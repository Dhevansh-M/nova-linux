# NOVA Linux Open-Source & Legal Compliance Audit

> **Status: PENDING HUMAN LEGAL REVIEW.**  
> This automated technical audit inventories packages, licenses, firmware, codecs, fonts, and source-code obligations present in the ISO. It is **not legal advice** and does not assert legal compliance until all flagged items below are reviewed and resolved by a human.

NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian.

The package counts below are historical. The 0.2 offline build adds a certifi CA bundle and its license notice. See [third-party notices](THIRD_PARTY_LICENSES.md). Refresh the inventory and review the actual build before public distribution.

## 1. Audit Scope
- **Binary Packages Audited:** 1178
- **Unique Source Packages:** 687
- **Copyleft Source Packages (GPL/LGPL/AGPL/MPL):** 529
- **Non-Free Firmware / Restricted Packages:** 38
- **Multimedia Codec / Player Packages Flagged for Patent Review:** 27
- **Packages with Unstructured/Missing DEP-5 License Headers:** 32

## 2. GPL / Copyleft Source Code Obligations (ACTION REQUIRED BEFORE DISTRIBUTION)
Under GPLv2, GPLv3, LGPL, AGPL, and MPL-2.0, distributing binary ISO images triggers an obligation to provide corresponding source code (e.g., hosting the exact matching Debian `.dsc`/`.tar.*` source archives alongside the ISO or providing a compliant written offer).

- **Source Inventory Generated:** [licenses/source-packages.txt](licenses/source-packages.txt)
- **Source Mirroring Script:** [scripts/fetch-gpl-sources.sh](scripts/fetch-gpl-sources.sh)
- **Required Human Action:** Run `./scripts/fetch-gpl-sources.sh` inside Debian 13 and host/publish the mirrored source tarballs alongside any public ISO release.

## 3. Proprietary Firmware & Non-Free Components (`non-free-firmware`)
Because `config/` enables Debian's `non-free-firmware` archive area for broad Wi-Fi/GPU hardware compatibility, the following binary firmware packages were pulled into the ISO and **require human review** before redistribution:

