# Miniconda Auto-Installer Script
$minicondaUrl = "https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe"
$installerPath = "$env:TEMP\Miniconda3-latest.exe"
$installDir = "C:\Users\$env:USERNAME\miniconda3"

Write-Host "=== Miniconda Auto-Installer ===" -ForegroundColor Cyan

# Check if already installed
if (Test-Path "$installDir\Scripts\conda.exe") {
    Write-Host "Miniconda already installed at $installDir" -ForegroundColor Green
} else {
    Write-Host "Downloading Miniconda3..." -ForegroundColor Yellow
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $minicondaUrl -OutFile $installerPath -UseBasicParsing
        Write-Host "Download complete." -ForegroundColor Green
    } catch {
        Write-Host "Download failed: $_" -ForegroundColor Red
        exit 1
    }

    Write-Host "Installing Miniconda3 silently..." -ForegroundColor Yellow
    $args = "/InstallationType=JustMe /RegisterPython=1 /S /D=$installDir"
    Start-Process -FilePath $installerPath -ArgumentList $args -Wait -NoNewWindow
    Write-Host "Installation complete." -ForegroundColor Green
}

# Add to PATH for current user
$condaPaths = @(
    "$installDir",
    "$installDir\Scripts",
    "$installDir\Library\bin",
    "$installDir\condabin"
)

$currentPath = [Environment]::GetEnvironmentVariable("PATH", "User")
foreach ($p in $condaPaths) {
    if ($currentPath -notlike "*$p*") {
        $currentPath = "$p;$currentPath"
        Write-Host "Added to PATH: $p" -ForegroundColor Green
    }
}
[Environment]::SetEnvironmentVariable("PATH", $currentPath, "User")
Write-Host "PATH updated successfully." -ForegroundColor Green

# Initialize conda for cmd
$condaExe = "$installDir\Scripts\conda.exe"
if (Test-Path $condaExe) {
    Write-Host "Initializing conda for cmd and powershell..." -ForegroundColor Yellow
    & $condaExe init cmd.exe powershell
    Write-Host "Conda initialized!" -ForegroundColor Green
    Write-Host ""
    Write-Host "=== SUCCESS ===" -ForegroundColor Cyan
    Write-Host "Miniconda installed at: $installDir" -ForegroundColor White
    Write-Host "Please CLOSE and REOPEN your Command Prompt, then run: conda --version" -ForegroundColor Yellow
} else {
    Write-Host "ERROR: conda.exe not found after install!" -ForegroundColor Red
}
