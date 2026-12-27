#!/usr/bin/env python3
"""Vibed OS — Expandable Desktop File Stacks (Downloads / Documents / Pictures)."""

import subprocess
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class StacksPopup(QMainWindow):
    def __init__(self, folder: Path):
        super().__init__()
        self.folder = folder
        self.setWindowTitle(f"Stack — {folder.name}")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Popup)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(360, 420)

        card = QWidget(objectName="card")
        card.setStyleSheet(
            """
            QWidget#card {
                background: rgba(15, 23, 42, 224);
                border: 1px solid rgba(255, 255, 255, 58);
                border-radius: 22px;
                color: #f8fafc;
            }
            QListWidget { background: transparent; border: none; color: #e2e8f0; font-size: 13px; }
            QListWidget::item { padding: 8px 10px; border-radius: 10px; }
            QListWidget::item:hover { background: rgba(56, 189, 248, 120); }
            QPushButton {
                background: rgba(255,255,255,28);
                border: 1px solid rgba(255,255,255,40);
                border-radius: 10px;
                color: #f8fafc;
                padding: 6px 12px;
            }
            """
        )
        self.setCentralWidget(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 14, 14, 14)

        hdr = QHBoxLayout()
        hdr.addWidget(QLabel(f"<b>{folder.name} Stack</b>"))
        hdr.addStretch()
        for label in ("Downloads", "Documents", "Pictures"):
            b = QPushButton(label[:4])
            b.clicked.connect(lambda _, n=label: self._load(Path.home() / n))
            hdr.addWidget(b)
        layout.addLayout(hdr)

        self.list_widget = QListWidget()
        self.list_widget.itemActivated.connect(self._open_item)
        layout.addWidget(self.list_widget, 1)

        open_dir = QPushButton("Open in Files")
        open_dir.clicked.connect(lambda: (subprocess.Popen(["xdg-open", str(self.folder)]), self.close()))
        layout.addWidget(open_dir)

        QShortcut(QKeySequence("Escape"), self, activated=self.close)
        self._load(folder)

    def _load(self, folder: Path):
        self.folder = folder
        self.list_widget.clear()
        if not folder.exists():
            return
        files = sorted(folder.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)[:40]
        for p in files:
            item = QListWidgetItem(p.name)
            item.setData(Qt.ItemDataRole.UserRole, str(p))
            self.list_widget.addItem(item)

    def _open_item(self, item: QListWidgetItem):
        path = item.data(Qt.ItemDataRole.UserRole)
        subprocess.Popen(["/usr/local/bin/vibed-preview", path])
        self.close()


def main() -> int:
    app = QApplication(sys.argv)
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads"
    win = StacksPopup(target)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
