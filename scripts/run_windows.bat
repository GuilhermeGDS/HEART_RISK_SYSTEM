@echo off
cd /d "%~dp0\.."

IF NOT EXIST venv (
  python -m venv venv
)

call venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

start "" "http://127.0.0.1:8000/docs"
python -m uvicorn api:app --host 127.0.0.1 --port 8000 --reload

pause
