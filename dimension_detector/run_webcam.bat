@echo off
echo ============================================================
echo  Object Dimension Detector - Webcam Capture
echo ============================================================
echo.
echo Place your object in frame with a REFERENCE object on the LEFT.
echo Default reference = credit card (85.6 mm wide).
echo Change --ref-width to match YOUR reference object.
echo.

call conda activate dim-detect

python detector.py --webcam --ref-width 85.6 --output result_webcam.jpg

echo.
echo Done! Check result_webcam.jpg
pause
