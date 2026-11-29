$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$lockPath = Join-Path $repoRoot 'tools\toolchain.lock.json'
$lock = Get-Content -Raw -LiteralPath $lockPath | ConvertFrom-Json
$uv = $lock.agent_reconstruction.lock_manager
$runPath = Join-Path $repoRoot "tools\rea\runs\uv-$($uv.version)"
New-Item -ItemType Directory -Path $runPath -Force | Out-Null

$assetUrl = $uv.windows_asset_url
$archivePath = Join-Path $runPath $uv.windows_asset
if (Test-Path -LiteralPath $archivePath -PathType Leaf) {
    $archiveHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $archivePath).Hash.ToLowerInvariant()
    if ($archiveHash -ne $uv.windows_asset_sha256) {
        throw "Existing uv archive SHA-256 mismatch; preserving it at $archivePath"
    }
} else {
    $partialPath = "$archivePath.$([guid]::NewGuid().ToString('N')).partial"
    Invoke-WebRequest -Uri $assetUrl -OutFile $partialPath -TimeoutSec 1800
    $partialHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $partialPath).Hash.ToLowerInvariant()
    if ($partialHash -ne $uv.windows_asset_sha256) {
        throw "Downloaded uv archive SHA-256 mismatch; preserving it at $partialPath"
    }
    if (Test-Path -LiteralPath $archivePath) {
        throw "uv archive destination already exists; preserving both files: $archivePath"
    }
    Move-Item -LiteralPath $partialPath -Destination $archivePath
}

$extractPath = Join-Path $runPath 'extract'
$uvExe = Get-ChildItem -LiteralPath $extractPath -Filter 'uv.exe' -File -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $uvExe) {
    if (Test-Path -LiteralPath $extractPath) {
        throw "Existing uv extraction has no uv.exe; preserving it at $extractPath"
    }
    New-Item -ItemType Directory -Path $extractPath | Out-Null
    Expand-Archive -LiteralPath $archivePath -DestinationPath $extractPath
    $uvExe = Get-ChildItem -LiteralPath $extractPath -Filter 'uv.exe' -File -Recurse | Select-Object -First 1
    if (-not $uvExe) { throw "Verified uv archive did not contain uv.exe: $archivePath" }
}

$versionOutput = & $uvExe.FullName --version 2>&1
if ($LASTEXITCODE -ne 0 -or ($versionOutput -join ' ') -notmatch [regex]::Escape($uv.version)) {
    throw "uv version mismatch; expected $($uv.version), got: $($versionOutput -join ' ')"
}

$env:UV_PYTHON_INSTALL_DIR = Join-Path $runPath 'python'
$env:UV_CACHE_DIR = Join-Path $runPath 'cache'
$env:UV_LINK_MODE = 'copy'
Push-Location $repoRoot
try {
    & $uvExe.FullName python install 3.12.10
    if ($LASTEXITCODE -ne 0) { throw "uv could not install Python 3.12.10 ($LASTEXITCODE)." }

    & $uvExe.FullName sync --locked --python 3.12.10 --project tools/reagent
    if ($LASTEXITCODE -ne 0) { throw "uv could not sync the locked ReAgent environment ($LASTEXITCODE)." }

    $pythonOutput = & $uvExe.FullName run --locked --python 3.12.10 --project tools/reagent python --version 2>&1
    if ($LASTEXITCODE -ne 0 -or ($pythonOutput -join ' ') -notmatch '3\.12\.10') {
        throw "Python version check failed: $($pythonOutput -join ' ')"
    }

    $reagentOutput = & $uvExe.FullName run --locked --project tools/reagent re-agent --version 2>&1
    if ($LASTEXITCODE -ne 0 -or ($reagentOutput -join ' ') -notmatch '0\.4\.0') {
        throw "ReAgent version check failed: $($reagentOutput -join ' ')"
    }
}
finally {
    Pop-Location
}

Write-Output "uv $($uv.version) verified: $($uvExe.FullName)"
Write-Output "Python 3.12.10 and ReAgent 0.4.0 synced from uv.lock."
Write-Output 'Use the project-specific README to configure reviewed validation commands before reverse execution.'
