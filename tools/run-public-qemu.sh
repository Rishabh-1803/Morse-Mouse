#!/bin/sh
# Start the extracted public ARM64 development image with a temporary disk overlay.
set -eu
cd "$(dirname "$0")"
if ! command -v qemu-system-aarch64 >/dev/null 2>&1; then
    echo "Install qemu-system-arm on Ubuntu to provide qemu-system-aarch64." >&2
    exit 1
fi
if [ ! -f Image ] || [ ! -f rootfs.ext4 ]; then
    echo "Run this launcher from the extracted QEMU release beside Image and rootfs.ext4." >&2
    exit 1
fi
exec qemu-system-aarch64 \
    -machine virt -cpu cortex-a57 -m 256 -smp 4 \
    -kernel Image -append "root=/dev/vda rw rootwait console=ttyAMA0,115200 swiotlb=0" \
    -drive id=disk0,file=rootfs.ext4,if=none,format=raw,snapshot=on \
    -device virtio-blk-pci,drive=disk0 \
    -device qemu-xhci -device usb-tablet -device usb-kbd \
    -object rng-random,filename=/dev/urandom,id=rng0 -device virtio-rng-pci,rng=rng0 \
    -nic none -display none -serial mon:stdio -no-reboot
