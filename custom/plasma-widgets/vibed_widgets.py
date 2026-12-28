#!/usr/bin/env python3
"""Mac-style Vibed desktop widgets: time, weather, photos, news and devices."""

import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QLabel,
    QMainWindow,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


CARD = """
QWidget#card {
    background: rgba(22, 28, 43, 205);
    border: 1px solid rgba(255, 255, 255, 54);
    border-radius: 26px;
    color: #f8fafc;
}
QLabel { color: #f8fafc; }
"""


def fetch_json(url: str):
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "VibedOS/1.0"})
        with urllib.request.urlopen(request, timeout=3) as response:
            return json.load(response)
    except Exception:
        return None


class WidgetWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vibed Widgets")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(820, 620)

        root = QWidget(objectName="root")
        root.setStyleSheet("QWidget#root { background: rgba(5, 8, 22, 180); }")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 28, 28, 28)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border:none; background:transparent")
        host = QWidget()
        host.setStyleSheet("background:transparent")
        grid = QGridLayout(host)
        grid.setSpacing(16)
        grid.setContentsMargins(0, 0, 0, 0)

        grid.addWidget(self._time_card(), 0, 0)
        grid.addWidget(self._weather_card(), 0, 1)
        grid.addWidget(self._sun_card(), 0, 2)
        grid.addWidget(self._photo_card(), 1, 0, 1, 2)
        grid.addWidget(self._news_card(), 1, 2)
        grid.addWidget(self._battery_card(), 2, 0)
        grid.addWidget(self._devices_card(), 2, 1, 1, 2)

        scroll.setWidget(host)
        layout.addWidget(scroll)

    def card(self) -> QWidget:
        card = QWidget(objectName="card")
        card.setStyleSheet(CARD)
        card.setMinimumHeight(150)
        return card

    def _time_card(self) -> QWidget:
        card = self.card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 18)
        now = datetime.now()
        title = QLabel(now.strftime("%A").upper())
        title.setStyleSheet("font-size:12px; letter-spacing:2px; color:#a9d8ff")
        time = QLabel(now.strftime("%-I:%M"))
        time.setStyleSheet("font-size:48px; font-weight:700")
        date = QLabel(now.strftime("%B %-d"))
        date.setStyleSheet("font-size:16px")
        layout.addWidget(title)
        layout.addWidget(time)
        layout.addWidget(date)
        return card

    def _weather_card(self) -> QWidget:
        card = self.card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 18)
        data = fetch_json("https://wttr.in/?format=j1")
        if data:
            current = data["current_condition"][0]
            temp = current["temp_C"]
            desc = current["weatherDesc"][0]["value"]
        else:
            temp, desc = "--", "Weather unavailable"
        layout.addWidget(QLabel("WEATHER"))
        temp_label = QLabel(f"{temp}°")
        temp_label.setStyleSheet("font-size:42px; font-weight:700")
        layout.addWidget(temp_label)
        layout.addWidget(QLabel(desc))
        return card

    def _sun_card(self) -> QWidget:
        card = self.card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 18)
        sunrise = sunset = "Unavailable"
        data = fetch_json("https://wttr.in/?format=j1")
        if data:
            astronomy = data.get("weather", [{}])[0].get("astronomy", [{}])[0]
            sunrise = astronomy.get("sunrise", "Unavailable")
            sunset = astronomy.get("sunset", "Unavailable")
        layout.addWidget(QLabel("SUNRISE / SUNSET"))
        layout.addWidget(QLabel(f"☀  {sunrise}"))
        layout.addWidget(QLabel(f"◡  {sunset}"))
        return card

    def _photo_card(self) -> QWidget:
        card = self.card()
        card.setMinimumHeight(230)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        photo = QLabel()
        photo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        for folder in (Path.home() / "Pictures", Path("/usr/share/backgrounds")):
            if folder.exists():
                images = [p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
                if images:
                    pixmap = QPixmap(str(images[0]))
                    if not pixmap.isNull():
                        photo.setPixmap(pixmap.scaled(380, 210, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation))
                        break
        if photo.pixmap().isNull():
            photo.setText("Photos")
            photo.setStyleSheet("font-size:22px")
        layout.addWidget(photo)
        return card

    def _news_card(self) -> QWidget:
        card = self.card()
        card.setMinimumHeight(230)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.addWidget(QLabel("TOP STORIES"))
        headlines = []
        try:
            request = urllib.request.Request("https://feeds.bbci.co.uk/news/rss.xml", headers={"User-Agent": "VibedOS/1.0"})
            with urllib.request.urlopen(request, timeout=3) as response:
                root = ET.fromstring(response.read())
                headlines = [item.findtext("title", "") for item in root.findall(".//item")[:4]]
        except Exception:
            headlines = ["News feed unavailable"]
        for headline in headlines:
            label = QLabel(headline)
            label.setWordWrap(True)
            layout.addWidget(label)
        return card

    def _battery_card(self) -> QWidget:
        card = self.card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.addWidget(QLabel("CONNECTED POWER"))
        found = False
        supply = Path("/sys/class/power_supply")
        if supply.exists():
            for device in supply.iterdir():
                capacity = device / "capacity"
                if capacity.exists():
                    found = True
                    layout.addWidget(QLabel(f"{device.name}: {capacity.read_text().strip()}%"))
        if not found:
            layout.addWidget(QLabel("No battery device reported"))
        return card

    def _devices_card(self) -> QWidget:
        card = self.card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.addWidget(QLabel("CONNECTED DEVICES"))
        devices = []
        usb = Path("/sys/bus/usb/devices")
        if usb.exists():
            for entry in usb.iterdir():
                product = entry / "product"
                if product.exists():
                    name = product.read_text(errors="ignore").strip()
                    if name:
                        devices.append(name)
        if devices:
            for name in devices[:5]:
                layout.addWidget(QLabel(name))
        else:
            layout.addWidget(QLabel("No USB devices reported"))
        return card


def main() -> int:
    app = QApplication(sys.argv)
    window = WidgetWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
