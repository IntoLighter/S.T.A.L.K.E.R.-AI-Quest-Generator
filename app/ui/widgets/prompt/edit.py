from config.constants.main import constants_config
from config.prompt_templates.repository import (
    PromptTemplateError,
    PromptTemplateRepository,
)
from PySide6.QtWidgets import QLabel, QMessageBox, QVBoxLayout, QWidget
from utils.translation import err, ui

from ui.dialog import BaseDialog
from ui.utils.layout import add_text_editor


class PromptTemplateEditDialog(BaseDialog):
    def __init__(
        self, parent: QWidget, repository: PromptTemplateRepository, name: str
    ) -> None:
        prompt = repository.get(name)
        super().__init__(parent)
        self.repository = repository
        self.name = name
        self.setWindowTitle(ui("Edit template “{name}”").format(name=name))

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(ui("Prompt")))
        self.editor = add_text_editor(layout, prompt, constants_config.ui.editor_size)
        self.add_close_buttons(layout, ui("Save"))

    def accept(self) -> None:
        prompt = self.editor.toPlainText()
        if not prompt.strip():
            QMessageBox.warning(
                self, ui("Prompt templates"), err("prompt_template_text_required")
            )
            return

        try:
            self.repository.update(self.name, prompt)
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))
        else:
            super().accept()
