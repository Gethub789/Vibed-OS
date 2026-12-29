#!/usr/bin/env python3
"""Vibed OS menu for the top global menu bar."""

import json
import os
import shutil
import subprocess
import sys

from PyQt6.QtCore import QPoint
from PyQt6.QtGui import QIcon, QKeySequence
from PyQt6.QtWidgets import QApplication, QMenu


ICON_DIR = "/usr/share/icons/VibedIcons/scalable/actions"


def launch(command):
    executable = command[0]
    if shutil.which(executable):
        subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def run_shell(command):
    subprocess.Popen(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def menu_icon(icon_name):
    icon_path = os.path.join(ICON_DIR, f"{icon_name}.svg")
    if not os.path.isfile(icon_path):
        raise FileNotFoundError(f"Vibed menu icon not found: {icon_path}")
    return QIcon(icon_path)


def add_action(menu, label, icon_name, callback, shortcut=None):
    action = menu.addAction(label)
    action.setIcon(menu_icon(icon_name))
    if shortcut:
        action.setShortcut(QKeySequence(shortcut))
    action.triggered.connect(callback)
    return action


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

    add_action(
        menu,
        "About Vibed OS",
        "vibed-about",
        lambda: launch(["/usr/local/bin/vibed-settings", "--page", "About"]),
    )
    menu.addSeparator()
    add_action(
        menu,
        "Settings…",
        "vibed-settings-menu",
        lambda: launch(["systemsettings"]),
        "Ctrl+,",
    )
    add_action(
        menu,
        "App Store",
        "vibed-app-store",
        lambda: launch(["plasma-discover"]),
        "Ctrl+Shift+A",
    )
    add_action(
        menu,
        "Vibed System Profiler",
        "vibed-profiler",
        lambda: launch(["/usr/local/bin/vibed-system-profiler"]),
    )
    menu.addSeparator()
    add_action(
        menu,
        "Recent Items",
        "vibed-recent",
        lambda: launch(["dolphin", "recent:/"]),
    )
    add_action(
        menu,
        "Applications",
        "vibed-applications",
        lambda: launch(["vibed-launcher"]),
        "Ctrl+Space",
    )
    locations = menu.addMenu(menu_icon("vibed-locations"), "Locations")
    add_action(
        locations,
        "Downloads",
        "vibed-downloads",
        lambda: launch(["dolphin", os.path.expanduser("~/Downloads")]),
    )
    add_action(
        locations,
        "Documents",
        "vibed-documents",
        lambda: launch(["dolphin", os.path.expanduser("~/Documents")]),
    )
    add_action(
        menu,
        "Control Center",
        "vibed-control-center-menu",
        lambda: launch(["/usr/local/bin/vibed-control-center"]),
    )
    add_action(
        menu,
        "Widgets",
        "vibed-widgets-menu",
        lambda: launch(["/usr/local/bin/vibed-widgets"]),
    )
    menu.addSeparator()
    add_action(
        menu,
        "Force Quit…",
        "vibed-force-quit",
        lambda: launch(["plasma-systemmonitor", "--page-name", "processes"]),
        "Ctrl+Alt+Esc",
    )
    menu.addSeparator()
    power = menu.addMenu(menu_icon("vibed-power"), "Power")
    add_action(power, "Sleep", "vibed-sleep", lambda: run_shell("systemctl suspend"))
    add_action(
        power, "Restart…", "vibed-restart", lambda: run_shell("systemctl reboot")
    )
    add_action(
        power, "Shut Down…", "vibed-shutdown", lambda: run_shell("systemctl poweroff")
    )
    menu.addSeparator()
    add_action(
        menu,
        "Lock Screen",
        "vibed-lock",
        lambda: run_shell("loginctl lock-sessions"),
        "Ctrl+Alt+L",
    )
    add_action(
        menu,
        "Log Out…",
        "vibed-logout",
        lambda: run_shell(
            "qdbus6 org.kde.ksmserver /KSMServer "
            "org.kde.KSMServerInterface.logout 0 0 0"
        ),
    )

    menu.exec(QPoint(4, 28))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
