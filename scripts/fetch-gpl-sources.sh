#!/bin/bash
# Fetch all corresponding Debian source packages (.dsc, .tar.*, .debian.tar.*)
# for every package installed in the NOVA Linux ISO to satisfy GPL/LGPL/MPL
# source-distribution obligations before public binary ISO release.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_LIST="${ROOT_DIR}/licenses/source-packages.txt"
OUT_SRC_DIR="${1:-${ROOT_DIR}/out/gpl-sources}"

if [ ! -f "${SRC_LIST}" ]; then
    echo "ERROR: ${SRC_LIST} not found. Run the license audit first." >&2
    exit 1
fi

mkdir -p "${OUT_SRC_DIR}"
cd "${OUT_SRC_DIR}"

echo "[NOVA] Ensuring deb-src entries are enabled in apt..."
if ! grep -rq "^deb-src " /etc/apt/sources.list /etc/apt/sources.list.d/ 2>/dev/null; then
    cat > /etc/apt/sources.list.d/nova-deb-src.list <<'EOF'
deb-src http://deb.debian.org/debian trixie main non-free-firmware
deb-src http://security.debian.org/debian-security trixie-security main non-free-firmware
EOF
fi

apt-get update -qq

echo "[NOVA] Downloading source archives listed in ${SRC_LIST}..."
while IFS=$'\t' read -r src_pkg src_ver; do
    [ -z "${src_pkg}" ] && continue
    echo "  -> ${src_pkg}=${src_ver}"
    apt-get source --download-only "${src_pkg}=${src_ver}" || \
        apt-get source --download-only "${src_pkg}" || \
        echo "WARNING: Could not fetch ${src_pkg}=${src_ver}" >> "${OUT_SRC_DIR}/MISSING_SOURCES.log"
done < <(tail -n +2 "${SRC_LIST}")

echo "[NOVA] Source mirroring finished in ${OUT_SRC_DIR}"
