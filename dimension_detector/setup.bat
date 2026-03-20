@echo off
echo ============================================================
echo  Setting up Conda environment: dim-detect
echo ============================================================

conda env create -f environment.yml

echo.
echo Setup complete!
echo Run "run_demo.bat" to test immediately.
pause
