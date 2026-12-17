param([Parameter(Mandatory=$true)][string]$Repo,[Parameter(Mandatory=$true)][string]$Lab)
& "$PSScriptRoot/Invoke-Baitermin.ps1" -Repo $Repo -Lab $Lab -Action "restore"
