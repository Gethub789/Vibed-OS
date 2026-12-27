#!/usr/bin/env bash
set -euo pipefail
ISO="${1:-releases/vibed-os-0.1.0-amd64.hybrid.iso}"
DISK="${2:-vibed-test-bios.qcow2}"
[[ -f "$DISK" ]] || qemu-img create -f qcow2 "$DISK" 30G
ACCEL=()
[[ -e /dev/kvm ]] && ACCEL=(-enable-kvm -cpu host)
exec qemu-system-x86_64 "${ACCEL[@]}" -m 4096 -smp 4 \
    -cdrom "$ISO" -drive file="$DISK",format=qcow2,if=virtio \
    -boot order=dc -vga virtio -display default \
    -audiodev pa,id=snd0 -device ich9-intel-hda -device hda-duplex,audiodev=snd0 \
    -nic user,model=virtio-net-pci
