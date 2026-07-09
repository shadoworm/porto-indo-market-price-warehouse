param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("run", "test", "source-freshness", "build")]
    [string] $Command
)

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$EnvPath = Join-Path $ProjectRoot ".env"

if (-not (Test-Path $EnvPath)) {
    throw ".env not found at $EnvPath"
}

Get-Content $EnvPath | ForEach-Object {
    if ($_ -match '^\s*#' -or $_ -notmatch '=') {
        return
    }

    $parts = $_ -split '=', 2
    [Environment]::SetEnvironmentVariable($parts[0].Trim(), $parts[1].Trim(), 'Process')
}

$DbtExe = Join-Path $ProjectRoot ".venv\Scripts\dbt.exe"
$DbtDir = Join-Path $ProjectRoot "dbt"

Push-Location $DbtDir
try {
    if ($Command -eq "source-freshness") {
        & $DbtExe source freshness --profiles-dir .
    } else {
        & $DbtExe $Command --profiles-dir .
    }
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
