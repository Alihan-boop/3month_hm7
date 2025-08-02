import sys
import sqlite3
from PyQt6.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout, QListWidget,
    QLineEdit, QTextEdit, QPushButton, QMessageBox
)

DB_NAME = "notes.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()


class NotesApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Менеджер Заметок")
        self.resize(800, 500)

        self.layout = QHBoxLayout(self)
        self.list_widget = QListWidget()
        self.layout.addWidget(self.list_widget, 2)

        self.right_layout = QVBoxLayout()
        self.title_input = QLineEdit()
        self.content_input = QTextEdit()
        self.add_btn = QPushButton("Добавить")
        self.save_btn = QPushButton("Сохранить")
        self.delete_btn = QPushButton("Удалить")

        self.right_layout.addWidget(self.title_input)
        self.right_layout.addWidget(self.content_input)
        self.right_layout.addWidget(self.add_btn)
        self.right_layout.addWidget(self.save_btn)
        self.right_layout.addWidget(self.delete_btn)
        self.layout.addLayout(self.right_layout, 3)

        self.load_notes()

        self.list_widget.currentRowChanged.connect(self.show_note)
        self.add_btn.clicked.connect(self.add_note)
        self.save_btn.clicked.connect(self.save_note)
        self.delete_btn.clicked.connect(self.delete_note)

    def load_notes(self):
        self.list_widget.clear()
        cursor.execute("SELECT id, title FROM notes ORDER BY created_at DESC")
        self.notes = cursor.fetchall()
        for _, title in self.notes:
            self.list_widget.addItem(title)

    def show_note(self, index):
        if index < 0 or index >= len(self.notes):
            self.title_input.clear()
            self.content_input.clear()
            return
        note_id = self.notes[index][0]
        cursor.execute("SELECT title, content FROM notes WHERE id=?", (note_id,))
        note = cursor.fetchone()
        if note:
            self.title_input.setText(note[0])
            self.content_input.setPlainText(note[1] if note[1] else "")

    def add_note(self):
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()
        if not title:
            QMessageBox.warning(self, "Ошибка", "Заголовок не может быть пустым!")
            return
        cursor.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))
        conn.commit()

        new_id = cursor.lastrowid
        cursor.execute("SELECT id, title FROM notes WHERE id=?", (new_id,))
        note = cursor.fetchone()
        self.notes.insert(0, note)
        self.list_widget.insertItem(0, note[1])
        self.list_widget.setCurrentRow(0)

    def save_note(self):
        index = self.list_widget.currentRow()
        if index < 0 or index >= len(self.notes):
            return
        note_id = self.notes[index][0]
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()
        if not title:
            QMessageBox.warning(self, "Ошибка", "Заголовок не может быть пустым!")
            return

        cursor.execute("UPDATE notes SET title=?, content=? WHERE id=?", (title, content, note_id))
        conn.commit()

        self.notes[index] = (note_id, title)
        self.list_widget.item(index).setText(title)

    def delete_note(self):
        index = self.list_widget.currentRow()
        if index < 0 or index >= len(self.notes):
            return
        note_id = self.notes[index][0]
        reply = QMessageBox.question(self, "Удаление", "Удалить эту заметку?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            cursor.execute("DELETE FROM notes WHERE id=?", (note_id,))
            conn.commit()
            self.notes.pop(index)
            self.list_widget.takeItem(index)
            self.title_input.clear()
            self.content_input.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NotesApp()
    window.show()
    sys.exit(app.exec())