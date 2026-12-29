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
