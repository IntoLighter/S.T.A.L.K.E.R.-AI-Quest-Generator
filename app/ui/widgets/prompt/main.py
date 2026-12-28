from dataclasses import dataclass

from PySide6.QtCore import Slot
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMenu,
    QMessageBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.config.constants.main import constants_config
from app.config.prompt_templates.repository import (
    PromptTemplateError,
    PromptTemplateRepository,
)
from app.ui.utils.layout import add_text_editor
from app.ui.utils.retranslate import RetranslateMixin
from app.ui.widgets.prompt.manage import PromptTemplatesManageDialog
from app.utils.translation import ui


@dataclass
class PromptTemplate:
    name: str
    prompt: str


class PromptEditor(RetranslateMixin, QWidget):
    def __init__(self, repository: PromptTemplateRepository) -> None:
        super().__init__()
        self.repository = repository
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        header = QHBoxLayout()
        layout.addLayout(header)

        self.prompt_label = QLabel()
        self.prompt_label.setObjectName("promptLabel")
        header.addWidget(self.prompt_label, stretch=1)

        self.templates_button = QToolButton()
        self.templates_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.templates_button.setStyleSheet(
            "QToolButton::menu-indicator { width: 0px; image: none; }"
        )
        header.addWidget(self.templates_button)

        menu = QMenu(self.templates_button)
        menu.aboutToShow.connect(self.update_template_actions)
        self.load_template_action = menu.addAction("", self.load_template)
        self.save_template_action = menu.addAction("", self.save_template)
        self.update_template_action = menu.addAction("", self.update_template)
        menu.addSeparator()
        self.manage_templates_action = menu.addAction("", self.manage_templates)
        self.templates_button.setMenu(menu)

        self.prompt_editor = add_text_editor(
            layout, "", constants_config.ui.editor_size
        )
        self.setFocusProxy(self.prompt_editor)

        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.prompt_label.setText(ui("Prompt"))
        self.prompt_editor.setPlaceholderText(
            ui("Describe the quest you want to generate…")
        )
        templates_label = ui("Templates")
        self.templates_button.setText(f"{templates_label} ▼")
        self.load_template_action.setText(ui("Load template"))
        self.save_template_action.setText(ui("Save template"))
        self.update_template_action.setText(ui("Update template"))
        self.manage_templates_action.setText(ui("Manage templates"))

    @Slot()
    def update_template_actions(self) -> None:
        has_prompt = bool(self.prompt)

        try:
            has_templates = bool(self.repository.load())
        except PromptTemplateError:
            has_templates = False

        self.load_template_action.setEnabled(has_templates)
        self.save_template_action.setEnabled(has_prompt)
        self.update_template_action.setEnabled(has_prompt and has_templates)
        self.manage_templates_action.setEnabled(has_templates)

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

        if template.prompt != self.prompt_editor.toPlainText():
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
        dialog.deleteLater()

    @property
    def prompt(self) -> str:
        return self.prompt_editor.toPlainText().strip()

    @prompt.setter
    def prompt(self, value: str) -> None:
        self.prompt_editor.setPlainText(value)
