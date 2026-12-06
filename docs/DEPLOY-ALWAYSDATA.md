# Put the app online with alwaysdata (free)

This guide hosts the app on a free [alwaysdata](https://www.alwaysdata.com) account.
Replace `ACCOUNT` everywhere with your alwaysdata account name.

Good to know about the free plan:
- You get a web address like `ACCOUNT.alwaysdata.net`. According to alwaysdata's changelog, free
  accounts cannot attach their own domain name to a website.
- It has only 256 MB of RAM, so the server never builds the CSS. You build it on your computer
  and commit it (this repo already tracks `static/css/output.css`).

## 1. Create the account and the database

1. Sign up, then open the admin panel.
2. **Remote access → SSH:** edit your user, set a password and tick the password-connection option.
3. **Databases → MySQL:** create a database and a database user. Give that user
   **GRANT ALL PRIVILEGES** on the database, or the app cannot create its tables.
   Note the exact names. They start with your account name, like `ACCOUNT_shift`.

## 2. Put the code on the server

Connect with SSH (`ssh ACCOUNT@ssh-ACCOUNT.alwaysdata.net`), then run:

```bash
git clone https://github.com/pperpleyn/Shift_Register.git ~/app
python -m venv ~/venv
~/venv/bin/pip install -r ~/app/requirements.txt
```

Use `python`, not `python3`, so the virtualenv matches the version the site runs.
If git says "dubious ownership", run
`git config --global --add safe.directory /home/ACCOUNT/app` and try again.

## 3. Create the `.env` file

```bash
nano ~/app/.env
```

Paste this and fill it in:

```
CAI_SECRET_KEY=<a long random string>
CAI_DB_HOST=mysql-ACCOUNT.alwaysdata.net
CAI_DB_PORT=3306
CAI_DB_USER=<your database user>
CAI_DB_PASSWORD=<its password>
CAI_DB_NAME=<your database name>
CAI_TEACHER_CODE=<a code you choose>
# Optional: remove the # to serve the app at https://ACCOUNT.alwaysdata.net/shift_register
# instead of the site root
# CAI_URL_PREFIX=/shift_register
```

Make a secret key with `~/venv/bin/python -c "import secrets; print(secrets.token_urlsafe(48))"`.
Then protect the file: `chmod 600 ~/app/.env`.

## 4. Create the tables (once)

```bash
cd ~/app && ~/venv/bin/python mariaDBSetup.py
```

The web server does not create the tables by itself, so this step is needed once. It also adds the
sample accounts. Change their passwords afterwards.

## 5. Create the site

**Web → Sites → Add a site**

| Field | Value |
|---|---|
| Addresses | `ACCOUNT.alwaysdata.net` |
| Type | Python (WSGI) |
| Application path | `app/wsgi.py` |
| Working directory | `app/` |
| Virtualenv directory | `venv/` |
| Environment variables | leave empty (the settings come from `.env`) |

The **Application path** is a *file* relative to your home folder. Do not write `wsgi:application`.
Save, restart the site, and open `https://ACCOUNT.alwaysdata.net`. If you set `CAI_URL_PREFIX`,
open `https://ACCOUNT.alwaysdata.net/shift_register` instead.

## 6. Updating later

On your computer: change the code, run `npm run build:css` if you touched templates or styles,
then commit and push. On the server:

```bash
cd ~/app && git pull
~/venv/bin/pip install -r requirements.txt   # only if requirements.txt changed
```

Restart the site from the admin panel.

## If something goes wrong

| Symptom | Likely cause |
|---|---|
| "Bad Gateway" or "Connection to upstream failed" | The app crashes on startup. Read the site's log in the admin panel (Web → Sites → the log icon), or the newest file in `~/admin/logs/`. Check the Application path is `app/wsgi.py`. |
| `Access denied for user` | Wrong `CAI_DB_PASSWORD` or `CAI_DB_USER` in `.env`. Check that no old variables are set in the site's Environment field, because they override `.env`. |
| `CREATE command denied` | The database user does not have **GRANT ALL PRIVILEGES**. Change it in Databases → MySQL. |
| The page has no styling | `static/css/output.css` is missing from the repo. Run `npm run build:css` on your computer, commit the file and push. |
| The site works at `/` but not at `/shift_register` | `CAI_URL_PREFIX` is missing from `.env`. Add it and restart. |
| Packages fail to install or import | The virtualenv was built with a different Python than the site uses. Delete it (`rm -rf ~/venv`), recreate it with `python -m venv ~/venv`, and reinstall. |
