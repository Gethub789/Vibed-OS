#!/usr/bin/env python3
"""Vibed OS — Spotlight-style Universal Search (Super+Space)."""

import ast
import configparser
import operator
import os
import shlex
import subprocess
import sys
import urllib.parse
import webbrowser
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def safe_calc(expr: str) -> str | None:
    try:
        node = ast.parse(expr, mode="eval").body
        def ev(n):
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
                return n.value
            if isinstance(n, ast.BinOp) and type(n.op) in OPS:
                return OPS[type(n.op)](ev(n.left), ev(n.right))
            if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
                return OPS[type(n.op)](ev(n.operand))
            raise ValueError("unsupported")
        val = ev(node)
        return f"= {val:g}"
    except Exception:
        return None


def load_apps() -> list[tuple[str, str]]:
    apps: dict[str, str] = {}
    dirs = [Path("/usr/share/applications"), Path.home() / ".local/share/applications"]
    for d in dirs:
        if not d.exists():
            continue
        for f in d.glob("*.desktop"):
            cp = configparser.ConfigParser(interpolation=None)
            try:
                cp.read(f, encoding="utf-8")
                if not cp.has_section("Desktop Entry"):
                    continue
                ent = cp["Desktop Entry"]
                if ent.get("NoDisplay", "false").lower() == "true":
                    continue
                name = ent.get("Name", "").strip()
                exec_cmd = ent.get("Exec", "").strip()
                if name and exec_cmd:
                    cleaned = " ".join(p for p in shlex.split(exec_cmd) if not p.startswith("%"))
                    apps[name] = cleaned
            except Exception:
                continue
    return sorted(apps.items(), key=lambda x: x[0].lower())


class Spotlight(QMainWindow):
    def __init__(self):
        super().__init__()
        self.apps = load_apps()
        self.setWindowTitle("Vibed Spotlight")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Popup
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(640, 420)

        card = QWidget(objectName="card")
        card.setStyleSheet(
            """
            QWidget#card {
                background: rgba(15, 23, 42, 224);
                border: 1px solid rgba(255, 255, 255, 65);
                border-radius: 26px;
                color: #f8fafc;
            }
            QLineEdit {
                background: transparent;
                border: none;
                border-bottom: 1px solid rgba(255, 255, 255, 36);
                color: #f8fafc;
                font-size: 20px;
                padding: 14px 16px;
            }
            QListWidget {
                background: transparent;
                border: none;
                color: #e2e8f0;
                font-size: 14px;
                padding: 6px;
            }
            QListWidget::item { padding: 9px 12px;             border-radius: 26px; }
            QListWidget::item:selected { background: rgba(56, 189, 248, 175); color: #0f172a; font-weight: 600; }
            """
        )
        self.setCentralWidget(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 6, 10, 10)

        self.query = QLineEdit()
        self.query.setPlaceholderText("Search apps, files, math, or web…")
        self.query.textChanged.connect(self._update_results)
        self.query.returnPressed.connect(self._launch_selected)
        layout.addWidget(self.query)

        self.results = QListWidget()
        self.results.itemActivated.connect(self._launch_selected)
        layout.addWidget(self.results, 1)

        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.center().x() - self.width() // 2, geo.top() + int(geo.height() * 0.18))

        QShortcut(QKeySequence("Escape"), self, activated=self.close)
        self._update_results("")
        self.query.setFocus()

    def _update_results(self, text: str):
        self.results.clear()
        q = text.strip()
        if q:
            calc = safe_calc(q)
            if calc:
                item = QListWidgetItem(f"Calculator: {q} {calc}")
                item.setData(Qt.ItemDataRole.UserRole, ("calc", calc[2:]))
                self.results.addItem(item)

        ql = q.lower()
        shown = 0
        for name, cmd in self.apps:
            if not ql or ql in name.lower():
                item = QListWidgetItem(f"App: {name}")
                item.setData(Qt.ItemDataRole.UserRole, ("cmd", cmd))
                self.results.addItem(item)
                shown += 1
                if shown >= 12:
                    break

        if q:
            # Local home file match (shallow, fast)
            home = Path.home()
            matches = 0
            for root_dir in (home / "Desktop", home / "Documents", home / "Downloads", home / "Pictures"):
                if not root_dir.exists():
                    continue
                for p in root_dir.iterdir():
                    if ql in p.name.lower():
                        item = QListWidgetItem(f"File: {p.name}  ({root_dir.name})")
                        item.setData(Qt.ItemDataRole.UserRole, ("open", str(p)))
                        self.results.addItem(item)
                        matches += 1
                        if matches >= 6:
                            break
            web_item = QListWidgetItem(f"Search web for \"{q}\"")
            web_item.setData(Qt.ItemDataRole.UserRole, ("web", q))
            self.results.addItem(web_item)

        if self.results.count() > 0:
            self.results.setCurrentRow(0)

    def _launch_selected(self):
        cur = self.results.currentItem()
        if not cur:
            return
        kind, payload = cur.data(Qt.ItemDataRole.UserRole)
        if kind == "cmd":
            subprocess.Popen(shlex.split(payload), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif kind == "open":
            subprocess.Popen(["xdg-open", payload], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif kind == "calc":
            QApplication.clipboard().setText(payload)
        elif kind == "web":
            webbrowser.open("https://duckduckgo.com/?q=" + urllib.parse.quote(payload))
        self.close()


def main() -> int:
    app = QApplication(sys.argv)
    win = Spotlight()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
