# Computer-Assisted Instruction: Shift Registers

An interactive course on shift registers. Students read short lessons, take a five-question quiz
for each section, and finish with a timed final exam. Teachers get a dashboard that shows how the
class is doing. Built with Flask, MariaDB and Tailwind CSS.

> **Just a student?** You only need the link your teacher gave you.
> Example: https://techmaidgames.alwaysdata.net/shift_register

## Pick how you want to run it

| I want to... | Use | You need |
|---|---|---|
| Run it on my own computer (easiest) | [Option 1: Docker](#option-1-docker-recommended) | Docker Desktop |
| Install it on a computer that has no Git or no internet | [Option 2: Offline package](#option-2-offline-package) | Docker Desktop on that computer |
| Change the code | [Option 3: Without Docker](#option-3-without-docker-for-developers) | Python 3.12+, Node.js, MariaDB |
| Put it online for a class | [docs/DEPLOY-ALWAYSDATA.md](docs/DEPLOY-ALWAYSDATA.md) | A free alwaysdata account |

## Option 1: Docker (recommended)

1. **Install Docker Desktop** (Windows / macOS) or Docker Engine with the Compose plugin (Linux),
   then open it and wait until it says Docker is running.
2. **Get the project.** On GitHub click **Code → Download ZIP** and unzip it, or run
   `git clone https://github.com/pperpleyn/Shift_Register.git`.
3. **Run the setup script** in the project folder:
   - Windows: double-click **`setup.bat`**
   - macOS / Linux: open a terminal there and run **`sh setup.sh`**
4. **Wait for "Done"**, then open **http://localhost:5000**.
   The first run downloads and builds everything, so it takes a few minutes.

The script creates a `.env` file with random passwords and a teacher code for you.
You do not have to edit anything. Running the script again is safe: it keeps your existing `.env`.

## First login

The first start fills the database with sample accounts:

| Role | ID | Password |
|---|---|---|
| Teacher | `TUPC-00-0000` | `Teacher123!` |
| Student | `TUPC-24-0001` | `Password123!` |

- Guests can open lessons 1 and 2 without an account.
- To register, choose an ID that looks like `TUPC-24-0001` and a password of at least 8 characters.
- To register as a **teacher**, type the **teacher code** on the Register page. The setup script
  prints it, and it is saved in `.env` as `CAI_TEACHER_CODE`.
- **Change the sample passwords** before anyone else can reach the site.

## Everyday commands (Docker)

Run these in the project folder.

| To... | Command |
|---|---|
| Stop the app | `docker compose down` |
| Start it again | `docker compose up -d` |
| Watch the logs | `docker compose logs -f web` |
| Update after `git pull` | `docker compose up -d --build` |
| Erase everything and start fresh | `docker compose down -v` (**deletes all student data**) |

## Option 2: Offline package

For a computer that only needs to *run* the app.

- **On your computer:** run `scripts\build-dist.bat` (Windows) or `sh scripts/build-dist.sh`
  (macOS / Linux). It creates `dist-out/cai-dist.zip` (about 300 MB, so share it with a USB drive
  or cloud drive, not email).
- **On the other computer:** install Docker Desktop, unzip the package, then double-click
  `start.bat` (Windows) or run `sh start.sh`. Open http://localhost:5000.

The package has its own plain-language instructions in `README.txt`.

## Option 3: Without Docker (for developers)

You need Python 3.12+, Node.js (LTS) and a running MariaDB server.

```bash
git clone https://github.com/pperpleyn/Shift_Register.git
cd Shift_Register
python -m venv venv
venv\Scripts\activate            # macOS / Linux: source venv/bin/activate
pip install -r requirements.txt
npm ci
copy .env.example .env           # macOS / Linux: cp .env.example .env
```

Open `.env` and fill in `CAI_SECRET_KEY` and the `CAI_DB_*` lines for your MariaDB. Then:

```bash
npm run build:css                # or `npm run dev:css` while editing styles
python app.py                    # creates the tables on first run
```

Open http://127.0.0.1:5000.

## Troubleshooting

| What you see | What to do |
|---|---|
| "Docker is not installed" or "not running" | Install Docker Desktop, open it, and wait until it says it is running. Then run the script again. |
| `docker compose` is not recognized | Update Docker Desktop. On Linux, install the Docker Compose plugin. |
| The page will not load right after "Done" | Wait about a minute and refresh. Check progress with `docker compose logs -f web`. |
| Port 5000 is already in use | In `docker-compose.yml` change `"5000:8000"` to `"8080:8000"`, run `docker compose up -d`, and open http://localhost:8080. |
| Error: "Set CAI_... in .env" | Your `.env` is missing a value. Delete `.env` and run the setup script again (this makes new passwords, so also run `docker compose down -v` if the app already ran). |
| Forgot the teacher code | Open `.env` in a text editor and look for `CAI_TEACHER_CODE`. |
| Everything looks broken | `docker compose down -v`, delete `.env`, then run the setup script again. This **erases all data**. |

## Sharing the source code

Do not zip the project folder by hand. That also packs your `.env` (your passwords),
`node_modules` and `dist-out` (hundreds of megabytes). Use Git instead, which leaves them out:

```bash
git archive --format=zip -o Shift_Register.zip HEAD
```

## Before putting it on the public internet

- Change or delete the sample accounts (`TUPC-00-0000`, `TUPC-24-0001`).
- Keep `CAI_SECRET_KEY` long and random, and set your own `CAI_TEACHER_CODE`.
  Leave it empty to turn teacher sign-up off.
- Never commit `.env`.

## Project layout

```
setup.bat / setup.sh   One-click setup (creates .env, builds and starts the app)
app.py                 Flask routes
wsgi.py                Entry point for web hosts such as alwaysdata
config.py              Settings, read from the environment / .env
db.py                  Database helpers
mariaDBSetup.py        Creates or repairs the tables and adds sample data
content.py             Lessons and the question bank
templates/             Jinja pages
static/                css (input.css -> output.css), js, img
scripts/               make-env helpers and the offline-package builder
dist/                  Files that go into the offline package
docs/                  Deployment guides
Dockerfile, docker-compose.yml
```

## Credits

Background image: "mobo" by Joachim Schnurle.
