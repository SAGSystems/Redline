#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed
# Crea el admin si no existe (usa DJANGO_SUPERUSER_USERNAME/EMAIL/PASSWORD)
python manage.py createsuperuser --no-input || true
