@echo off
:: Real-Time Scene Text Translator - One-Click Launcher
:: This script checks dependencies, verifies webcam connection, and launches the translator

cd /d "%~dp0"

:: Check and install required packages
echo.
echo ============================================================
echo  Real-Time Scene Text Translator - Dependency Check
echo ============================================================
echo.

:: Function to check and install a package
:check_package
if "%~1"=="" goto :eof
python -c "import %~1" 2>nul || (
    echo Installing %~2...
    pip install %~2
)
goto :eof

:: Check core packages
call :check_package cv2 opencv-python
call :check_package paddleocr paddleocr
call :check_package paddlepaddle paddlepaddle
call :check_package deep_translator deep_translator
call :check_package numpy numpy

echo.
echo All required packages are installed.
echo.

:: Create a temporary webcam check script
echo Checking webcam connection...
> "%temp%\check_webcam.py" (
    echo import cv2
    echo import sys
    echo import time
    echo
    echo def check_webcam():
    echo     # Try indices 0-4 (common for webcams)
    echo     for i in range(5):
    echo         cap = cv2.VideoCapture(i)
    echo         if cap.isOpened():
    echo             ret, frame = cap.read()
    echo             cap.release()
    echo             if ret:
    echo                 return True
    echo     return False
    echo
    echo if __name__ == '__main__':
    echo     if check_webcam():
    echo         sys.exit(0)
    echo     else:
    echo         sys.exit(1)
)

:: Run the webcam check with a timeout-like behavior (we'll just run it)
python "%temp%\check_webcam.py"
if errorlevel 1 (
    :: Webcam not available, show popup and exit
    echo.
    echo ============================================================
    echo  ERROR: No webcam detected
    echo ============================================================
    echo.
    echo Please ensure your phone is connected via DroidCam/Iriun and
    echo selected as the webcam device in the PC client.
    echo.
    echo Common issues:
    echo  - Phone not connected via USB or WiFi
    echo  - DroidCam/Iriun app not running on phone
    echo  - Phone not selected as webcam device in PC client
    echo.
    :: Create a VBScript for popup
    > "%temp%\popup.vbs" (
        echo MsgBox "No webcam detected. Please ensure your phone is connected via DroidCam/Iriun and selected as the webcam device.", 16, "Webcam Error"
    )
    cscript //nologo "%temp%\popup.vbs"
    goto :cleanup
)

:: If we get here, webcam is available, run the main script
echo.
echo ============================================================
echo  Starting Real-Time Scene Text Translator
echo ============================================================
echo.
echo Press 'q' in the translator window to quit.
echo.
python real_time_translator_final.py

:cleanup
:: Clean up temporary files
if exist "%temp%\check_webcam.py" del "%temp%\check_webcam.py" >nul 2>&1
if exist "%temp%\popup.vbs" del "%temp%\popup.vbs" >nul 2>&1

echo.
echo Translator has ended.
echo Press any key to close this window...
pause >nul