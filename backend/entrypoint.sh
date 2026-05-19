#!/bin/bash

echo "Waiting for database..."
sleep 5

echo "Running migrations..."
if ! python manage.py migrate --noinput 2>&1; then
    echo "Migration failed, trying fake initial..."
    python manage.py migrate files 0001 --fake
    python manage.py migrate --noinput
fi

echo "Starting server..."
exec python manage.py runserver 0.0.0.0:8000
