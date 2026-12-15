#!/usr/bin/env bash
# Exit on error
set -o errexit

echo "==> Upgrading pip..."
python -m pip install --upgrade pip

echo "==> Installing Python dependencies..."
pip install -r requirements.txt

echo "==> Collecting static files..."
python manage.py collectstatic --no-input

echo "==> Running database migrations..."
if [ -n "$DATABASE_URL" ]; then
    echo "DATABASE_URL is set, applying database migrations..."
    python manage.py migrate --no-input
else
    echo "=========================================================================="
    echo "WARNING: DATABASE_URL is NOT set!"
    echo "On Render's free plan, falling back to SQLite (db.sqlite3) means ALL"
    echo "users, logins, and data will be WIPED whenever the container restarts"
    echo "or spins down after inactivity."
    echo "Fix: Add a PostgreSQL database and set DATABASE_URL in Render Env Vars."
    echo "=========================================================================="
    python manage.py migrate --no-input || echo "Warning: Migrations failed. Ensure DATABASE_URL is set in Render environment variables."
fi

# Automatically create superuser if DJANGO_SUPERUSER_USERNAME & DJANGO_SUPERUSER_PASSWORD are set
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
    echo "==> Ensuring superuser from environment variables..."
    python manage.py ensure_superuser
fi

echo "==> Build process completed successfully!"
