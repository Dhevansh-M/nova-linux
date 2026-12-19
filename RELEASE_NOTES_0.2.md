# NOVA Linux 0.2 (Horizon)

Local test build for x86-64 PCs, based on Debian 13 and GNOME 48.

NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian.

## Try the desktop

- Hover over an app in the centered dock. Its icon and its neighbors grow. Turn off animations in Low-RAM Performance Mode to disable this effect.
- In NOVA Welcome, open **Appearance & Performance** to choose light or dark mode and toggle Liquid Glass. GNOME Shell, the dock and supported windows use blur and translucent surfaces. Some apps draw their own controls. Video players and Calamares are excluded from application blur.
- Open **NOVA → Choose Web Browser**. Firefox ESR is preinstalled. An installed system can download Chromium or GNOME Web from Debian. Other registered web browsers, including Chrome and Brave, appear when installed.
- Open **NOVA → NOVA Apps** for optional compatibility software. Setup requires an installed system and internet access. Use only applications you trust.

| Platform | What to try | Limits |
| --- | --- | --- |
| Windows | Set up Wine, then open an EXE or MSI. | Adds Debian i386 support. Drivers and some programs will not work. |
| Android | On Wayland, set up Waydroid, start Android, then install a trusted APK. | Needs Binder support, functioning graphics and an Android image. ARM-only APKs may fail on x86-64. |
| Mac | Follow the Darling guide, refresh, then select an unpacked .app folder. | Experimental. The launcher reads the executable name from Info.plist. Many apps need unavailable frameworks. |

## Installing

The drive check displays disk sizes, models, active mounts and disc-image signatures. **Rescan** refreshes the results. **Open Disks** lets you inspect the layout. The check itself never modifies storage. Calamares may still hide a disk carrying an ISO signature. Confirm the model and back up important data before making any partition changes.

The installer allows an empty user password. GDM uses Debian PAM nullok for accounts with an empty password. Empty passwords reduce security, and some administrative actions may still require authentication. The live session uses Debian live-config privileges. The ISO does not make changes to an existing installation at startup.

## Updating after installation

The updater is part of 0.2. Check manually via **NOVA → Check for Updates** or **NOVA Welcome → Updates & Software**. Background checks start 90 seconds after login, run at most once per day after success and retry hourly if offline. They are disabled on the live USB. Manual checks still work.

A newer published stable release in [Dhevansh-M/nova-linux](https://github.com/Dhevansh-M/nova-linux/releases) prompts you to review it, postpone or skip that version. The updater compares numeric tags such as v0.3, 0.3.1 and v0.10. Drafts and prereleases are ignored. A release containing only an ISO opens the release page. An in-place update requires the matching NOVA desktop package. See [the update workflow](UPDATES.md). Debian packages have a separate update button.

## Image integrity and test status

- File `nova-linux-0.2-horizon-amd64-nopass.iso`
- SHA-256 `dcefbab550ebf7c1ff25fc2222dd26cc89f6955fd005cd8ae60de5c3d23fc358`
- Built offline using the verified 0.1 image from commit `f7bdbe1`. The kernel, initramfs, EFI files and BIOS boot code were retained.
- Offline tests cover launcher arguments, drive reporting, browser associations and simulated release checks. Archive and checksum validation passed. Physical boot, the installer, rendered graphics, runtime setup, live update checks and a real desktop upgrade still need testing.
- Public distribution review is pending. The existing [audit](COMPLIANCE_AUDIT.md) covers the earlier package inventory.
