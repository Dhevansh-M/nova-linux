param(
    [int]$MemoryMB = 4096,
    [int]$Cores = 2,
    [string]$IsoPath = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($IsoPath)) {
    $IsoPath = Join-Path $RepoRoot "out\nova-linux-1.0-horizon-amd64.iso"
}

if (-not (Test-Path $IsoPath)) {
    throw "ISO not found at $IsoPath. Run .\scripts\build-iso.ps1 first."
}

$DiskImg = Join-Path $RepoRoot "out\test-disk.qcow2"
if (-not (Test-Path $DiskImg)) {
    Write-Host "[NOVA] Creating 24 GB virtual test disk at $DiskImg..." -ForegroundColor Cyan
    qemu-img create -f qcow2 $DiskImg 24G | Out-Null
}

Write-Host "[NOVA] Booting NOVA Linux in visible QEMU window (${MemoryMB} MB RAM, ${Cores} vCPUs)..." -ForegroundColor Green
& qemu-system-x86_64 `
    -m $MemoryMB `
    -smp $Cores `
    -accel whpx -accel tcg `
    -cdrom $IsoPath `
    -hda $DiskImg `
    -boot d `
    -vga virtio `
    -display gtk `
    -device virtio-net-pci,netdev=net0 `
    -netdev user,id=net0 `
    -device qemu-xhci `
    -device usb-tablet
