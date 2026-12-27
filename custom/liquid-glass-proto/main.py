#!/usr/bin/env python3
"""
Vibed OS — Standalone Liquid Glass OpenGL 3.3 Prototype (Full).
Includes SDF smooth-min panel morphing, optical edge-lensing refraction, RGB chromatic
aberration, frosted blur, pointer-reactive specular highlight, soft shadow, live FPS,
readability overlay, accessibility toggles, preset buttons, and 3-tier fallback.
"""

import sys
import time

from PyQt6.QtCore import QPointF, Qt, QTimer
from PyQt6.QtGui import QSurfaceFormat
from PyQt6.QtOpenGL import QOpenGLShader, QOpenGLShaderProgram
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

PROTO_FRAG = """
#version 330 core
in vec2 vUV;
out vec4 fragColor;

uniform vec2 uRes;
uniform vec2 uPointer;
uniform float uTime;
uniform float uRefraction;
uniform float uBlur;
uniform float uTint;
uniform float uOpacity;
uniform int uTier;
uniform float uReduceMotion;

vec3 sampleBackdrop(vec2 uv) {
    vec2 p = uv;
    vec3 col = mix(vec3(0.04, 0.07, 0.18), vec3(0.14, 0.10, 0.32), p.y);
    float o1 = exp(-dot(p - vec2(0.28 + 0.05*sin(uTime*0.4), 0.35), p - vec2(0.28 + 0.05*sin(uTime*0.4), 0.35)) * 7.5);
    float o2 = exp(-dot(p - vec2(0.74, 0.62 + 0.05*cos(uTime*0.35)), p - vec2(0.74, 0.62 + 0.05*cos(uTime*0.35))) * 6.5);
    float o3 = exp(-dot(p - vec2(0.52, 0.25), p - vec2(0.52, 0.25)) * 10.0);
    col += vec3(0.22, 0.74, 0.97) * o1 * 0.9;
    col += vec3(0.66, 0.33, 0.97) * o2 * 0.85;
    col += vec3(0.18, 0.83, 0.75) * o3 * 0.6;
    vec2 grid = abs(fract(uv * vec2(18.0, 10.0) - 0.5) - 0.5) / vec2(0.018);
    float line = 1.0 - min(min(grid.x, grid.y), 1.0);
    col = mix(col, vec3(0.92, 0.97, 1.0), line * 0.28);
    return col;
}

vec3 sampleBlurred(vec2 uv, float radius) {
    vec3 acc = vec3(0.0);
    float total = 0.0;
    vec2 px = radius * vec2(1.0) / uRes;
    for (int x = -2; x <= 2; x++) {
        for (int y = -2; y <= 2; y++) {
            float w = exp(-float(x*x + y*y) * 0.25);
            acc += sampleBackdrop(uv + vec2(float(x), float(y)) * px) * w;
            total += w;
        }
    }
    return acc / total;
}

float sdRoundRect(vec2 p, vec2 b, float r) {
    vec2 q = abs(p) - b + r;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

// Smooth minimum (smin) for fluid Liquid Glass panel morphing
float smin(float a, float b, float k) {
    float h = max(k - abs(a - b), 0.0) / k;
    return min(a, b) - h * h * k * 0.25;
}

float glassField(vec2 px) {
    vec2 c1 = uRes * 0.5;
    vec2 c2 = uPointer;
    if (uReduceMotion > 0.5) {
        c2 = uRes * 0.5 + vec2(180.0, 0.0);
    } else {
        c1 += (uPointer - uRes * 0.5) * 0.05;
    }
    float dMain = sdRoundRect(px - c1, vec2(min(uRes.x * 0.30, 270.0), min(uRes.y * 0.21, 130.0)), 32.0);
    float dPill = sdRoundRect(px - c2, vec2(66.0, 38.0), 38.0);
    return smin(dMain, dPill, 36.0);
}

vec2 getNormal(vec2 px) {
    float e = 1.6;
    float dx = glassField(px + vec2(e,0)) - glassField(px - vec2(e,0));
    float dy = glassField(px + vec2(0,e)) - glassField(px - vec2(0,e));
    vec2 n = vec2(dx, dy);
    return length(n) > 1e-4 ? normalize(n) : vec2(0.0);
}

void main() {
    vec2 px = vUV * uRes;
    float d = glassField(px);

    if (d > 0.0) {
        vec3 bg = sampleBackdrop(vUV);
        float sh = exp(-max(glassField(px - vec2(0.0, 14.0)), 0.0) * 0.04) * 0.42;
        fragColor = vec4(bg * (1.0 - sh), 1.0);
        return;
    }

    vec3 tintCol = vec3(0.09, 0.14, 0.26);
    if (uTier >= 2) {
        fragColor = vec4(mix(tintCol, vec3(0.16, 0.22, 0.36), uTint), 1.0);
        return;
    }
    if (uTier == 1) {
        vec3 b = mix(sampleBackdrop(vUV), sampleBlurred(vUV, 4.0 + uBlur * 10.0), uBlur);
        fragColor = vec4(mix(b, tintCol, uTint) + smoothstep(-2.0, 0.0, d) * 0.18, 1.0);
        return;
    }

    float edge = smoothstep(-40.0, 0.0, d);
    vec2 n = getNormal(px);
    float lens = edge * edge * uRefraction;
    vec2 off = n * (lens * 42.0) / uRes;
    float ca = lens * 6.0 / max(uRes.x, 1.0);

    vec3 sharp = vec3(
        sampleBackdrop(vUV - off - vec2(ca, 0.0)).r,
        sampleBackdrop(vUV - off).g,
        sampleBackdrop(vUV - off + vec2(ca, 0.0)).b
    );
    vec3 blur = vec3(
        sampleBlurred(vUV - off - vec2(ca, 0.0), 3.0 + uBlur * 11.0).r,
        sampleBlurred(vUV - off, 3.0 + uBlur * 11.0).g,
        sampleBlurred(vUV - off + vec2(ca, 0.0), 3.0 + uBlur * 11.0).b
    );
    vec3 glass = mix(sharp, blur, uBlur);
    float luma = dot(glass, vec3(0.2126, 0.7152, 0.0722));
    float adaptiveTint = mix(uTint, max(uTint, 0.42), smoothstep(0.55, 0.92, luma));
    glass = mix(glass, tintCol, adaptiveTint);

    vec2 toPtr = uPointer - px;
    float falloff = (uReduceMotion > 0.5) ? 0.0 : exp(-length(toPtr) * 0.0045);
    float spec = pow(max(dot(n, normalize(toPtr + 0.001)), 0.0), 5.0) * smoothstep(-14.0, 0.0, d) * (0.28 + 0.65 * falloff);
    float bevel = smoothstep(-2.5, -0.3, d) * 0.36;

    vec3 outCol = mix(sampleBackdrop(vUV), clamp(glass + spec + bevel, 0.0, 1.0), uOpacity);
    fragColor = vec4(outCol, 1.0);
}
"""

