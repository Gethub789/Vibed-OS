# VISUALS: Vibed OS visual specification and build instructions

This replaces all earlier visual instructions, including COPILOT-TASK.md.

Goal: the look and behaviour of macOS 26 Tahoe with Liquid Glass, on Debian
trixie with KDE Plasma (KWin), using original icons, wallpapers, sounds and
names. Never copy Apple assets. Sizes are our targets at 100% scale, not
official Apple values. All tunable values live in
`custom/theme/vibed-theme.json`.

---

## 0. HOW TO WORK (read before every task)

1. Do ONE task from the stage list at a time, in order. Do not read ahead and
   build later stages.
2. Before editing, state in three lines: the task, the files you will touch,
   and how you will prove it works.
3. Keep `tools/check.sh` as the single check. It runs the same steps as CI
   inside a `debian:trixie` container. Run it before every push. If you cannot
   run it here, say so. Never claim a result you did not see.
4. Never guess a KWin, Qt or Plasma API. Read the installed headers or the
   source (`apt-get source kwin`) and name the file you read.
5. When something fails:
   - Quote the FIRST error exactly.
   - State the cause, then make one focused fix and rerun.
   - After 3 failed attempts at the same task, STOP. Restore the last working
     commit (without deleting history), write `BLOCKED.md` with the error,
     what you tried and your best next idea, and wait for me.
6. Never make a check pass by deleting it, weakening it, skipping a test,
   adding `|| true` or hiding errors. If a test is wrong, explain why and ask.
7. One small commit per working task. Push only when the check passes.
8. A passing build does not prove anything looks right. Visual tasks are done
   only when I approve screenshots or a recording from a real session or VM.
   Never fake these, and never fake glass with a static image.
9. Keep `PROGRESS.md` updated: done, current task, next. Read it first in every
   new chat.

---

## STAGE LIST

### Stage 0: a clean baseline
- 0.1 Create `tools/check.sh` from the current CI steps.
- 0.2 Make it pass without weakening any check.
- 0.3 Make the install hook FAIL if the glass plugin fails to build.

### Stage 1: Liquid Glass
- 1.1 Fork KWin's blur effect from the exact KWin version in the ISO, under a
  new plugin id, keeping licence headers. Compile it with no visual change.
- 1.2 Load it in a session and confirm in the KWin log that it is active.
  Disable the stock blur effect to avoid double blur.
- 1.3 Add the refraction shader (section 1) on one test surface.
- 1.4 Add frost, tint, rim light and colour fringe.
- 1.5 Apply it to the dock. Add soft shadow in a separate pass.
- 1.6 Add Clear and Tinted styles, sliders, reduce-transparency fallback.
- 1.7 Add the Wayland protocol so surfaces can declare glass regions.
- 1.8 Add shape morphing with springs.
**STOP for approval.**

### Stage 2: menu bar and menus (sections 2 and 2A). STOP for approval.
### Stage 3: dock (section 3). STOP for approval.
### Stage 4: windows, sidebar, progressive blur (sections 4, 4A, 4B). STOP.
### Stage 5: other surfaces (section 5). STOP after each surface.
### Stage 6: elements, apps and features (section 7), one item per task.
### Stage 7: Mock-SIP (section 8). Test only in a disposable VM. STOP.

Before starting any stage, split it into small tasks in `PROGRESS.md` and show
me the list.

---

## 1. LIQUID GLASS: a native OS material

No CSS, SVG filters, backdrop-filter, HTML, Electron or webviews anywhere in
the effect.

- **Compositor:** a KWin C++ effect with GLSL renders glass on the GPU from the
  live desktop BEHIND each surface (wallpaper, windows, video). It must sample
  the background, never the surface's own pixels.
- **Protocol:** surfaces declare glass regions, shape, radius, style (Clear or
  Tinted) and press state over Wayland.
- **Toolkit:** shared Qt/QML components and a Qt widget style, GTK where
  feasible. Glass over an app's own scrolling content is done in the toolkit
  with the same shader. List the apps that cannot support it.
