# Computer-Assisted Instruction - Shift Registers

Flask + MariaDB web app with a Tailwind CSS front end.

## Option A: Docker (recommended - works the same on any computer)

Requires Docker Desktop (or Docker Engine + Compose) and Git.

```bash
git clone <your-repo-url>
cd computer-assisted-instruction
cp .env.example .env        # Windows: copy .env.example .env
# edit .env: set CAI_SECRET_KEY, CAI_DB_PASSWORD, CAI_DB_ROOT_PASSWORD
docker compose up --build
```

Open http://localhost:5000. The database schema is created on first start.
Stop with `Ctrl+C`; remove containers with `docker compose down`
(add `-v` to also delete the database data).

## Option B: Run without Docker

Requires Python 3.12+, Node.js LTS, and a running MariaDB.

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
npm ci
copy .env.example .env           # macOS/Linux: cp .env.example .env
# edit .env: DB host/user/password, secret key
npm run build:css                # or `npm run dev:css` while editing styles
python app.py
```

## Project layout

```
app.py              Flask routes
config.py           Settings (read from environment / .env)
db.py               Database helpers
mariaDBSetup.py     Creates/repairs the schema and seeds sample data
content.py          Lessons and question bank
templates/          Jinja pages
static/             css (input.css -> generated output.css), js, img
Dockerfile, docker-compose.yml
```

## Before deploying anywhere public

- `mariaDBSetup.py` seeds a default teacher (`TUPC-00-0000`) and sample students
  with known passwords. Change or remove them.
- Set a real `CAI_SECRET_KEY` and a strong `CAI_TEACHER_CODE`.

## Credits

Background image: "mobo" by Joachim Schnurle.

## Handing the app to another computer (no source, no build)

```bash
scripts\build-dist.bat        # Windows   (macOS/Linux: sh scripts/build-dist.sh)
```

This creates `dist-out/cai-dist.zip` containing the app image, the MariaDB image,
a compose file, and `start.bat` / `start.sh`. On the target computer: install
Docker, unzip, run the start script. Bump the `cai-web:1.0` tag in
`docker-compose.yml` and `dist/docker-compose.yml` when you release a new version.

Alternative: publish the image to a registry (Docker Hub / GitHub Container
Registry) with `docker push` and let others `docker pull` it.
