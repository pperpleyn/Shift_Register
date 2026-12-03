import hashlib
import hmac
import json
import random
import re
import secrets
import sys
from functools import wraps

import pymysql
from flask import (Flask, abort, flash, g, jsonify, make_response, redirect,
                   render_template, request, session, url_for)
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

import config
import db
from content import EXAM_BANK, SECTIONS
from mariaDBSetup import ensure_schema

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

SECTION_BY_ID = {s["id"]: s for s in SECTIONS}
QUESTIONS = {q["id"]: q for s in SECTIONS for q in s["quiz"]}
QUESTIONS.update({q["id"]: q for q in EXAM_BANK})

ID_RE = re.compile(config.ID_PATTERN)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ---------------------------------------------------------------- helpers
def current_user():
    if "user" not in g:
        g.user = None
        uid = session.get("user_id")
        if uid:
            try:
                g.user = db.query(
                    "SELECT id, first_name, last_name, student_id, email, role, created_at "
                    "FROM users WHERE id=%s", (uid,), one=True)
            except pymysql.MySQLError:
                g.user = None
            else:
                if g.user is None:
                    session.pop("user_id", None)
    return g.user


def is_guest():
    return bool(session.get("guest")) and not session.get("user_id")


def can_open(section_id):
    return bool(current_user()) or section_id in config.GUEST_SECTIONS


def access_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        if not (current_user() or is_guest()):
            flash("Log in or continue as a guest to open the lessons.", "error")
            return redirect(url_for("login"))
        return f(*a, **k)
    return wrapper


def user_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        if not current_user():
            flash("That area is for registered students only.", "error")
            return redirect(url_for("lessons" if is_guest() else "login"))
        return f(*a, **k)
    return wrapper


def student_required(f):
    """Registered students only. Teachers are sent to their own dashboard."""
    @wraps(f)
    def wrapper(*a, **k):
        user = current_user()
        if not user:
            flash("That area is for registered students only.", "error")
            return redirect(url_for("lessons" if is_guest() else "login"))
        if user["role"] == "teacher":
            return redirect(url_for("teacher_dashboard"))
        return f(*a, **k)
    return wrapper


def teacher_required(f):
    @wraps(f)
    def wrapper(*a, **k):
        user = current_user()
        if not user:
            flash("Log in with a teacher account to open that page.", "error")
            return redirect(url_for("login"))
        if user["role"] != "teacher":
            flash("That page is for teachers only.", "error")
            return redirect(url_for("dashboard"))
        return f(*a, **k)
    return wrapper


def opt_token(qid, text):
    """Opaque id for an answer option, so the page never reveals which one is right."""
    msg = f"{qid}|{text}".encode()
    return hmac.new(app.secret_key.encode(), msg, hashlib.sha256).hexdigest()[:12]


def public_question(q):
    options = [q["correct"]] + q["wrong"]
    random.shuffle(options)
    return {"id": q["id"], "q": q["q"],
            "options": [{"text": t, "token": opt_token(q["id"], t)} for t in options]}


def grade(questions, answers):
    score, results = 0, []
    for q in questions:
        correct_token = opt_token(q["id"], q["correct"])
        given = answers.get(q["id"])
        ok = isinstance(given, str) and hmac.compare_digest(given, correct_token)
        score += ok
        results.append({"id": q["id"], "q": q["q"], "correct": ok, "answer": q["correct"],
                        "correct_token": correct_token, "why": q["why"]})
    return score, results


def no_store(html):
    resp = make_response(html)
    resp.headers["Cache-Control"] = "no-store"
    return resp


def clean_profile(form):
    first = form.get("first_name", "").strip()
    last = form.get("last_name", "").strip()
    email = form.get("email", "").strip() or None
    errors = []
    if not first or len(first) > 60:
        errors.append("Enter a first name (up to 60 characters).")
    if not last or len(last) > 60:
        errors.append("Enter a last name (up to 60 characters).")
    if email and (len(email) > 120 or not EMAIL_RE.match(email)):
        errors.append("That email address does not look right.")
    return first, last, email, errors


