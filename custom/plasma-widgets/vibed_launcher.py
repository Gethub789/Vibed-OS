#!/usr/bin/env python3
"""Vibed OS — Fullscreen Glassy Launcher Grid (Launchpad-style app drawer)."""

import configparser
import shlex
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import QPointF, QSize, Qt
from PyQt6.QtGui import QIcon, QKeySequence, QPainter, QPainterPath, QPixmap, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


def load_entries() -> list[tuple[str, str, str]]:
    found: dict[str, tuple[str, str]] = {}
    for d in (Path("/usr/share/applications"), Path.home() / ".local/share/applications"):
        if not d.exists():
            continue
        for f in d.glob("*.desktop"):
            cp = configparser.ConfigParser(interpolation=None)
            try:
                cp.read(f, encoding="utf-8")
                ent = cp["Desktop Entry"]
                if ent.get("NoDisplay", "false").lower() == "true":
                    continue
                if ent.get("Type", "Application") != "Application":
                    continue
                name = ent.get("Name", "").strip()
                cmd = ent.get("Exec", "").strip()
                icon = ent.get("Icon", "application-x-executable").strip()
                if name and cmd:
                    cleaned = " ".join(p for p in shlex.split(cmd) if not p.startswith("%"))
                    found[name] = (cleaned, icon)
            except Exception:
                continue
    return sorted(((k, v[0], v[1]) for k, v in found.items()), key=lambda x: x[0].lower())


def squircle_icon(icon_name: str, size: int = 96) -> QIcon:
    source = QIcon.fromTheme(icon_name, QIcon.fromTheme("application-x-executable"))
    pixmap = source.pixmap(size, size)
    canvas = QPixmap(size, size)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    points = []
    for i in range(181):
        angle = 2 * 3.141592653589793 * i / 180
        c = 1.0
        cx = c * __import__("math").cos(angle)
        cy = c * __import__("math").sin(angle)
        # Superellipse n=4 approximation for a continuous 26pt-style squircle.
        scale = 1.0 / (abs(cx) ** 4 + abs(cy) ** 4) ** 0.25
        points.append((size * 0.5 + cx * scale * size * 0.46,
                       size * 0.5 + cy * scale * size * 0.46))
    path.moveTo(QPointF(*points[0]))
    for point in points[1:]:
        path.lineTo(QPointF(*point))
    path.closeSubpath()
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, pixmap)
    painter.setClipping(False)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.end()
    return QIcon(canvas)


class LauncherGrid(QMainWindow):
    def __init__(self):
        super().__init__()
        self.entries = load_entries()
        self.setWindowTitle("Vibed Launcher")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.showFullScreen()

        root = QWidget(objectName="bg")
        root.setStyleSheet(
            """
            QWidget#bg { background: rgba(5, 8, 22, 212); color: #f8fafc; }
            QLineEdit {
                background: rgba(255, 255, 255, 28);
                border: 1px solid rgba(255, 255, 255, 58);
                border-radius: 26px;
                color: #f8fafc;
                font-size: 16px;
                padding: 10px 18px;
                max-width: 360px;
            }
            QPushButton#tile {
                background: transparent;
                border: none;
                border-radius: 26px;
                color: #f1f5f9;
                padding: 12px;
                font-size: 13px;
            }
            QPushButton#tile:hover { background: rgba(255, 255, 255, 28); }
            """
        )
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(64, 48, 64, 48)
        vbox.setSpacing(24)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search applications…")
        self.search.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.search.textChanged.connect(self._render)
        vbox.addWidget(self.search, alignment=Qt.AlignmentFlag.AlignHCenter)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background:transparent; border:none;")
        self.grid_host = QWidget()
        self.grid_host.setStyleSheet("background:transparent;")
        self.grid = QGridLayout(self.grid_host)
        self.grid.setSpacing(18)
        scroll.setWidget(self.grid_host)
        vbox.addWidget(scroll, 1)

        hint = QLabel("Press Esc to close")
        hint.setStyleSheet("color: rgba(255,255,255,140); font-size: 12px;")
        vbox.addWidget(hint, alignment=Qt.AlignmentFlag.AlignHCenter)

        QShortcut(QKeySequence("Escape"), self, activated=self.close)
        self._render("")

    def _render(self, q: str):
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        ql = q.strip().lower()
        cols = 6
        idx = 0
        for name, cmd, icon_name in self.entries:
            if ql and ql not in name.lower():
                continue
            btn = QPushButton(name[:18], objectName="tile")
            btn.setIcon(squircle_icon(icon_name, 96))
            btn.setIconSize(QSize(72, 72))
            btn.setFixedSize(152, 126)
            btn.clicked.connect(lambda _, c=cmd: (
                subprocess.Popen(shlex.split(c), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
                self.close(),
            ))
            self.grid.addWidget(btn, idx // cols, idx % cols)
            idx += 1


def main() -> int:
    app = QApplication(sys.argv)
    win = LauncherGrid()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
