# VISUALS: Vibed OS visual specification and build instructions

This replaces all earlier visual instructions, including COPILOT-TASK.md and
the previous Visuals.md.

Goal: the look and behaviour of macOS 26 Tahoe with Liquid Glass, plus the
macOS 27 style Liquid Glass slider, on Debian trixie with KDE Plasma, using
original icons, wallpapers, sounds and names. Never copy Apple assets. Sizes
are our targets at 100% scale, not official Apple values. All tunable values
live in `custom/theme/vibed-theme.json`.

---

## 0. HOW TO WORK (read before every task)

1. **Never ask me anything and never wait for approval.** Do everything in this
   file. Make sensible choices yourself and record them.
2. **PROGRESS.md** lists what you did: task, proof, and whether it is
   "Built, untested" or "Verified", plus the next task. Read it first in every
   chat.
3. **Your own mistakes are not blockers.** Build errors, failed tests and bugs
   must be fixed, not written off. Do not create or use `BLOCKED.md`. If it
   exists, retry everything in it, then delete it.
4. Work in stage order, one task at a time. If a fix fails 3 times, read the
   headers or source again and try a different approach. If the session cannot
   solve it, mark it "Unfinished" in PROGRESS.md with the error, continue, and
   come back to it later. "Not possible" is only for things the hardware or
   Apple's closed services truly prevent.
5. `tools/check.sh` is the single check, the same as CI in `debian:trixie`.
   Commit and push each working task. Never claim a result you did not see.
6. Never make a check pass by deleting it, weakening it, skipping a test,
   adding `|| true` or hiding errors.
7. Never guess a KWin, Qt or Plasma API. Read the installed headers or source.
8. A passing build does not prove anything looks right. Never fake screenshots
   or glass. What you cannot see running stays "Built, untested".
9. Do not build an ISO. I will do that.

---

## STAGE LIST

### Stage 0: a clean baseline
- 0.1 Create `tools/check.sh` from the current CI steps.
- 0.2 Make it pass without weakening any check.
- 0.3 Make the install hook FAIL if the glass renderer or its host fails to
  build.

### Stage 1: Liquid Glass (our own renderer)
- 1.1 Save the code in section 1C as `custom/glass/demo.py`, unchanged. Add
  its `--shot` mode to the check.
- 1.2 Move its shaders into shared files in `custom/glass/shaders/`. The demo
  loads them from there and looks the same.
- 1.3 Improve the frost: replace the downscaled copy with GPU dual Kawase blur.
- 1.4 Add the glass slider and advanced sliders (section 1A).
- 1.5 Build the renderer library for in-app and shell use.
- 1.6 Build the thin compositor host so glass refracts other windows. Log that
  it loaded. Disable stock blur to avoid double blur.
- 1.7 Apply it to the dock. Add soft shadow in a separate pass.
- 1.8 Add reduce-transparency fallback.
- 1.9 Add the Wayland protocol so surfaces can declare glass regions.
- 1.10 Add shape morphing with springs.

### Stage 2: menu bar and menus (sections 2 and 2A)
### Stage 3: dock (section 3)
### Stage 4: windows, sidebar, progressive blur (sections 4, 4A, 4B)
### Stage 5: other surfaces (section 5)
### Stage 6: elements, apps and features (section 7), one item per task.
### Stage 7: Mock-SIP (section 8). Test only in a disposable VM

Before starting any stage, split it into small tasks in `PROGRESS.md`.

---

## 1. LIQUID GLASS: our own renderer

`custom/glass/demo.py` is the reference for how the glass LOOKS. Its shader,
optics and values are the source of truth. Do not use KWin's blur look or the
earlier KWin liquid glass look.

No CSS, SVG filters, backdrop-filter, HTML, Electron or webviews anywhere in
the effect.

- **One renderer, one set of shaders**, shared by every surface. No copies.
- **Optics (from the demo):** rounded slab with a curved bezel, convex squircle
  height `f(x) = (1-(1-x)^4)^(1/4)`, x = distance from edge / bezel width, one
  refraction, index 1.5, colour fringe, saturation 1.4, rim highlight.
  Start: bezel 24, thickness 40. Keep bezel no larger than the corner radius
  where possible.
- **Background:** the glass samples the live content BEHIND it, never its own
  pixels.
- **In apps:** the toolkit renders the app's content to a texture and draws the
  glass over it.
- **Over other windows:** on Wayland only the compositor can see them. Write
  the smallest possible KWin host that hands the live background texture to OUR
  shaders and does nothing else. Reuse existing plumbing where it helps. Do not
  write a new compositor. If this cannot work, mark it in PROGRESS.md.
- **Protocol:** surfaces declare glass regions, shape, radius, glass level and
  press state over Wayland.
- **Toolkit:** shared Qt/QML components and a Qt widget style, GTK where
  feasible. List the apps that cannot support it.
- **Performance:** redraw only damaged regions (including the blur and
  refraction margin), follow the refresh rate, no frame copies to the CPU.

**Proof:** drag a glass capsule over a checkerboard, a playing video and
another app's window. Lines visibly bend at the edges and stay nearly straight
in the centre.

