#!/usr/bin/env python3
"""Vibed OS menu for the top global menu bar."""

import json
import os
import shutil
import subprocess
import sys

from PyQt6.QtCore import QPoint
from PyQt6.QtWidgets import QApplication, QMenu


def launch(command):
    executable = command[0]
    if shutil.which(executable):
        subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_shell(command):
    subprocess.Popen(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    app = QApplication(sys.argv)
    menu = QMenu()
    menu.setTitle("Vibed")
    with open("/usr/share/vibed/theme/vibed-theme.json", encoding="utf-8") as theme_file:
        menu_theme = json.load(theme_file)["menuBar"]
    menu.setStyleSheet(f"""
        QMenu {{
            background: rgba(20, 24, 34, 236);
            color: #fafafa;
            border: 1px solid rgba(255,255,255,45);
            border-radius: {menu_theme["menuRadius"]}px;
            padding: 8px;
            min-width: 280px;
        }}
        QMenu::item {{ padding: 8px 24px 8px 18px; border-radius: 8px; }}
        QMenu::item:selected {{ background: {menu_theme["menuHoverAccent"]}; }}
        QMenu::separator {{ height: 1px; background: rgba(255,255,255,35); margin: 5px 8px; }}
    """)

    menu.addAction("About Vibed OS").triggered.connect(
        lambda: launch(["/usr/local/bin/vibed-settings", "--page", "About"])
    )
    menu.addSeparator()
    menu.addAction("Settings…").triggered.connect(
        lambda: launch(["systemsettings"])
    )
    menu.addAction("App Store").triggered.connect(
        lambda: launch(["plasma-discover"])
    )
    menu.addAction("Vibed System Profiler").triggered.connect(
        lambda: launch(["/usr/local/bin/vibed-system-profiler"])
    )
    menu.addSeparator()
    menu.addAction("Recent Items").triggered.connect(
        lambda: launch(["dolphin", "recent:/"])
    )
    menu.addAction("Applications").triggered.connect(
        lambda: launch(["vibed-launcher"])
    )
    menu.addAction("Downloads").triggered.connect(
        lambda: launch(["dolphin", os.path.expanduser("~/Downloads")])
    )
    menu.addAction("Documents").triggered.connect(
        lambda: launch(["dolphin", os.path.expanduser("~/Documents")])
    )
    menu.addAction("Control Center").triggered.connect(
        lambda: launch(["/usr/local/bin/vibed-control-center"])
    )
    menu.addAction("Widgets").triggered.connect(
        lambda: launch(["/usr/local/bin/vibed-widgets"])
    )
    menu.addSeparator()
    menu.addAction("Force Quit…").triggered.connect(
        lambda: launch(["plasma-systemmonitor", "--page-name", "processes"])
    )
    menu.addSeparator()
    menu.addAction("Sleep").triggered.connect(lambda: run_shell("systemctl suspend"))
    menu.addAction("Restart…").triggered.connect(lambda: run_shell("systemctl reboot"))
    menu.addAction("Shut Down…").triggered.connect(lambda: run_shell("systemctl poweroff"))
    menu.addSeparator()
    menu.addAction("Lock Screen").triggered.connect(
        lambda: run_shell("loginctl lock-sessions")
    )
    menu.addAction("Log Out…").triggered.connect(
        lambda: run_shell("qdbus6 org.kde.ksmserver /KSMServer org.kde.KSMServerInterface.logout 0 0 0")
    )

    menu.exec(QPoint(4, 28))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
