# Vibed OS — Master Build Prompt

## Objective

Build and release a complete, bootable, installable Debian 13 "trixie" amd64 ISO named
Vibed OS. The distribution must use Debian packages and live-build; do not write or
reinvent the kernel or base system.

## Single build entry point

On a Debian 13 amd64 host or VM, from any directory, run exactly:

```bash
./build.sh
```

Do not run Docker, live-build subcommands, apt commands, or test scripts separately as
part of a normal build. [build.sh](/workspaces/Vibed-OS/build.sh) is responsible for
privilege handling, prerequisite installation, configuration, staging, building,
checksums, cleanup, and placing successful outputs in [releases/](/workspaces/Vibed-OS/releases).

The script must be able to elevate an interactive non-root invocation itself. A
successful build is completed only when live-build produces:

- `releases/vibed-os-<version>-amd64.hybrid.iso`
- `releases/SHA256SUMS`

No failed-build ISO or checksum may remain in `releases/`. Build logs must not be stored
as repository files.

## Base system

- Debian stable trixie, amd64, Debian live-build.
- Hybrid BIOS/UEFI ISO; signed-shim Secure Boot support.
- Enable `main`, `contrib`, `non-free`, and `non-free-firmware`.
- Include Calamares offline installer with full-disk, dual-boot, and LUKS options.
- Include firmware and hardware support for Wi-Fi, Bluetooth, graphics, audio, printing,
  power management, touchpads, and Intel/AMD microcode.
- Offer proprietary NVIDIA drivers after installation when applicable.

## Desktop and applications

Use KDE Plasma 6 on Wayland as shipped in Debian trixie. Apply the Vibed theme and layout:
top global menu, floating magnifying dock, traffic-light buttons on the left, rounded
windows, launcher grid, spotlight search, overview, hot corners, control center,
notifications, desktop stacks, quick preview, and settings.

Reuse packaged open-source applications, restyle them consistently, and package:

- LibreOffice office suite under Vibed Pages/Sheets/Slides naming.
- Firefox ESR.
- KDE Discover with Flatpak/Flathub.
- Thunderbird for mail/calendar/contacts.
- NeoChat or an appropriate Matrix client.
- Dolphin, Gwenview, digiKam, Okular, Elisa/Haruna/VLC, Kamoso, KRecorder, Marble,
  KWeather, KClock, KCalc, Spectacle, KeePassXC, KDE Connect, Ark, and terminal.
- Vibed custom notes, settings, preview, welcome, and VibeTime components.

No Apple/Pear names, trademarks, icons, wallpapers, or sounds may be used. Record
third-party licenses.

## Liquid Glass

Implement the real-time GPU effect described by the project: live-content sampling,
refraction, edge lensing, controlled chromatic aberration, frosted blur, pointer-reactive
specular highlights, and soft shadows. Apply it to appropriate Plasma surfaces. Provide
reduce-transparency/reduce-motion settings and full-blur-solid fallbacks. A shader
prototype must be retained and built/verified before desktop integration.

## Release quality

- Keep the repository reproducible and all source/configuration in Git.
- Update directly related README, install guide, known-issues, test report, and licensing
  documentation.
- Run the smallest applicable build validation available; boot testing in VM or real
  hardware must be reported accurately rather than claimed.
- Never claim boot/installer/Secure Boot/Wi-Fi/audio/suspend success without evidence.
- Never run destructive disk commands on the host.
- Never include secret keys, credentials, personal data, failed-build logs, or
  unverified release artifacts.
