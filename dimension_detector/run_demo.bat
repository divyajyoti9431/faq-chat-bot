@echo off
echo ============================================================
echo  Object Dimension Detector - Demo Run
echo ============================================================

REM Activate the conda environment
call conda activate dim-detect

REM Run demo (generates synthetic image + detects dimensions)
python detector.py --demo --ref-width 50 --output result_demo.jpg

echo.
echo Done! Check result_demo.jpg for annotated output.
pause
