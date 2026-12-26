from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QInputDialog,
    QListWidget,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.config.prompt_templates.repository import (
    PromptTemplateError,
    PromptTemplateRepository,
)
from app.ui.widgets.prompt.edit import PromptTemplateEditDialog
from app.utils.translation import ui


class PromptTemplatesManageDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        repository: PromptTemplateRepository,
    ) -> None:
        templates = repository.load()
        super().__init__(parent)
        self.repository = repository
        self.setWindowTitle(ui("Manage templates"))

        layout = QVBoxLayout(self)
        self.templates = QListWidget()
        self.templates.setSortingEnabled(True)
        self.templates.addItems(list(templates))
        layout.addWidget(self.templates)

        actions = QHBoxLayout()
        self.edit_button = QPushButton(ui("Edit"))
        self.edit_button.clicked.connect(self.edit_template)
        actions.addWidget(self.edit_button)
        self.rename_button = QPushButton(ui("Rename"))
        self.rename_button.clicked.connect(self.rename_template)
        actions.addWidget(self.rename_button)
        self.remove_button = QPushButton(ui("Delete"))
        self.remove_button.clicked.connect(self.remove_template)
        actions.addWidget(self.remove_button)
        actions.addStretch()
        layout.addLayout(actions)

        buttons = QDialogButtonBox()
        buttons.addButton(ui("Close"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.templates.currentItemChanged.connect(self.update_actions)
        self.update_actions()

    @Slot()
    def update_actions(self) -> None:
        has_selection = self.templates.currentItem() is not None
        self.edit_button.setEnabled(has_selection)
        self.rename_button.setEnabled(has_selection)
        self.remove_button.setEnabled(has_selection)

    @Slot()
    def edit_template(self) -> None:
        item = self.templates.currentItem()
        if item is None:
            return

        try:
            dialog = PromptTemplateEditDialog(self, self.repository, item.text())
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))
            return

        dialog.exec()
        dialog.deleteLater()

    @Slot()
    def rename_template(self) -> None:
        item = self.templates.currentItem()
        if item is None:
            return

        new_name, accepted = QInputDialog.getText(
            self, ui("Rename template"), ui("Name"), text=item.text()
        )
        if not accepted:
            return

        try:
            self.repository.rename(item.text(), new_name)
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))
        else:
            item.setText(new_name.strip())

    @Slot()
    def remove_template(self) -> None:
        item = self.templates.currentItem()
        if item is None:
            return

        answer = QMessageBox.question(
            self,
            ui("Delete template"),
            ui("Delete template “{name}”?").format(name=item.text()),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.repository.remove(item.text())
        except PromptTemplateError as error:
            QMessageBox.warning(self, ui("Prompt templates"), str(error))
        else:
            self.templates.takeItem(self.templates.row(item))
