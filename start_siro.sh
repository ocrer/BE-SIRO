#!/bin/bash
cd /var/www/siro/backend
source venv/bin/activate
exec gunicorn --bind 127.0.0.1:8001 backend.wsgi:application --pythonpath backend
