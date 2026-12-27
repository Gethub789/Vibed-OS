# Vibed OS 0.1.0 — Known Issues & Caveats

1. **ISO Compilation Host:** `live-build` requires a Debian 13 (`trixie`) `amd64` host or Linux container with root privileges. The ISO was **not** compiled on the macOS `arm64` authoring VM (see `docs/test-report.md`).
2. **UTM / QEMU Software Rendering:** Without 3D GPU acceleration (`llvmpipe`), Liquid Glass automatically falls back to **Tier 2 (Solid)** to stay responsive.
3. **VibeTime Cross-Internet Calls:** The built-in 6-character VibeTime Code server is peer-to-peer on the same LAN/Wi-Fi with **zero paid servers**. Calling friends over the internet without port forwarding requires an external Jitsi server (note: `meet.jit.si` requires hosts to sign in and enforces a 95-minute cap) or a self-hosted Jitsi/TURN server.
4. **LocalSend / Marknote / Element:** Not packaged in Debian 13 `trixie` main. `localsend` and `marknote` can be installed via the pre-configured **Flathub** remote in KDE Discover. Matrix uses **NeoChat** (native Trixie & Plasma 6).
5. **KWin 6.3 API Verification:** The custom `liquidglass` C++ plugin targets KWin 6.3 headers in Debian `trixie`. If an upstream point-release header refactor causes a build error, `050-vibed-install.hook.chroot` logs a warning and Plasma cleanly falls back to its built-in blur effect.
6. **NVIDIA + Secure Boot:** Proprietary `nvidia-driver` DKMS modules require MOK enrollment when UEFI Secure Boot is active.
7. **Dolphin Spacebar Quick Preview:** `vibed-preview` is installed as a Dolphin right-click service menu and CLI helper; binding bare `Space` globally inside Dolphin requires a custom Dolphin shortcut or KWin window rule.
