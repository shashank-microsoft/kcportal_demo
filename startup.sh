#!/usr/bin/env bash
# Azure App Service startup script for Django on Linux.
#
# The App Service Linux Python images already ship with:
#   - Python 3.x
#   - Microsoft ODBC Driver 18 for SQL Server (msodbcsql18)
#   - unixodbc
# so we do NOT need to install the driver here.
set -e

echo "==> Running migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Seeding demo data..."
python manage.py seed || true

echo "==> Starting gunicorn..."
exec gunicorn kcportal.wsgi:application \
  --bind 0.0.0.0:8000 \
  --workers 3 \
  --timeout 120 \
  --access-logfile '-' \
  --error-logfile '-'
