@echo off
echo -----------------------------------------
echo   Refund Project - Auto Flask Launcher
echo -----------------------------------------

REM Go to project folder
cd /d G:\Refund

REM Activate Virtual Environment
echo Activating Virtual Environment...
call venv\Scripts\activate

REM Start Flask server
echo Starting Flask Development Server...
set FLASK_APP=run.py
set FLASK_DEBUG=1

flask run

pause
