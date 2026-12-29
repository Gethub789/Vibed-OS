# Unfinished visual work

The current implementation task is blocked at Stage 1.2. The recorded
dependency/configuration fixes are in place and `tools/check.sh` passed,
including both effect builds. The follow-up ISO build stopped during
debootstrap because this host's Docker environment denied chroot device setup,
before reaching the install hook. See the “Stage 1.2 image build” entry in
[`BLOCKED.md`](./BLOCKED.md) for the exact error and next environment
requirement.

## Stage 1.2 still required

- Verify the updated dependency list, stock-blur fork install hook, font-viewer
  replacement, KWin plugin IDs, and shader lookup in an actual ISO build.
- Build and boot the ISO in a trixie Wayland session/VM; verify both plugins in
  KWin logs with built-in blur disabled. The host is Ubuntu noble with no KWin
  session, Wayland socket, or QEMU executable.
- Capture genuine runtime/visual evidence; compilation and source checks are
  not runtime proof.

## Later work, not started

Complete in the sequence specified by [`Visuals.md`](./Visuals.md):

- **Stage 1.3–1.8:** refraction on a test surface; frost, tint, rim light and
  colour fringe; dock integration/shadow; Clear/Tinted styles and accessibility
  fallback; Wayland glass-region protocol; spring-based shape morphing.
- **Stage 2:** system menu bar and shared menus/right-click menus.
- **Stage 3:** dock behavior and placement.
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