## 1A. LIQUID GLASS SLIDER (macOS 27 style)

In Settings > Appearance > Liquid Glass, with a live preview. One slider from
**Ultra Clear** to **Fully Tinted**, applied instantly to every glass surface.

| Position | frost | tint amount |
| --- | --- | --- |
| 0 (ultra clear) | 0.0 | 0.0 |
| 0.5 (default) | 0.25 | 0.12 |
| 1 (fully tinted) | 1.0 | 0.7 |

- Interpolate between these, as the demo's `look()` does.
- Tint is light in light mode and dark in dark mode. Text stays readable.
- Also add it to Control Center. Save the value per user.
- Under "Advanced": opacity (tint strength), frost, refraction (thickness),
  bezel width, colour fringe, saturation, highlight strength, and Reset.
- Reduce transparency overrides the slider with a solid fill.

## 1B. BUILD IT THE NATIVE APPLE WAY

Apple has not published the source of Liquid Glass. Copy the structure visible
in its public developer APIs: SwiftUI `glassEffect` and `GlassEffectContainer`,
and AppKit `NSGlassEffectView` and `NSGlassEffectContainerView`.

- **The system draws the material, apps only ask for it.** No app has its own
  glass shader. Offer one Qt/QML call, for example
  `GlassEffect { variant: Regular; shape: Capsule; tint: ...; interactive: true }`.
- **Variants:** Regular (default) and Clear (for use over photos and video).
- **Containers:** a `GlassContainer` draws nearby shapes in one pass from one
  shared background sample, so they blend and morph. Glass never samples other
  glass.
- **Identity:** shapes carry an id, so a button can morph into its menu.
- **Interactive:** pressed glass scales, flexes and lights up from the touch
  point, with springs.
- **Layering:** glass is for the floating control layer, content stays solid.
- **Native code:** the final renderer is C++ and GLSL on the GPU. Python is
  only for the preview.

## 1C. THE REFERENCE PREVIEW (save as `custom/glass/demo.py`)

Run: `sudo apt install python3-pyqt6 python3-moderngl`, then
`python3 custom/glass/demo.py`. The Python window, stylesheet and downscaled
blur are preview shortcuts; the shader and `look()` values are the reference.

