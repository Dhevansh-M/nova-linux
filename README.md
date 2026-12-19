# NOVA Linux 0.2 (Horizon)

A lightweight, fast, macOS-inspired desktop Linux distribution built on **Debian 13 Stable (Trixie)** for `x86_64` (`amd64`).

> **Disclaimer:** NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian.

---

## What's new in 0.2

Open the NOVA menu for **Choose Web Browser**, **NOVA Apps** and **Check for Updates**. NOVA Welcome now includes controls for Liquid Glass and a browser picker. The installed desktop checks for newer stable releases on GitHub. The live installer checks drive status before launching Calamares.

See [release notes and testing limits](RELEASE_NOTES_0.2.md) and [how desktop updates work](UPDATES.md).

## Key Features

- **Base OS**: Debian 13 Stable (`trixie`), APT & dpkg, `systemd`, `NetworkManager`, `PipeWire`, `GRUB 2` (hybrid BIOS + UEFI).
- **Display Stack**: Wayland preferred (trimmed GNOME Shell 48 + Mutter), with X11 fallback selectable at login.
- **macOS-Inspired Interface**:
  - Translucent top menu bar with NOVA launcher menu (`nova-launchpad`), centered clock/calendar/notifications, system monitor, clipboard history (`GPaste`), and drive eject indicator.
  - Centered floating bottom dock (`Dash to Dock`).
  - `Nova-Light` and `Nova-Dark` GTK3/GTK4/Shell themes with rounded window corners, subtle blur (`Blur my Shell`), and circular left-aligned traffic-light window controls.
  - Launchpad app folders enhanced with a `< Back` button (`nova-launchpad@novalinux.org`).
  - Original vector & procedural wallpapers, icons, GRUB theme, Plymouth boot splash, and GDM3 login screen.
- **Performance (2 GB RAM minimum, 4 GB recommended)**:
  - Trimmed GNOME package set (no heavy background tracker indexing).
  - `systemd-zram-generator` (`zstd` compressed RAM swap) and tuned `sysctl` VM settings.
  - Automatic Low-RAM Performance Mode for ≤ 2.5 GB RAM systems (`nova-lowram-tune`).
- **Preinstalled Applications**: Firefox ESR, uGet, LibreOffice (Writer, Calc, Impress), Papers (PDF), GNOME Text Editor, Calculator, Calendar, Nautilus, GNOME Console, System Monitor, Disk Utility, File Roller, Synaptic, VLC, Loupe, Amberol, Blueman, and **NOVA Welcome** + **NOVA Desktop Widgets**.
- **Graphical Installer**: **Install NOVA Linux** (Calamares) supporting `ext4` and `Btrfs` partitioning.

---

## Installation Instructions

### 1. Download & Verify the ISO

Verify the integrity of `nova-linux-0.2-horizon-amd64.iso` against `nova-linux-0.2-horizon-amd64.iso.sha256`:

On Windows (PowerShell):
```powershell
Get-FileHash .\out\nova-linux-0.2-horizon-amd64.iso -Algorithm SHA256
Get-Content .\out\nova-linux-0.2-horizon-amd64.iso.sha256
```

On Linux / macOS:
```bash
sha256sum -c nova-linux-0.2-horizon-amd64.iso.sha256
```

### 2. Boot on Real Hardware (USB) or a Virtual Machine

- **USB Flash Drive**: Flash the hybrid ISO using **Rufus** (DD mode), **balenaEtcher**, or `dd if=nova-linux-0.2-horizon-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync`.
- **VMware Workstation / Player**:
  - Guest OS: **Linux → Debian 13.x 64-bit**
  - Memory: `4096 MB` recommended (`2048 MB` minimum)
  - Storage: `20 GB+`
  - Firmware: UEFI or BIOS
- **QEMU (Windows helper)**:
  ```powershell
  .\scripts\test-qemu.ps1 -MemoryMB 4096
  ```

### 3. Live Session & Installing to Disk

- The Live ISO boots through the NOVA GRUB menu into the live desktop (`user` / `live` if prompted).
- Default live timezone is set to `Asia/Kolkata` (IST) and can be changed in Settings or during installation.
- Click **Install NOVA Linux** in the dock, application menu, or **NOVA Welcome** to install to disk via Calamares.

---

## Building from Source

### Offline build from the verified 0.1 ISO

Run from the project root with Python 3.12 or later. The builder uses Git for Windows' libzstd.dll or a system libzstd on Linux. It accepts only the specific base ISO with SHA-256 `0cbbe4481546b6d49ec0afb1e5952d143a0aa2d3b9ec36585b69394baa9fea21`. The original is opened read-only. The resulting ISO and checksum go under `out/`.

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/remaster.py ".\out\nova-linux-0.1-horizon-amd64.iso"
```

This remaster retains the original bootloader, kernel and Debian packages. It applies NOVA desktop and installer file changes only. For a different base or package set, use the full build. The historical patch-01.sh and patch-iso.sh are for earlier images.

### Full build

The full build requires Docker with privileged loop-mount support and access to the Debian mirrors. The output and hash will differ from the offline build.

```powershell
.\scripts\build-iso.ps1
```

## Licensing & Compliance

- Original NOVA Linux code, configs, and extensions: [LICENSE](LICENSE) (`GPL-3.0-or-later`)
- Original artwork & wallpapers: `CC-BY-SA-4.0`
- Third-party Debian packages & copyright inventory: [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) and [licenses/](licenses/)
- Compliance audit & open review items: [COMPLIANCE_AUDIT.md](COMPLIANCE_AUDIT.md)
- Trademarks & Debian disclaimer: [TRADEMARKS_AND_DISCLAIMER.md](TRADEMARKS_AND_DISCLAIMER.md)
- Contributing guidelines: [CONTRIBUTING.md](CONTRIBUTING.md)
