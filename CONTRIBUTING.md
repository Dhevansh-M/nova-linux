# Contributing to NOVA Linux

Thank you for your interest in contributing to **NOVA Linux**!

## Ways to Contribute

- **Bug Reports**: Open an issue with reproduction steps, hardware/VM specs (RAM, GPU, BIOS vs UEFI), and logs (`/var/log/syslog`, `journalctl --user -u gnome-shell`).
- **Desktop & UX Polish**: Improve `Nova-Light`/`Nova-Dark` GTK3/GTK4/Shell CSS, `dconf` defaults, `nova-welcome`, `nova-widgets`, or `nova-launchpad@novalinux.org`.
- **Build & Packaging**: Keep `config/package-lists/nova.list.chroot` minimal, reproducible, and compatible with Debian Stable.
- **License & Compliance Reviews**: Audit package additions for license compatibility, GPL source availability, and non-free firmware transparency.

## Development Workflow

1. Fork this repository and create a feature branch:
   ```bash
   git checkout -b feat/my-improvement
   ```
2. Keep project scripts compatible with Linux (`LF` line endings) and avoid adding copyrighted third-party brand assets or proprietary blobs without explicit documentation in `COMPLIANCE_AUDIT.md`.
3. Test your changes by building the ISO:
   ```powershell
   .\scripts\build-iso.ps1
   ```
   Or test quick config/UI changes with `scripts/patch-iso.sh`, then boot-test in QEMU (`.\scripts\test-qemu.ps1 -MemoryMB 2048` and `-MemoryMB 4096`) or VMware.
4. Submit a clear pull request describing what changed, why, and how it was tested.

## Licensing

By contributing original code or assets to this repository, you agree that your contributions will be licensed under the project's `LICENSE` (`GPL-3.0-or-later` for code/configs, `CC-BY-SA-4.0` for original artwork).
