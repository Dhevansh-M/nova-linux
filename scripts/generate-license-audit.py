#!/usr/bin/env python3
"""Audit every installed package in the NOVA Linux ISO and generate third-party license & compliance artifacts."""

import csv
import os
import re
import tarfile
from collections import Counter
from pathlib import Path

ROOT = Path(os.environ.get("NOVA_ROOT", r"D:\Dhevansh\nova-linux"))
RAW_DIR = ROOT / "out" / "audit-raw"
LIC_DIR = ROOT / "licenses"


def load_copyright_texts(tgz_path: Path) -> dict[str, str]:
    texts: dict[str, str] = {}
    with tarfile.open(tgz_path, "r:gz") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            parts = Path(member.name).parts
            # Expect ./<pkg>/copyright or <pkg>/copyright
            pkg = parts[1] if parts[0] == "." and len(parts) >= 3 else parts[0]
            f = tf.extractfile(member)
            if f:
                texts[pkg] = f.read().decode("utf-8", errors="replace")
    return texts


def extract_license_summary(pkg: str, section: str, text: str) -> tuple[str, str, list[str]]:
    """Return (licenses_detected, category, review_flags)."""
    flags: list[str] = []
    if not text:
        return "MISSING_COPYRIGHT_FILE", "Needs Manual Verification", ["Missing /usr/share/doc/<pkg>/copyright"]

    # DEP-5 structured License lines
    dep5_lics: list[str] = []
    for line in text.splitlines():
        m = re.match(r"^\s*License:\s*(.+)$", line)
        if m:
            val = m.group(1).strip()
            if val and val not in dep5_lics:
                dep5_lics.append(val)

    hay = text.lower()
    detected: list[str] = []
    patterns = [
        ("GPL-3+", r"\bgpl-?3(\.\d+)?\+|\bversion 3 of the license, or \(at your option\) any later"),
        ("GPL-3", r"\bgpl-?3(\.0)?\b|general public license.{0,40}version 3"),
        ("GPL-2+", r"\bgpl-?2(\.\d+)?\+|\bversion 2 of the license, or \(at your option\) any later"),
        ("GPL-2", r"\bgpl-?2(\.0)?\b|general public license.{0,40}version 2"),
        ("GPL", r"\bgnu general public license\b|\bgpl\b"),
        ("LGPL-3", r"\blgpl-?3(\.\d+)?\+?"),
        ("LGPL-2.1", r"\blgpl-?2\.1\+?|\blesser general public license"),
        ("LGPL", r"\blgpl\b|\blibrary general public license"),
        ("AGPL", r"\bagpl\b|affero general public license"),
        ("MPL-2.0", r"\bmpl-?2(\.0)?\b|mozilla public license"),
        ("Apache-2.0", r"\bapache-?2(\.0)?\b|apache license,?\s*version 2"),
        ("MIT/Expat", r"\bexpat\b|\bmit\b|permission is hereby granted, free of charge"),
        ("BSD", r"\bbsd-[234]-clause|\bbsd\b|redistribution and use in source and binary forms"),
        ("ISC", r"\bisc\b|permission to use, copy, modify, and(/or)? distribute this software"),
        ("OFL-1.1", r"\bofl-?1\.1\b|sil open font license"),
        ("CC-BY/SA", r"\bcc-by(-sa)?\b|creative commons"),
        ("Zlib", r"\bzlib\b"),
        ("PSF", r"\bpsf\b|python software foundation"),
        ("Public-Domain", r"\bpublic[- ]domain\b|\bcc0\b"),
        ("Proprietary/Binary-Firmware", r"redistributable|no modification|binary only|firmware|non-free"),
    ]
    for label, pat in patterns:
        if re.search(pat, hay):
            detected.append(label)

    # Prefer DEP-5 summary if concise, otherwise regex summary
    if dep5_lics:
        lic_str = "; ".join(dep5_lics[:5])
        if len(dep5_lics) > 5:
            lic_str += f" (+{len(dep5_lics) - 5} more)"
    elif detected:
        lic_str = ", ".join(detected[:5])
    else:
        lic_str = "Unstructured (see copyright file)"
        flags.append("Unstructured copyright text; verify license terms manually")

    # Categorize
    is_nonfree_sec = "non-free" in section.lower() or "contrib" in section.lower()
    is_fw = pkg.startswith("firmware-") or "non-free-firmware" in section.lower()
    is_copyleft = any(k in (lic_str + " " + " ".join(detected)).upper() for k in ["GPL", "LGPL", "AGPL", "MPL"])

    if is_fw or is_nonfree_sec:
        category = "Non-Free Firmware / Restricted"
        flags.append(f"Archive section '{section}' (binary firmware/non-free redistribution rules apply)")
    elif is_copyleft:
        category = "Copyleft (GPL/LGPL/AGPL/MPL)"
    elif any(k in (lic_str + " " + " ".join(detected)).upper() for k in ["OFL", "CC-BY"]):
        category = "Fonts / Content (OFL/CC)"
    elif detected or dep5_lics:
        category = "Permissive (MIT/BSD/Apache/ISC/Zlib)"
    else:
        category = "Needs Manual Verification"

    # Codec / Patent / Trademark watch flags
    codec_keywords = ("ffmpeg", "libavcodec", "libavformat", "x264", "x265", "hevc", "h264", "vlc", "gstreamer", "faad", "mad", "mp3", "lame", "mpeg")
    if any(ck in pkg.lower() for ck in codec_keywords):
        flags.append("Multimedia codec/player: review patent & distribution terms for target jurisdictions")

    if pkg in ("firefox-esr", "libreoffice-core", "vlc"):
        flags.append("Contains upstream trademarks; do not alter branding unless permitted by trademark policy")

    return lic_str, category, flags


