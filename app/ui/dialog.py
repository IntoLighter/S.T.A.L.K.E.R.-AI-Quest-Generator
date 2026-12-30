from PySide6.QtCore import Qt
from PySide6.QtWidgets import QBoxLayout, QDialog, QDialogButtonBox, QWidget

from app.config.constants.main import constants_config
from app.utils.translation import ui


class BaseDialog(QDialog):
    def __init__(
        self,
        parent: QWidget,
        size: tuple[int, int] | None = constants_config.ui.dialog_size,
    ) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Window)

        if size is not None:
            self.resize(*size)


class CloseOnlyDialog(BaseDialog):
    def add_close_button(self, layout: QBoxLayout) -> None:
        buttons = QDialogButtonBox()
        buttons.addButton(ui("Close"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)


class AcceptCancelDialog(BaseDialog):
    def add_accept_cancel_buttons(self, layout: QBoxLayout, accept_text: str) -> None:
        buttons = QDialogButtonBox()
        accept = buttons.addButton(accept_text, QDialogButtonBox.ButtonRole.AcceptRole)
        accept.setObjectName("primaryDialogAction")
        buttons.addButton(ui("Cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
