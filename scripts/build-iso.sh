#!/bin/bash
set -euo pipefail

ROOT_DIR="/work"
WORK_IMG_DIR="${ROOT_DIR}/build"
WORK_IMG="${WORK_IMG_DIR}/lb-disk.img"
BUILD_DIR="/mnt/nova-build"
OUT_DIR="${ROOT_DIR}/out"

cleanup() {
    set +e
    sync
    if mountpoint -q "${BUILD_DIR}" 2>/dev/null; then
        umount -R "${BUILD_DIR}" 2>/dev/null || umount -l "${BUILD_DIR}" 2>/dev/null || true
        sleep 1
    fi
    rm -f "${WORK_IMG}"
}
trap cleanup EXIT

echo "[NOVA] Generating original visual assets..."
NOVA_ROOT="${ROOT_DIR}" python3 "${ROOT_DIR}/scripts/generate-assets.py"

echo "[NOVA] Preparing native ext4 loopback workspace on D: (${WORK_IMG})..."
mkdir -p "${WORK_IMG_DIR}" "${BUILD_DIR}" "${OUT_DIR}"
rm -f "${WORK_IMG}"
truncate -s 18G "${WORK_IMG}"
mkfs.ext4 -F -q "${WORK_IMG}"
mount -o loop "${WORK_IMG}" "${BUILD_DIR}"

cp -a "${ROOT_DIR}/config" "${BUILD_DIR}/config"

find "${BUILD_DIR}/config" -type f \( \
    -name "*.sh" -o -name "*.chroot" -o -name "*.binary" -o -name "*.list*" \
    -o -name "*.conf" -o -name "*.css" -o -name "*.desktop" -o -name "*.xml" \
    -o -name "*.txt" -o -name "*.plymouth" -o -name "*.script" -o -name "*.desc" \
    -o -name "*.theme" -o -name "00-nova-desktop" -o -name "01-nova-extensions" \
    -o -name "user" -o -name "greeter.dconf-defaults" \
    -o -name "nova-sources" -o -name "nova-update" -o -name "nova-update-watch" -o -name "nova-browser" -o -name "nova-apps" -o -name "nova-install" -o -name "nova-runtime" -o -name "nova-welcome" -o -name "nova-widgets" -o -name "nova-lowram-tune" -o -name "nova-session-init" \
    -o -name "*.service" -o -name "*.rules" -o -name "99-nova-nopasswd" \
    \) -exec sed -i 's/\r$//' {} +

chmod +x "${BUILD_DIR}/config/hooks/normal/"*.chroot || true

cd "${BUILD_DIR}"

echo "[NOVA] Running lb config for Debian 13 (trixie) amd64..."
lb config \
    --mode debian \
    --distribution trixie \
    --architectures amd64 \
    --archive-areas "main non-free-firmware" \
    --binary-images iso-hybrid \
    --bootloaders "grub-pc,grub-efi" \
    --debian-installer none \
    --apt-recommends false \
    --iso-application "NOVA Linux 0.3" \
    --iso-publisher "NOVA Linux Project" \
    --iso-volume "NOVA_LINUX_0_3" \
    --bootappend-live "boot=live components quiet splash timezone=Asia/Kolkata" \
    --memtest none \
    --zsync false \
    --checksums sha256

# Customize live-build GRUB bootloader theme for both BIOS (grub-pc) and UEFI (grub-efi)
if [ -d /usr/share/live/build/bootloaders/grub-pc ]; then
    mkdir -p "${BUILD_DIR}/config/bootloaders"
    rm -rf "${BUILD_DIR}/config/bootloaders/grub-pc"
    cp -a /usr/share/live/build/bootloaders/grub-pc "${BUILD_DIR}/config/bootloaders/grub-pc"
    cat > "${BUILD_DIR}/config/bootloaders/grub-pc/theme.cfg" <<'EOF'
set color_normal=light-gray/black
set color_highlight=white/dark-gray

if [ -e /boot/grub/themes/nova/theme.txt ]; then
    set theme=/boot/grub/themes/nova/theme.txt
    export theme
fi
EOF
    sed -i 's/set gfxmode=800x600/set gfxmode=1024x768,auto/' "${BUILD_DIR}/config/bootloaders/grub-pc/config.cfg" || true
    sed -i 's/set gfxpayload=keep/set gfxpayload=text/' "${BUILD_DIR}/config/bootloaders/grub-pc/config.cfg" || true
    sed -i '/^insmod play$/d; /^play /d' "${BUILD_DIR}/config/bootloaders/grub-pc/config.cfg" || true
fi

echo "[NOVA] Building bootable ISO (this may take 15-30 minutes depending on network speed)..."
lb build 2>&1 | tee "${OUT_DIR}/build.log"

ISO_FILE=$(ls -1 "${BUILD_DIR}"/*.iso 2>/dev/null | head -n 1 || true)
if [ -z "${ISO_FILE}" ]; then
    echo "[NOVA] ERROR: No ISO generated! Check ${OUT_DIR}/build.log"
    exit 1
fi

FINAL_ISO="${OUT_DIR}/nova-linux-0.3-horizon-amd64.iso"
cp -f "${ISO_FILE}" "${FINAL_ISO}"
(cd "$OUT_DIR" && sha256sum "$(basename "$FINAL_ISO")") > "$FINAL_ISO.sha256"
echo "[NOVA] Build succeeded: ${FINAL_ISO}"
ls -lh "${FINAL_ISO}"
