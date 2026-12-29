# Vibed OS visual implementation progress

- Done: Stage 0 — `tools/check.sh` is the single trixie/container check, install-hook plugin build failures are fatal, and the latest Actions run passed.
- Repository pass: central theme tuning, stock-blur/KWin defaults, package optimization and skip notes have been added; the latest Visual implementation compile Actions run passed.
- Done: Stage 2.1 — the Vibed menu reads its radius and hover accent from the shared theme.
- Done: Stage 2.2 implementation — menu actions have original Vibed icons, shortcuts, and Locations/Power submenus; source checks and the trixie check pass.
- Done: Stage 3.2 implementation — a custom Plasma task applet provides theme-driven magnification, startup bounce with reduce-motion support, running indicators, hover labels, ordered Downloads/Trash actions, panel auto-hide, drag-to-pin/reorder/remove, and basic pin/remove/hide/quit context actions. Source tests and Qt QML parsing pass.
- Legacy: the earlier KWin Liquid Glass shader/effect is not the renderer source of truth; do not extend it for the new specification.
- Current: Stage 1.1 — save the supplied OpenGL reference demo unchanged as `custom/glass/demo.py` and run its `--shot` mode from `tools/check.sh`.
- Next: Stage 1.2 — move the demo shaders into shared files under `custom/glass/shaders/` and keep the preview visually unchanged.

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

## Stage 1 breakdown

- [ ] 1.1 Save the specified Python/OpenGL preview unchanged and add `--shot` to the check.
- [ ] 1.2 Move its vertex, background, and glass shaders to shared files.
- [ ] 1.3 Replace the preview's downscaled blur with GPU dual-Kawase blur.
- [ ] 1.4 Add the main and advanced Liquid Glass sliders.
- [ ] 1.5 Build a shared renderer library for in-app and shell use.
- [ ] 1.6 Build the minimal Wayland compositor host and disable stock blur.
- [ ] 1.7 Apply the renderer to the dock with a separate soft-shadow pass.
- [ ] 1.8 Add the reduce-transparency fallback.
- [ ] 1.9 Add the Wayland glass-region protocol.
- [ ] 1.10 Add spring-based shape morphing.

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
