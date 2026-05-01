#!/bin/sh
set -e

# Optional: run migrations only when explicitly enabled.
if [ "${RUN_MIGRATIONS:-0}" = "1" ]; then
  python manage.py migrate --noinput
fi

# Compile project locale overrides (e.g., Jazzmin labels).
python manage.py compilemessages

# Build static files for Django admin/assets.
python manage.py collectstatic --noinput

exec gunicorn config.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers "${GUNICORN_WORKERS:-1}" \
  --threads "${GUNICORN_THREADS:-2}" \
  --timeout "${GUNICORN_TIMEOUT:-60}"