```python
#!/usr/bin/env python3
"""Vibed glass prototype: our own OpenGL renderer, no KWin. Drag the capsule.
Debian: sudo apt install python3-pyqt6 python3-moderngl"""
import sys
import moderngl
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtWidgets import QApplication, QSlider

W, H, SIZE = 1000, 640, (460, 100)

VERT = """#version 330
uniform vec2 rectPos, rectSize, screen;
out vec2 uv;
void main() {
    uv = vec2(gl_VertexID & 1, gl_VertexID >> 1);      // (0,0) = top left
    vec2 p = (rectPos + uv * rectSize) / screen;
    gl_Position = vec4(p.x*2.0 - 1.0, 1.0 - p.y*2.0, 0.0, 1.0);
}"""

BACK = """#version 330
uniform sampler2D sharpTex;
in vec2 uv; out vec4 outColor;
void main() { outColor = texture(sharpTex, uv); }"""

GLASS = """#version 330
uniform sampler2D sharpTex, blurTex;
uniform vec2 rectPos, rectSize, screen;
const float radius=50.0, bezel=24.0, thickness=40.0;
uniform float frost, tintAmount;
in vec2 uv; out vec4 outColor;
float sdf(vec2 p) {
    vec2 q = abs(p) - rectSize*0.5 + radius;
    return length(max(q,0.0)) + min(max(q.x,q.y),0.0) - radius;
}
vec3 bg(vec2 px) {
    vec2 t = (rectPos + px) / screen;
    return mix(texture(sharpTex,t).rgb, texture(blurTex,t).rgb, frost);
}
void main() {
    vec2 px = uv*rectSize, p = px - rectSize*0.5;
    float d = sdf(p);
    if (d > 0.5) discard;
    vec2 g = normalize(vec2(sdf(p+vec2(1,0)) - sdf(p-vec2(1,0)),
                            sdf(p+vec2(0,1)) - sdf(p-vec2(0,1))) + 1e-6);
    float a = 1.0 - clamp(-d/bezel, 0.001, 1.0);
    float base = 1.0 - a*a*a*a;
    float h = thickness * pow(base, 0.25);
    float t1 = atan((thickness/bezel) * a*a*a * pow(base, -0.75));
    float t2 = asin(sin(t1)/1.5);
    vec2 off = -g * h * tan(t1 - t2);
    vec3 c = vec3(bg(px + off*1.03).r, bg(px + off).g, bg(px + off*0.97).b);
    c = mix(vec3(dot(c, vec3(0.2126,0.7152,0.0722))), c, 1.4);
    c = mix(c, vec3(1.0), tintAmount);
    float rim = 1.0 - smoothstep(0.0, 2.5, -d);
    c += rim * (0.15 + 0.55*pow(abs(dot(g, normalize(vec2(-0.6,-0.8)))), 3.0));
    float aa = 1.0 - smoothstep(-0.5, 0.5, d);
    outColor = vec4(c*aa, aa);
}"""


def wallpaper():
    img = QImage(W, H, QImage.Format.Format_RGBA8888)
    p = QPainter(img)
    for y in range(0, H, 40):
        for x in range(0, W, 40):
            p.fillRect(x, y, 40, 40, QColor("#1d4ed8" if (x + y) // 40 % 2 else "#f8fafc"))
    p.fillRect(QRectF(0, 250, W, 110), QColor("#f97316"))
    p.setFont(QFont("Inter", 40, QFont.Weight.Bold))
    p.drawText(QRectF(0, 250, W, 110), Qt.AlignmentFlag.AlignCenter, "Vibed Liquid Glass")
    p.end()
    return img


def look(amount):
    """One slider: 0 = ultra clear, 0.5 = your spec values, 1 = fully tinted."""
    def curve(low, mid, high):
        if amount < 0.5:
            return low + (mid - low) * amount * 2
        return mid + (high - mid) * (amount - 0.5) * 2
    return {"frost": curve(0.0, 0.25, 1.0), "tintAmount": curve(0.0, 0.12, 0.7)}


class Renderer:
    def __init__(self, ctx):
        self.ctx = ctx
        sharp = wallpaper()
        smooth = Qt.TransformationMode.SmoothTransformation
        keep = Qt.AspectRatioMode.IgnoreAspectRatio
        blur = sharp.scaled(W // 8, H // 8, keep, smooth).scaled(W, H, keep, smooth)
        self.textures = [self.texture(sharp), self.texture(blur)]
        self.passes = []
        for frag in (BACK, GLASS):
            prog = ctx.program(vertex_shader=VERT, fragment_shader=frag)
            self.passes.append((prog, ctx.vertex_array(prog, [])))

    def texture(self, img):
        img = img.convertToFormat(QImage.Format.Format_RGBA8888)
        tex = self.ctx.texture((W, H), 4, img.constBits().asstring(img.sizeInBytes()))
        tex.repeat_x = tex.repeat_y = False
        return tex

    def draw(self, pos, amount=0.5):
        for unit, tex in enumerate(self.textures):
            tex.use(unit)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        rects = (((0, 0), (W, H)), (pos, SIZE))
        for (prog, vao), (at, size) in zip(self.passes, rects):
            for name, value in (("sharpTex", 0), ("blurTex", 1), ("screen", (W, H)),
                                ("rectPos", at), ("rectSize", size),
                                *look(amount).items()):
                if name in prog:
                    prog[name].value = value
            vao.render(moderngl.TRIANGLE_STRIP, vertices=4)


class Demo(QOpenGLWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(W, H)
        self.setWindowTitle("Vibed glass prototype: drag me")
        self.pos_ = (270.0, 300.0)
        self.slider = QSlider(Qt.Orientation.Horizontal, self)
        self.slider.setRange(0, 100)
        self.slider.setValue(50)
        self.slider.setGeometry(W // 2 - 180, H - 60, 360, 36)
        self.slider.setStyleSheet("background:#ffffff;border-radius:18px;padding:0 14px")
        self.slider.valueChanged.connect(lambda _: self.update())

    def initializeGL(self):
        self.renderer = Renderer(moderngl.create_context())

    def paintGL(self):
        ctx = self.renderer.ctx
        fbo = ctx.detect_framebuffer(self.defaultFramebufferObject())
        fbo.use()
        ratio = self.devicePixelRatioF()
        ctx.viewport = (0, 0, round(W * ratio), round(H * ratio))
        self.renderer.draw(self.pos_, self.slider.value() / 100)

    def mouseMoveEvent(self, e):
        self.pos_ = (e.position().x() - SIZE[0] / 2, e.position().y() - SIZE[1] / 2)
        self.update()


def screenshot(path):
    app = QGuiApplication(sys.argv[:1])
    ctx = moderngl.create_context(standalone=True, backend="egl")
    fbo = ctx.simple_framebuffer((W, H), components=4)
    fbo.use()
    Renderer(ctx).draw((270.0, 300.0))
    data = fbo.read(components=4)
    QImage(data, W, H, QImage.Format.Format_RGBA8888).mirrored(False, True).save(path)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--shot":
        screenshot(sys.argv[2])
    else:
        app = QApplication(sys.argv)
        demo = Demo()
        demo.show()
        sys.exit(app.exec())
```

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
- If the stock Plasma panel cannot do this, write a custom dock and record why.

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
- Build it in the toolkit as a shared shader, reusing the renderer's blur
  levels; heights and strength go in the theme file. Turn it into a plain fill
  with reduce transparency.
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
  storage, login items, appearance (including the Liquid Glass slider),
  accessibility, Control Center, desktop and dock, displays, wallpaper, screen
  saver, notifications, sound, focus, screen time, lock screen, privacy, users,
  input devices, printers, sharing, backup, date, language.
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

Write the design in `docs/vibed-sip.md`, then build it. Keep it off by default
until it has passed the VM tests. Design:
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