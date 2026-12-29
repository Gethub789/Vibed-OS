# Unfinished visual work

Stage 1.2 source/configuration fixes are in place, but the ISO install hook and
runtime are still unverified. The fixes are on the `stage-1-2-build-fixes`
branch; the ISO can be built through the existing GitHub Actions workflow on
that branch. The local ISO attempt stopped during debootstrap before reaching
the install hook. See the “Stage 1.2 image build” entry in
[`BLOCKED.md`](./BLOCKED.md) for details.

Stages 2.1 and 2.2 source implementations are in place and checked. Menu
keyboard/screen-edge behavior and top-panel integration still need a real
Plasma session; this host has none. Stage 1.2 ISO/runtime proof is deferred at
the user's direction.
Stock Plasma 6.3.6 lacks task-manager magnification; Stage 3.1 source review is
done, and Stage 3.2 now has a custom panel applet with themed magnification,
running markers, labels, a reduce-motion-aware startup bounce, Downloads/Trash
footer actions, auto-hide, launcher reordering, drag-to-Trash removal, and
pin/remove/hide/quit context actions. Its QML parses and source tests pass, but
interaction and visual behavior still need verification in Plasma.

## Stage 1.2 still required

- Run the ISO workflow on `stage-1-2-build-fixes` and verify the updated
  dependency list, stock-blur fork install hook, font-viewer replacement, KWin
  plugin IDs, and shader lookup in the resulting image.
- Build and boot the ISO in a trixie Wayland session/VM; verify both plugins in
  KWin logs with built-in blur disabled. The host is Ubuntu noble with no KWin
  session, Wayland socket, or QEMU executable.
- Capture genuine runtime/visual evidence; compilation and source checks are
  not runtime proof.

## Remaining work, not started

Complete in the sequence specified by [`Visuals.md`](./Visuals.md):

- **Stage 1.3–1.8:** refraction on a test surface; frost, tint, rim light and
  colour fringe; dock integration/shadow; Clear/Tinted styles and accessibility
  fallback; Wayland glass-region protocol; spring-based shape morphing.
- **Stage 2 runtime:** verify menu keyboard navigation, screen-edge placement,
  top-panel app-menu and status-item integration in Plasma.
- **Stage 3 runtime/features:** verify the dock in Plasma; implement or verify
  drag-to-add, complete window/options/show-in-files context actions, badges,
  genie minimize, left/right placement, glass material, and auto-hide behavior.
- **Stage 4:** window treatment, floating sidebar and progressive blur.
- **Stage 5:** Control Center, notifications, search/launcher, widgets,
  folders, icons, lock screen, capsules, overview, window strip and app
  switcher; stop after each surface for genuine visual proof.
- **Stage 6:** the element, app, utility, settings, security/continuity and
  accessibility backlog in `Visuals.md` section 7, one item per task.
- **Stage 7 / Mock-SIP:** prepare the design before implementation and test only
  in a disposable VM, including recovery and package/kernel-update cases.

Full GTK/Qt/Firefox/LibreOffice glass integration, Apple-proprietary services,
hardware-dependent features, complete application parity, and graphical
screenshots/recordings remain subject to the limitations documented in
`BLOCKED.md`.
