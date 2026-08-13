#!/bin/sh
set -e
python manage.py migrate --noinput
python manage.py ensure_bucket
python manage.py seed_site --if-empty
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers "${GUNICORN_WORKERS:-2}" --timeout 60 &
exec nginx -g "daemon off;"
