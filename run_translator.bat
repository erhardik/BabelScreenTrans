@echo off
:: Set the directory to where this bat file is located
cd /d "%~dp0"

:: Check and install required packages
echo Checking required packages...
python -c "import cv2" 2>nul || (
    echo Installing opencv-python...
    pip install opencv-python
)
python -c "from paddleocr import PaddleOCR" 2>nul || (
    echo Installing paddleocr and paddlepaddle...
    pip install paddleocr paddlepaddle
)
python -c "from deep_translator import GoogleTranslator" 2>nul || (
    echo Installing deep_translator...
    pip install deep_translator
)

:: Create a temporary webcam check script
echo Creating webcam check script...
> "%temp%\check_webcam.py" (
    echo import cv2
    echo import sys
    echo
    echo def check_webcam():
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

:: Run the webcam check
echo Checking webcam connection...
python "%temp%\check_webcam.py"
if errorlevel 1 (
    :: Webcam not available, show popup and exit
    echo.
    echo Error: No webcam detected. Please ensure your phone is connected via DroidCam/Iriun and selected as the webcam device.
    echo.
    :: Create a VBScript for popup
    > "%temp%\popup.vbs" (
        echo MsgBox "No webcam detected. Please ensure your phone is connected via DroidCam/Iriun and selected as the webcam device.", vbCritical, "Webcam Error"
    )
    cscript //nologo "%temp%\popup.vbs"
    exit /b 1
)

:: If we get here, webcam is available, run the main script
echo Starting Real-Time Scene Text Translator...
python real_time_translator_final.py

:: Clean up temporary files
del "%temp%\check_webcam.py" 2>nul
del "%temp%\popup.vbs" 2>nul