@echo off
TITLE Contest Monitor Client
CLS

REM Check for Python
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python from https://www.python.org/downloads/
    echo IMPORTANT: Check the box "Add Python to PATH" during installation.
    PAUSE
    EXIT /B
)

REM Create virtual environment if it doesn't exist
IF NOT EXIST "venv" (
    echo [INFO] Setting up environment (First time only)...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
) ELSE (
    call venv\Scripts\activate
)

REM Check if registered
IF NOT EXIST ".contest_config" (
    echo.
    echo [INFO] Starting Registration...
    python client.py --register --url http://10.169.145.13:8000
    IF %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Registration failed. Check connection.
        PAUSE
        EXIT /B
    )
)

REM Start Monitoring
CLS
echo ==========================================
echo      CONTEST MONITOR RUNNING
echo ==========================================
echo.
python client.py --start

PAUSE