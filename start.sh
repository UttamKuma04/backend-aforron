#!/bin/sh
echo "Applying database migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Checking and seeding database if empty..."
python manage.py seed_data

echo "Starting Gunicorn server..."
exec gunicorn Aforro_backend.wsgi:application --bind 0.0.0.0:8000
