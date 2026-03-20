@echo off
echo ============================================
echo   Dimension Detector - Full Setup
echo ============================================

SET CONDA_PATH=C:\Users\%USERNAME%\miniconda3

:: Check conda
if not exist "%CONDA_PATH%\Scripts\conda.exe" (
    echo ERROR: Miniconda not found. Run run_install.bat first!
    pause
    exit /b 1
)

echo [1/4] Creating conda environment 'dimdetect' with Python 3.10...
call "%CONDA_PATH%\Scripts\activate.bat" base
call conda create -n dimdetect python=3.10 -y

echo [2/4] Activating environment...
call conda activate dimdetect

echo [3/4] Installing packages...
call pip install opencv-python numpy matplotlib scipy imutils Pillow

echo [4/4] Verifying installation...
python -c "import cv2; import numpy; import matplotlib; print('All packages OK! OpenCV version:', cv2.__version__)"

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo To run the detector:
echo   1. conda activate dimdetect
echo   2. python dimension_detector.py
echo ============================================
pause