- **Performance:** redraw only damaged regions (including the blur and
  refraction margin), follow the refresh rate, no frame copies to the CPU.

Shape: a rounded slab with a curved bezel. Height is a convex squircle
`f(x) = (1-(1-x)^4)^(1/4)`, x = distance from edge / bezel width. One
refraction, air to glass, index 1.5.

Starting fragment shader. Adapt it to KWin's shader conventions, check the Y
axis and fix anything that does not compile.

```glsl
uniform sampler2D sharpTex, blurTex;   // live background
uniform vec2 size;                     // surface size, px
uniform vec2 texSize;                  // background texture size, px
uniform vec2 origin;                   // surface position in texture, px
uniform vec2 light;                    // normalised light direction
uniform float radius, bezel, thickness, frost, tintAmount;
uniform vec3 tint;
in vec2 uv;                            // 0..1 across the surface
out vec4 outColor;

float sdf(vec2 p) {
    vec2 q = abs(p) - size*0.5 + radius;
    return length(max(q,0.0)) + min(max(q.x,q.y),0.0) - radius;
}
vec3 bg(vec2 px) {
    vec2 t = (origin + px) / texSize;
    return mix(texture(sharpTex,t).rgb, texture(blurTex,t).rgb, frost);
}
void main() {
    vec2 px = uv*size, p = px - size*0.5;
    float d = sdf(p);
    if (d > 0.5) discard;
    vec2 g = normalize(vec2(sdf(p+vec2(1,0)) - sdf(p-vec2(1,0)),
                            sdf(p+vec2(0,1)) - sdf(p-vec2(0,1))) + 1e-6);
    float x = clamp(-d/bezel, 0.001, 1.0);
    float a = 1.0 - x;
    float base = 1.0 - a*a*a*a;
    float h = thickness * pow(base, 0.25);
    float slope = (thickness/bezel) * a*a*a * pow(base, -0.75);
    float t1 = atan(slope);
    float t2 = asin(sin(t1)/1.5);
    vec2 off = -g * h * tan(t1 - t2);       // bend inwards
    vec3 c = vec3(bg(px + off*1.03).r,      // colour fringe
                  bg(px + off).g,
                  bg(px + off*0.97).b);
    float l = dot(c, vec3(0.2126,0.7152,0.0722));
    c = mix(vec3(l), c, 1.4);               // saturation
    c = mix(c, tint, tintAmount);
    float rim = 1.0 - smoothstep(0.0, 2.5, -d);
    c += rim * (0.15 + 0.55*pow(abs(dot(g,light)), 3.0));
    float aa = 1.0 - smoothstep(-0.5, 0.5, d);
    outColor = vec4(c*aa, aa);              // premultiplied
}
```

Start: bezel 24, thickness 40, frost 0.25, tintAmount 0.12. Keep bezel no
larger than the corner radius where possible. Morph shapes with a smooth
minimum, animated by springs. Provide a slider for every value.

**Proof:** drag a glass capsule over a checkerboard and a playing video. Lines
visibly bend at the edges and stay nearly straight in the centre.

## 2. MENU BAR
- The menu bar is NOT an app. It is part of the system shell: always on screen,
  never in the dock or app switcher, no window, no title, cannot be closed or
  moved. It takes no keyboard focus from the active app, and windows never
  cover it (except full screen, where it slides in on hover). It restarts
  automatically if the shell crashes.
- Its app menus always belong to the focused app. With no window focused it
  shows the file manager's menus.
- Status items: click to open a glass panel, drag to reorder. Camera,
  microphone and screen recording indicators appear here.
- Top, 30 px, fully transparent: no fill, border or line. Text turns light or
  dark from the wallpaper, with a faint shadow. Optional solid setting.
- Left: logo menu (About, Settings, App Store, Recent, Force Quit, Sleep,
  Restart, Shut Down, Lock, Log Out), bold app name, File, Edit, View, Go,
  Window, Help.
