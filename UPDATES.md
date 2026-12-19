# NOVA desktop updates

## What makes a release visible

Publish a release in [Dhevansh-M/nova-linux](https://github.com/Dhevansh-M/nova-linux/releases) with a numeric tag such as `v0.3` or `v0.3.1`. Leave **Set as a pre-release** unchecked for the stable channel. A tag by itself does not publish a release. NOVA checks the 100 most recent public releases and compares the highest eligible version with the installed VERSION_ID. It does not need a GitHub token.

If the only asset is an ISO, NOVA offers to view the release. The updater never flashes a drive or reinstalls the system.

## Offering installation from the desktop

For a release tagged `v0.3`, attach a tested, architecture-independent Debian package named `nova-desktop_0.3_all.deb`. Use the same numeric version in the tag, file and Debian control metadata. The package name is `nova-desktop` and the architecture is `all`. Limit it to 64 MiB. Include the desktop files, updater and version metadata required by that release. The installed operating system must keep ID=novalinux and report the new VERSION_ID after installation. Test upgrading from 0.2 before publishing.

The client accepts a matching GitHub release asset with a SHA-256 digest and asks before downloading. It checks the release again, validates size, digest, package name, version and architecture, then asks for confirmation in Terminal before running APT with removals disabled. The GitHub digest is an integrity check tied to the publishing account. It does not provide an independent publisher signature. Protect the publishing account and review the Debian package, including maintainer scripts, before uploading.

The current build does not include a future release package. No installation from GitHub was performed during testing.

## Operations

- Check immediately by running `nova-update` in the installed GNOME session.
- To turn off background checks, disable **NOVA Update Check** in startup applications or override the system autostart desktop file with a user copy containing `Hidden=true`.
- The local state file is `~/.local/state/nova-update/state.json`. A manual check ignores the skipped release and the daily timer.
- Source files include `usr/local/bin/nova-update`, `usr/local/bin/nova-update-watch` and `etc/xdg/autostart/nova-update.desktop` under `config/includes.chroot`.
- When Debian's CA bundle is absent, the updater uses the packaged Mozilla roots from certifi. New full builds install Debian's ca-certificates package. Refresh the fallback and its license when preparing future releases.