# ---------------------------------------------------------------- hooks
@app.before_request
def csrf_protect():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    if request.method == "POST":
        sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token") or ""
        if not hmac.compare_digest(sent, session["csrf"]):
            abort(400, "Your session expired. Go back, refresh the page and try again.")


@app.context_processor
def inject():
    user = current_user()
    return dict(user=user, is_guest=is_guest(), is_teacher=bool(user and user['role'] == 'teacher'),
                csrf_token=lambda: session.get("csrf", ""),
                pass_mark=config.PASS_MARK, guest_sections=sorted(config.GUEST_SECTIONS))


@app.errorhandler(HTTPException)
def http_error(e):
    return render_template("error.html", code=e.code, message=e.description), e.code


@app.errorhandler(pymysql.MySQLError)
def db_error(e):
    app.logger.exception(e)
    return render_template("error.html", code=503,
                           message="The database is unavailable. Make sure MariaDB is running, then refresh."), 503


# ---------------------------------------------------------------- public pages
@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/credits")
def credits():
    return render_template("credits.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        return redirect(url_for("lessons"))
    if request.method == "POST":
        ident = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")
        row = db.query("SELECT * FROM users WHERE student_id=%s OR email=%s",
                       (ident.upper(), ident), one=True) if ident else None
        if row and check_password_hash(row["password_hash"], password):
            session.clear()
            session["user_id"] = row["id"]
            flash(f"Welcome back, {row['first_name']}!", "success")
            return redirect(url_for("teacher_dashboard" if row["role"] == "teacher" else "dashboard"))
        flash("ID number/email or password is incorrect.", "error")
    return render_template("login.html")


@app.post("/guest")
def guest():
    session.clear()
    session["guest"] = True
    flash("You are in guest mode: Parts 1 and 2 are open and progress stays in this browser.", "success")
    return redirect(url_for("lessons"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("lessons"))
    form = {}
    if request.method == "POST":
        first, last, email, errors = clean_profile(request.form)
        student_id = request.form.get("student_id", "").strip().upper()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        teacher_code = request.form.get("teacher_code", "").strip()
        role = "student"
        if teacher_code:
            if config.TEACHER_CODE and hmac.compare_digest(teacher_code.encode(), config.TEACHER_CODE.encode()):
                role = "teacher"
            else:
                errors.append("The teacher code is incorrect.")
        form = {"first_name": first, "last_name": last, "student_id": student_id, "email": email or ""}
        if not ID_RE.match(student_id):
            errors.append("ID number must look like TUPC-00-0000.")
        if len(password) < 8:
            errors.append("Password needs at least 8 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")
        if not errors:
            try:
                db.insert("INSERT INTO users (first_name, last_name, student_id, email, role, password_hash) "
                          "VALUES (%s,%s,%s,%s,%s,%s)",
                          (first, last, student_id, email, role, generate_password_hash(password)))
            except pymysql.err.IntegrityError as exc:
                errors.append("That ID number is already registered." if "student_id" in str(exc)
                              else "That email address is already used.")
            else:
                flash("Teacher account created. Log in to open the class dashboard." if role == "teacher"
                      else "Account created. Log in to start learning.", "success")
                return redirect(url_for("login"))
        for e in errors:
            flash(e, "error")
    return render_template("register.html", form=form, teacher_signup=bool(config.TEACHER_CODE))


@app.post("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("landing"))


# ---------------------------------------------------------------- lessons
@app.route("/lessons")
@access_required
def lessons():
    user = current_user()
    progress = {}
    if user:
        for r in db.query("SELECT section_id, best_score, attempts, completed "
                          "FROM section_progress WHERE user_id=%s", (user["id"],)):
            progress[str(r["section_id"])] = {"best": r["best_score"], "attempts": r["attempts"],
                                              "completed": bool(r["completed"])}
    available = [s["id"] for s in SECTIONS if can_open(s["id"])]
    return render_template("lessons.html", sections=SECTIONS, progress=progress, available=available)


@app.route("/lessons/<int:sid>")
@access_required
def lesson(sid):
    section = SECTION_BY_ID.get(sid) or abort(404)
    if not can_open(sid):
        flash("Register to unlock this part of the course.", "error")
        return redirect(url_for("lessons"))
    questions = [public_question(q) for q in section["quiz"]]
    nxt = sid + 1
    next_url = url_for("lesson", sid=nxt) if nxt in SECTION_BY_ID and can_open(nxt) else None
    return render_template("lesson.html", section=section, questions=questions, next_url=next_url)


@app.post("/api/quiz/<int:sid>")
def quiz_api(sid):
    user = current_user()
    if not (user or is_guest()):
        return jsonify(error="Please log in first."), 401
    section = SECTION_BY_ID.get(sid)
    if not section or not can_open(sid):
        return jsonify(error="Section not available."), 403
    answers = (request.get_json(silent=True) or {}).get("answers", {})
    score, results = grade(section["quiz"], answers if isinstance(answers, dict) else {})
    passed = score >= config.PASS_MARK
    if user and user["role"] == "student":
        db.execute(
            "INSERT INTO section_progress (user_id, section_id, best_score, last_score, attempts, completed) "
            "VALUES (%s,%s,%s,%s,1,%s) "
            "ON DUPLICATE KEY UPDATE best_score=GREATEST(best_score, VALUES(best_score)), "
            "last_score=VALUES(last_score), attempts=attempts+1, completed=GREATEST(completed, VALUES(completed))",
            (user["id"], sid, score, score, int(passed)))
    return jsonify(score=score, total=len(results), passed=passed, results=results)


# ---------------------------------------------------------------- final exam
@app.route("/exam")
@student_required
def exam_intro():
    attempts = db.query("SELECT score, total, taken_at FROM exam_attempts WHERE user_id=%s "
                        "ORDER BY taken_at DESC, id DESC LIMIT 3", (current_user()["id"],))
    return render_template("exam.html", attempts=attempts, pool=len(EXAM_BANK),
                           count=config.EXAM_QUESTIONS, minutes=config.EXAM_MINUTES)


@app.post("/exam/start")
@student_required
def exam_start():
    uid = current_user()["id"]
    db.execute("UPDATE exam_sessions SET state='dropped' WHERE user_id=%s AND state IN ('issued','active')", (uid,))
    picked = random.sample(EXAM_BANK, config.EXAM_QUESTIONS)
    token = secrets.token_hex(16)
    db.insert("INSERT INTO exam_sessions (token, user_id, question_ids, state) VALUES (%s,%s,%s,'issued')",
              (token, uid, json.dumps([q["id"] for q in picked])))
    session["exam_token"] = token
    return redirect(url_for("exam_take"))


@app.route("/exam/take")
@student_required
def exam_take():
    uid = current_user()["id"]
    token = session.pop("exam_token", None)          # a page load can only happen once
    row = db.query("SELECT * FROM exam_sessions WHERE token=%s AND user_id=%s", (token, uid), one=True) if token else None
    if not row or row["state"] != "issued":
        if row and row["state"] == "active":
            db.execute("UPDATE exam_sessions SET state='dropped' WHERE token=%s", (token,))
        return no_store(render_template("exam_dropped.html"))
    db.execute("UPDATE exam_sessions SET state='active', started_at=NOW() WHERE token=%s", (token,))
    questions = [public_question(QUESTIONS[i]) for i in json.loads(row["question_ids"])]
    random.shuffle(questions)
    return no_store(render_template("exam_take.html", questions=questions, token=token,
                                    seconds=config.EXAM_MINUTES * 60))


@app.post("/api/exam/submit")
def exam_submit():
    user = current_user()
    if not user:
        return jsonify(error="Please log in first."), 401
    data = request.get_json(silent=True) or {}
    token = str(data.get("token", ""))
    row = db.query("SELECT *, TIMESTAMPDIFF(SECOND, started_at, NOW()) AS elapsed "
                   "FROM exam_sessions WHERE token=%s AND user_id=%s", (token, user["id"]), one=True)
    if not row or row["state"] != "active":
        return jsonify(error="This exam session is no longer active."), 409
    if row["elapsed"] > config.EXAM_MINUTES * 60 + 20:
        db.execute("UPDATE exam_sessions SET state='dropped' WHERE token=%s", (token,))
        return jsonify(error="The time limit was exceeded."), 409
    if not db.execute("UPDATE exam_sessions SET state='submitted' WHERE token=%s AND state='active'", (token,)):
        return jsonify(error="This exam was already submitted."), 409
    questions = [QUESTIONS[i] for i in json.loads(row["question_ids"])]
    answers = data.get("answers", {})
    score, results = grade(questions, answers if isinstance(answers, dict) else {})
    db.insert("INSERT INTO exam_attempts (user_id, score, total, duration_seconds) VALUES (%s,%s,%s,%s)",
              (user["id"], score, len(questions), max(0, int(row["elapsed"]))))
    return jsonify(score=score, total=len(questions), results=results)


@app.post("/api/exam/abort")
def exam_abort():
    """Called with navigator.sendBeacon when the student leaves, refreshes or switches tab."""
    user = current_user()
    if user:
        db.execute("UPDATE exam_sessions SET state='dropped' "
                   "WHERE token=%s AND user_id=%s AND state IN ('issued','active')",
                   (request.form.get("token", ""), user["id"]))
    return "", 204


# ---------------------------------------------------------------- dashboard
@app.route("/dashboard")
@student_required
def dashboard():
    user = current_user()
    rows = db.query("SELECT section_id, best_score, last_score, attempts, completed "
                    "FROM section_progress WHERE user_id=%s", (user["id"],))
    by_sid = {r["section_id"]: r for r in rows}
    attempts = db.query("SELECT score, total, duration_seconds, taken_at FROM exam_attempts "
                        "WHERE user_id=%s ORDER BY taken_at ASC, id ASC", (user["id"],))
    scores = [a["score"] for a in attempts]
    chart = {
        "total_sections": len(SECTIONS),
        "completed": sum(1 for r in rows if r["completed"]),
        "section_labels": [f"Part {s['id']}" for s in SECTIONS],
        "section_best": [by_sid[s["id"]]["best_score"] if s["id"] in by_sid else 0 for s in SECTIONS],
        "exam_labels": [a["taken_at"].strftime("%b %d") for a in attempts],
        "exam_scores": scores,
    }
    stats = {
        "completed": chart["completed"], "total": len(SECTIONS),
        "best": max(scores) if scores else None,
        "average": round(sum(scores) / len(scores), 1) if scores else None,
        "attempts": len(scores),
    }
    recent = [{"when": a["taken_at"].strftime("%b %d, %Y %H:%M"), "score": a["score"], "total": a["total"],
               "time": f"{a['duration_seconds'] // 60}m {a['duration_seconds'] % 60:02d}s"}
              for a in reversed(attempts[-8:])]
    return render_template("dashboard.html", chart=chart, stats=stats, recent=recent,
                           sections=SECTIONS, by_sid=by_sid)


@app.post("/dashboard/profile")
@user_required
def profile_update():
    first, last, email, errors = clean_profile(request.form)
    if not errors:
        try:
            db.execute("UPDATE users SET first_name=%s, last_name=%s, email=%s WHERE id=%s",
                       (first, last, email, current_user()["id"]))
            flash("Profile updated.", "success")
        except pymysql.err.IntegrityError:
            errors.append("That email address is already used.")
    for e in errors:
        flash(e, "error")
    return redirect(url_for("dashboard"))


@app.post("/dashboard/password")
@user_required
def password_update():
    uid = current_user()["id"]
    row = db.query("SELECT password_hash FROM users WHERE id=%s", (uid,), one=True)
    new, confirm = request.form.get("new_password", ""), request.form.get("confirm_password", "")
    if not check_password_hash(row["password_hash"], request.form.get("current_password", "")):
        flash("Your current password is incorrect.", "error")
    elif len(new) < 8:
        flash("The new password needs at least 8 characters.", "error")
    elif new != confirm:
        flash("The new passwords do not match.", "error")
    else:
        db.execute("UPDATE users SET password_hash=%s WHERE id=%s", (generate_password_hash(new), uid))
        flash("Password changed.", "success")
    return redirect(url_for("dashboard"))


@app.post("/dashboard/reset")
@student_required
def progress_reset():
    uid = current_user()["id"]
    db.execute("DELETE FROM section_progress WHERE user_id=%s", (uid,))
    db.execute("DELETE FROM exam_attempts WHERE user_id=%s", (uid,))
    flash("Your progress and exam history were cleared.", "success")
    return redirect(url_for("dashboard"))


@app.post("/dashboard/delete")
@student_required
def account_delete():
    uid = current_user()["id"]
    row = db.query("SELECT password_hash FROM users WHERE id=%s", (uid,), one=True)
    if not check_password_hash(row["password_hash"], request.form.get("password", "")):
        flash("Password incorrect. Your account was not deleted.", "error")
        return redirect(url_for("dashboard"))
    db.execute("DELETE FROM users WHERE id=%s", (uid,))
    session.clear()
    flash("Your account was deleted.", "success")
    return redirect(url_for("landing"))


# ---------------------------------------------------------------- teacher side
SECTION_POINTS = len(SECTIONS) * 5            # best quiz score of every part
EXAM_POINTS = config.EXAM_QUESTIONS           # best final-exam score
MAX_POINTS = SECTION_POINTS + EXAM_POINTS


def get_class_size():
    row = db.query("SELECT value FROM settings WHERE name='class_size'", one=True)
    try:
        return max(0, int(row["value"])) if row else config.DEFAULT_CLASS_SIZE
    except (TypeError, ValueError):
        return config.DEFAULT_CLASS_SIZE


def class_overview():
    """Everything the teacher pages need, computed once."""
    students = db.query("SELECT id, first_name, last_name, student_id, email, created_at "
                        "FROM users WHERE role='student'")
    progress = {}
    for r in db.query("SELECT user_id, section_id, best_score, completed FROM section_progress"):
        progress.setdefault(r["user_id"], {})[r["section_id"]] = r
    exams = {r["user_id"]: r for r in db.query(
        "SELECT user_id, MAX(score) AS best, AVG(score) AS average, COUNT(*) AS n "
        "FROM exam_attempts GROUP BY user_id")}

    rows = []
    for st in students:
        mine = progress.get(st["id"], {})
        ex = exams.get(st["id"])
        completed = sum(1 for r in mine.values() if r["completed"])
        lesson_pts = sum(r["best_score"] for r in mine.values())
        exam_best = int(ex["best"]) if ex else None
        points = lesson_pts + (exam_best or 0)
        started = bool(mine) or bool(ex)
        rows.append({
            "id": st["id"], "student_id": st["student_id"], "email": st["email"],
            "created_at": st["created_at"], "name": f"{st['last_name']}, {st['first_name']}",
            "full_name": f"{st['first_name']} {st['last_name']}",
            "completed": completed, "progress_pct": round(completed / len(SECTIONS) * 100),
            "lesson_pts": lesson_pts, "exam_best": exam_best,
            "exam_avg": round(float(ex["average"]), 1) if ex else None,
            "exam_n": int(ex["n"]) if ex else 0,
            "points": points, "percent": round(points / MAX_POINTS * 100),
            "started": started,
            "status": ("completed" if completed == len(SECTIONS)
                       else "in_progress" if started else "not_started"),
            "rank": None,
        })

    # standard competition ranking (1, 2, 2, 4) among students who have started
    ranked = sorted((r for r in rows if r["started"]), key=lambda r: (-r["points"], r["name"].lower()))
    prev_points, prev_rank = None, 0
    for i, r in enumerate(ranked, start=1):
        r["rank"] = prev_rank if r["points"] == prev_points else i
        prev_points, prev_rank = r["points"], r["rank"]
    unranked = sorted((r for r in rows if not r["started"]), key=lambda r: r["name"].lower())
    ordered = ranked + unranked

    class_size = get_class_size()
    registered = len(rows)
    section_avg = []
    for s in SECTIONS:
        vals = [progress[r["id"]][s["id"]]["best_score"] for r in rows
                if s["id"] in progress.get(r["id"], {})]
        section_avg.append(round(sum(vals) / len(vals), 1) if vals else 0)
    bests = [r["exam_best"] for r in rows if r["exam_best"] is not None]

    summary = {
        "class_size": class_size, "registered": registered,
        "not_registered": max(0, class_size - registered),
        "over_capacity": registered > class_size,
        "not_started": sum(1 for r in rows if r["status"] == "not_started"),
        "in_progress": sum(1 for r in rows if r["status"] == "in_progress"),
        "completed_all": sum(1 for r in rows if r["status"] == "completed"),
        "ranked": len(ranked),
        "avg_percent": round(sum(r["percent"] for r in ranked) / len(ranked)) if ranked else None,
        "exam_takers": len(bests),
        "exam_avg": round(sum(bests) / len(bests), 1) if bests else None,
    }
    chart = {
        "status_labels": ["Not registered", "Registered, not started", "In progress", "Completed all parts"],
        "status_data": [summary["not_registered"], summary["not_started"],
                        summary["in_progress"], summary["completed_all"]],
        "section_labels": [f"Part {s['id']}" for s in SECTIONS],
        "section_avg": section_avg,
    }
    return {"students": ordered, "summary": summary, "chart": chart}


@app.route("/teacher")
@teacher_required
def teacher_dashboard():
    return render_template("teacher.html", max_points=MAX_POINTS, **class_overview())


@app.post("/teacher/class-size")
@teacher_required
def class_size_update():
    raw = request.form.get("class_size", "").strip()
    if not raw.isdigit() or int(raw) > 1000:
        flash("Enter a whole number from 0 to 1000.", "error")
    else:
        db.execute("INSERT INTO settings (name, value) VALUES ('class_size', %s) "
                   "ON DUPLICATE KEY UPDATE value=VALUES(value)", (raw,))
        flash("Class size updated.", "success")
    return redirect(url_for("teacher_dashboard"))


@app.route("/teacher/student/<int:uid>")
@teacher_required
def teacher_student(uid):
    overview = class_overview()
    student = next((r for r in overview["students"] if r["id"] == uid), None) or abort(404)
    rows = db.query("SELECT section_id, best_score, last_score, attempts, completed, updated_at "
                    "FROM section_progress WHERE user_id=%s", (uid,))
    by_sid = {r["section_id"]: r for r in rows}
    attempts = db.query("SELECT score, total, duration_seconds, taken_at FROM exam_attempts "
                        "WHERE user_id=%s ORDER BY taken_at ASC, id ASC", (uid,))
    chart = {
        "section_labels": [f"Part {s['id']}" for s in SECTIONS],
        "section_best": [by_sid[s["id"]]["best_score"] if s["id"] in by_sid else 0 for s in SECTIONS],
        "exam_labels": [a["taken_at"].strftime("%b %d") for a in attempts],
        "exam_scores": [a["score"] for a in attempts],
    }
    history = [{"when": a["taken_at"].strftime("%b %d, %Y %H:%M"), "score": a["score"], "total": a["total"],
                "time": f"{a['duration_seconds'] // 60}m {a['duration_seconds'] % 60:02d}s"}
               for a in reversed(attempts)]
    return render_template("teacher_student.html", stu=student, sections=SECTIONS, by_sid=by_sid,
                           chart=chart, history=history, summary=overview["summary"],
                           max_points=MAX_POINTS)


# ---------------------------------------------------------------- launch
if __name__ == "__main__":
    try:
        ensure_schema()
    except pymysql.MySQLError as exc:
        print(f"\n[!] Could not prepare MariaDB: {exc}\n"
              "    Start MariaDB and check the CAI_DB_* values in config.py, then run again.\n")
        sys.exit(1)
    app.run(debug=True)
