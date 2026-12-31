from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QBoxLayout,
    QCheckBox,
    QFormLayout,
    QPlainTextEdit,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.config.constants.sections.ui import EditorSize


def get_layout_with_scroll(parent: QWidget) -> QVBoxLayout:
    main_layout = QVBoxLayout(parent)
    main_layout.setContentsMargins(0, 0, 0, 0)

    scroll = QScrollArea(widgetResizable=True)
    main_layout.addWidget(scroll)

    scroll_widget = QWidget()
    layout = QVBoxLayout(scroll_widget)
    scroll.setWidget(scroll_widget)

    return layout


def add_checkbox_row(
    layout: QBoxLayout | QFormLayout, text: str, *, checked: bool
) -> QCheckBox:
    checkbox = QCheckBox()
    checkbox.setChecked(checked)

    if isinstance(layout, QFormLayout):
        layout.addRow(text, checkbox)
    else:
        checkbox.setText(text)
        checkbox.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        layout.addWidget(
            checkbox,
            alignment=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignAbsolute,
        )

    return checkbox


def add_text_editor(layout: QBoxLayout, text: str, size: EditorSize) -> QPlainTextEdit:
    editor = QPlainTextEdit()
    editor.setPlainText(text)
    editor.setMinimumHeight(size.height)
    layout.addWidget(editor, size.stretch)
    return editor
