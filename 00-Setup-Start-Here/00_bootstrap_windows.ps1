# One-stop setup: installs uv (if needed) and syncs the Python
# environment of this repo. Safe to re-run any time.
#
# Usage (from the repo root), in PowerShell:
#   powershell -ExecutionPolicy ByPass -File 00-Setup-Start-Here\00_bootstrap_windows.ps1
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

Write-Host "== Designing Quantum Applications: environment bootstrap =="

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "-> uv not found, installing..."
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

    $UvBin = Join-Path $env:USERPROFILE ".local\bin"
    if (Test-Path $UvBin) {
        $env:Path = "$UvBin;$env:Path"
    }

    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        Write-Host ""
        Write-Host "uv was installed but is not on PATH in this session."
        Write-Host "Close and reopen PowerShell, then re-run:"
        Write-Host "  powershell -ExecutionPolicy ByPass -File 00-Setup-Start-Here\00_bootstrap_windows.ps1"
        exit 1
    }
} else {
    Write-Host "-> uv already installed ($(uv --version))"
}

Write-Host "-> Setting up the environment (uv sync)..."
Set-Location $RepoRoot
uv sync
# $ErrorActionPreference does not stop on a failed native command, so check
# the exit code of each one.
if ($LASTEXITCODE -ne 0) {
    Write-Host "uv sync failed (exit code $LASTEXITCODE). Fix the error above and run this script again."
    exit $LASTEXITCODE
}

Write-Host "-> Verifying the install..."
uv run 00-Setup-Start-Here/01_check_install.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "The install check failed (exit code $LASTEXITCODE). See the messages above."
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "== Bootstrap complete =="
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Save your IBM Quantum API token:"
Write-Host "       uv run 00-Setup-Start-Here/02_save_token.py --name default"
Write-Host "     (paste your key at the hidden prompt, or use --from-file apikey.json)"
Write-Host "  2. Verify the token and check your instance:"
Write-Host "       uv run 00-Setup-Start-Here/03_check_token.py"
Write-Host "  3. Run a test circuit on the Aer simulator:"
Write-Host "       uv run 00-Setup-Start-Here/04_test_quantum.py"
Write-Host "  4. Run the same circuit on IBM hardware:"
Write-Host "       uv run 00-Setup-Start-Here/04_test_quantum.py --hardware"
Write-Host ""
Write-Host "See README.md for full details."
