param(
    [string] $RunDirectory
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$lockPath = Join-Path $repoRoot 'tools\toolchain.lock.json'
$lock = Get-Content -Raw -LiteralPath $lockPath | ConvertFrom-Json
$compiler = $lock.kernel_build_compiler

if (-not $RunDirectory) {
    $RunDirectory = "clang-$($compiler.revision)-$($compiler.upstream_commit)"
}

$runsRootPath = Join-Path $repoRoot 'tools\rea\runs'
New-Item -ItemType Directory -Path $runsRootPath -Force | Out-Null
$runsRoot = (Resolve-Path $runsRootPath).Path
$runPath = [System.IO.Path]::GetFullPath((Join-Path $runsRoot $RunDirectory))
$runsPrefix = $runsRoot.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
if (-not $runPath.StartsWith($runsPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "RunDirectory must stay under tools\rea\runs: $RunDirectory"
}
New-Item -ItemType Directory -Path $runPath -Force | Out-Null

$parent = Split-Path -Parent $repoRoot
$defaultKernelRoot = Join-Path $parent 'NX809J_Android16_kernel(6.12.23)'
$defaultLegacyRoot = Join-Path $parent 'drivers\zte-kernel-nx809j-drivers'
if (-not $env:NX809J_KERNEL_ROOT) { $env:NX809J_KERNEL_ROOT = $defaultKernelRoot }
if (-not $env:NX809J_LEGACY_ROOT) { $env:NX809J_LEGACY_ROOT = $defaultLegacyRoot }
if (-not (Test-Path -LiteralPath $env:NX809J_KERNEL_ROOT -PathType Container)) {
    throw "Kernel oficial não encontrado: $env:NX809J_KERNEL_ROOT"
}
if (-not (Test-Path -LiteralPath $env:NX809J_LEGACY_ROOT -PathType Container)) {
    throw "Repositório de evidências legado não encontrado: $env:NX809J_LEGACY_ROOT"
}

$archivePath = Join-Path $runPath "clang-$($compiler.revision).tar.gz"
$toolchainPath = Join-Path $runPath 'toolchain'
$clangPath = Join-Path $toolchainPath 'bin\clang'

if (Test-Path -LiteralPath $archivePath -PathType Leaf) {
    $archive = Get-Item -LiteralPath $archivePath
    if ($archive.Length -ne [long]$compiler.archive_bytes) {
        throw "Existing archive size mismatch; preserving it at $archivePath"
    }
    $archiveHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $archivePath).Hash.ToLowerInvariant()
    if ($archiveHash -ne $compiler.archive_sha256) {
        throw "Existing archive SHA-256 mismatch; preserving it at $archivePath"
    }
} else {
    $partialPath = "$archivePath.$([guid]::NewGuid().ToString('N')).partial"
    Write-Output "Downloading pinned Android Clang $($compiler.revision) archive ($($compiler.archive_bytes) bytes)."
    Invoke-WebRequest -Uri $compiler.archive_url -OutFile $partialPath -TimeoutSec 3600
    $partial = Get-Item -LiteralPath $partialPath
    if ($partial.Length -ne [long]$compiler.archive_bytes) {
        throw "Downloaded archive size mismatch; partial file preserved at $partialPath"
    }
    $partialHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $partialPath).Hash.ToLowerInvariant()
    if ($partialHash -ne $compiler.archive_sha256) {
        throw "Downloaded archive SHA-256 mismatch; partial file preserved at $partialPath"
    }
    if (Test-Path -LiteralPath $archivePath) {
        throw "Archive destination already exists; preserving both files: $archivePath"
    }
    Move-Item -LiteralPath $partialPath -Destination $archivePath
}

if (Test-Path -LiteralPath $toolchainPath) {
    if (-not (Test-Path -LiteralPath $clangPath -PathType Leaf)) {
        throw "Toolchain directory exists without clang; preserving it at $toolchainPath. Choose a new RunDirectory to extract."
    }
} else {
    New-Item -ItemType Directory -Path $toolchainPath | Out-Null
    $relativeRunPath = [System.IO.Path]::GetRelativePath($runsRoot, $runPath).Replace('\', '/')
    $containerArchive = "/workspace/runs/$relativeRunPath/clang-$($compiler.revision).tar.gz"
    $containerToolchain = "/workspace/runs/$relativeRunPath/toolchain"
    Push-Location $repoRoot
    try {
        & docker compose -f tools/rea/compose.yml run --rm --entrypoint tar rea -xzf $containerArchive -C $containerToolchain --strip-components=1
        if ($LASTEXITCODE -ne 0) { throw "Extração do Clang falhou ($LASTEXITCODE); os arquivos extraídos foram preservados." }
    }
    finally {
        Pop-Location
    }
}

$clangHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $clangPath).Hash.ToLowerInvariant()
if ($clangHash -ne $compiler.compiler_binary_sha256) {
    throw "Extracted clang SHA-256 mismatch; preserving toolchain at $toolchainPath"
}

$relativeRunPath = [System.IO.Path]::GetRelativePath($runsRoot, $runPath).Replace('\', '/')
$containerClang = "/workspace/runs/$relativeRunPath/toolchain/bin/clang"
Push-Location $repoRoot
try {
    & docker compose -f tools/rea/compose.yml build rea
    if ($LASTEXITCODE -ne 0) { throw "Build da imagem REA falhou ($LASTEXITCODE)." }

    if (-not (Test-Path -LiteralPath $clangPath -PathType Leaf)) {
        throw "Compiler binary not found after extraction: $clangPath"
    }
    $versionOutput = & docker compose -f tools/rea/compose.yml run --rm --entrypoint $containerClang rea --version 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Pinned clang did not execute in Docker ($LASTEXITCODE)." }
}
finally {
    Pop-Location
}
$versionText = $versionOutput -join "`n"
if ($versionText -notmatch [regex]::Escape($compiler.revision)) {
    throw "Compiler version output does not identify $($compiler.revision):`n$versionText"
}

Write-Output "Clang archive SHA-256: $($compiler.archive_sha256)"
Write-Output "Clang binary SHA-256:  $clangHash"
Write-Output $versionText
Write-Output "Verified toolchain: $toolchainPath"
