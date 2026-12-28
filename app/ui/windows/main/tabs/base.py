from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from app.config.constants.main import constants_config
from app.config.constants.sections.ui import EditorSize
from app.generation.workers.base import BaseWorker
from app.ui.utils.layout import get_layout_with_scroll
from app.ui.utils.retranslate import RetranslateMixin


class GenerationTab(RetranslateMixin, QWidget):
    def __init__(self, *, scrollable: bool = False) -> None:
        super().__init__()
        if scrollable:
            self.main_layout = get_layout_with_scroll(self)
        else:
            self.main_layout = QVBoxLayout(self)

        spacing = constants_config.ui.generation_tab_spacing
        self.main_layout.setContentsMargins(0, spacing if scrollable else 0, 0, 0)
        self.main_layout.setSpacing(spacing)

    def bind_worker(self, worker: BaseWorker) -> None:
        pass

    @staticmethod
    def add_field_label(layout: QVBoxLayout) -> QLabel:
        label = QLabel()
        label.setContentsMargins(constants_config.ui.field_label_left_margin, 0, 0, 0)
        layout.addWidget(label)

        return label

    def create_plain_text_editor(
        self, size: EditorSize
    ) -> tuple[QLabel, QPlainTextEdit]:
        label = self.add_field_label(self.main_layout)

        editor = QPlainTextEdit()
        editor.setReadOnly(True)
        editor.setMinimumHeight(size.height)
        self.main_layout.addWidget(editor, size.stretch)

        return label, editor

    def create_image_preview(self, layout: QVBoxLayout, editor: QLabel) -> QLabel:
        label = self.add_field_label(layout)

        editor.setObjectName("imagePreview")
        editor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(editor, stretch=1)

        return label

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
