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
