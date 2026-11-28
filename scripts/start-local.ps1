param(
    [string]$LegacyRepoPath = (Join-Path $PSScriptRoot '..\..\drivers\zte-kernel-nx809j-drivers'),
    [string]$KernelRootPath = (Join-Path $PSScriptRoot '..\..\NX809J_Android16_kernel(6.12.23)'),
    [switch]$OpenBrowser
)

$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$LegacyRepoPath = (Resolve-Path -LiteralPath $LegacyRepoPath).Path
$KernelRootPath = (Resolve-Path -LiteralPath $KernelRootPath).Path
$importPath = Join-Path $projectRoot 'data\legacy-import.json'
$envPath = Join-Path $projectRoot '.env'

if (-not (Test-Path -LiteralPath (Join-Path $LegacyRepoPath 'reference_modules\FULL_VENDOR_BOOT_MANIFEST.json'))) {
    throw "Não encontrei o manifesto do inventário em $LegacyRepoPath"
}
if (-not (Test-Path -LiteralPath (Join-Path $KernelRootPath 'kernel_platform\common\Makefile'))) {
    throw "Não encontrei a árvore Linux 6.12 em $KernelRootPath"
}

if (-not (Test-Path -LiteralPath $envPath)) {
    $bytes = New-Object byte[] 32
    $generator = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $generator.GetBytes($bytes)
    $generator.Dispose()
    $password = [Convert]::ToHexString($bytes).ToLowerInvariant()
    Set-Content -LiteralPath $envPath -Value "LAB_DB_PASSWORD=$password" -Encoding ascii
    Write-Host 'Arquivo .env local criado com uma senha aleatória.'
}

$python = Get-Command py -ErrorAction SilentlyContinue
if ($python) {
    & py -3 (Join-Path $projectRoot 'tools\import_legacy.py') --repo-root $LegacyRepoPath --kernel-root $KernelRootPath --output $importPath
} else {
    & python (Join-Path $projectRoot 'tools\import_legacy.py') --repo-root $LegacyRepoPath --kernel-root $KernelRootPath --output $importPath
}
if ($LASTEXITCODE -ne 0) { throw 'A leitura do inventário legado falhou.' }

Push-Location $projectRoot
try {
    docker compose up --build -d
    if ($LASTEXITCODE -ne 0) { throw 'Docker Compose não iniciou o Hub.' }
} finally {
    Pop-Location
}

$url = 'http://127.0.0.1:5187'
for ($attempt = 0; $attempt -lt 30; $attempt++) {
    try {
        $health = Invoke-RestMethod -Uri "$url/healthz" -TimeoutSec 3
        Write-Host "NX809J Driver Lab ativo em $url"
        Write-Host ("Snapshot: {0} | inventário carregado: {1}" -f $health.snapshot, $health.imported)
        if ($OpenBrowser) { Start-Process $url }
        exit 0
    } catch {
        Start-Sleep -Seconds 2
    }
}
docker compose -p nx809j-driver-lab logs --tail 80 hub
throw 'O Hub não respondeu dentro de 60 segundos.'
