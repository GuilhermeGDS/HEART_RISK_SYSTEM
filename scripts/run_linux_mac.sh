#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."

python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "Abrindo docs em: http://127.0.0.1:8000/docs"
python -m uvicorn api:app --host 127.0.0.1 --port 8000 --reload
