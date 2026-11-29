param(
    [string] $RunDirectory = 'manual',
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $BridgeArguments
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$runsRootPath = Join-Path $repoRoot 'tools\rea\runs'
New-Item -ItemType Directory -Path $runsRootPath -Force | Out-Null
$runsRoot = (Resolve-Path $runsRootPath).Path
$runPath = [System.IO.Path]::GetFullPath((Join-Path $runsRoot $RunDirectory))
$runsPrefix = $runsRoot.TrimEnd([System.IO.Path]::DirectorySeparatorChar) + [System.IO.Path]::DirectorySeparatorChar
if (-not $runPath.StartsWith($runsPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "RunDirectory must stay under tools\rea\runs: $RunDirectory"
}
New-Item -ItemType Directory -Path $runPath -Force | Out-Null
$containerRunPath = '/workspace/runs/' + [System.IO.Path]::GetRelativePath($runsRoot, $runPath).Replace('\', '/')
$workspaceRoot = Split-Path -Parent $repoRoot
$defaultKernelRoot = Join-Path $workspaceRoot 'NX809J_Android16_kernel(6.12.23)'
$defaultLegacyRoot = Join-Path $workspaceRoot 'drivers\zte-kernel-nx809j-drivers'

if (-not $env:NX809J_KERNEL_ROOT) { $env:NX809J_KERNEL_ROOT = $defaultKernelRoot }
if (-not $env:NX809J_LEGACY_ROOT) { $env:NX809J_LEGACY_ROOT = $defaultLegacyRoot }
if (-not (Test-Path -LiteralPath $env:NX809J_KERNEL_ROOT -PathType Container)) {
    throw "Kernel oficial não encontrado: $env:NX809J_KERNEL_ROOT"
}
if (-not (Test-Path -LiteralPath $env:NX809J_LEGACY_ROOT -PathType Container)) {
    throw "Repositório de evidências legado não encontrado: $env:NX809J_LEGACY_ROOT"
}

Push-Location $repoRoot
try {
    & docker compose -f tools/rea/compose.yml build rea
    if ($LASTEXITCODE -ne 0) { throw "Build da imagem REA falhou ($LASTEXITCODE)." }

    & docker compose -f tools/reagent/compose.bridge.yml run --build --rm --workdir $containerRunPath reagent-bridge @BridgeArguments
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
