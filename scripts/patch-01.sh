#!/bin/bash
set -euo pipefail

OUT_DIR="/work/out"
ISO_OLD="${OUT_DIR}/nova-linux-1.0-horizon-amd64.iso"
[ -f "${ISO_OLD}" ] || ISO_OLD="${OUT_DIR}/nova-linux-0.1-horizon-amd64.iso"
ISO_NEW="${OUT_DIR}/nova-linux-0.1-horizon-amd64.iso"
ISO_TMP="${OUT_DIR}/nova-linux-0.1-horizon-amd64.tmp.iso"
WORK_IMG="/work/build/nova-01-patch.img"
MNT="/mnt/nova-01"

cleanup() {
    set +e
    sync
    for sub in dev/pts dev proc sys ""; do
        t="${MNT}/squashfs-root/${sub}"
        [ -n "$sub" ] || t="${MNT}"
        if mountpoint -q "$t" 2>/dev/null; then
            umount -R "$t" 2>/dev/null || umount -l "$t" 2>/dev/null || true
        fi
    done
    sleep 1
    rm -f "${WORK_IMG}"
}
trap cleanup EXIT

mkdir -p /work/build "${MNT}"
rm -f "${WORK_IMG}"
truncate -s 14G "${WORK_IMG}"
mkfs.ext4 -F -q "${WORK_IMG}"
mount -o loop "${WORK_IMG}" "${MNT}"

mkdir -p "${MNT}/binary"
xorriso -indev "${ISO_OLD}" -osirrox on -extract / "${MNT}/binary" >/dev/null 2>&1
chmod -R u+w "${MNT}/binary"

# GRUB 0.1 branding & timezone
cp -f /work/config/includes.binary/boot/grub/themes/nova/theme.txt "${MNT}/binary/boot/grub/themes/nova/theme.txt"
sed -i 's/\r$//' "${MNT}/binary/boot/grub/themes/nova/theme.txt"
sed -i 's/NOVA Linux 1.0/NOVA Linux 0.1/g' "${MNT}/binary/boot/grub/grub.cfg"
if ! grep -q "timezone=Asia/Kolkata" "${MNT}/binary/boot/grub/grub.cfg"; then
    sed -i 's|quiet splash|quiet splash timezone=Asia/Kolkata|g' "${MNT}/binary/boot/grub/grub.cfg"
fi

echo "[NOVA] Unpacking filesystem.squashfs..."
unsquashfs -d "${MNT}/squashfs-root" "${MNT}/binary/live/filesystem.squashfs" >/dev/null

# OS identity 0.1
cat > "${MNT}/squashfs-root/usr/lib/os-release" <<'EOF'
PRETTY_NAME="NOVA Linux 0.1 (Horizon)"
NAME="NOVA Linux"
VERSION_ID="0.1"
VERSION="0.1 (Horizon)"
VERSION_CODENAME=horizon
ID=novalinux
ID_LIKE=debian
HOME_URL="https://novalinux.org/"
SUPPORT_URL="https://novalinux.org/support"
BUG_REPORT_URL="https://novalinux.org/bugs"
LOGO=nova-logo
EOF
ln -sf /usr/lib/os-release "${MNT}/squashfs-root/etc/os-release"

# Copy updated scripts, autostart, CSS, extension, dconf, nopasswd, timezone service, Calamares
mkdir -p "${MNT}/squashfs-root/etc/default/grub.d" "${MNT}/squashfs-root/etc/initramfs-tools" "${MNT}/squashfs-root/usr/share/calamares/helpers"
cp -f /work/config/includes.chroot/etc/default/grub.d/99-nova-theme.cfg "${MNT}/squashfs-root/etc/default/grub.d/99-nova-theme.cfg"
cp -f /work/config/includes.chroot/etc/initramfs-tools/modules "${MNT}/squashfs-root/etc/initramfs-tools/modules"
cp -f /work/config/includes.chroot/usr/share/calamares/helpers/calamares-bootloader-config "${MNT}/squashfs-root/usr/share/calamares/helpers/calamares-bootloader-config"
cp -f /work/config/includes.chroot/etc/calamares/modules/partition.conf "${MNT}/squashfs-root/etc/calamares/modules/partition.conf"
cp -f /work/config/includes.chroot/etc/calamares/modules/welcome.conf "${MNT}/squashfs-root/etc/calamares/modules/welcome.conf"

# External-disk UEFI fallback in Calamares bootloader module
if [ -f "${MNT}/squashfs-root/usr/lib/x86_64-linux-gnu/calamares/modules/bootloader/main.py" ]; then
    python3 - "${MNT}/squashfs-root/usr/lib/x86_64-linux-gnu/calamares/modules/bootloader/main.py" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
