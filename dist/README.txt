Computer-Assisted Instruction - install on this computer
========================================================
1. Install Docker Desktop (Windows/macOS) or Docker Engine + Compose (Linux)
   and make sure it is running.
2. Windows: double-click start.bat      macOS/Linux: sh start.sh
3. First run asks you to fill in .env (secret key + passwords).
4. Open http://localhost:5000

Stop:             docker compose down
Stop + wipe data: docker compose down -v
Logs:             docker compose logs -f web
Update:           replace cai-images.tar with the new one, run start again
                  (your database is kept in a Docker volume).
