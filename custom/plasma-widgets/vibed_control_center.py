#!/usr/bin/env python3
"""Vibed OS — Glassy Control Center popover (top-right quick settings panel)."""

import shutil
import subprocess
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)


def run_out(args: list[str]) -> str:
    if not shutil.which(args[0]):
        return ""
    res = subprocess.run(args, capture_output=True, text=True, check=False)
    return res.stdout.strip()


def run_bg(args: list[str]) -> None:
    if shutil.which(args[0]):
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def kwrite(group: str, key: str, val: str) -> None:
    tool = shutil.which("kwriteconfig6") or shutil.which("kwriteconfig5")
    if tool:
        subprocess.run([tool, "--file", "kwinrc", "--group", group, "--key", key, val], check=False)
    for qd in ("qdbus6", "qdbus"):
        if shutil.which(qd):
            subprocess.run([qd, "org.kde.KWin", "/KWin", "reconfigure"], check=False)
            break


class ControlCenter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vibed Control Center")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Popup
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(352, 430)

        card = QWidget(objectName="card")
        card.setStyleSheet(
            """
            QWidget#card {
                background: rgba(15, 23, 42, 218);
                border: 1px solid rgba(255, 255, 255, 58);
                border-radius: 26px;
                color: #f8fafc;
                font-family: Inter, sans-serif;
            }
            QPushButton {
                background: rgba(255, 255, 255, 26);
                border: 1px solid rgba(255, 255, 255, 36);
                border-radius: 26px;
                padding: 10px 12px;
                color: #f8fafc;
                font-weight: 600;
                font-size: 12px;
                text-align: left;
            }
            QPushButton:hover { background: rgba(56, 189, 248, 120); }
            QPushButton[active="true"] {
                background: rgba(56, 189, 248, 210);
                color: #0f172a;
                border-color: rgba(255, 255, 255, 110);
            }
            QLabel { color: #e2e8f0; font-size: 12px; }
            QSlider::groove:horizontal { height: 8px; border-radius: 4px; background: rgba(255,255,255,40); }
            QSlider::sub-page:horizontal { border-radius: 4px; background: #38bdf8; }
            QSlider::handle:horizontal { width: 16px; height: 16px; margin: -4px 0; border-radius: 8px; background: #f8fafc; }
            """
        )
        self.setCentralWidget(card)
        vbox = QVBoxLayout(card)
        vbox.setContentsMargins(16, 16, 16, 16)
        vbox.setSpacing(12)

        hdr = QHBoxLayout()
        title = QLabel("<b>Control Center</b>")
        title.setStyleSheet("font-size:14px; color:#f8fafc;")
        hdr.addWidget(title)
        hdr.addStretch()
        settings_btn = QPushButton("Settings")
        settings_btn.setStyleSheet("padding:5px 10px; border-radius:10px;")
        settings_btn.clicked.connect(lambda: (run_bg(["/usr/local/bin/vibed-settings"]), self.close()))
        hdr.addWidget(settings_btn)
        vbox.addLayout(hdr)

        # Quick toggle tiles
        grid = QGridLayout()
        grid.setSpacing(8)
        self.wifi_btn = QPushButton("Wi-Fi\nConnected")
        self.wifi_btn.setProperty("active", "true")
        self.wifi_btn.clicked.connect(self._toggle_wifi)
        grid.addWidget(self.wifi_btn, 0, 0)

        self.bt_btn = QPushButton("Bluetooth\nReady")
        self.bt_btn.clicked.connect(lambda: run_bg(["systemsettings", "kcm_bluetooth"]))
        grid.addWidget(self.bt_btn, 0, 1)

        self.dark_btn = QPushButton("Appearance\nDark / Light")
        self.dark_btn.clicked.connect(self._toggle_theme)
        grid.addWidget(self.dark_btn, 1, 0)

        self.shot_btn = QPushButton("Screenshot\nSpectacle")
        self.shot_btn.clicked.connect(lambda: (run_bg(["spectacle"]), self.close()))
        grid.addWidget(self.shot_btn, 1, 1)
        vbox.addLayout(grid)

        # Volume slider (PipeWire / wpctl)
        vbox.addWidget(QLabel("<b>Sound</b>"))
        vol = QSlider(Qt.Orientation.Horizontal)
        vol.setRange(0, 100)
        vol.setValue(65)
        vol.valueChanged.connect(lambda v: run_bg(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{v / 100:.2f}"]))
        vbox.addWidget(vol)

        # Display Brightness slider (powerdevil / brightnessctl fallback)
        vbox.addWidget(QLabel("<b>Display</b>"))
        bri = QSlider(Qt.Orientation.Horizontal)
        bri.setRange(10, 100)
        bri.setValue(80)
        bri.valueChanged.connect(lambda v: run_bg(["brightnessctl", "set", f"{v}%"]))
        vbox.addWidget(bri)

        # Liquid Glass quick preset row
        vbox.addWidget(QLabel("<b>Liquid Glass</b>"))
        glass_row = QHBoxLayout()
        for label, tx, motion in [("Full", "false", "false"), ("Blur Only", "false", "true"), ("Solid", "true", "true")]:
            b = QPushButton(label)
            b.setStyleSheet("text-align:center; padding:8px;")
            b.clicked.connect(lambda _, t=tx, m=motion: (
                kwrite("Effect-liquidglass", "ReduceTransparency", t),
                kwrite("Effect-liquidglass", "ReduceMotion", m),
            ))
            glass_row.addWidget(b)
        vbox.addLayout(glass_row)

        # Power profile row
        vbox.addWidget(QLabel("<b>Power Profile</b>"))
        pwr_row = QHBoxLayout()
        for label, prof in [("Saver", "power-saver"), ("Balanced", "balanced"), ("Perf", "performance")]:
            b = QPushButton(label)
            b.setStyleSheet("text-align:center; padding:8px;")
            b.clicked.connect(lambda _, p=prof: run_bg(["powerprofilesctl", "set", p]))
            pwr_row.addWidget(b)
        vbox.addLayout(pwr_row)

        # Position top-right below top bar
        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.right() - self.width() - 12, geo.top() + 8)

        QShortcut(QKeySequence("Escape"), self, activated=self.close)

    def _toggle_wifi(self):
        state = run_out(["nmcli", "radio", "wifi"])
        new_state = "off" if state == "enabled" else "on"
        run_bg(["nmcli", "radio", "wifi", new_state])
        self.wifi_btn.setText(f"Wi-Fi\n{'Off' if new_state == 'off' else 'On'}")
        self.wifi_btn.setProperty("active", "true" if new_state == "on" else "false")
        self.wifi_btn.style().unpolish(self.wifi_btn)
        self.wifi_btn.style().polish(self.wifi_btn)

    def _toggle_theme(self):
        cur = run_out(["kreadconfig6", "--file", "kdeglobals", "--group", "KDE", "--key", "ColorScheme"])
        nxt = "VibedGlassLight" if "Dark" in cur else "VibedGlassDark"
        run_bg(["plasma-apply-colorscheme", nxt])


def main() -> int:
    app = QApplication(sys.argv)
    win = ControlCenter()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
