#!/usr/bin/env bash
set -euo pipefail
ISO="${1:-releases/vibed-os-0.1.0-amd64.hybrid.iso}"
DISK="${2:-vibed-test-sb.qcow2}"
OVMF_CODE="${OVMF_CODE:-/usr/share/OVMF/OVMF_CODE_4M.secboot.fd}"
OVMF_VARS_SRC="${OVMF_VARS_SRC:-/usr/share/OVMF/OVMF_VARS_4M.ms.fd}"
OVMF_VARS="./OVMF_VARS_secboot.fd"
[[ -f "$DISK" ]] || qemu-img create -f qcow2 "$DISK" 30G
[[ -f "$OVMF_VARS" ]] || cp "$OVMF_VARS_SRC" "$OVMF_VARS"
ACCEL=()
[[ -e /dev/kvm ]] && ACCEL=(-enable-kvm -cpu host)
exec qemu-system-x86_64 "${ACCEL[@]}" -m 4096 -smp 4 -machine q35,smm=on \
    -global driver=cfi.pflash01,property=secure,value=on \
    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
    -drive if=pflash,format=raw,file="$OVMF_VARS" \
    -cdrom "$ISO" -drive file="$DISK",format=qcow2,if=virtio \
    -boot order=dc -vga virtio -display default \
    -nic user,model=virtio-net-pci
