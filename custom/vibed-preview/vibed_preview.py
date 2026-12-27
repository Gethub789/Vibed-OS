#!/usr/bin/env python3
"""Vibed Preview — lightweight macOS-style Spacebar Quick Preview helper for Dolphin."""

import mimetypes
import os
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QKeySequence, QPixmap, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)


def human_size(num: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if num < 1024:
            return f"{num:.0f} {unit}" if unit == "B" else f"{num:.1f} {unit}"
        num /= 1024
    return f"{num:.1f} TB"


class PreviewWindow(QMainWindow):
    def __init__(self, target: Path):
        super().__init__()
        self.target = target
        self.setWindowTitle(f"Preview — {target.name}")
        self.resize(860, 620)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setStyleSheet(
            """
            QMainWindow, QWidget#root {
                background: rgba(15, 23, 42, 235);
                color: #f1f5f9;
                border: 1px solid rgba(255, 255, 255, 50);
                border-radius: 18px;
            }
            QPushButton {
                background: rgba(255, 255, 255, 26);
                color: #f8fafc;
                border: 1px solid rgba(255, 255, 255, 45);
                border-radius: 10px;
                padding: 6px 14px;
            }
            QPushButton:hover { background: rgba(56, 189, 248, 120); }
            QPlainTextEdit {
                background: rgba(15, 23, 42, 160);
                color: #e2e8f0;
                border: none;
                font-family: "JetBrains Mono", monospace;
                font-size: 12px;
                padding: 12px;
            }
            """
        )

        root = QWidget(objectName="root")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(16, 12, 16, 14)
        layout.setSpacing(10)

        # Header bar
        header = QHBoxLayout()
        size_str = human_size(target.stat().st_size) if target.exists() and target.is_file() else ""
        title = QLabel(f"<b>{target.name}</b>  <span style='color:#94a3b8'>{size_str}</span>")
        title.setTextFormat(Qt.TextFormat.RichText)
        header.addWidget(title)
        header.addStretch()

        open_btn = QPushButton("Open")
        open_btn.clicked.connect(lambda: os.spawnlp(os.P_NOWAIT, "xdg-open", "xdg-open", str(target)))
        close_btn = QPushButton("Close (Space)")
        close_btn.clicked.connect(self.close)
        header.addWidget(open_btn)
        header.addWidget(close_btn)
        layout.addLayout(header)

        # Content area
        mime, _ = mimetypes.guess_type(str(target))
        mime = mime or ""

        if not target.exists():
            layout.addWidget(QLabel(f"File not found: {target}"))
        elif target.is_dir():
            items = sorted(p.name for p in target.iterdir())[:120]
            view = QPlainTextEdit()
            view.setReadOnly(True)
            view.setPlainText("\n".join(items) if items else "(Empty folder)")
            layout.addWidget(view, 1)
        elif mime.startswith("image/"):
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("border:none; background:transparent;")
            img_label = QLabel()
            img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            pix = QPixmap(str(target))
            if not pix.isNull():
                img_label.setPixmap(
                    pix.scaled(800, 520, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                )
            else:
                img_label.setText("Could not decode image.")
            scroll.setWidget(img_label)
            layout.addWidget(scroll, 1)
        elif mime == "application/pdf":
            try:
                from PyQt6.QtWebEngineWidgets import QWebEngineView
                web = QWebEngineView()
                web.load(QUrl.fromLocalFile(str(target.resolve())))
                layout.addWidget(web, 1)
            except Exception:
                lbl = QLabel("PDF preview requires PyQt6-WebEngine. Click Open to launch Okular.")
                lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(lbl, 1)
        elif mime.startswith("text/") or target.suffix.lower() in {
            ".md", ".py", ".sh", ".json", ".yaml", ".yml", ".toml", ".conf", ".cpp", ".h", ".qml", ".glsl", ".frag", ".vert", ".js", ".css", ".html", ".svg", ".txt", ".log", ".ini"
        }:
            view = QPlainTextEdit()
            view.setReadOnly(True)
            try:
                content = target.read_text(encoding="utf-8", errors="replace")[:200_000]
            except OSError as exc:
                content = f"Could not read file: {exc}"
            view.setPlainText(content)
            layout.addWidget(view, 1)
        else:
            info = QLabel(
                f"Type: {mime or 'Unknown'}\nPath: {target}\nSize: {size_str}\n\nClick 'Open' to launch default app."
            )
            info.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(info, 1)

        # Keyboard shortcuts to dismiss quickly
        for key in ("Space", "Escape", "Q"):
            QShortcut(QKeySequence(key), self, activated=self.close)


def main() -> int:
    app = QApplication(sys.argv)
    if len(sys.argv) < 2:
        print("Usage: vibed-preview <file-or-directory>", file=sys.stderr)
        return 1
    win = PreviewWindow(Path(sys.argv[1]))
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
