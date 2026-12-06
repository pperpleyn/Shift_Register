"""WSGI entry point for shared hosting such as alwaysdata (Docker uses gunicorn app:app instead).

Serves the app at the site root by default. To serve it under a path, such as
https://example.com/shift_register, add this line to the .env file next to app.py:

    CAI_URL_PREFIX=/shift_register
"""
import os

# Importing app also loads config.py, which reads .env into the environment.
from app import app as flask_app

PREFIX = os.environ.get("CAI_URL_PREFIX", "").strip().rstrip("/")
if PREFIX and not PREFIX.startswith("/"):
    PREFIX = "/" + PREFIX

if PREFIX:
    from werkzeug.middleware.dispatcher import DispatcherMiddleware
    from werkzeug.wrappers import Response

    def _not_found(environ, start_response):
        return Response("Not Found", status=404)(environ, start_response)

    application = DispatcherMiddleware(_not_found, {PREFIX: flask_app})
else:
    application = flask_app
