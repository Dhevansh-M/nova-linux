param(
    [switch]$SkipDockerBuild
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

if (-not $SkipDockerBuild) {
    Write-Host "[NOVA] Building Docker builder image (nova-builder)..." -ForegroundColor Cyan
    docker build -t nova-builder $RepoRoot
    if ($LASTEXITCODE -ne 0) { throw "Docker image build failed." }
}

Write-Host "[NOVA] Launching live-build ISO creation in Docker (--privileged)..." -ForegroundColor Cyan
docker run --rm --privileged `
    -v "${RepoRoot}:/work" `
    nova-builder `
    bash -c "sed -i 's/\r$//' /work/scripts/build-iso.sh && bash /work/scripts/build-iso.sh"

if ($LASTEXITCODE -ne 0) { throw "ISO build failed." }
Write-Host "[NOVA] Done! ISO is located in $RepoRoot\out\" -ForegroundColor Green
