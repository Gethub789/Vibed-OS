#!/usr/bin/env python3
"""Vibed OS — Single-Window Glassy Settings App (Full)."""

import shutil
import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

AUTOTHEME_FLAG = Path.home() / ".config" / "vibed-autotheme"

ACCENTS = [
    ("Sky Glass", "56,189,248", "#38bdf8"),
    ("Indigo", "129,140,248", "#818cf8"),
    ("Violet", "192,132,252", "#c084fc"),
    ("Teal", "45,212,191", "#2dd4bf"),
    ("Rose", "251,113,133", "#fb7185"),
    ("Amber", "251,191,36", "#fbbf24"),
]


def run_cmd(args: list[str]) -> bool:
    if not shutil.which(args[0]):
        return False
    return subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def kwriteconfig(file: str, group: str, key: str, value: str) -> None:
    tool = shutil.which("kwriteconfig6") or shutil.which("kwriteconfig5")
    if tool:
        subprocess.run([tool, "--file", file, "--group", group, "--key", key, value], check=False)


def reconfigure_kwin() -> None:
    for qdbus in ("qdbus6", "qdbus"):
        if shutil.which(qdbus):
            subprocess.run([qdbus, "org.kde.KWin", "/KWin", "reconfigure"], check=False)
            return


class SettingsWindow(QMainWindow):
    def __init__(self, initial_page: str | None = None):
        super().__init__()
        self.setWindowTitle("Vibed Settings")
        self.resize(920, 610)
        self.setStyleSheet(
            """
            QMainWindow { background: #0b1120; color: #f1f5f9; font-family: Inter, sans-serif; }
            QListWidget {
                background: rgba(15, 23, 42, 230);
                border: 1px solid rgba(255,255,255,28);
                border-radius: 16px;
                padding: 6px;
                color: #e2e8f0;
                font-size: 13px;
            }
            QListWidget::item { padding: 9px 12px; border-radius: 10px; }
            QListWidget::item:selected { background: rgba(56,189,248,185); color: #0f172a; font-weight: 600; }
            QLineEdit {
                background: rgba(30,41,59,200);
                border: 1px solid rgba(255,255,255,34);
                border-radius: 12px;
                padding: 8px 12px;
                color: #f8fafc;
            }
            QPushButton {
                background: rgba(255,255,255,24);
                border: 1px solid rgba(255,255,255,38);
                border-radius: 12px;
                padding: 9px 14px;
                color: #f8fafc;
                font-weight: 500;
            }
            QPushButton:hover { background: rgba(56,189,248,140); color: #0f172a; }
            QLabel { color: #e2e8f0; }
            QCheckBox { color: #e2e8f0; padding: 4px; }
            """
        )

        root = QWidget()
        self.setCentralWidget(root)
        main = QHBoxLayout(root)
        main.setContentsMargins(16, 16, 16, 16)
        main.setSpacing(14)

        left = QVBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search settings…")
        self.search.textChanged.connect(self._filter_sidebar)
        left.addWidget(self.search)

        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(220)
        self.page_names = [
            "Appearance",
            "Liquid Glass",
            "Account",
            "Wi-Fi",
            "Bluetooth",
            "Network",
            "VPN",
            "Battery",
            "General",
            "Updates",
            "Storage",
            "Login Items",
            "Accessibility",
            "Control Center",
            "Desktop & Dock",
            "Displays & Power",
            "Wallpaper",
            "Screen Saver",
            "Notifications",
            "Sound",
            "Focus",
            "Screen Time",
            "Lock Screen",
            "Privacy & Security",
            "Users",
            "Keyboard",
            "Mouse",
            "Trackpad",
            "Printers",
            "Sharing",
            "Backup",
            "Date & Language",
            "Network & Sound",
            "Privacy & Backups",
            "Graphics (NVIDIA)",
            "About Vibed OS",
        ]
        self.sidebar.addItems(self.page_names)
        left.addWidget(self.sidebar, 1)
        main.addLayout(left)

        self.pages = QStackedWidget()
        main.addWidget(self.pages, 1)

        self._build_appearance()
        self._build_liquid_glass()
        self._build_shortcuts_page("Account", [("Accounts", ["systemsettings", "kcm_users"])])
        self._build_shortcuts_page("Wi-Fi", [("Wi-Fi", ["systemsettings", "kcm_networkmanagement"])])
        self._build_shortcuts_page("Bluetooth", [("Bluetooth", ["systemsettings", "kcm_bluetooth"])])
        self._build_shortcuts_page("Network", [("Network", ["systemsettings", "kcm_networkmanagement"])])
        self._build_shortcuts_page("VPN", [("VPN", ["systemsettings", "kcm_vpn"])])
        self._build_shortcuts_page("Battery", [("Power", ["systemsettings", "kcm_powerdevilprofilesconfig"])])
        self._build_shortcuts_page("General", [("Regional & General", ["systemsettings"])])
        self._build_shortcuts_page("Updates", [("Software Updates", ["plasma-discover", "--mode", "update"])])
        self._build_shortcuts_page("Storage", [("Storage", ["systemsettings", "kcm_kscreen"])])
        self._build_shortcuts_page("Login Items", [("Startup & Autostart", ["systemsettings", "kcm_autostart"])])
        self._build_shortcuts_page("Accessibility", [("Accessibility", ["systemsettings", "kcm_access"])])
        self._build_shortcuts_page("Control Center", [("Control Center", ["vibed-control-center"])])
        self._build_shortcuts_page("Desktop & Dock", [("Desktop & Dock", ["systemsettings", "kcm_panel"])])
        self._build_shortcuts_page("Wallpaper", [("Wallpaper", ["systemsettings", "kcm_desktop"])])
        self._build_shortcuts_page("Screen Saver", [("Screen Saver", ["systemsettings", "kcm_screenlocker"])])
        self._build_shortcuts_page("Notifications", [("Notifications", ["systemsettings", "kcm_notifications"])])
        self._build_shortcuts_page("Sound", [("Sound", ["systemsettings", "kcm_pulseaudio"])])
        self._build_shortcuts_page("Focus", [("Focus", ["systemsettings", "kcm_notifications"])])
        self._build_shortcuts_page("Screen Time", [("Screen Time", ["systemsettings"])])
        self._build_shortcuts_page("Lock Screen", [("Lock Screen", ["systemsettings", "kcm_screenlocker"])])
        self._build_shortcuts_page("Privacy & Security", [("Privacy & Security", ["systemsettings"])])
        self._build_shortcuts_page("Users", [("Users", ["systemsettings", "kcm_users"])])
        self._build_shortcuts_page("Keyboard", [("Keyboard", ["systemsettings", "kcm_keyboard"])])
        self._build_shortcuts_page("Mouse", [("Mouse", ["systemsettings", "kcm_mouse"])])
        self._build_shortcuts_page("Trackpad", [("Trackpad", ["systemsettings", "kcm_touchpad"])])
        self._build_shortcuts_page("Printers", [("Printers", ["systemsettings", "kcm_printer_manager"])])
        self._build_shortcuts_page("Sharing", [("Sharing", ["systemsettings", "kcm_krfb"])])
        self._build_shortcuts_page("Backup", [("Backup", ["btrfs-assistant"])])
        self._build_shortcuts_page("Date & Language", [("Date & Language", ["systemsettings", "kcm_clock"])])
        self._build_shortcuts_page(
            "Displays & Power",
            [
                ("Display Settings", ["systemsettings", "kcm_kscreen"]),
                ("Power & Battery", ["systemsettings", "kcm_powerdevilprofilesconfig"]),
                ("Touchpad & Gestures", ["systemsettings", "kcm_touchpad"]),
                ("Lock Screen", ["systemsettings", "kcm_screenlocker"]),
            ],
        )
        self._build_shortcuts_page(
            "Network & Sound",
            [
                ("Wi-Fi & Network", ["systemsettings", "kcm_networkmanagement"]),
                ("Bluetooth", ["systemsettings", "kcm_bluetooth"]),
                ("Sound (PipeWire)", ["systemsettings", "kcm_pulseaudio"]),
                ("Printers (CUPS)", ["systemsettings", "kcm_printer_manager"]),
            ],
        )
        self._build_shortcuts_page(
            "Privacy & Backups",
            [
                ("Password Manager (KeePassXC)", ["keepassxc"]),
                ("Btrfs Timeline Restore (Btrfs Assistant)", ["btrfs-assistant"]),
                ("KDE Connect (Phone)", ["kdeconnect-app"]),
                ("Screenshot & Recording (Spectacle)", ["spectacle"]),
            ],
        )
        self._build_nvidia()
        self._build_about()

        self.sidebar.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.sidebar.setCurrentRow(0)
        if initial_page:
            matches = [
                i for i, name in enumerate(self.page_names)
                if initial_page.lower() in name.lower()
            ]
            if matches:
                self.sidebar.setCurrentRow(matches[0])

    def _filter_sidebar(self, text: str):
        ql = text.strip().lower()
        for i in range(self.sidebar.count()):
            item = self.sidebar.item(i)
            item.setHidden(bool(ql and ql not in item.text().lower()))

    def _build_appearance(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.addWidget(QLabel("<h2>Appearance & Dynamic Wallpaper</h2>"))

        mode_box = QComboBox()
        mode_box.addItems([
            "Auto (Follow Time of Day)",
            "Dark (Vibed Glass Dark)",
            "Light (Vibed Glass Light)",
        ])
        l.addWidget(QLabel("Theme Mode:"))
        l.addWidget(mode_box)

        l.addWidget(QLabel("Accent Color:"))
        accent_row = QHBoxLayout()
        for name, rgb, hex_col in ACCENTS:
            b = QPushButton(name)
            b.setStyleSheet(f"border: 2px solid {hex_col}; border-radius: 10px; padding: 6px 10px;")
            b.clicked.connect(lambda _, r=rgb: kwriteconfig("kdeglobals", "General", "AccentColor", r))
            accent_row.addWidget(b)
        l.addLayout(accent_row)

        apply_btn = QPushButton("Apply Theme Mode")
        def apply_theme():
            AUTOTHEME_FLAG.parent.mkdir(parents=True, exist_ok=True)
            if mode_box.currentIndex() == 0:
                AUTOTHEME_FLAG.write_text("on\n", encoding="utf-8")
                run_cmd(["/usr/local/bin/vibed-autotheme"])
            elif mode_box.currentIndex() == 1:
                AUTOTHEME_FLAG.write_text("off\n", encoding="utf-8")
                run_cmd(["plasma-apply-colorscheme", "VibedGlassDark"])
                run_cmd(["plasma-apply-wallpaperimage", "/usr/share/wallpapers/VibedGlass/contents/images/dark.svg"])
            else:
                AUTOTHEME_FLAG.write_text("off\n", encoding="utf-8")
                run_cmd(["plasma-apply-colorscheme", "VibedGlassLight"])
                run_cmd(["plasma-apply-wallpaperimage", "/usr/share/wallpapers/VibedGlass/contents/images/light.svg"])
            QMessageBox.information(self, "Appearance", "Appearance updated.")
        apply_btn.clicked.connect(apply_theme)
        l.addWidget(apply_btn)
        l.addStretch()
        self.pages.addWidget(w)

    def _build_liquid_glass(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.addWidget(QLabel("<h2>Liquid Glass Shader</h2>"))
        l.addWidget(QLabel("Tunes real-time refraction, blur, tint, opacity, and accessibility fallbacks."))

        sliders = {}
        for key, label, default in [
            ("RefractionStrength", "Refraction Strength", 67),
            ("BlurAmount", "Frosted Blur", 65),
            ("TintAmount", "Tint Intensity", 12),
            ("Opacity", "Surface Opacity", 92),
            ("Bezel", "Bezel Width", 24),
            ("Thickness", "Glass Thickness", 40),
            ("Frost", "Frost Amount", 25),
            ("CornerRadius", "Corner Radius", 22),
        ]:
            l.addWidget(QLabel(label))
            s = QSlider(Qt.Orientation.Horizontal)
            s.setRange(0, 100 if key not in ("Bezel", "Thickness", "CornerRadius") else 80)
            s.setValue(default)
            sliders[key] = s
            l.addWidget(s)

        reduce_tx = QCheckBox("Reduce transparency (forces solid fallback)")
        reduce_motion = QCheckBox("Reduce motion (disables pointer specular & morphing)")
        l.addWidget(reduce_tx)
        l.addWidget(reduce_motion)

        row = QHBoxLayout()
        apply_btn = QPushButton("Apply to KWin")
        proto_btn = QPushButton("Launch Interactive Prototype")
        proto_btn.clicked.connect(lambda: subprocess.Popen(["/usr/local/bin/vibed-glass-proto"]))

        def apply_glass():
            for key, s in sliders.items():
                if key in ("Bezel", "Thickness", "CornerRadius"):
                    kwriteconfig("kwinrc", "Effect-liquidglass", key, str(s.value()))
                else:
                    kwriteconfig("kwinrc", "Effect-liquidglass", key, f"{s.value() / 100.0:.2f}")
            kwriteconfig("kwinrc", "Effect-liquidglass", "ReduceTransparency", str(reduce_tx.isChecked()).lower())
            kwriteconfig("kwinrc", "Effect-liquidglass", "ReduceMotion", str(reduce_motion.isChecked()).lower())
            reconfigure_kwin()
            QMessageBox.information(self, "Liquid Glass", "Shader settings applied and reloaded.")

        apply_btn.clicked.connect(apply_glass)
        row.addWidget(apply_btn)
        row.addWidget(proto_btn)
        l.addLayout(row)
        l.addStretch()
        self.pages.addWidget(w)

    def _build_shortcuts_page(self, title: str, entries: list[tuple[str, list[str]]]):
        w = QWidget()
        l = QVBoxLayout(w)
        l.addWidget(QLabel(f"<h2>{title}</h2>"))
        for label, cmd in entries:
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, c=cmd: subprocess.Popen(c))
            l.addWidget(btn)
        l.addStretch()
        self.pages.addWidget(w)

    def _build_nvidia(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.addWidget(QLabel("<h2>Graphics & NVIDIA Driver</h2>"))
        l.addWidget(QLabel(
            "Vibed OS ships Mesa open-source graphics out of the box and detects NVIDIA GPUs post-install.\n"
            "Under UEFI Secure Boot, installing nvidia-driver prompts for MOK enrollment on reboot."
        ))
        btn = QPushButton("Run NVIDIA Detection Check")
        btn.clicked.connect(lambda: subprocess.Popen(["/usr/local/bin/vibed-nvidia-offer"]))
        l.addWidget(btn)
        l.addStretch()
        self.pages.addWidget(w)

    def _build_about(self):
        w = QWidget()
        l = QVBoxLayout(w)
        l.addWidget(QLabel("<h2>Vibed OS 0.1.0 (Glass)</h2>"))
        l.addWidget(QLabel("<i>Built on vibes. Runs on Debian 13 (\"trixie\").</i>"))
        l.addWidget(QLabel("<b>Made by James with Vibes.</b>"))
        l.addWidget(QLabel(
            "Desktop: KDE Plasma 6.3 (Wayland)\n"
            "Installer: Calamares 3.3.14 (Offline / LUKS / Btrfs)\n"
            "Browser: Firefox ESR  •  Mail: Thunderbird  •  Matrix: NeoChat\n"
            "Calls: VibeTime (Free Local P2P Codes + Optional Jitsi)\n"
            "Backup: Snapper + Btrfs Assistant"
        ))
        l.addStretch()
        self.pages.addWidget(w)


def main() -> int:
    app = QApplication(sys.argv)
    initial_page = None
    if "--page" in sys.argv:
        index = sys.argv.index("--page")
        if index + 1 < len(sys.argv):
            initial_page = sys.argv[index + 1]
    win = SettingsWindow(initial_page)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
