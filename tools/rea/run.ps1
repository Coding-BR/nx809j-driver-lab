param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $ReaArguments
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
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

$composeFile = Join-Path $PSScriptRoot 'compose.yml'
$arguments = @('-f', $composeFile, 'run', '--build', '--rm', 'rea')
if ($ReaArguments.Count -eq 0) {
    $ReaArguments = @('doctor', '--provider', 'ghidra', '--json')
}

Push-Location $repoRoot
try {
    & docker compose @arguments @ReaArguments
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
