"""Central settings. Override any of them with environment variables (CAI_*)."""
import os
import secrets

# Local runs: read settings from a .env file if python-dotenv is installed.
# Real environment variables (e.g. from Docker Compose) always win.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# No secrets live in this file. Set them in .env (see .env.example).
# If no key is set, a random one is used (fine for dev: logins reset on restart).
SECRET_KEY = os.environ.get("CAI_SECRET_KEY") or secrets.token_urlsafe(48)

# ---- MariaDB connection ----
DB_HOST = os.environ.get("CAI_DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("CAI_DB_PORT", "3306"))
DB_USER = os.environ.get("CAI_DB_USER", "root")
DB_PASSWORD = os.environ.get("CAI_DB_PASSWORD", "1126")
DB_NAME = os.environ.get("CAI_DB_NAME", "cai_shift_registers")

# ---- App rules ----
ID_PATTERN = r"^TUPC-\d{2}-\d{4}$"   # TUPC-00-0000
PASS_MARK = 3                         # correct answers (out of 5) to complete a section
EXAM_QUESTIONS = 20                   # items shown in the final exam
EXAM_MINUTES = 20                     # time limit of the final exam
GUEST_SECTIONS = {1, 2}               # sections a guest may open

# ---- Teacher side ----
# Secret code that lets a teacher register themselves. Give it only to teachers.
# Leave it empty to turn teacher self-registration OFF.
TEACHER_CODE = os.environ.get("CAI_TEACHER_CODE", "admin@123")
DEFAULT_CLASS_SIZE = 40               # used until the teacher types their own number on the dashboard
