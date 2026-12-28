from PySide6.QtCore import Qt
from PySide6.QtWidgets import QBoxLayout, QDialog, QDialogButtonBox, QWidget

from app.config.constants.main import constants_config
from app.utils.translation import ui


class BaseDialog(QDialog):
    def __init__(self, parent: QWidget) -> None:
        super().__init__(parent)
        self.resize(*constants_config.ui.dialog_size)
        self.setWindowFlags(Qt.WindowType.Window)

    def add_close_buttons(self, layout: QBoxLayout, accept_text: str) -> None:
        buttons = QDialogButtonBox()
        accept = buttons.addButton(accept_text, QDialogButtonBox.ButtonRole.AcceptRole)
        accept.setObjectName("primaryDialogAction")
        buttons.addButton(ui("Cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