txt = p.read_text(encoding="utf-8")
old = """        else:
            check_target_env_call([libcalamares.job.configuration["grubInstall"],
                                   "--target=" + efi_target,
                                   "--efi-directory=" + efi_directory,
                                   "--bootloader-id=" + efi_bootloader_id,
                                   "--force"])"""
new = """        else:
            try:
                check_target_env_call([libcalamares.job.configuration["grubInstall"],
                                       "--target=" + efi_target,
                                       "--efi-directory=" + efi_directory,
                                       "--bootloader-id=" + efi_bootloader_id,
                                       "--force"])
            except Exception:
                check_target_env_call([libcalamares.job.configuration["grubInstall"],
                                       "--target=" + efi_target,
                                       "--efi-directory=" + efi_directory,
                                       "--bootloader-id=" + efi_bootloader_id,
                                       "--removable",
                                       "--no-nvram",
                                       "--force"])"""
if old in txt and "--no-nvram" not in txt:
    p.write_text(txt.replace(old, new, 1), encoding="utf-8")
PY
fi

cp -f /work/config/includes.chroot/usr/local/bin/nova-welcome "${MNT}/squashfs-root/usr/local/bin/nova-welcome"
cp -f /work/config/includes.chroot/usr/local/bin/nova-session-init "${MNT}/squashfs-root/usr/local/bin/nova-session-init"
cp -f /work/config/includes.chroot/etc/skel/.config/autostart/nova-session-init.desktop "${MNT}/squashfs-root/etc/skel/.config/autostart/nova-session-init.desktop"
cp -f /work/config/includes.chroot/etc/skel/.config/gtk-4.0/gtk.css "${MNT}/squashfs-root/etc/skel/.config/gtk-4.0/gtk.css"
cp -f /work/config/includes.chroot/etc/skel/.config/gtk-3.0/gtk.css "${MNT}/squashfs-root/etc/skel/.config/gtk-3.0/gtk.css"
cp -f /work/config/includes.chroot/usr/share/themes/Nova-Light/gtk-3.0/gtk.css "${MNT}/squashfs-root/usr/share/themes/Nova-Light/gtk-3.0/gtk.css"
cp -f /work/config/includes.chroot/usr/share/themes/Nova-Dark/gtk-3.0/gtk.css "${MNT}/squashfs-root/usr/share/themes/Nova-Dark/gtk-3.0/gtk.css"
cp -f /work/config/includes.chroot/boot/grub/themes/nova/theme.txt "${MNT}/squashfs-root/boot/grub/themes/nova/theme.txt"

mkdir -p "${MNT}/squashfs-root/usr/share/gnome-shell/extensions/nova-launchpad@novalinux.org"
cp -a /work/config/includes.chroot/usr/share/gnome-shell/extensions/nova-launchpad@novalinux.org/. \
    "${MNT}/squashfs-root/usr/share/gnome-shell/extensions/nova-launchpad@novalinux.org/"

cp -f /work/config/includes.chroot/etc/dconf/db/local.d/00-nova-desktop "${MNT}/squashfs-root/etc/dconf/db/local.d/00-nova-desktop"
cp -f /work/config/includes.chroot/etc/dconf/db/local.d/01-nova-extensions "${MNT}/squashfs-root/etc/dconf/db/local.d/01-nova-extensions"

mkdir -p "${MNT}/squashfs-root/etc/systemd/system" "${MNT}/squashfs-root/etc/sudoers.d" "${MNT}/squashfs-root/etc/polkit-1/rules.d"
cp -f /work/config/includes.chroot/etc/systemd/system/nova-timezone.service "${MNT}/squashfs-root/etc/systemd/system/nova-timezone.service"
cp -f /work/config/includes.chroot/etc/sudoers.d/99-nova-nopasswd "${MNT}/squashfs-root/etc/sudoers.d/99-nova-nopasswd"
cp -f /work/config/includes.chroot/etc/polkit-1/rules.d/49-nova-nopasswd.rules "${MNT}/squashfs-root/etc/polkit-1/rules.d/49-nova-nopasswd.rules"

cp -f /work/config/includes.chroot/etc/calamares/modules/users.conf "${MNT}/squashfs-root/etc/calamares/modules/users.conf"
cp -f /work/config/includes.chroot/etc/calamares/modules/locale.conf "${MNT}/squashfs-root/etc/calamares/modules/locale.conf"
cp -a /work/config/includes.chroot/etc/calamares/branding/nova/. "${MNT}/squashfs-root/etc/calamares/branding/nova/"

