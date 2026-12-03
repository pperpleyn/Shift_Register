# syntax=docker/dockerfile:1

# ---------- Stage 1: build the Tailwind CSS ----------
FROM node:22-alpine AS css
WORKDIR /build
COPY package*.json ./
RUN npm ci
COPY static/css/input.css static/css/input.css
COPY templates templates
RUN npx @tailwindcss/cli -i static/css/input.css -o static/css/output.css --minify

# ---------- Stage 2: the Flask app ----------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
COPY --from=css /build/static/css/output.css static/css/output.css

RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

# 1) create/upgrade the MariaDB schema, 2) start the web server
CMD ["sh", "-c", "python mariaDBSetup.py && exec gunicorn --workers 2 --bind 0.0.0.0:8000 app:app"]
