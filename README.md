# NOVA Linux 0.3 (Horizon)

A macOS-inspired Linux desktop based on **Debian 13 (Trixie)** for x86-64 PCs.

> NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian.

## What's new

- **Software Sources** diagnoses DNS and APT package policy. Repair backs up the main source list and refreshes official Debian repositories.
- **Passwordless installation** remains available in Calamares. The installer disables password dictionary checks. Empty passwords reduce security.
- **Desktop** features stronger dock magnification, Liquid Glass styling and automatic low-RAM mode on systems with up to 4 GiB of RAM.
- **NOVA Apps** offers optional Wine and Waydroid setup and experimental Mac app launching. Compatibility varies by application.
- **Browser selection** lets you choose the default browser and install supported Debian browsers.
- **NOVA Updater** checks stable GitHub releases and offers compatible desktop packages.

See [release notes](RELEASE_NOTES_0.3.md) and [desktop updates](UPDATES.md).

## Install

Download the ISO and its checksum from the release assets. Verify the download before flashing a USB drive.

On Windows, run PowerShell in the download folder.

~~~powershell
Get-FileHash .\nova-linux-0.3-horizon-amd64.iso -Algorithm SHA256
Get-Content .\nova-linux-0.3-horizon-amd64.iso.sha256
~~~

On Linux, run the following in the download folder.

~~~bash
sha256sum -c nova-linux-0.3-horizon-amd64.iso.sha256
~~~

Use Rufus in DD mode or balenaEtcher to write the ISO to a spare USB drive. Flashing erases the selected USB drive. Boot from it, open **Install NOVA Linux**, and inspect the drive check before selecting the installation target. Back up important data first.

For a virtual machine, use a 64-bit Debian guest, 4 GiB RAM and at least 20 GiB of storage. BIOS and UEFI boot files are included.

## Software and updates

Open the NOVA menu for **Software Sources**, **NOVA Apps**, **Choose Web Browser** and **Check for Updates**. Runtime setup requires an installed system and internet access. Android requires Wayland and Binder support. Mac compatibility is experimental.

The updater prompts for newer stable releases. A matching `nova-desktop_VERSION_all.deb` asset enables desktop updates. See [UPDATES.md](UPDATES.md) for publishing details.

## Build from source

For the offline remaster, install Python 3.12 or later and libzstd. Windows builds use Git for Windows' libzstd.dll. Supply the verified 0.1 ISO with SHA-256 `0cbbe4481546b6d49ec0afb1e5952d143a0aa2d3b9ec36585b69394baa9fea21`.

~~~powershell
python -B -m unittest discover -s tests -v
python -B scripts/remaster.py "path\to\nova-linux-0.1-horizon-amd64.iso"
python -B scripts/build-desktop-deb.py --version 0.3
~~~

Outputs go to `out/`. The remaster retains the base kernel and Debian packages. The full build requires Docker with privileged loop-mount support and access to Debian mirrors.

~~~powershell
.\scripts\build-iso.ps1
~~~

Automated checks cover source behavior and image integrity. Boot, installation, live APT transactions and real upgrades still need Linux testing.

## Licensing

- NOVA code and configuration use [GPL-3.0-or-later](LICENSE). Original artwork uses CC-BY-SA-4.0.
- [Third-party notices](THIRD_PARTY_LICENSES.md) and [package inventory](licenses/).
- [Compliance audit](COMPLIANCE_AUDIT.md) remains pending human legal review.
- [Trademarks and disclaimer](TRADEMARKS_AND_DISCLAIMER.md) and [contributing guidelines](CONTRIBUTING.md).
