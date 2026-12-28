# Vibed-OS
Built on vibes, runs on Debian.

# Vibed OS

> **"Built on vibes. Runs on Debian."**

A calm, fluid, glassy desktop Linux distribution built on **Debian 13 ("trixie")** (`amd64`), featuring **KDE Plasma 6.3 on Wayland**, **Calamares 3.3.14**, hardware firmware out of the box, and a custom **Liquid Glass** GPU shader.

---

## Features

- **Liquid Glass** — Real-time KWin 6.3 shader with frosted Dual Kawase blur, edge-lensing refraction, subtle chromatic aberration, pointer-reactive specular highlights, soft shadows, accessibility toggles (**Reduce transparency** / **Reduce motion**), and automatic 3-tier fallback (**Full → Plain Blur → Solid**).
- **Glassy Desktop Experience** — Top global menu bar, centered floating dock, rounded windows with left traffic-light buttons, **Spotlight** universal search (`Super+Space`), fullscreen **Launcher Grid**, **Control Center**, expandable **Desktop File Stacks**, **Quick Preview**, Overview hot corners, and touchpad gestures.
- **Original Theme, Icons, Wallpapers & Sound** — Custom `VibedIcons` glassy squircle icon set, **4-phase dynamic wallpapers** (`dawn`, `day`, `sunset`, `dark`, plus `light`) with automatic time-of-day switching, **6 original synthesized chimes**, custom boot splash, login screen, lock screen, Konsole theme, and rounded Firefox ESR theme.
- **VibeTime (Free Local Calls)** — Host video/voice calls right from your computer with **zero paid servers**. Share a **6-character VibeTime Code** with other Vibed OS PCs on the same Wi-Fi/LAN, or share an HTTPS link for Windows, macOS, and phones (includes screen sharing). Optional Jitsi Meet tab for internet calls.
- **Curated Apps**
  - **Mail / Calendar / Contacts:** Thunderbird
  - **Messages (Matrix):** NeoChat
  - **Office (Vibed Pages / Sheets / Slides):** LibreOffice 25.2
  - **Notes & Reminders:** Vibed Notes + BasKet
  - **Browser & App Store:** Firefox ESR (privacy-hardened) & KDE Discover with Flathub enabled
  - **Media & Utilities:** Dolphin, Gwenview, digiKam, Okular, Elisa, Haruna, VLC, Kamoso, KRecorder, Marble, KWeather, KClock, KCalc, Spectacle, KeePassXC, KDE Connect, KRDC, Ark
  - **System:** Single-window **Vibed Settings**, **First-Run Welcome Wizard**, and post-install **NVIDIA driver detector**
- **Hardware & Installer**
  - Hybrid **BIOS + UEFI + Secure Boot** ISO
  - **Calamares** offline installer with full-disk, dual-boot, **LUKS encryption**, and **Btrfs** snapshots (**Snapper + Btrfs Assistant**)
  - Out-of-the-box Wi-Fi, Bluetooth, Intel/AMD microcode, Mesa, PipeWire, CUPS, and power management

---

## Build (Not needed, check releases)

Use one build entry point. On a Debian 13 (`trixie`) amd64 host or VM:

```bash
cd /path/to/Vibed-OS
./build.sh
```

The script elevates itself when needed and creates the ISO/checksum under `releases/`.
Do not invoke Docker or live-build subcommands separately for a normal build. See
`MASTERPROMPT.md` for the complete project and release requirements.

---

## Licensing

All custom branding, icons, wallpapers, sounds, and code are original or openly licensed. No Apple or Pear assets or trademarks are included. See `LICENSES.md`.
