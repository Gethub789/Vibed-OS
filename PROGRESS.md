# Vibed OS visual implementation progress

- Done: Stage 0 — `tools/check.sh` is the single trixie/container check, install-hook plugin build failures are fatal, and the latest Actions run passed.
- Repository pass: central theme tuning, stock-blur/KWin defaults, package optimization and skip notes have been added; the latest Visual implementation compile Actions run passed.
- Current: Stage 1.2 — build dependencies, fork installation, plugin IDs, font-viewer package, and shader path are corrected. `tools/check.sh` passes, including both effect builds. The follow-up ISO build is blocked because this host's Docker environment denies debootstrap chroot device setup.
- Next: build the ISO on an unrestricted Debian trixie runner, then boot a real Wayland session/VM and capture KWin activation logs and visual evidence.

## Stage 0.3

- [x] Install hook returns failure when the liquid-glass CMake/build/install sequence fails.
- [x] Hook has no success-shaped fallback for a missing or failed plugin.

## Stage 1.1

- [x] Debian trixie 6.3.6 KWin source obtained via `apt-get source kwin`.
- [x] Stock blur plugin source and licence/header reviewed for a separate plugin fork.
- [x] Fork builds with no visual change.

Stage 1.1 is Built, untested in CI runtime; the trixie container build is
verified. Runtime loading remains untested.

## Repository pass completed

- Centralized additional menu, dock, surface, control, progressive-blur and
  floating-sidebar tuning values.
- Added KDE continuity/KDE Connect-facing packages and removed identified
  duplicate app packages.
- Added an explicit stock-blur/KWin custom-effect separation.
- Added repository skip/runtime notes for graphical proof, proprietary Apple
  features, full native app parity, shared toolkit adoption and hardware
  accessibility/continuity.
- Dock layout now uses the native Vibed Stacks entry instead of a missing
  downloads alias.
- Added additional desktop/window shortcuts for desktop reveal and tiling.
