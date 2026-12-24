#Requires -Version 5.1
# Local deploy: venv, dependencies, DB init/migration, start the app, health check.
# Usage: .\deploy-local.ps1   (if blocked by execution policy: powershell -ExecutionPolicy Bypass -File .\deploy-local.ps1)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

function Assert-Ok($step) {
    if ($LASTEXITCODE -ne 0) { throw "$step failed (exit code $LASTEXITCODE)" }
}

if (-not (Test-Path .\venv\Scripts\python.exe)) {
    python -m venv venv
    Assert-Ok 'Creating venv'
}
$py = (Resolve-Path .\venv\Scripts\python.exe).Path

& $py -m pip install -r requirements.txt
Assert-Ok 'pip install'

if (Test-Path .env) {
    foreach ($line in Get-Content .env) {
        if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$') {
            [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2], 'Process')
        }
    }
}
if (-not $env:SECRET_KEY) {
    $bytes = New-Object byte[] 32
    [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $env:SECRET_KEY = ($bytes | ForEach-Object { $_.ToString('x2') }) -join ''
    Write-Warning 'SECRET_KEY not set in the environment or .env; generated a random key for this run only.'
}

if (Get-NetTCPConnection -LocalPort 5000 -State Listen -ErrorAction SilentlyContinue) {
    throw 'Port 5000 is already in use. Stop the running app first.'
}

& $py init_db.py
Assert-Ok 'init_db.py'
& $py migrate_db.py
Assert-Ok 'migrate_db.py'

$app = Start-Process -FilePath $py -ArgumentList 'app.py' -PassThru -WindowStyle Hidden
Write-Host "Started app.py (PID $($app.Id))."

& $py health_check.py http://localhost:5000 --wait 30
if ($LASTEXITCODE -ne 0) {
    Stop-Process -Id $app.Id -Force -ErrorAction SilentlyContinue
    throw 'Health check failed; the app was stopped.'
}

Write-Host "Running at http://localhost:5000. Stop it with: Stop-Process -Id $($app.Id)"
