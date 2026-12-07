#!/bin/sh
set -eu
mkdir -p /app/data /app/staticfiles /app/media/videos
# Seed the supplied videos, including when a fresh volume is mounted.
cp -an /opt/weblab-seed/videos/. /app/media/videos/
chmod a+x /app/media /app/media/videos
for seed in /opt/weblab-seed/videos/*; do
    if [ -f "$seed" ]; then
        chmod a+r "/app/media/videos/${seed##*/}"
    fi
done
python manage.py migrate --noinput
python manage.py collectstatic --noinput
python manage.py check
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2 --access-logfile - --error-logfile -
