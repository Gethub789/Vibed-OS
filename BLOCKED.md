# Blocked items

## Real graphical-session proof

- Blocked: loading the KWin effect, confirming it in the KWin log, and capturing
  checkerboard/video refraction require an actual trixie desktop or VM with
  Wayland, an installed/running KWin and GPU/session access.
- Evidence available: trixie 6.3.6 source and headers, a trixie build of
  `liquidglass.so`, and shader validation. This is not runtime proof.
- Best next action: run the built plugin in the target trixie ISO/VM, disable
  stock blur, inspect `journalctl --user -u plasma-kwin_wayland`/KWin logs,
  and record the compositor renderer and proof surface.

## macOS-specific/proprietary features

- Proven impossible to reproduce exactly in this Linux repository/hardware:
  Apple proprietary protocols/APIs and closed macOS application implementations,
  iCloud/Handoff/AirDrop compatibility, Apple hardware biometrics and Continuity
  features. Closest Linux alternatives are KDE Connect, KDE portals, PipeWire,
  KWallet/KeePassXC and open-source applications; they are not Apple-compatible
  substitutes.

## Skipped until the required environment or approval exists

- Mock-SIP: the specification requires a design/approval wait before coding;
  no implementation is attempted.
- Live runtime proof: no real trixie Wayland/GPU session or VM is available in
  this workspace, so effect loading, renderer identity and screenshots/video
  cannot be proven.
- Stage approval screenshots/recordings: no graphical session or capture
  tooling in this environment.
- Full native application suite: repository native implementations exist for
  selected apps (Notes, Settings, Preview, Pages/Sheets/Slides and VibeTime);
  complete standalone replacements for the whole macOS app catalog are not
  present and would be large separate projects.
- Apple proprietary services: iCloud/Handoff/AirDrop/Apple Silicon/Apple
  biometric and Apple phone-relay protocols cannot be reproduced here.
- Full GTK/Qt/Firefox/LibreOffice glass adoption: a shared native toolkit and
  per-app shader integration are not implementable as reliable repository-only
  changes; some apps can be themed, but internal live refraction is skipped.
- Full accessibility hardware/input features: hardware-dependent switch control,
  dictation, fingerprint, and screen-reader integration require target hardware
  and desktop-session testing.
- Full continuity: KDE Connect and portal/KDE alternatives can be packaged, but
  Apple-equivalent shared keyboard/mouse, phone mirroring/webcam and relay are
  skipped as proprietary/hardware/platform-dependent.