- Right: background and status items, battery, Wi-Fi, search, Control Center,
  date and time ("Mon 28 Dec 11:40").
- Menus: glass, 12 px radius, rounded accent hover, icons left, shortcuts
  right.

## 2A. MENUS AND RIGHT-CLICK MENUS
One menu component for right-click, menu bar, dock and pop-up menus, so they
all look and behave the same everywhere (Qt, GTK, Firefox, desktop).
- Rounded glass panel, 12 px radius, soft shadow. Rows with rounded accent
  highlight, an icon on the left, label, shortcut or submenu arrow on the right.
- Separators, section titles, checkmarks, disabled items, colour tag row,
  submenus, type to select, keyboard navigation, stays on screen.
- Icons are original and consistent, one per command.
- Right-click contents fit the target: desktop (New Folder, Get Info, Change
  Wallpaper, Stacks, Sort, View Options), file (Open, Open With, Trash, Get
  Info, Rename, Compress, Duplicate, Alias, Quick Look, Copy, Share, Tags,
  Quick Actions), dock icon (windows, Options, Show in Files, Hide, Quit),
  text (Look Up, Translate, Cut, Copy, Paste, Spelling, Share).
- List any app that cannot use this component.

## 3. DOCK
- Floating centred glass capsule, content width only, 8 px above the bottom,
  about 22 px radius.
- Icons 52 px, gaps 6 px, magnification up to 1.6x with cosine falloff; the
  dock widens smoothly.
- Order: file manager, launcher, pinned, running, divider, Downloads, Trash.
- Running dots, hover names, launch bounce, badges, drag to add, reorder or
  remove, right-click menu, genie minimise, bottom/left/right, auto-hide.
- If the stock Plasma panel cannot do this, say so and propose a custom dock
  before writing it.

## 4. WINDOWS AND CONTROLS
- Radius 26 px with toolbar, 16 px without. Large soft shadow, deeper when
  active.
