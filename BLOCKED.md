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

## Stage 1.2 image build

- Blocked after three attempts at the same image-build task. Each ISO attempt
  used a disposable copy under `/tmp`; implementation files in the worktree
  were restored to their starting revision after the third failure.
- First error: `E: Unable to locate package kfontview`. Attempted fix:
  substitute the available `gnome-font-viewer` package and its executable.
- Second error: CMake could not find `KDecoration3`. Attempted fix: add
  `libkdecorations3-dev` to the build-only package list.
- Third error: `fatal error: xcb/composite.h: No such file or directory`.
  The stock-blur fork includes KWin's `utils/xcbutils.h`, which requires the
  XCB Composite development headers. No further attempt was made.
- Follow-up configuration: added `libkdecorations3-dev` and
  `libxcb-composite0-dev` to the build-only package list, replaced unavailable
  `kfontview` with `gnome-font-viewer`, added the stock-blur fork build/install
  to the image hook, corrected effect plugin IDs, and aligned the Liquid Glass
  shader lookup with its install path. `tools/check.sh` passed, including both
  effect builds, but it does not exercise the ISO install hook.
- The single follow-up ISO attempt stopped during debootstrap, before the
  install hook. First error:
  `/usr/sbin/debootstrap: 1858: cannot create /work/chroot/test-dev-null: Permission denied`.
  The local Docker environment also denied `/dev/null` and `/dev/pts` setup,
  so live-build cannot create its chroot device nodes here. This is an
  environment limitation, not a plugin compilation result.
- Best next action: run the ISO build on an unrestricted Debian trixie runner
  with the required privileged chroot/device setup. Then boot it in a real
  Wayland session/VM, verify both effects in KWin logs with built-in blur
  disabled, and capture genuine visual evidence. Do not treat the standalone
  `tools/check.sh` build as proof that the ISO install hook or runtime works.

## Stage 3 stock dock limitation

- Debian trixie Plasma 6.3.6's stock `org.kde.plasma.icontasks` does not expose
  dock magnification. Its `applets/taskmanager/package/contents/ui/ConfigAppearance.qml`
  only configures icon spacing; `contents/config/main.xml` has no magnification
  setting, and `contents/ui/Task.qml` sizes icons from panel thickness.
- Closest alternative: a custom QML Plasma applet hosted in the bottom panel,
  reusing Plasma's `TaskManager.TasksModel`. This keeps the dock in Plasma's
  panel layer on Wayland rather than creating an unsupported standalone dock
  window. Runtime interaction and visual proof still require a Plasma session.
- Implementation status: the applet now has theme-driven magnification, task
  indicators, hover labels, Downloads/Trash footer actions, panel auto-hide,
  launcher reordering, a reduce-motion-aware startup bounce, basic
  pin/remove/hide/quit context actions, drag-to-Trash removal, and a
  theme-generated panel layout. The QML parser and source checks pass. Drag to
  add/reorder/remove is implemented, but full window/options/show-in-files
  menus, badges, genie minimize, side placement, glass rendering, and all
  runtime behavior remain unimplemented or unverified.