def main():
    LIC_DIR.mkdir(parents=True, exist_ok=True)
    pkg_tsv = RAW_DIR / "packages.tsv"
    tgz = RAW_DIR / "copyrights.tar.gz"

    if not pkg_tsv.exists() or not tgz.exists():
        raise SystemExit(f"Missing audit raw files in {RAW_DIR}")

    copyrights = load_copyright_texts(tgz)

    rows = []
    source_pkgs: dict[tuple[str, str], str] = {}
    cat_counts: Counter[str] = Counter()
    flagged_rows = []
    gpl_sources: set[tuple[str, str]] = set()

    with open(pkg_tsv, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            parts = line.split("\t")
            while len(parts) < 7:
                parts.append("")
            pkg, ver, arch, src_pkg, src_ver, section, maintainer = parts[:7]
            if not src_pkg:
                src_pkg = pkg
            if not src_ver:
                src_ver = ver

            ctext = copyrights.get(pkg, "")
            lic_str, category, flags = extract_license_summary(pkg, section, ctext)
            cat_counts[category] += 1

            source_pkgs[(src_pkg, src_ver)] = category
            if "Copyleft" in category:
                gpl_sources.add((src_pkg, src_ver))

            row = {
                "package": pkg,
                "version": ver,
                "arch": arch,
                "source_package": src_pkg,
                "source_version": src_ver,
                "section": section,
                "category": category,
                "detected_licenses": lic_str,
                "review_flags": "; ".join(flags),
                "maintainer": maintainer,
            }
            rows.append(row)
            if flags:
                flagged_rows.append(row)

    # 1. Write CSV inventory
    csv_path = LIC_DIR / "package-licenses.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # 2. Write deduplicated source-packages list
    src_path = LIC_DIR / "source-packages.txt"
    with open(src_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("# source_package\tsource_version\n")
        for sp, sv in sorted(source_pkgs.keys()):
            f.write(f"{sp}\t{sv}\n")

    # 3. Write consolidated COPYRIGHT_NOTICES.txt
    notices_path = LIC_DIR / "COPYRIGHT_NOTICES.txt"
    with open(notices_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("NOVA LINUX 0.2 - CONSOLIDATED THIRD-PARTY COPYRIGHT & LICENSE NOTICES\n")
        f.write("=" * 74 + "\n\n")
        for r in rows:
            pkg = r["package"]
            f.write(f"=== Package: {pkg} ({r['version']}) | Source: {r['source_package']} ({r['source_version']}) ===\n")
            txt = copyrights.get(pkg, "[No /usr/share/doc/<pkg>/copyright found]")
            f.write(txt.rstrip() + "\n\n")

    # 4. Write THIRD_PARTY_LICENSES.md
    tp_md = ROOT / "THIRD_PARTY_LICENSES.md"
    with open(tp_md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Third-Party License Inventory (NOVA Linux 0.1)\n\n")
        f.write(f"This inventory was generated directly from the **{len(rows)}** installed Debian packages inside `nova-linux-1.0-horizon-amd64.iso`.\n\n")
        f.write("## Summary by License Category\n\n")
        f.write("| Category | Package Count |\n|---|---:|\n")
        for cat, cnt in cat_counts.most_common():
            f.write(f"| {cat} | {cnt} |\n")
        f.write(f"\n- **Unique Debian Source Packages:** {len(source_pkgs)}\n")
        f.write(f"- **Copyleft (GPL/LGPL/AGPL/MPL) Source Packages:** {len(gpl_sources)}\n")
        f.write("- **Full Machine-Readable CSV:** [licenses/package-licenses.csv](licenses/package-licenses.csv)\n")
        f.write("- **Full Consolidated Copyright Notices:** [licenses/COPYRIGHT_NOTICES.txt](licenses/COPYRIGHT_NOTICES.txt)\n")
        f.write("- **Corresponding Source Package List:** [licenses/source-packages.txt](licenses/source-packages.txt)\n\n")

        f.write("## Highlighted User-Facing & Core Packages\n\n")
        f.write("| Package | Version | Category | Detected License(s) |\n|---|---|---|---|\n")
        highlight = {
            "linux-image-6.12.122+deb13-amd64", "systemd", "gnome-shell", "mutter", "gdm3",
            "firefox-esr", "libreoffice-writer", "libreoffice-calc", "libreoffice-impress",
            "vlc", "nautilus", "gnome-console", "gnome-text-editor", "papers", "loupe", "amberol",
            "synaptic", "calamares", "calamares-settings-debian", "network-manager", "pipewire-audio",
            "grub-pc-bin", "grub-efi-amd64-bin", "plymouth", "papirus-icon-theme", "fonts-inter",
            "fonts-jetbrains-mono", "gnome-shell-extension-dashtodock", "gnome-shell-extension-blur-my-shell",
            "gnome-shell-extension-arc-menu", "uget", "aria2", "btrfs-progs", "e2fsprogs", "dosfstools",
        }
        for r in rows:
            if r["package"] in highlight or r["package"].startswith("linux-image-amd64"):
                lic_cell = r["detected_licenses"].replace("|", "/")
                f.write(f"| `{r['package']}` | `{r['version']}` | {r['category']} | {lic_cell} |\n")

    # 5. Write COMPLIANCE_AUDIT.md
    fw_rows = [r for r in rows if "Non-Free Firmware" in r["category"]]
    codec_rows = [r for r in flagged_rows if "Multimedia codec/player" in r["review_flags"]]
    unstructured_rows = [r for r in flagged_rows if "Unstructured copyright" in r["review_flags"] or "Missing /usr/share/doc" in r["review_flags"]]
    font_rows = [r for r in rows if r["package"].startswith("fonts-")]

    audit_md = ROOT / "COMPLIANCE_AUDIT.md"
    with open(audit_md, "w", encoding="utf-8", newline="\n") as f:
        f.write("# NOVA Linux Open-Source & Legal Compliance Audit\n\n")
        f.write("> **Status: PENDING HUMAN LEGAL REVIEW.**  \n")
        f.write("> This automated technical audit inventories packages, licenses, firmware, codecs, fonts, and source-code obligations present in the ISO. It is **not legal advice** and does not assert legal compliance until all flagged items below are reviewed and resolved by a human.\n\n")
        f.write("NOVA Linux is an independent Debian-based distribution and is not affiliated with or endorsed by Debian.\n\n")

        f.write("## 1. Audit Scope\n")
        f.write(f"- **Binary Packages Audited:** {len(rows)}\n")
        f.write(f"- **Unique Source Packages:** {len(source_pkgs)}\n")
        f.write(f"- **Copyleft Source Packages (GPL/LGPL/AGPL/MPL):** {len(gpl_sources)}\n")
        f.write(f"- **Non-Free Firmware / Restricted Packages:** {len(fw_rows)}\n")
        f.write(f"- **Multimedia Codec / Player Packages Flagged for Patent Review:** {len(codec_rows)}\n")
        f.write(f"- **Packages with Unstructured/Missing DEP-5 License Headers:** {len(unstructured_rows)}\n\n")

        f.write("## 2. GPL / Copyleft Source Code Obligations (ACTION REQUIRED BEFORE DISTRIBUTION)\n")
        f.write("Under GPLv2, GPLv3, LGPL, AGPL, and MPL-2.0, distributing binary ISO images triggers an obligation to provide corresponding source code (e.g., hosting the exact matching Debian `.dsc`/`.tar.*` source archives alongside the ISO or providing a compliant written offer).\n\n")
        f.write("- **Source Inventory Generated:** [licenses/source-packages.txt](licenses/source-packages.txt)\n")
        f.write("- **Source Mirroring Script:** [scripts/fetch-gpl-sources.sh](scripts/fetch-gpl-sources.sh)\n")
        f.write("- **Required Human Action:** Run `./scripts/fetch-gpl-sources.sh` inside Debian 13 and host/publish the mirrored source tarballs alongside any public ISO release.\n\n")

        f.write("## 3. Proprietary Firmware & Non-Free Components (`non-free-firmware`)\n")
        f.write("Because `config/` enables Debian's `non-free-firmware` archive area for broad Wi-Fi/GPU hardware compatibility, the following binary firmware packages were pulled into the ISO and **require human review** before redistribution:\n\n")
        if fw_rows:
            f.write("| Package | Version | Source | Section |\n|---|---|---|---|\n")
            for r in fw_rows:
                f.write(f"| `{r['package']}` | `{r['version']}` | `{r['source_package']}` | `{r['section']}` |\n")
        else:
            f.write("- None detected.\n")
        f.write("\n*Note: Each `firmware-*` package above includes its upstream redistribution license in `licenses/COPYRIGHT_NOTICES.txt`. If you want a 100% DFSG-free ISO with zero proprietary firmware, remove `non-free-firmware` from `--archive-areas` in `scripts/build-iso.sh`.*\n\n")

        f.write("## 4. Multimedia Codecs & Patent Review\n")
        f.write("The following multimedia packages were flagged for human patent/licensing review depending on target distribution jurisdictions:\n\n")
        for r in codec_rows:
            f.write(f"- `{r['package']}` (`{r['version']}`) — {r['detected_licenses']}\n")
        f.write("\n")

        f.write("## 5. Fonts Audit\n")
        f.write("| Font Package | Version | Detected License |\n|---|---|---|\n")
        for r in font_rows:
            f.write(f"| `{r['package']}` | `{r['version']}` | {r['detected_licenses'].replace('|', '/')} |\n")
        f.write("\n")

        f.write("## 6. Original NOVA Branding & Assets Verification\n")
        f.write("- Logos (`nova-logo.svg`, `nova-launcher.svg`), wallpapers (`nova-horizon-light.png`, `nova-horizon-dark.png`, `nova-aurora.png`), Plymouth splash graphics, and GRUB graphics are procedurally generated by `scripts/generate-assets.py`.\n")
        f.write("- Themes (`Nova-Light`, `Nova-Dark`) and GTK CSS rules use original stylesheets without Apple/macOS proprietary assets or fonts.\n")
        f.write("- **Human Review Item:** Verify third-party trademarks (`firefox-esr`, `libreoffice`, `vlc`, `Debian`) comply with upstream trademark policies if you modify those packages.\n\n")

        f.write("## 7. Packages with Unstructured / Missing Copyright Headers (Flagged for Manual Review)\n")
        for r in unstructured_rows[:60]:
            f.write(f"- `{r['package']}` (`{r['version']}`): {r['review_flags']}\n")
        if len(unstructured_rows) > 60:
            f.write(f"- ...and {len(unstructured_rows) - 60} more (filter `review_flags` in `licenses/package-licenses.csv`).\n")

    print(f"Audited {len(rows)} packages, {len(source_pkgs)} source packages, {len(fw_rows)} firmware packages.")


if __name__ == "__main__":
    main()
