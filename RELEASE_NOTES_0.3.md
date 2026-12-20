# NOVA Linux 0.3 (Horizon)

Debian 13 and GNOME 48. Test build.

## Changes

- Software Sources diagnoses DNS and APT package policy. Repair backs up the main source list and refreshes official signed Debian repositories.
- Initial APT sources use HTTP to work before the system certificate bundle is installed. Debian verifies repository signatures.
- Calamares allows empty passwords and disables the password dictionary check. Empty passwords reduce security.
- Stronger dock magnification and automatic low-RAM mode on systems with up to 4 GiB of RAM.
- Liquid Glass, browser selection, Windows and Android setup, and experimental Mac launching remain available.
- The release updater can install nova-desktop_0.3_all.deb from a stable GitHub release.

## Testing

The image is an offline remaster of the verified 0.1 base. Automated tests and image integrity checks cover generated files. Boot, installation, network access, APT transactions, app runtimes and real upgrades need testing on Linux. The kernel and Debian package set are inherited from the base.

## Release assets

- nova-linux-0.3-horizon-amd64.iso
- nova-linux-0.3-horizon-amd64.iso.sha256
- nova-desktop_0.3_all.deb

NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian. Public distribution review remains pending.
