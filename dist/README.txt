Computer-Assisted Instruction (Shift Registers) - install on this computer
==========================================================================

You need: Docker Desktop (Windows / macOS) or Docker Engine + Compose (Linux).
Nothing else. No internet is needed after Docker is installed.

1. Install Docker Desktop and open it. Wait until it says Docker is running.
2. Unzip this folder somewhere (for example your Desktop).
3. Start the app:
      Windows:        double-click  start.bat
      macOS / Linux:  open a terminal in this folder and run  sh start.sh
4. When it says "Done", open  http://localhost:5000  in your browser.
   The very first start can take a minute. If the page does not load, wait and refresh.

The first start fills the database with sample accounts:
      Teacher:  TUPC-00-0000   password  Teacher123!
      Student:  TUPC-24-0001   password  Password123!
Teachers who register their own account need the teacher code. It is printed at the end
of start and saved in the file  .env  (CAI_TEACHER_CODE).
If other people can reach this computer, change the sample passwords first.

Everyday use (run these in this folder)
---------------------------------------
Stop:               docker compose down
Start again:        docker compose up -d          (or run start again)
See what happens:   docker compose logs -f web
Stop and DELETE ALL DATA:  docker compose down -v

Update to a new version
-----------------------
Replace cai-images.tar (and docker-compose.yml if it changed) with the new files,
then run start again. Your data stays, because it lives in a Docker volume.

Problems?
---------
- "Docker is not running"   Open Docker Desktop and wait until it is ready.
- Port 5000 is already used Edit docker-compose.yml, change "5000:8000" to "8080:8000",
                            run start again, and open http://localhost:8080
- Forgot the teacher code   Open the file  .env  in Notepad and look for CAI_TEACHER_CODE.
