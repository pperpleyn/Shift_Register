"""
mariaDBSetup.py - makes sure MariaDB has a schema this app can use.

* app.py calls ensure_schema() on every launch.
* If the database/tables are missing or incompatible (missing columns), it
    1. creates the database if needed,
    2. copies any incompatible tables to bak_<timestamp>_<table>,
    3. creates fresh tables,
    4. inserts sample data.
* If the schema is already compatible, it does nothing.

* Databases made by an earlier version are upgraded in place (adds users.role and
  the settings table) without losing data.
* If no teacher account exists, a default one is created (see TEACHER_* below).

Run it by hand:
    python mariaDBSetup.py                              # check / create / upgrade
    python mariaDBSetup.py --reset                      # back up and rebuild everything with sample data
    python mariaDBSetup.py --make-teacher TUPC-24-0001  # promote an existing account to teacher
"""
import sys
from datetime import datetime

from werkzeug.security import generate_password_hash

import config
from db import connect

ENGINE = "ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"

# table name -> (CREATE statement, columns the app needs)
TABLES = {
    "users": (
        f"""CREATE TABLE users (
            id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            first_name    VARCHAR(60)  NOT NULL,
            last_name     VARCHAR(60)  NOT NULL,
            student_id    CHAR(12)     NOT NULL UNIQUE,
            email         VARCHAR(120) NULL UNIQUE,
            role          ENUM('student','teacher') NOT NULL DEFAULT 'student',
            password_hash VARCHAR(255) NOT NULL,
            created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) {ENGINE}""",
        {"id", "first_name", "last_name", "student_id", "email", "role", "password_hash", "created_at"},
    ),
    "section_progress": (
        f"""CREATE TABLE section_progress (
            user_id     INT UNSIGNED     NOT NULL,
            section_id  TINYINT UNSIGNED NOT NULL,
            best_score  TINYINT UNSIGNED NOT NULL DEFAULT 0,
            last_score  TINYINT UNSIGNED NOT NULL DEFAULT 0,
            attempts    INT UNSIGNED     NOT NULL DEFAULT 0,
            completed   TINYINT(1)       NOT NULL DEFAULT 0,
            updated_at  TIMESTAMP        NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, section_id),
            CONSTRAINT fk_progress_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) {ENGINE}""",
        {"user_id", "section_id", "best_score", "last_score", "attempts", "completed", "updated_at"},
    ),
    "exam_attempts": (
        f"""CREATE TABLE exam_attempts (
            id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
            user_id          INT UNSIGNED NOT NULL,
            score            TINYINT UNSIGNED NOT NULL,
            total            TINYINT UNSIGNED NOT NULL,
            duration_seconds INT UNSIGNED NOT NULL DEFAULT 0,
            taken_at         TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_attempt_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) {ENGINE}""",
        {"id", "user_id", "score", "total", "duration_seconds", "taken_at"},
    ),
    "exam_sessions": (
        f"""CREATE TABLE exam_sessions (
            token        CHAR(32)     NOT NULL PRIMARY KEY,
            user_id      INT UNSIGNED NOT NULL,
            question_ids TEXT         NOT NULL,
            state        ENUM('issued','active','submitted','dropped') NOT NULL DEFAULT 'issued',
            started_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
            CONSTRAINT fk_session_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        ) {ENGINE}""",
        {"token", "user_id", "question_ids", "state", "started_at"},
    ),
    "settings": (
        f"""CREATE TABLE settings (
            name  VARCHAR(40)  NOT NULL PRIMARY KEY,
            value VARCHAR(255) NOT NULL
        ) {ENGINE}""",
        {"name", "value"},
    ),
}
ORDER = ["users", "section_progress", "exam_attempts", "exam_sessions", "settings"]

# Default teacher account (created only when no teacher exists yet)
TEACHER_ID, TEACHER_EMAIL, TEACHER_PASSWORD = "TUPC-00-0000", "teacher@example.com", "Teacher123!"


def _log(msg):
    print(f"[mariaDBSetup] {msg}")


