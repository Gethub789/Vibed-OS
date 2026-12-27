#!/usr/bin/env python3
"""Vibed OS — Multi-Step First-Run Welcome Wizard."""

import shutil
import subprocess
import sys
from pathlib import Path

from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

MARKER = Path.home() / ".config" / "vibed-welcome-done"


def run_bg(args: list[str]) -> None:
    if shutil.which(args[0]):
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class WelcomeWizard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Welcome to Vibed OS")
        self.resize(680, 440)
        self.setStyleSheet(
            """
            QMainWindow { background: #0b1120; color: #f8fafc; font-family: Inter, sans-serif; }
            QLabel { color: #e2e8f0; }
            QPushButton {
                background: rgba(56,189,248,200);
                color: #0f172a;
                font-weight: 600;
                border-radius: 12px;
                padding: 9px 18px;
                border: none;
            }
            QPushButton#secondary { background: rgba(255,255,255,28); color: #f8fafc; }
            QPushButton:hover { background: #7dd3fc; }
            """
        )

        root = QWidget()
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(28, 24, 28, 24)

        self.stack = QStackedWidget()
        vbox.addWidget(self.stack, 1)

        # Page 1: Welcome
        p1 = QWidget()
        l1 = QVBoxLayout(p1)
        l1.addWidget(QLabel("<h1>Welcome to Vibed OS</h1>"))
        l1.addWidget(QLabel("<h3>Built on vibes. Runs on Debian 13.</h3>"))
        l1.addWidget(QLabel(
            "A calm, fluid, glassy desktop powered by KDE Plasma 6.3 on Wayland.\n\n"
            "• Press <b>Super + Space</b> for Spotlight search\n"
            "• Press <b>Super + W</b> or touch the top-left corner for Overview\n"
            "• Click <b>Control Center</b> in the top bar for instant toggles"
        ))
        l1.addStretch()
        self.stack.addWidget(p1)

        # Page 2: Choose Theme
        p2 = QWidget()
        l2 = QVBoxLayout(p2)
        l2.addWidget(QLabel("<h2>Pick Your Look</h2>"))
        l2.addWidget(QLabel("Switch anytime in Vibed Settings or Control Center."))
        r2 = QHBoxLayout()
        for label, args in [
            ("Dark Glass", ["plasma-apply-colorscheme", "VibedGlassDark"]),
            ("Light Glass", ["plasma-apply-colorscheme", "VibedGlassLight"]),
            ("Auto (Time of Day)", ["/usr/local/bin/vibed-autotheme"]),
        ]:
            b = QPushButton(label, objectName="secondary")
            b.clicked.connect(lambda _, a=args: run_bg(a))
            r2.addWidget(b)
        l2.addLayout(r2)
        l2.addStretch()
        self.stack.addWidget(p2)

        # Page 3: Apps & Hardware
        p3 = QWidget()
        l3 = QVBoxLayout(p3)
        l3.addWidget(QLabel("<h2>Ready to Explore</h2>"))
        l3.addWidget(QLabel(
            "Everything is pre-configured:\n"
            "• <b>VibeTime</b>: Free local P2P video calls with a 6-character code\n"
            "• <b>Thunderbird</b> (Mail/Calendar) & <b>NeoChat</b> (Matrix)\n"
            "• <b>Discover + Flathub</b> for extra apps like LocalSend\n"
            "• <b>Snapper + Btrfs Assistant</b> for timeline backups"
        ))
        r3 = QHBoxLayout()
        for label, cmd in [
            ("Open App Store", ["plasma-discover"]),
            ("Check NVIDIA GPU", ["/usr/local/bin/vibed-nvidia-offer"]),
            ("Open VibeTime", ["/usr/local/bin/vibetime"]),
        ]:
            b = QPushButton(label, objectName="secondary")
            b.clicked.connect(lambda _, c=cmd: run_bg(c))
            r3.addWidget(b)
        l3.addLayout(r3)
        self.dont_show = QCheckBox("Don't show this wizard again on login")
        self.dont_show.setChecked(True)
        l3.addWidget(self.dont_show)
        l3.addStretch()
        self.stack.addWidget(p3)

        # Navigation row
        nav = QHBoxLayout()
        self.back_btn = QPushButton("Back", objectName="secondary")
        self.back_btn.clicked.connect(self._prev)
        self.next_btn = QPushButton("Next")
        self.next_btn.clicked.connect(self._next)
        nav.addWidget(self.back_btn)
        nav.addStretch()
        nav.addWidget(self.next_btn)
        vbox.addLayout(nav)
        self._sync_nav()

    def _sync_nav(self):
        i = self.stack.currentIndex()
        self.back_btn.setEnabled(i > 0)
        self.next_btn.setText("Get Started" if i == self.stack.count() - 1 else "Next")

    def _prev(self):
        if self.stack.currentIndex() > 0:
            self.stack.setCurrentIndex(self.stack.currentIndex() - 1)
            self._sync_nav()

    def _next(self):
        if self.stack.currentIndex() < self.stack.count() - 1:
            self.stack.setCurrentIndex(self.stack.currentIndex() + 1)
            self._sync_nav()
        else:
            if self.dont_show.isChecked():
                MARKER.parent.mkdir(parents=True, exist_ok=True)
                MARKER.write_text("done\n", encoding="utf-8")
            self.close()


def main() -> int:
    if "--autostart" in sys.argv and MARKER.exists():
        return 0
    app = QApplication(sys.argv)
    win = WelcomeWizard()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
