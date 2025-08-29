@echo off
echo ========================================
echo    Offline Voice Assistant Setup
echo ========================================
echo.

echo Installing Python dependencies...
echo.

REM Install pipwin first (helps with PyAudio on Windows)
echo 1. Installing pipwin...
pip install pipwin

REM Install PyAudio using pipwin
echo.
echo 2. Installing PyAudio...
pipwin install pyaudio

REM Install other dependencies
echo.
echo 3. Installing other dependencies...
pip install -r requirements.txt

echo.
echo ========================================
echo    Installation Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure LM Studio is running on http://127.0.0.1:1234
echo 2. Test connection: python test_lm_studio.py
echo 3. Run voice assistant: python simple_voice_assistant.py
echo.
pause