PROTO_VERT = """
#version 330 core
out vec2 vUV;
void main() {
    vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
    vUV = p;
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}
"""


class GlassCanvas(QOpenGLWidget):
    def __init__(self, fps_label: QLabel):
        super().__init__()
        self.fps_label = fps_label
        self.setMouseTracking(True)
        self.program = None
        self.pointer = QPointF(420, 260)
        self.t = 0.0
        self.refraction = 0.55
        self.blur = 0.60
        self.tint = 0.22
        self.opacity = 0.94
        self.tier = 0
        self.reduce_motion = False
        self._frames = 0
        self._fps_t0 = time.monotonic()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(16)

    def _tick(self):
        if not self.reduce_motion:
            self.t += 0.016
        self.update()

    def mouseMoveEvent(self, event):
        self.pointer = event.position()
        self.update()

    def initializeGL(self):
        self.program = QOpenGLShaderProgram(self)
        self.program.addShaderFromSourceCode(QOpenGLShader.ShaderTypeBit.Vertex, PROTO_VERT)
        self.program.addShaderFromSourceCode(QOpenGLShader.ShaderTypeBit.Fragment, PROTO_FRAG)
        self.program.link()

    def paintGL(self):
        if not self.program or not self.program.isLinked():
            return
        self.program.bind()
        self.program.setUniformValue("uRes", float(self.width()), float(self.height()))
        self.program.setUniformValue("uPointer", float(self.pointer.x()), float(self.height() - self.pointer.y()))
        self.program.setUniformValue("uTime", self.t)
        self.program.setUniformValue("uRefraction", self.refraction)
        self.program.setUniformValue("uBlur", self.blur)
        self.program.setUniformValue("uTint", self.tint)
        self.program.setUniformValue("uOpacity", self.opacity)
        self.program.setUniformValue("uTier", int(self.tier))
        self.program.setUniformValue("uReduceMotion", 1.0 if self.reduce_motion else 0.0)
        self.context().functions().glDrawArrays(4, 0, 3)
        self.program.release()

        self._frames += 1
        now = time.monotonic()
        if now - self._fps_t0 >= 0.5:
            fps = self._frames / (now - self._fps_t0)
            self.fps_label.setText(f"FPS: {fps:.0f}  |  Move pointer to morph glass pill")
            self._frames = 0
            self._fps_t0 = now


class PrototypeWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vibed OS — Liquid Glass Prototype")
        self.resize(1020, 720)
        root = QWidget()
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)

        self.fps_label = QLabel("FPS: --  |  Move pointer to morph glass pill")
        vbox.addWidget(self.fps_label)

        self.canvas = GlassCanvas(self.fps_label)
        overlay = QLabel("<b>Liquid Glass Readability Check</b> — Crisp contrast over refraction", self.canvas)
        overlay.setStyleSheet("color:#f8fafc; font-size:15px; background:transparent;")
        overlay.move(26, 20)
        overlay.adjustSize()
        vbox.addWidget(self.canvas, 1)

        presets = QHBoxLayout()
        sliders = {}

        def apply_preset(ref, blr, tnt, op, tier):
            for k, val in (("r", ref), ("b", blr), ("t", tnt), ("o", op)):
                sliders[k].setValue(int(val * 100))
            tier_box.setCurrentIndex(tier)

        for name, vals in [
            ("Calm Glass", (0.35, 0.65, 0.25, 0.92, 0)),
            ("Crystal", (0.80, 0.25, 0.12, 0.96, 0)),
            ("Frosted", (0.20, 0.95, 0.35, 0.95, 0)),
            ("Battery Saver", (0.0, 0.65, 0.30, 0.95, 1)),
            ("Solid", (0.0, 0.0, 0.45, 1.0, 2)),
        ]:
            b = QPushButton(name)
            b.clicked.connect(lambda _, v=vals: apply_preset(*v))
            presets.addWidget(b)
        vbox.addLayout(presets)

        controls = QHBoxLayout()

        def add_slider(key, label, init_val, cb):
            col = QVBoxLayout()
            col.addWidget(QLabel(label))
            s = QSlider(Qt.Orientation.Horizontal)
            s.setRange(0, 100)
            s.setValue(int(init_val * 100))
            s.valueChanged.connect(lambda v: cb(v / 100.0))
            col.addWidget(s)
            sliders[key] = s
            controls.addLayout(col)

        add_slider("r", "Refraction", 0.55, lambda v: setattr(self.canvas, "refraction", v))
        add_slider("b", "Blur", 0.60, lambda v: setattr(self.canvas, "blur", v))
        add_slider("t", "Tint", 0.22, lambda v: setattr(self.canvas, "tint", v))
        add_slider("o", "Opacity", 0.94, lambda v: setattr(self.canvas, "opacity", v))

        tier_box = QComboBox()
        tier_box.addItems(["Tier 0: Liquid Glass", "Tier 1: Plain Blur", "Tier 2: Solid"])
        tier_box.currentIndexChanged.connect(lambda idx: setattr(self.canvas, "tier", idx))
        controls.addWidget(tier_box)

        rm = QCheckBox("Reduce motion")
        rm.toggled.connect(lambda checked: setattr(self.canvas, "reduce_motion", checked))
        controls.addWidget(rm)
        vbox.addLayout(controls)


def main():
    fmt = QSurfaceFormat()
    fmt.setVersion(3, 3)
    fmt.setProfile(QSurfaceFormat.OpenGLContextProfile.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(sys.argv)
    win = PrototypeWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
