@echo off
cd /d "%~dp0\.."

IF NOT EXIST venv (
  python -m venv venv
)

call venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

python train.py

pause