- Three 14 px buttons top left (#FF5F57, #FEBC2E, #28C840), symbols on hover,
  grey when inactive.
- Inset floating glass sidebar, grouped glass toolbar capsules, no heavy title
  bar.
- Capsule buttons, search fields and segmented controls; switches and sliders
  become a lens while dragged; thin auto-hiding scrollbars.
- Same style in Qt, GTK, Firefox and LibreOffice.

## 4A. FLOATING SIDEBAR
- A rounded glass panel inset 8 px from the window edges, floating over the
  content, which extends underneath it and is refracted.
- Corner radius concentric with the window (window radius minus inset).
- Small grey section titles, icon and label rows, rounded accent selection,
  collapsible sections, resizable, show/hide with a spring.
- One shared component used by the file manager, settings and every app.

## 4B. PROGRESSIVE BLUR (scroll edge effect)
- Where content scrolls under a toolbar, sidebar header or other bar, blur
  strength rises smoothly from 0 at the inner boundary to full at the outer
  edge, with a gentle fade. No hard line and no solid strip.
- Vary the blur radius itself (blend between blur levels by position). Fading
  the opacity of one blurred copy is not enough.
- Build it in the toolkit as a shared shader; heights and strength go in the
  theme file. Turn it into a plain fill with reduce transparency.
- Proof: scroll small text under a toolbar. It loses sharpness gradually.

## 5. OTHER SURFACES
Control Center (separate glass tiles, no backing panel, editable),
notifications (top right, stacked by app), search and app launcher (glass
capsule morphing into results: Apps, Files, Actions, Clipboard), widgets,
folders with colour and emoji, original layered icons (light, dark, tinted,
clear), lock screen with large glass clock, volume and brightness capsules,
overview, side window strip, app switcher.

## 6. TYPE, COLOUR, MOTION
Inter 13 px, 8 px grid, accent #0A84FF (selectable), interruptible springs of
200 to 400 ms. Respect reduce motion and reduce transparency.

Remove default Plasma traces (bottom panel, Breeze icons, decorations, splash)
only as each replacement is ready, so the desktop never breaks.

## 7. EVERY ELEMENT AND FEATURE (Stage 6 backlog)

- **Boot and session:** black boot with logo and thin progress bar, login with
  shake on wrong password, user switching, lock screen notifications and media,
  aerial screen saver, setup assistant, shutdown and restart countdown.
- **Desktop and pointer:** time-of-day wallpaper, grid icons, stacks,
  rubber-band select, context menus, fading widgets, click to show desktop;
  black pointer with white outline, all cursor shapes, colour wheel, shake to
  enlarge.
- **Windows:** all active, inactive, drag, resize, minimise, zoom, full screen
  and tiling states; green-button layout menu; Mission Control, desktops, Stage
  Manager, Split View, App Expose, Super+Tab, hide, cycling, hot corners.
- **Dialogs and controls:** sheets, alerts, Open/Save, Force Quit, progress,
  permissions; every standard control with normal, hover, pressed, focused and
  disabled states; drag and drop with badges and snap back.
- **Sounds:** original startup, alert, Trash, screenshot, volume, charging and
  notification sounds.
- **File manager:** four views, sidebar, tags, tabs, preview, Get Info, smart
  folders, batch rename, aliases, compress, quick actions, Quick Look, Put Back.
- **Search and input:** actions, clipboard history, calculator, conversions,
  definitions, web; gestures, shortcuts, text replacement, spelling, dictation.
- **Apps:** browser, mail, calendar, contacts, reminders, notes, messages,
  video calls, phone, photos, music, video, TV, podcasts, books, news, stocks,
  weather, maps, clock, calculator, voice memos, journal, preview, text editor,
  documents, sheets, slides, movie editor, music studio, camera, whiteboard,
  translate, dictionary, font book, passwords, automation, app store, games,
  help. Prefer theming existing open-source apps over writing new ones.
- **Utilities:** terminal, activity monitor, disk utility, system information,
  console, screenshot and recorder, archives, colour meter, migration.
- **Settings:** account, network, Bluetooth, VPN, battery, general, updates,
  storage, login items, appearance, accessibility, Control Center, desktop and
  dock, displays, wallpaper, screen saver, notifications, sound, focus, screen
  time, lock screen, privacy, users, input devices, printers, sharing, backup,
  date, language.
- **Security and continuity:** encryption, firewall, permissions, camera and mic
  indicators, keychain, fingerprint; nearby file drop, shared clipboard,
  hand-off, shared keyboard and mouse, second display, phone webcam, mirroring
  and relay.
- **Assistant (optional, local) and accessibility:** voice and typed requests,
  writing tools, translation, captions; screen reader, magnifier, voice and
  switch control, contrast, filters, larger text, on-screen keyboard.

For anything Linux or the hardware cannot do, say so and give the closest
alternative. Check Apple's official macOS 26 documentation for missing items.

## 8. MOCK-SIP (System Integrity Protection imitation)
An original feature, named "Vibed SIP". It guards against accidents and casual
damage. It is NOT a real security boundary; a determined root user can bypass
it, and the UI and docs must say so.

Before coding, propose a design and wait for approval. Starting idea:
- Protect `/usr`, `/bin`, `/sbin`, `/boot` and Vibed system files, with a
  read-only mount or AppArmor. Never lock `/home`, `/etc`, `/var`, `/tmp` or
  `/usr/local`.
- Even `sudo rm` on a protected path fails with a clear message.
- System updates through apt and the software store still work: protection is
  lifted only for the package transaction and restored afterwards, including
  after a failure or reboot.
- `vibed-sip status` works normally. `disable` and `enable` work only from a
  recovery boot entry, with the admin password.
- Settings > Privacy and Security shows the state.
- There must always be a tested way to recover a system that will not boot.
- Test in a disposable VM only, never on my real computer: blocked writes,
  apt install and upgrade, kernel update, reboot, disable and enable.