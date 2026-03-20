@echo off
echo ============================================
echo   Fixing SHELL environment variable
echo ============================================

:: Check if Git Bash exists
if exist "C:\Program Files\Git\bin\bash.exe" (
    echo Found Git Bash at: C:\Program Files\Git\bin\bash.exe
    setx SHELL "C:\Program Files\Git\bin\bash.exe"
    echo SHELL variable set successfully!
) else (
    echo Git Bash not found at default location.
    echo Searching...
    for /f "delims=" %%i in ('where bash 2^>nul') do (
        setx SHELL "%%i"
        echo SHELL set to: %%i
        goto :done
    )
    echo ERROR: bash.exe not found. Please install Git for Windows.
    goto :end
)

:done
echo.
echo ============================================
echo   Verifying Conda installation...
echo ============================================
if exist "C:\Users\%USERNAME%\miniconda3\Scripts\conda.exe" (
    echo [OK] Miniconda found at C:\Users\%USERNAME%\miniconda3
    "C:\Users\%USERNAME%\miniconda3\Scripts\conda.exe" --version
) else (
    echo [WARN] Miniconda not found - run run_install.bat first
)

echo.
echo ============================================
echo IMPORTANT:
echo 1. Close this window
echo 2. RESTART Claude Code completely
echo 3. Come back and tell Claude "shell is fixed"
echo ============================================

:end
pause
