# NOVA Linux 0.1 (Horizon) — Release Notes

**Release Date:** 2026-12-18  
**Base Distribution:** Debian 13 Stable (`trixie`), `amd64` (`x86_64`)  
**Kernel:** Linux `6.12.122+deb13-amd64`  

> **Disclaimer:** NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian.

---

## Highlights in 0.1

- **Debian 13 Stable Foundation**: Built on Debian 13 (`trixie`) `amd64` with `systemd`, APT/dpkg, `NetworkManager`, `PipeWire`, `GRUB 2` (BIOS + UEFI), and `ext4`/`Btrfs`/`FAT32` support.
- **Trimmed macOS-Inspired GNOME Desktop**:
  - Wayland default with X11 fallback (`gdm3` + `gnome-session-xsession`).
  - Translucent top menu bar (`ArcMenu`, clock/calendar/notifications, `system-monitor`, `GPaste`, `drive-menu`) and floating bottom dock (`Dash to Dock`).
  - `Nova-Light` & `Nova-Dark` GTK3/GTK4/Shell themes with rounded corners, subtle blur (`Blur my Shell`), and circular left-aligned traffic-light window controls.
  - `nova-launchpad@novalinux.org` extension adding a `< Back` button inside Launchpad App Folders.
- **Original Branding & First-Boot Experience**:
  - Custom GRUB theme, Plymouth boot splash, GDM3 login screen, original wallpapers & SVG logos, **NOVA Welcome** (GTK4/Libadwaita), and **NOVA Desktop Widgets**.
  - Default live & installer timezone set to `Asia/Kolkata` (IST).
- **Installer & Live Session**:
  - Preconfigured live `user` (`user-setup`) and branded **Calamares** installer (`Install NOVA Linux`).
  - Added passwordless (`nopassword`) support: passwordless `sudo`/`polkit` rules and optional empty password in Calamares (`users.conf`).
  - Added external/portable disk and offline installation support: USB/UAS/NVMe `initramfs` modules, `rootwait`, offline-safe `calamares-bootloader-config`, `partition.conf` (`defaultPartitionTableType: "gpt"`, `efiSystemPartitionSize: 300M`), `welcome.conf` (`requiredStorage: 8`), `gdisk`, `console-setup` (`ckbcomp`), Qt6 QML slideshow modules (`qml6-module-qtquick*`), and `--removable --no-nvram` UEFI GRUB fallback.
- **Low-RAM Optimizations**:
  - `systemd-zram-generator` (`zstd`), tuned `sysctl` VM settings, disabled background tracker indexing, and automatic Low-RAM Performance Mode for ≤ 2.5 GB RAM (`nova-lowram-tune`).
- **Open-Source Release Preparation**:
  - Added `LICENSE` (`GPL-3.0-or-later` / `CC-BY-SA-4.0`), `CONTRIBUTING.md`, `TRADEMARKS_AND_DISCLAIMER.md`, `THIRD_PARTY_LICENSES.md`, `COMPLIANCE_AUDIT.md`, and `scripts/fetch-gpl-sources.sh`.

## Release Artifact & Checksum

- **ISO Filename:** `nova-linux-0.1-horizon-amd64.iso`
- **SHA-256:** `0cbbe4481546b6d49ec0afb1e5952d143a0aa2d3b9ec36585b69394baa9fea21` (`out/nova-linux-0.1-horizon-amd64.iso.sha256`)

## Known Issues & Review Flags

- **Compliance Review Pending**: See [COMPLIANCE_AUDIT.md](COMPLIANCE_AUDIT.md) — public binary ISO distribution requires hosting corresponding GPL/LGPL source packages (`./scripts/fetch-gpl-sources.sh`) and reviewing `non-free-firmware` / multimedia codec obligations.
- **2 GB RAM Systems**: Recommended to keep Low-RAM Performance Mode enabled (configured automatically on first boot by `nova-lowram-tune`).