find \
    "${MNT}/squashfs-root/usr/local/bin" \
    "${MNT}/squashfs-root/etc/skel/.config" \
    "${MNT}/squashfs-root/usr/share/themes/Nova-Light" \
    "${MNT}/squashfs-root/usr/share/themes/Nova-Dark" \
    "${MNT}/squashfs-root/usr/share/gnome-shell/extensions/nova-launchpad@novalinux.org" \
    "${MNT}/squashfs-root/etc/dconf/db/local.d" \
    "${MNT}/squashfs-root/etc/systemd/system" \
    "${MNT}/squashfs-root/etc/sudoers.d" \
    "${MNT}/squashfs-root/etc/polkit-1/rules.d" \
    "${MNT}/squashfs-root/etc/calamares" \
    "${MNT}/squashfs-root/etc/default/grub.d" \
    "${MNT}/squashfs-root/etc/initramfs-tools" \
    "${MNT}/squashfs-root/usr/share/calamares/helpers" \
    "${MNT}/squashfs-root/boot/grub/themes/nova" \
    -type f ! -name "*.png" -exec sed -i 's/\r$//' {} +

chmod 0644 "${MNT}/squashfs-root/etc/systemd/system/nova-timezone.service"
chmod 0755 "${MNT}/squashfs-root/usr/local/bin/nova-welcome" "${MNT}/squashfs-root/usr/local/bin/nova-session-init" "${MNT}/squashfs-root/usr/share/calamares/helpers/calamares-bootloader-config"
chmod 0755 "${MNT}/squashfs-root/usr/share/gnome-shell/extensions/nova-launchpad@novalinux.org"
chmod 0644 "${MNT}/squashfs-root/usr/share/gnome-shell/extensions/nova-launchpad@novalinux.org"/*
chmod 0440 "${MNT}/squashfs-root/etc/sudoers.d/99-nova-nopasswd"
echo "Asia/Kolkata" > "${MNT}/squashfs-root/etc/timezone"
ln -sf /usr/share/zoneinfo/Asia/Kolkata "${MNT}/squashfs-root/etc/localtime"

mount --bind /dev "${MNT}/squashfs-root/dev"
mount --bind /proc "${MNT}/squashfs-root/proc"
mount --bind /sys "${MNT}/squashfs-root/sys"
cp /etc/resolv.conf "${MNT}/squashfs-root/etc/resolv.conf"
chroot "${MNT}/squashfs-root" bash -c "
    DEBIAN_FRONTEND=noninteractive apt-get update -qq
    DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends squashfs-tools efibootmgr grub2-common gdisk console-setup qml6-module-qtquick qml6-module-qtquick-window qml6-module-qtquick-controls qml6-module-qtquick-layouts
    apt-get clean
    rm -rf /var/lib/apt/lists/*
    printf 'tzdata tzdata/Areas select Asia\ntzdata tzdata/Zones/Asia select Kolkata\n' | debconf-set-selections
    systemctl enable nova-timezone.service || true
    dconf update
"
rm -f "${MNT}/squashfs-root/etc/resolv.conf"
umount "${MNT}/squashfs-root/sys" "${MNT}/squashfs-root/proc" "${MNT}/squashfs-root/dev"

echo "[NOVA] Repacking filesystem.squashfs..."
rm -f "${MNT}/binary/live/filesystem.squashfs"
mksquashfs "${MNT}/squashfs-root" "${MNT}/binary/live/filesystem.squashfs" -comp zstd -Xcompression-level 15 -noappend >/dev/null
rm -rf "${MNT}/squashfs-root"

echo "[NOVA] Building nova-linux-0.1-horizon-amd64.iso..."
rm -f "${ISO_TMP}"
xorriso -as mkisofs \
    -R -r -J -joliet-long -l -iso-level 3 \
    --grub2-boot-info --grub2-mbr /usr/lib/grub/i386-pc/boot_hybrid.img \
    -efi-boot-part --efi-boot-image \
    -A "NOVA Linux 0.1" -publisher "NOVA Linux Project" -V "NOVA_LINUX_0_1" \
    -no-emul-boot -boot-load-size 4 -boot-info-table -b boot/grub/grub_eltorito \
    -eltorito-alt-boot -e boot/grub/efi.img -no-emul-boot \
    -isohybrid-gpt-basdat -isohybrid-apm-hfsplus \
    -o "${ISO_TMP}" "${MNT}/binary" >/dev/null 2>&1

mv -f "${ISO_TMP}" "${ISO_NEW}"
if [ "${ISO_OLD}" != "${ISO_NEW}" ]; then
    rm -f "${ISO_OLD}" "${ISO_OLD}.sha256"
fi
sha256sum "${ISO_NEW}" > "${ISO_NEW}.sha256"
echo "[NOVA] 0.1 ISO ready!"
ls -lh "${ISO_NEW}"
