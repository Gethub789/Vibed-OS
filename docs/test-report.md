# Vibed OS 0.1.0 — Verification & Test Report

> **Build Status:** Source tree, `live-build` config, custom C++/GLSL/QML/Python components, hooks, docs, and GitHub Actions workflow are complete and syntax-checked locally. **The `.iso` itself has NOT yet been compiled or booted** because the authoring machine is macOS 26.6.2 (`arm64`) with no `live-build`, Docker, QEMU, or Homebrew installed.

| Test Case | Environment | Status | Notes |
| :--- | :--- | :--- | :--- |
| Script & syntax checks (`bash -n`, `py_compile`, JSON/XML/SVG) | macOS `arm64` host | **Passed** | See commit/validation output |
| ISO Build (`sudo ./build.sh`) | Debian 13 `amd64` / GitHub Actions | **Pending CI/Debian run** | Use `.github/workflows/build-iso.yml` or Debian 13 VM |
| UEFI Boot | QEMU `tests/qemu-uefi.sh` / UTM | **Pending ISO** | Configured via `--bootloaders grub-efi` |
| BIOS Boot | QEMU `tests/qemu-bios.sh` | **Pending ISO** | Configured via `--binary-images iso-hybrid` + `grub-pc-bin` |
| Secure Boot (`shim-signed`) | QEMU `tests/qemu-secureboot.sh` | **Pending ISO** | Configured via `--uefi-secure-boot auto` |
| Offline Install (Calamares + LUKS + Btrfs) | Virtual disk (30 GiB qcow2 / UTM) | **Pending ISO** | `packages.conf` skips network & disables apt updates |
| Liquid Glass Tier 0 (60 fps) | Real GPU hardware (Intel/AMD/NVIDIA) | **Hardware required** | Fallback Tier 2 activates automatically on `llvmpipe` |
| Wi-Fi firmware (`iwlwifi`/`realtek`/`atheros`/`brcm80211`) | Real hardware | **Hardware required** | Packages included in `02-hardware.list.chroot` |
| Audio (PipeWire + `firmware-sof-signed`) | Real hardware / VM HDA | **Hardware required (SOF)** | Test basic HDA in QEMU/UTM |
| Suspend / Resume | Real hardware | **Hardware required** | ACPI/powerdevil included |
| VibeTime Local Code Call (2 devices on LAN) | 2 machines on same Wi-Fi/LAN | **Pending ISO / local test** | Pure stdlib HTTPS + WebRTC + UDP discovery |
