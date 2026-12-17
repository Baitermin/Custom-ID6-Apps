param([Parameter(Mandatory=$true)][string]$Repo,[Parameter(Mandatory=$true)][string]$Lab)
$ErrorActionPreference = "Stop"
if (-not $Repo.StartsWith("/") -or -not $Lab.StartsWith("/")) { throw "Use absolute WSL paths." }
$commands = @(
    @("tools/baitermin_resources.py","$Lab/inputs-v2","--write","--reuse-binaries"),
    @("tools/baitermin_resources.py","$Lab/inputs-v2"),
    @("tools/stage_payload.py"),
    @("tools/stage_payload.py","--check")
)
foreach ($arguments in $commands) {
    & wsl.exe -d Ubuntu-24.04 --cd "$Repo/source" "$Lab/venv/bin/python" -B @arguments
    if ($LASTEXITCODE -ne 0) { throw "Resource validation failed (exit $LASTEXITCODE)." }
}
