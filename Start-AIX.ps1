$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
try {
    $aixPython = Join-Path $PSScriptRoot '.venv-studio\Scripts\python.exe'
    if (-not (Test-Path $aixPython)) {
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 -m venv .venv-studio
        } elseif (Get-Command python -ErrorAction SilentlyContinue) {
            & python -m venv .venv-studio
        } else {
            throw 'Python is not installed. Install Python 3.11 or later, then run Start-AIX again.'
        }
        if ($LASTEXITCODE -ne 0) { throw 'Could not create the AIX Python environment.' }
    }
    $requirements = Get-Content (Join-Path $PSScriptRoot 'requirements.txt') -Raw
    $marker = Join-Path $PSScriptRoot '.venv-studio\aix-requirements.txt'
    if (-not (Test-Path $marker) -or (Get-Content $marker -Raw) -ne $requirements) {
        & $aixPython -m pip install -r requirements.txt
        if ($LASTEXITCODE -ne 0) { throw 'AIX dependency installation failed. See the message above.' }
        Set-Content -Path $marker -Value $requirements -NoNewline
    }
    Write-Host 'Starting AIX. Keep this window open; press Ctrl+C to stop.'
    & $aixPython -m studio --open-browser
    if ($LASTEXITCODE -ne 0) { throw 'AIX stopped with an error. Copy the message above.' }
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    Read-Host 'Press Enter to close'
    exit 1
}
