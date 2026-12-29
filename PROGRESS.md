# Vibed OS visual implementation progress

- Done: Stage 0 — `tools/check.sh` is the single trixie/container check, install-hook plugin build failures are fatal, and the latest Actions run passed.
- Repository pass: central theme tuning, stock-blur/KWin defaults, package optimization and skip notes have been added; the latest Visual implementation compile Actions run passed.
- Done: Stage 2.1 — the Vibed menu reads its radius and hover accent from the shared theme.
- Done: Stage 2.2 implementation — menu actions have original Vibed icons, shortcuts, and Locations/Power submenus; source checks and the trixie check pass.
- Done: Stage 3.2 implementation — a custom Plasma task applet provides theme-driven magnification, startup bounce with reduce-motion support, running indicators, hover labels, ordered Downloads/Trash actions, panel auto-hide, launcher reordering, drag-to-Trash removal, and basic pin/remove/hide/quit context actions. Source tests and Qt QML parsing pass.
- Current: Stage 3.3 — verify dock behavior and visual proof in a real Plasma session. Stage 2 runtime verification and Stage 1.2 ISO/runtime proof also need a real session and remain deferred.
- Next: Continue feasible visual implementation after the required stage review; Stages 1.3–1.8, 2 runtime verification, Stage 3 runtime/missing interactions, and 4–7 remain unfinished.

## Stage 2 breakdown

- [x] 2.1 Use `menuRadius` and `menuHoverAccent` from `vibed-theme.json` in the Vibed menu.
- [x] 2.2 Add custom menu icons, shortcuts, submenus, and keyboard navigation support.
- [ ] 2.3 Verify the top-panel app menu and status items in a Plasma session.

## Stage 3 breakdown

- [x] 3.1 Inspect stock Plasma dock/task-manager capabilities against the dock spec.
- [x] 3.2 Implement a custom QML applet inside the Plasma panel for magnification and task presentation.
- [ ] 3.3 Verify dock behavior and visual proof in a real Plasma session.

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