| Package | Version | Source | Section |
|---|---|---|---|
| `amd64-microcode` | `3.20250311.1` | `amd64-microcode` | `non-free-firmware/admin` |
| `atmel-firmware` | `1.3-7.1` | `atmel-firmware` | `non-free-firmware/kernel` |
| `bluez-firmware` | `1.2-13` | `bluez-firmware` | `non-free-firmware/kernel` |
| `dahdi-firmware-nonfree` | `2.11.1.0.20170917-3` | `dahdi-firmware` | `non-free-firmware/comm` |
| `firmware-amd-graphics` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-ast` | `20140808-10` | `firmware-ast` | `non-free-firmware/kernel` |
| `firmware-ath9k-htc` | `1.4.0-110-ge888634+dfsg1-0.1` | `open-ath9k-htc-firmware` | `kernel` |
| `firmware-atheros` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-bnx2` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-bnx2x` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-brcm80211` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-carl9170` | `1.9.9-450-gad1c721+dfsg-0.1` | `carl9170fw` | `kernel` |
| `firmware-cavium` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-cirrus` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-intel-graphics` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-intel-misc` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-intel-sound` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-ipw2x00` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-ivtv` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-iwlwifi` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-libertas` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-linux` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/metapackages` |
| `firmware-linux-free` | `20241210-2` | `firmware-free` | `kernel` |
| `firmware-linux-nonfree` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/metapackages` |
| `firmware-marvell-prestera` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-mediatek` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-misc-nonfree` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-myricom` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-netronome` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-netxen` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-nvidia-graphics` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-nvidia-tesla-535-gsp` | `535.274.02-1~deb13u1` | `nvidia-graphics-drivers-tesla-535` | `non-free-firmware/kernel` |
| `firmware-qlogic` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-realtek` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-siano` | `20250410-2` | `firmware-nonfree` | `non-free-firmware/kernel` |
| `firmware-sof-signed` | `2025.01-1` | `firmware-sof` | `non-free-firmware/kernel` |
| `firmware-zd1211` | `1:1.5-13` | `zd1211-firmware` | `non-free-firmware/kernel` |
| `intel-microcode` | `3.20260925.1~deb13u1` | `intel-microcode` | `non-free-firmware/admin` |

*Note: Each `firmware-*` package above includes its upstream redistribution license in `licenses/COPYRIGHT_NOTICES.txt.gz`. If you want a 100% DFSG-free ISO with zero proprietary firmware, remove `non-free-firmware` from `--archive-areas` in `scripts/build-iso.sh`.*

## 4. Multimedia Codecs & Patent Review
The following multimedia packages were flagged for human patent/licensing review depending on target distribution jurisdictions:

- `gir1.2-gstreamer-1.0` (`1.26.2-2`) — LGPL-2+; LGPL-2.1+; GPL-2+; GPL-3+; MPL-2.0 (+4 more)
- `gstreamer1.0-pipewire` (`1.4.2-1`) — Expat and LGPL-2.1+; Expat; BZIP2; LGPL-2.1+; GPL-2 (+3 more)
- `gstreamer1.0-plugins-base` (`1.26.2-1+deb13u3`) — LGPL-2+; MIT/X11 (BSD like) LGPL-2+; BSD (2 clause); BSD (3 clause); GPL-2+ (+5 more)
- `gstreamer1.0-plugins-good` (`1.26.2-1+deb13u3`) — LGPL-2+; LGPL-2.1+; MIT/X11 (BSD like) LGPL-2+; GPL-2+; LGPL-2 (+1 more)
- `libavcodec61` (`7:7.1.6-0+deb13u1`) — LGPL-2.1+; LGPL-2.1+ and Sundry; GPL-2+; GPL-3+; Expat (+15 more)
- `libavformat61` (`7:7.1.6-0+deb13u1`) — LGPL-2.1+; LGPL-2.1+ and Sundry; GPL-2+; GPL-3+; Expat (+15 more)
- `libfaad2` (`2.11.2-1`) — GPL-2+; GPL-3+
- `libgstreamer-gl1.0-0` (`1.26.2-1+deb13u3`) — LGPL-2+; MIT/X11 (BSD like) LGPL-2+; BSD (2 clause); BSD (3 clause); GPL-2+ (+5 more)
- `libgstreamer-plugins-bad1.0-0` (`1.26.2-3+deb13u4`) — LGPL-2+; MIT/X11 (BSD like) LGPL-2+; UNKNOWN; GPL-2+; MPL-1.1 LGPL-2+ (+10 more)
- `libgstreamer-plugins-base1.0-0` (`1.26.2-1+deb13u3`) — LGPL-2+; MIT/X11 (BSD like) LGPL-2+; BSD (2 clause); BSD (3 clause); GPL-2+ (+5 more)
- `libgstreamer1.0-0` (`1.26.2-2`) — LGPL-2+; LGPL-2.1+; GPL-2+; GPL-3+; MPL-2.0 (+4 more)
- `libgtk-4-media-gstreamer` (`4.18.6+ds-2`) — LGPL-2.1+; LGPL-2+ and LGPL-2.1+ and sun-permissive and lcs-telegraphics-permissive and X11R5-permissive and Expat and BSD-3-clause-Google and Apache-2.0 and CC0-1.0 and ZPL-2.1; Unicode-DFS-2016; GPL-3+; Apache-2.0 with LLVM exception (+9 more)
- `libmad0` (`0.15.1b-11+b1`) — GPL-2+
- `libmp3lame0` (`3.100-6+b3`) — LGPL-2+; LGPL-2.1+; zlib/libpng; BSD-3-clause; GPL-1+
- `libtwolame0` (`0.4.0-2+b2`) — LGPL-2+
- `libvlc-bin` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `libvlc5` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `libvlccore9` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `libx264-164` (`2:0.164.3108+git31e19f9-2+b1`) — GPL-2+; ISC; GPL-2+ with other exception; LGPL-2.1+; BSD-3-clause (+2 more)
- `libx265-215` (`4.1-2`) — GPL-2+; Expat; LGPL-2.1+; ISC
- `vlc` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `vlc-bin` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `vlc-data` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `vlc-plugin-base` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `vlc-plugin-pipewire` (`3-3+b2`) — GPL-3+
- `vlc-plugin-qt` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)
- `vlc-plugin-video-output` (`3.0.24-0+deb13u1`) — GPL-2+; LGPL-2.1+; BSD-3-clause; Expat or GPL-2; FSFULLR (+17 more)

## 5. Fonts Audit
| Font Package | Version | Detected License |
|---|---|---|
| `fonts-cantarell` | `0.303.1-4` | OFL-1.1; CC0-1.0 |
| `fonts-dejavu-core` | `2.37-8` | bitstream-vera; GPL-2+ |
| `fonts-dejavu-mono` | `2.37-8` | bitstream-vera; GPL-2+ |
| `fonts-inter` | `4.1+ds-1` | OFL-1.1 and Apache-2.0; OFL-1.1; Apache-2.0; GPL-2+ |
| `fonts-jetbrains-mono` | `2.304+ds-5` | Apache-2; GPL-3+ |
| `fonts-noto-color-emoji` | `2.051-0+deb13u1` | Apache-2.0; SIL-1.1 |
| `fonts-opensymbol` | `4:102.12+LibO26.8.3.1-0+deb13u1` | MPL-2.0; Apache-2.0; CC0-1.0; GPL-2+; CC-BY-SA-3.0 (+10 more) |
| `fonts-quicksand` | `0.2016-2.1` | OFL-1.1; GPL-2+ |

## 6. Original NOVA Branding & Assets Verification
- Logos (`nova-logo.svg`, `nova-launcher.svg`), wallpapers (`nova-horizon-light.png`, `nova-horizon-dark.png`, `nova-aurora.png`), Plymouth splash graphics, and GRUB graphics are procedurally generated by `scripts/generate-assets.py`.
- Themes (`Nova-Light`, `Nova-Dark`) and GTK CSS rules use original stylesheets without Apple/macOS proprietary assets or fonts.
- **Human Review Item:** Verify third-party trademarks (`firefox-esr`, `libreoffice`, `vlc`, `Debian`) comply with upstream trademark policies if you modify those packages.

## 7. Packages with Unstructured / Missing Copyright Headers (Flagged for Manual Review)
- `cpp` (`4:14.2.0-1`): Missing /usr/share/doc/<pkg>/copyright
- `cpp-14` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `cpp-14-x86-64-linux-gnu` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `debconf-i18n` (`1.5.91`): Missing /usr/share/doc/<pkg>/copyright
- `fontconfig` (`2.15.0-2.3`): Unstructured copyright text; verify license terms manually
- `fontconfig-config` (`2.15.0-2.3`): Unstructured copyright text; verify license terms manually
- `grub-efi-amd64-unsigned` (`2.12-9+deb13u4`): Missing /usr/share/doc/<pkg>/copyright
- `grub-pc-bin` (`2.12-9+deb13u4`): Missing /usr/share/doc/<pkg>/copyright
- `klibc-utils` (`2.0.14-1`): Missing /usr/share/doc/<pkg>/copyright
- `kmod` (`34.2-2`): Missing /usr/share/doc/<pkg>/copyright
- `libatomic1` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `libfontconfig1` (`2.15.0-2.3`): Unstructured copyright text; verify license terms manually
- `libgcc-s1` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `libgfortran5` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `libgomp1` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `libice6` (`2:1.1.1-1`): Unstructured copyright text; verify license terms manually
- `libncurses6` (`6.5+20250216-2`): Missing /usr/share/doc/<pkg>/copyright
- `libncursesw6` (`6.5+20250216-2`): Missing /usr/share/doc/<pkg>/copyright
- `libpython3.13` (`3.13.5-2+deb13u5`): Missing /usr/share/doc/<pkg>/copyright
- `libpython3.13-stdlib` (`3.13.5-2+deb13u5`): Missing /usr/share/doc/<pkg>/copyright
- `libsm6` (`2:1.2.6-1`): Unstructured copyright text; verify license terms manually
- `libstdc++6` (`14.2.0-19`): Missing /usr/share/doc/<pkg>/copyright
- `libxau6` (`1:1.0.11-1`): Unstructured copyright text; verify license terms manually
- `libxcursor1` (`1:1.2.3-1`): Unstructured copyright text; verify license terms manually
- `libxdamage1` (`1:1.1.6-1+b2`): Unstructured copyright text; verify license terms manually
- `libxft2` (`2.3.6-1+b4`): Unstructured copyright text; verify license terms manually
- `libxrandr2` (`2:1.5.4-1+b3`): Unstructured copyright text; verify license terms manually
- `libxrender1` (`1:0.9.12-1`): Unstructured copyright text; verify license terms manually
- `libxshmfence1` (`1.3.3-1`): Unstructured copyright text; verify license terms manually
- `linux-image-amd64` (`6.12.122-1`): Missing /usr/share/doc/<pkg>/copyright
- `p11-kit-modules` (`0.25.5-3`): Missing /usr/share/doc/<pkg>/copyright
- `parted` (`3.6-5+deb13u1`): Missing /usr/share/doc/<pkg>/copyright
