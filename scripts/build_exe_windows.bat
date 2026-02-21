@echo off
cd /d "%~dp0\.."

IF EXIST venv rmdir /s /q venv
IF EXIST build rmdir /s /q build
IF EXIST dist rmdir /s /q dist
IF EXIST HeartRiskSystem.spec del /q HeartRiskSystem.spec

py -3.12 -m venv venv
call venv\Scripts\activate

python -m pip install --upgrade pip setuptools wheel
python -m pip install --only-binary=:all: -r requirements.txt

REM Treina e gera model.json
python train.py

python -m PyInstaller --noconfirm --clean ^
--name HeartRiskSystem ^
--windowed ^
--add-data "models;models" ^
--add-data "data;data" ^
app_main.py

echo ========================================
echo PRONTO:
echo dist\HeartRiskSystem\HeartRiskSystem.exe
echo ========================================
pause