FROM debian:stable

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    live-build \
    debootstrap \
    squashfs-tools \
    xorriso \
    isolinux \
    syslinux-common \
    grub-pc-bin \
    grub-efi-amd64-bin \
    mtools \
    dosfstools \
    e2fsprogs \
    ca-certificates \
    python3 \
    python3-pil \
    python3-cairo \
    librsvg2-bin \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /work
