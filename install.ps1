#Requires -Version 5.1
<#
.SYNOPSIS
    Install ydl globally on Windows so the command persists across reboots.

.DESCRIPTION
    Installs the ydl package with pip and ensures Python Scripts is on the user PATH.
    Run from the project root:  .\install.ps1
#>
$ErrorActionPreference = "Stop"

$ProjectRoot = $PSScriptRoot
Set-Location $ProjectRoot

Write-Host "Installing ydl..." -ForegroundColor Cyan

function Get-PythonScriptsDir {
    return python -c "import sysconfig; print(sysconfig.get_path('scripts', 'nt_user'))"
}

# Prefer pipx for isolated global CLI; fall back to pip
$pipx = Get-Command pipx -ErrorAction SilentlyContinue
if ($pipx) {
    pipx install --force "$ProjectRoot"
    $scriptsDir = Join-Path $env:USERPROFILE ".local\bin"
    if (-not (Test-Path (Join-Path $scriptsDir "ydl.exe"))) {
        $scriptsDir = Get-PythonScriptsDir
    }
} else {
    python -m pip install --upgrade pip
    python -m pip install "$ProjectRoot"
    $scriptsDir = Get-PythonScriptsDir
}

# Ensure Scripts directory is on user PATH (persists across reboots)
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$paths = $userPath -split ";" | Where-Object { $_ -ne "" }

if ($scriptsDir -and ($paths -notcontains $scriptsDir)) {
    Write-Host "Adding to user PATH: $scriptsDir" -ForegroundColor Yellow
    $newPath = ($paths + $scriptsDir) -join ";"
    [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
    $env:Path = "$env:Path;$scriptsDir"
}

Write-Host ""
Write-Host "Done! Open a new terminal and run:" -ForegroundColor Green
Write-Host "  ydl links.example.txt" -ForegroundColor White
Write-Host ""
Write-Host "Copy .env.example to .env and edit your tag folders first." -ForegroundColor Gray
