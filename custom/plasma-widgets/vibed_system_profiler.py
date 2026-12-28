#!/usr/bin/env python3
"""Simple Vibed OS system profile/OS information window."""

import platform
import sys

from PyQt6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget


def os_release():
    values = {}
    try:
        with open("/etc/os-release", encoding="utf-8") as source:
            for line in source:
                if "=" in line and not line.startswith("#"):
                    key, value = line.rstrip().split("=", 1)
                    values[key] = value.strip('"')
    except OSError:
        pass
    return values


def main():
    app = QApplication(sys.argv)
    release = os_release()
    window = QMainWindow()
    window.setWindowTitle("Vibed System Profiler")
    window.resize(620, 430)
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setContentsMargins(28, 24, 28, 24)

    layout.addWidget(QLabel("<h1>Vibed OS</h1>"))
    layout.addWidget(QLabel("<h3>Made by James with Vibes</h3>"))
    layout.addWidget(QLabel(
        f"<b>OS:</b> {release.get('PRETTY_NAME', 'Vibed OS')}<br>"
        f"<b>Version:</b> {release.get('VERSION', '')}<br>"
        f"<b>Desktop:</b> KDE Plasma 6.3 (Wayland)<br>"
        f"<b>Architecture:</b> {platform.machine()}<br>"
        f"<b>Kernel:</b> {platform.uname().release}"
    ))
    layout.addWidget(QLabel(
        "<br><b>Hardware overview</b><br>"
        "Use KSystemStats or KInfoCenter for detailed hardware reports."
    ))
    layout.addStretch()
    window.setCentralWidget(page)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