def _create_database():
    conn = connect(with_db=False)
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{config.DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        conn.close()


def _table_columns(cur, name):
    cur.execute(
        "SELECT COLUMN_NAME AS c FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s",
        (config.DB_NAME, name),
    )
    return {r["c"] for r in cur.fetchall()}


def find_problems(conn):
    """Return a list of human-readable reasons the schema is not usable."""
    problems = []
    with conn.cursor() as cur:
        for name in ORDER:
            have = _table_columns(cur, name)
            if not have:
                problems.append(f"table '{name}' is missing")
            else:
                missing = TABLES[name][1] - have
                if missing:
                    problems.append(f"table '{name}' lacks columns: {', '.join(sorted(missing))}")
    return problems


def _migrate(conn):
    """Non-destructive upgrades for a database created by an earlier version."""
    with conn.cursor() as cur:
        users = _table_columns(cur, "users")
        if not users:
            return
        if "role" not in users:
            cur.execute("ALTER TABLE users ADD COLUMN role ENUM('student','teacher') "
                        "NOT NULL DEFAULT 'student' AFTER email")
            _log("upgraded: added users.role")
        if not _table_columns(cur, "settings"):
            cur.execute(TABLES["settings"][0])
            _log("upgraded: created table 'settings'")


def ensure_teacher(conn):
    """Make sure at least one teacher account exists."""
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS n FROM users WHERE role='teacher'")
        if cur.fetchone()["n"]:
            return False
        cur.execute("SELECT id FROM users WHERE student_id=%s OR email=%s", (TEACHER_ID, TEACHER_EMAIL))
        if cur.fetchone():
            _log("no teacher account yet. Promote one with: python mariaDBSetup.py --make-teacher TUPC-XX-XXXX")
            return False
        cur.execute(
            "INSERT INTO users (first_name, last_name, student_id, email, role, password_hash) "
            "VALUES ('Teacher','Account',%s,%s,'teacher',%s)",
            (TEACHER_ID, TEACHER_EMAIL, generate_password_hash(TEACHER_PASSWORD)),
        )
        _log(f"created default teacher  ->  log in with {TEACHER_ID} / {TEACHER_PASSWORD} (change the password!)")
        return True


def make_teacher(student_id):
    conn = connect()
    try:
        with conn.cursor() as cur:
            n = cur.execute("UPDATE users SET role='teacher' WHERE student_id=%s", (student_id.upper(),))
        _log(f"{student_id.upper()} is now a teacher" if n else f"no user with ID {student_id.upper()}")
    finally:
        conn.close()


def _backup_and_drop(conn):
    stamp = datetime.now().strftime("%Y%m%d%H%M%S")
    with conn.cursor() as cur:
        cur.execute("SET FOREIGN_KEY_CHECKS=0")
        for name in reversed(ORDER):
            cur.execute(
                "SELECT COUNT(*) AS n FROM information_schema.TABLES "
                "WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s",
                (config.DB_NAME, name),
            )
            if cur.fetchone()["n"]:
                cur.execute(f"CREATE TABLE `bak_{stamp}_{name}` AS SELECT * FROM `{name}`")
                cur.execute(f"DROP TABLE `{name}`")
                _log(f"backed up old '{name}' to bak_{stamp}_{name}")
        cur.execute("SET FOREIGN_KEY_CHECKS=1")


def _create_tables(conn):
    with conn.cursor() as cur:
        for name in ORDER:
            cur.execute(TABLES[name][0])
            _log(f"created table '{name}'")


def seed_sample_data(conn):
    pw = generate_password_hash("Password123!")
    teacher_pw = generate_password_hash(TEACHER_PASSWORD)
    people = [  # first, last, id, email, role
        ("Teacher", "Account", TEACHER_ID, TEACHER_EMAIL, "teacher"),
        ("Juan", "Dela Cruz", "TUPC-24-0001", "juan.delacruz@example.com", "student"),
        ("Maria", "Santos", "TUPC-24-0002", None, "student"),
        ("Carlo", "Reyes", "TUPC-24-0003", None, "student"),
        ("Bea", "Lim", "TUPC-24-0004", None, "student"),
        ("Paolo", "Cruz", "TUPC-24-0005", None, "student"),   # registered, has not started
    ]
    with conn.cursor() as cur:
        ids = {}
        for first, last, sid, email, role in people:
            cur.execute(
                "INSERT INTO users (first_name, last_name, student_id, email, role, password_hash) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (first, last, sid, email, role, teacher_pw if role == "teacher" else pw),
            )
            ids[sid] = cur.lastrowid
        juan, maria, carlo, bea = (ids[f"TUPC-24-000{i}"] for i in (1, 2, 3, 4))

        cur.executemany(
            "INSERT INTO section_progress "
            "(user_id, section_id, best_score, last_score, attempts, completed) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            [
                (juan, 1, 5, 5, 2, 1), (juan, 2, 4, 4, 1, 1), (juan, 3, 3, 2, 3, 1),
                (maria, 1, 3, 3, 1, 1),
                (carlo, 1, 4, 4, 1, 1), (carlo, 2, 5, 5, 1, 1), (carlo, 3, 5, 5, 2, 1), (carlo, 4, 4, 4, 1, 1),
                (bea, 1, 5, 5, 1, 1), (bea, 2, 2, 2, 2, 0),
            ],
        )
        for uid, score, secs, days_ago in [
            (juan, 11, 620, 14), (juan, 14, 540, 10), (juan, 16, 500, 6), (juan, 18, 455, 2),
            (maria, 12, 700, 5), (carlo, 17, 480, 4), (carlo, 19, 430, 1),
        ]:
            cur.execute(
                "INSERT INTO exam_attempts (user_id, score, total, duration_seconds, taken_at) "
                "VALUES (%s,%s,20,%s, NOW() - INTERVAL %s DAY)",
                (uid, score, secs, days_ago),
            )
        cur.execute("INSERT INTO settings (name, value) VALUES ('class_size', '30')")
    _log("sample data inserted")
    _log(f"  teacher: {TEACHER_ID} / {TEACHER_PASSWORD}")
    _log("  student: TUPC-24-0001 / Password123!")


def ensure_schema(force=False):
    """Create/repair the schema. Returns True if anything was (re)built."""
    _create_database()
    conn = connect()
    try:
        if not force:
            _migrate(conn)
        problems = ["forced rebuild requested"] if force else find_problems(conn)
        if not problems:
            ensure_teacher(conn)
            _log("schema OK - nothing to do")
            return False
        for p in problems:
            _log(f"problem: {p}")
        _backup_and_drop(conn)
        _create_tables(conn)
        seed_sample_data(conn)
        return True
    finally:
        conn.close()


if __name__ == "__main__":
    try:
        if "--make-teacher" in sys.argv:
            make_teacher(sys.argv[sys.argv.index("--make-teacher") + 1])
        else:
            ensure_schema(force="--reset" in sys.argv)
    except Exception as exc:  # noqa: BLE001
        _log(f"FAILED: {exc}")
        _log("Is MariaDB running, and are the CAI_DB_* settings in config.py correct?")
        sys.exit(1)
