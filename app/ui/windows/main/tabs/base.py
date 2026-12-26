from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from app.config.constants.sections.ui import EditorSize
from app.generation.workers.base import BaseWorker
from app.ui.utils.retranslate import RetranslateMixin


class GenerationTab(RetranslateMixin, QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.main_layout = QVBoxLayout(self)

    def bind_worker(self, worker: BaseWorker) -> None:
        pass

    def create_plain_text_editor(
        self, size: EditorSize
    ) -> tuple[QLabel, QPlainTextEdit]:
        label = QLabel()
        self.main_layout.addWidget(label)

        editor = QPlainTextEdit()
        editor.setReadOnly(True)
        editor.setMinimumHeight(size.height)
        self.main_layout.addWidget(editor, size.stretch)

        return label, editor

    def create_label_editor(self) -> tuple[QLabel, QLabel]:
        label = QLabel()
        self.main_layout.addWidget(label)

        editor = QLabel()
        self.main_layout.addWidget(editor)

        return label, editor

    @staticmethod
    def append_chunk(editor: QPlainTextEdit, chunk: str) -> None:
        user_cursor = editor.textCursor()
        scrollbar = editor.verticalScrollBar()
        scroll_position = scrollbar.value()
        at_bottom = scroll_position == scrollbar.maximum()

        end_cursor = QTextCursor(editor.document())
        end_cursor.movePosition(QTextCursor.MoveOperation.End)
        end_cursor.insertText(chunk)

        editor.setTextCursor(user_cursor)
        scrollbar.setValue(scrollbar.maximum() if at_bottom else scroll_position)

    def clear(self) -> None:
        pass
