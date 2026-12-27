# Vibed OS 0.1.0 — Install Guide

## Running in UTM on macOS (`arm64` Mac → `amd64` VM)
1. Download `releases/vibed-os-0.1.0-amd64.hybrid.iso` and `releases/SHA256SUMS`.
2. Verify checksum:
   ```bash
   cd releases
   shasum -a 256 -c SHA256SUMS
   ```
3. Open **UTM** → **Create a New Virtual Machine** → **Emulate** → **Linux**.
4. Select `releases/vibed-os-0.1.0-amd64.hybrid.iso` as the boot ISO.
5. Allocate at least **4096 MiB RAM**, **4 CPU cores**, and a **30 GiB** virtual disk.
6. Note: Emulated `x86_64` on Apple Silicon uses software rendering (`llvmpipe`), so **Liquid Glass** will automatically drop to **Tier 2 (Solid)** for smooth usability. On physical x86_64 hardware with a GPU, it runs full **Tier 0** refraction and blur.

## Installing to Real Hardware (USB)
> Always double-check your target USB device name before running `dd`.
```bash
sudo dd if=releases/vibed-os-0.1.0-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress conv=fsync
```
Boot from USB (BIOS, UEFI, or UEFI Secure Boot supported via Debian's signed shim). Launch **Install Vibed OS** (Calamares) to choose:
- Full-disk install (Btrfs default with `@`, `@home`, `@snapshots` for Snapper timeline restore, or ext4)
- Dual-boot alongside existing OS
- Optional full-disk encryption (LUKS)
- Fully **offline** installation

## Post-Install Notes
- **NVIDIA GPUs:** Vibed OS runs a post-install check (`vibed-nvidia-offer`) and offers `nvidia-driver` from Debian `non-free`. Under Secure Boot, enroll the MOK key on reboot.
- **VibeTime Local Calls:** Works on the same Wi-Fi/LAN with **zero paid servers** using a 6-character VibeTime Code. Other OSes (Windows/macOS/phones) open the HTTPS URL shown by the host (accept the local self-signed cert once).
