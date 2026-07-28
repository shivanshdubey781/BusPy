#!/bin/bash
pkill -f uvicorn || true
sleep 1
cd /var/www/buspy
PYTHONPATH=backend nohup .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 > /var/log/buspy-api.log 2>&1 &
sleep 2
systemctl reload nginx
echo "SERVICES_RESTARTED"
