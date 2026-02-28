#!/bin/sh
set -e

echo "Waiting for database..."

python - <<'PY'
import time, psycopg2

for _ in range(60):
    try:
        psycopg2.connect(
            host="db",
            dbname="app",
            user="app",
            password="app",
            port=5432,
        ).close()
        break
    except Exception:
        time.sleep(1)
PY

echo "Apply migrations"
python manage.py migrate --noinput

echo "Run server"
python manage.py runserver 0.0.0.0:8000