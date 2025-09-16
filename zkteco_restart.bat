@echo off
SETLOCAL

REM প্রোজেক্ট ডিরেক্টরি সেট করুন
SET PROJECT_DIR=D:\python\zkteco-api-integration
SET VENV_DIR=%PROJECT_DIR%\myenv

REM ভার্চুয়াল এনভায়রনমেন্ট অ্যাক্টিভেট করুন
if exist "%VENV_DIR%\Scripts\activate.bat" (
    call "%VENV_DIR%\Scripts\activate.bat"
) else (
    echo Virtual environment not found at %VENV_DIR%
    pause
    exit /b 1
)

REM Python স্ক্রিপ্ট রান করুন
:loop
python "%PROJECT_DIR%\main.py"
if %errorlevel% neq 0 (
    timeout /t 30 /nobreak
)
goto loop

REM অপশনাল: এনভায়রনমেন্ট ডি-অ্যাক্টিভেট করুন (যদি প্রয়োজন হয়)
call deactivate

ENDLOCAL
pause