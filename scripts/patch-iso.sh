#!/bin/bash
set -euo pipefail

ROOT_DIR="/work"
OUT_DIR="${ROOT_DIR}/out"
ISO_IN="${OUT_DIR}/nova-linux-1.0-horizon-amd64.iso"
ISO_PATCHED="${OUT_DIR}/nova-linux-1.0-horizon-amd64.patched.iso"
WORK_IMG="${ROOT_DIR}/build/patch-disk.img"
MNT="/mnt/nova-patch"

cleanup() {
    set +e
    sync
    for sub in dev/pts dev proc sys ""; do
        target="${MNT}/squashfs-root/${sub}"
        [ -n "$sub" ] || target="${MNT}"
        if mountpoint -q "$target" 2>/dev/null; then
            umount -R "$target" 2>/dev/null || umount -l "$target" 2>/dev/null || true
        fi
    done
    sleep 1
    rm -f "${WORK_IMG}"
}
trap cleanup EXIT

echo "[NOVA] Regenerating clean binary PNG assets..."
NOVA_ROOT="${ROOT_DIR}" python3 "${ROOT_DIR}/scripts/generate-assets.py"

echo "[NOVA] Creating ext4 loopback workspace for fast ISO patch..."
mkdir -p "${ROOT_DIR}/build" "${MNT}"
rm -f "${WORK_IMG}"
truncate -s 14G "${WORK_IMG}"
mkfs.ext4 -F -q "${WORK_IMG}"
mount -o loop "${WORK_IMG}" "${MNT}"

echo "[NOVA] Extracting full ISO tree from existing ISO..."
mkdir -p "${MNT}/binary"
xorriso -indev "${ISO_IN}" -osirrox on -extract / "${MNT}/binary" >/dev/null 2>&1
chmod -R u+w "${MNT}/binary"

echo "[NOVA] Updating GRUB theme & boot config..."
cp -a "${ROOT_DIR}/config/includes.binary/boot/grub/themes/nova/." "${MNT}/binary/boot/grub/themes/nova/"
sed -i 's/\r$//' "${MNT}/binary/boot/grub/themes/nova/theme.txt"
sed -i 's/set gfxpayload=.*/set gfxpayload=text/' "${MNT}/binary/boot/grub/config.cfg" || true
sed -i 's/Live system (amd64)/NOVA Linux 1.0 (Live Desktop)/' "${MNT}/binary/boot/grub/grub.cfg" || true
sed -i 's/NOVA Linux 1.0 (Live Desktop) fail-safe mode/NOVA Linux 1.0 (Safe Graphics Mode)/' "${MNT}/binary/boot/grub/grub.cfg" || true
sed -i 's/memtest noapic noapm nodma nomce nosmp nosplash vga=788/nomodeset nosplash/' "${MNT}/binary/boot/grub/grub.cfg" || true

echo "[NOVA] Unpacking filesystem.squashfs to restore clean PNGs and rebuild initrd..."
unsquashfs -d "${MNT}/squashfs-root" "${MNT}/binary/live/filesystem.squashfs" >/dev/null

# Restore clean PNGs & updated GRUB theme inside rootfs
cp -a "${ROOT_DIR}/config/includes.chroot/usr/share/backgrounds/nova/." "${MNT}/squashfs-root/usr/share/backgrounds/nova/"
cp -a "${ROOT_DIR}/config/includes.chroot/usr/share/pixmaps/." "${MNT}/squashfs-root/usr/share/pixmaps/"
cp -a "${ROOT_DIR}/config/includes.chroot/usr/share/plymouth/themes/nova/." "${MNT}/squashfs-root/usr/share/plymouth/themes/nova/"
cp -a "${ROOT_DIR}/config/includes.chroot/etc/calamares/branding/nova/." "${MNT}/squashfs-root/etc/calamares/branding/nova/"
cp -a "${ROOT_DIR}/config/includes.chroot/boot/grub/themes/nova/." "${MNT}/squashfs-root/boot/grub/themes/nova/"
find "${MNT}/squashfs-root/usr/share/plymouth/themes/nova" "${MNT}/squashfs-root/boot/grub/themes/nova" -type f \( -name "*.txt" -o -name "*.plymouth" -o -name "*.script" \) -exec sed -i 's/\r$//' {} +

# Refresh initramfs so Plymouth uses clean nova-logo.png
mount --bind /dev "${MNT}/squashfs-root/dev"
mount --bind /proc "${MNT}/squashfs-root/proc"
mount --bind /sys "${MNT}/squashfs-root/sys"
chroot "${MNT}/squashfs-root" update-initramfs -u
umount "${MNT}/squashfs-root/sys" "${MNT}/squashfs-root/proc" "${MNT}/squashfs-root/dev"

cp -f "${MNT}/squashfs-root"/boot/initrd.img-* "${MNT}/binary/live/"

echo "[NOVA] Repacking filesystem.squashfs (zstd for fast boot & compression)..."
rm -f "${MNT}/binary/live/filesystem.squashfs"
mksquashfs "${MNT}/squashfs-root" "${MNT}/binary/live/filesystem.squashfs" -comp zstd -Xcompression-level 15 -noappend >/dev/null
rm -rf "${MNT}/squashfs-root"

echo "[NOVA] Rebuilding hybrid BIOS/UEFI ISO with xorriso -as mkisofs..."
rm -f "${ISO_PATCHED}"
xorriso -as mkisofs \
    -R -r -J -joliet-long -l -iso-level 3 \
    --grub2-boot-info --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img \
    -efi-boot-part --efi-boot-image \
    -A "NOVA Linux 1.0" -publisher "NOVA Linux Project" -V "NOVA_LINUX_1_0" \
    -no-emul-boot -boot-load-size 4 -boot-info-table -b boot/grub/grub_eltorito \
    -eltorito-alt-boot -e boot/grub/efi.img -no-emul-boot \
    -isohybrid-gpt-basdat -isohybrid-apm-hfsplus \
    -o "${ISO_PATCHED}" "${MNT}/binary" >/dev/null 2>&1

mv -f "${ISO_PATCHED}" "${ISO_IN}"
sha256sum "${ISO_IN}" > "${ISO_IN}.sha256"
echo "[NOVA] Patched ISO ready: ${ISO_IN}"
ls -lh "${ISO_IN}"
