from dataclasses import dataclass

from config.constants.main import constants_config
from config.prompt_templates.repository import (
    PromptTemplateError,
    PromptTemplateRepository,
)
from PySide6.QtCore import Slot
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QToolButton,
    QVBoxLayout,
    QWidget,
)
from utils.translation import ui

from ui.utils.retranslate import RetranslateMixin
from ui.widgets.prompt.manage import PromptTemplatesManageDialog


@dataclass
class PromptTemplate:
    name: str
    prompt: str


class PromptEditor(RetranslateMixin, QWidget):
    def __init__(self, repository: PromptTemplateRepository) -> None:
        super().__init__()
        self.repository = repository
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.add_prompt_editor()
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.prompt_label.setText(ui("Prompt"))
        templates_label = ui("Templates")
        self.templates_button.setText(f"{templates_label} ▼")
        self.load_template_action.setText(ui("Load template"))
        self.save_template_action.setText(ui("Save template"))
        self.update_template_action.setText(ui("Update template"))
        self.manage_templates_action.setText(ui("Manage templates"))

    def add_prompt_editor(self) -> None:
        header = QHBoxLayout()
        self.main_layout.addLayout(header)

        self.prompt_label = QLabel()
        header.addWidget(self.prompt_label, stretch=1)

        self.add_templates_menu(header)

        self.prompt_editor = QPlainTextEdit()
        self.prompt_editor.setMinimumHeight(constants_config.ui.editor_size.height)
        self.main_layout.addWidget(
            self.prompt_editor, constants_config.ui.editor_size.stretch
        )
        self.prompt_editor.textChanged.connect(self.update_template_actions)
        self.update_template_actions()

    def add_templates_menu(self, header: QHBoxLayout) -> None:
        self.templates_button = QToolButton()
        self.templates_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.templates_button.setStyleSheet(
            "QToolButton::menu-indicator { width: 0px; image: none; }"
        )
        menu = QMenu(self.templates_button)
        self.load_template_action = menu.addAction("")
        self.load_template_action.triggered.connect(self.load_template)
        self.save_template_action = menu.addAction("")
        self.save_template_action.triggered.connect(self.save_template)
        self.update_template_action = menu.addAction("")
        self.update_template_action.triggered.connect(self.update_template)
        menu.addSeparator()
        self.manage_templates_action = menu.addAction("")
        self.manage_templates_action.triggered.connect(self.manage_templates)

        self.templates_button.setMenu(menu)
        header.addWidget(self.templates_button)

    @Slot()
    def update_template_actions(self) -> None:
        has_prompt = bool(self.prompt.strip())
        self.save_template_action.setEnabled(has_prompt)
        self.update_template_action.setEnabled(has_prompt)

    def choose_template(self, title: str) -> PromptTemplate | None:
        templates = self.repository.load()
        if not templates:
            QMessageBox.information(
                self, ui("Prompt templates"), ui("No saved templates.")
            )
            return None

        name, accepted = QInputDialog.getItem(
            self,
            title,
            ui("Name"),
            sorted(templates, key=str.casefold),
            editable=False,
        )
        return PromptTemplate(name=name, prompt=templates[name]) if accepted else None

    @Slot()
    def load_template(self) -> None:
        try:
            template = self.choose_template(ui("Load template"))
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))
            return

        if template is None:
            return

        if template.prompt != self.prompt:
            cursor = self.prompt_editor.textCursor()
            cursor.select(QTextCursor.SelectionType.Document)
            cursor.beginEditBlock()
            cursor.insertText(template.prompt)
            cursor.endEditBlock()
            self.prompt_editor.setTextCursor(cursor)

        self.prompt_editor.setFocus()

    @Slot()
    def save_template(self) -> None:
        name, accepted = QInputDialog.getText(self, ui("Save template"), ui("Name"))
        if accepted:
            try:
                self.repository.add(name, self.prompt)
            except PromptTemplateError as error:
                QMessageBox.warning(self, ui("Prompt templates"), str(error))

    @Slot()
    def update_template(self) -> None:
        try:
            template = self.choose_template(ui("Update template"))
            if template is not None:
                self.repository.update(template.name, self.prompt)
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))

    @Slot()
    def manage_templates(self) -> None:
        try:
            dialog = PromptTemplatesManageDialog(self, self.repository)
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))
            return

        dialog.exec()

    @property
    def prompt(self) -> str:
        return self.prompt_editor.toPlainText()

    @prompt.setter
    def prompt(self, value: str) -> None:
        self.prompt_editor.setPlainText(value)
