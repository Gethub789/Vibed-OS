#!/usr/bin/env python3
"""Vibed Notes & Reminders — clean glassy two-pane notes and checkable reminders app."""

import json
import sys
import time
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

DATA_DIR = Path.home() / ".local" / "share" / "vibed-notes"
NOTES_FILE = DATA_DIR / "notes.json"
REM_FILE = DATA_DIR / "reminders.json"


class VibedNotesWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vibed Notes & Reminders")
        self.resize(840, 560)
        self.setStyleSheet(
            """
            QMainWindow { background: #0f172a; color: #f1f5f9; }
            QListWidget, QTextEdit, QLineEdit {
                background: rgba(30, 41, 59, 190);
                border: 1px solid rgba(255,255,255,32);
                border-radius: 12px;
                color: #f1f5f9;
                padding: 8px;
            }
            QPushButton {
                background: rgba(56, 189, 248, 190);
                color: #0f172a;
                font-weight: 600;
                border-radius: 10px;
                padding: 7px 14px;
                border: none;
            }
            QPushButton:hover { background: #7dd3fc; }
            QTabWidget::pane { border: none; }
            QCheckBox { color: #f1f5f9; font-size: 14px; padding: 6px; }
            """
        )
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.notes = self._load(NOTES_FILE, [{"id": "1", "title": "Welcome to Vibed Notes", "body": "Jot down ideas, snippets, or plans.\nEverything saves locally."}])
        self.reminders = self._load(REM_FILE, [{"text": "Explore Vibed Settings & Liquid Glass", "done": False}])

        tabs = QTabWidget()
        self.setCentralWidget(tabs)
        tabs.addTab(self._build_notes_tab(), "Notes")
        tabs.addTab(self._build_reminders_tab(), "Reminders")

    def _load(self, path: Path, fallback):
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                return fallback
        return fallback

    def _save(self, path: Path, data):
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _build_notes_tab(self) -> QWidget:
        w = QWidget()
        row = QHBoxLayout(w)
        left = QVBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search notes…")
        self.search.textChanged.connect(self._refresh_notes)
        self.note_list = QListWidget()
        self.note_list.currentRowChanged.connect(self._select_note)
        btn_row = QHBoxLayout()
        new_btn = QPushButton("+ New")
        new_btn.clicked.connect(self._new_note)
        del_btn = QPushButton("Delete")
        del_btn.clicked.connect(self._del_note)
        btn_row.addWidget(new_btn)
        btn_row.addWidget(del_btn)
        left.addWidget(self.search)
        left.addWidget(self.note_list, 1)
        left.addLayout(btn_row)
        row.addLayout(left, 1)

        right = QVBoxLayout()
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Note title")
        self.title_edit.textEdited.connect(self._save_current_note)
        self.body_edit = QTextEdit()
        self.body_edit.textChanged.connect(self._save_current_note)
        right.addWidget(self.title_edit)
        right.addWidget(self.body_edit, 1)
        row.addLayout(right, 2)

        self._active_idx = 0
        self._refresh_notes("")
        return w

    def _refresh_notes(self, q: str = ""):
        self.note_list.blockSignals(True)
        self.note_list.clear()
        ql = q.strip().lower()
        for i, n in enumerate(self.notes):
            if ql and ql not in n["title"].lower() and ql not in n["body"].lower():
                continue
            item = QListWidgetItem(n["title"] or "Untitled")
            item.setData(Qt.ItemDataRole.UserRole, i)
            self.note_list.addItem(item)
        self.note_list.blockSignals(False)
        if self.note_list.count() > 0:
            self.note_list.setCurrentRow(0)
            self._select_note(0)

    def _select_note(self, row_idx: int):
        item = self.note_list.item(row_idx)
        if not item:
            return
        idx = item.data(Qt.ItemDataRole.UserRole)
        self._active_idx = idx
        n = self.notes[idx]
        self.title_edit.blockSignals(True)
        self.body_edit.blockSignals(True)
        self.title_edit.setText(n["title"])
        self.body_edit.setPlainText(n["body"])
        self.title_edit.blockSignals(False)
        self.body_edit.blockSignals(False)

    def _save_current_note(self):
        if 0 <= self._active_idx < len(self.notes):
            self.notes[self._active_idx]["title"] = self.title_edit.text()
            self.notes[self._active_idx]["body"] = self.body_edit.toPlainText()
            self._save(NOTES_FILE, self.notes)
            cur = self.note_list.currentItem()
            if cur:
                cur.setText(self.title_edit.text() or "Untitled")

    def _new_note(self):
        self.notes.insert(0, {"id": str(time.time()), "title": "New Note", "body": ""})
        self._save(NOTES_FILE, self.notes)
        self._refresh_notes(self.search.text())

    def _del_note(self):
        if 0 <= self._active_idx < len(self.notes):
            self.notes.pop(self._active_idx)
            self._save(NOTES_FILE, self.notes)
            self._active_idx = 0
            self._refresh_notes(self.search.text())

    def _build_reminders_tab(self) -> QWidget:
        w = QWidget()
        v = QVBoxLayout(w)
        add_row = QHBoxLayout()
        self.rem_input = QLineEdit()
        self.rem_input.setPlaceholderText("Add a reminder and press Enter…")
        self.rem_input.returnPressed.connect(self._add_reminder)
        add_btn = QPushButton("Add")
        add_btn.clicked.connect(self._add_reminder)
        add_row.addWidget(self.rem_input, 1)
        add_row.addWidget(add_btn)
        v.addLayout(add_row)
        self.rem_box = QVBoxLayout()
        v.addLayout(self.rem_box)
        v.addStretch()
        self._render_reminders()
        return w

    def _render_reminders(self):
        while self.rem_box.count():
            child = self.rem_box.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        for i, r in enumerate(self.reminders):
            cb = QCheckBox(r["text"])
            cb.setChecked(r.get("done", False))
            cb.toggled.connect(lambda checked, idx=i: self._toggle_reminder(idx, checked))
            self.rem_box.addWidget(cb)

    def _add_reminder(self):
        text = self.rem_input.text().strip()
        if not text:
            return
        self.reminders.append({"text": text, "done": False})
        self.rem_input.clear()
        self._save(REM_FILE, self.reminders)
        self._render_reminders()

    def _toggle_reminder(self, idx: int, done: bool):
        self.reminders[idx]["done"] = done
        self._save(REM_FILE, self.reminders)


def main() -> int:
    app = QApplication(sys.argv)
    win = VibedNotesWindow()
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
