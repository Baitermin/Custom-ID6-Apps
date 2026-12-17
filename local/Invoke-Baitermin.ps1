param(
    [Parameter(Mandatory=$true)][string]$Repo,
    [Parameter(Mandatory=$true)][string]$Lab,
    [ValidateSet("start","stop","status","deploy","remove","test","capture","restore")][string]$Action,
    [string]$Name = "screen"
)
$ErrorActionPreference = "Stop"
if (-not $Repo.StartsWith("/") -or -not $Lab.StartsWith("/")) { throw "Repo and Lab must be absolute WSL paths." }
& wsl.exe -d Ubuntu-24.04 --cd $Repo "$Lab/venv/bin/python" -B local/idemu_lab.py $Action --lab $Lab --name $Name
if ($LASTEXITCODE -ne 0) { throw "Local emulator operation failed (exit $LASTEXITCODE). Read the lab results; do not bypass the check." }
