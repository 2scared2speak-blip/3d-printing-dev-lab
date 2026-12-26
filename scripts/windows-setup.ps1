# Sets up the lab on Windows. Read it first, then run in PowerShell from the project folder:
#   powershell -ExecutionPolicy Bypass -File scripts\windows-setup.ps1
# The bypass is valid for this one run only. No Windows setting is changed.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot)

foreach ($tool in "git", "python") {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        $id = @{ git = "Git.Git"; python = "Python.Python.3.13" }[$tool]
        Write-Host "$tool is missing. Install it with:  winget install --id $id -e"
        Write-Host "Then open a NEW PowerShell window and run this script again."
        exit 1
    }
}
if (-not (Test-Path .venv)) { python -m venv .venv }
$py = Join-Path $PWD ".venv\Scripts\python.exe"
& $py -m pip install --upgrade pip
& $py -m pip install -r requirements-dev.txt
if ($LASTEXITCODE) { throw "pip reported a problem, see above" }
& $py projects\p01_calibration_cube.py
Write-Host "Ready. In every new window:  .venv\Scripts\Activate.ps1"
