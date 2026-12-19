from collections.abc import Collection

from config.preferences.sections.types import TextProvider
from pydantic import ValidationError
from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QStyle,
    QWidget,
)
from utils.translation import err, ui

from ui.windows.preferences.tab.model.loader import ModelsLoader


class ProviderDialog(QDialog):
    def __init__(self, parent: QWidget, existing_names: Collection[str]) -> None:
        super().__init__(parent)
        self.existing_names = existing_names
        self.request_id = 0
        self.models_loader = ModelsLoader()
        self.models_loader.loaded.connect(self.on_connection_checked)
        self.setWindowTitle(ui("New provider"))
        form = QFormLayout(self)

        self.name_edit = QLineEdit()
        form.addRow(ui("Provider name"), self.name_edit)

        self.url_edit = QLineEdit()
        self.url_edit.setPlaceholderText("https://api.example.com/v1")
        url_width = self.url_edit.fontMetrics().horizontalAdvance(
            self.url_edit.placeholderText()
        )
        self.url_edit.setMinimumWidth(url_width + 5)
        form.addRow(ui("OpenAI-compatible API URL"), self.url_edit)

        self.key_edit = QLineEdit(echoMode=QLineEdit.EchoMode.Password)
        form.addRow(ui("API key (optional)"), self.key_edit)

        connection_row = QHBoxLayout()
        form.addRow(connection_row)

        self.check_button = QPushButton(ui("Test connection"))
        self.check_button.setAutoDefault(False)
        self.check_button.clicked.connect(self.check_connection)
        connection_row.addWidget(
            self.check_button, alignment=Qt.AlignmentFlag.AlignLeft
        )

        self.status_icon = QLabel()
        icon_size = self.style().pixelMetric(QStyle.PixelMetric.PM_SmallIconSize)
        self.status_icon.setFixedWidth(icon_size)
        connection_row.addWidget(self.status_icon)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        status_font = self.status_label.fontMetrics()
        status_width = max(
            status_font.horizontalAdvance(err("text_provider_connection_failed")),
            status_font.horizontalAdvance(err("text_provider_url_invalid")),
        )
        self.status_label.setMinimumWidth(status_width + 5)
        connection_row.addWidget(self.status_label, stretch=1)

        buttons = QDialogButtonBox()
        buttons.addButton(ui("OK"), QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton(ui("Cancel"), QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def accept(self) -> None:
        self.reset_connection_status()

        name = self.name_edit.text().strip()
        if not name:
            self.show_error(err("text_provider_name_required"))
            return
        if name in self.existing_names:
            self.show_error(err("text_provider_name_duplicate"))
            return

        provider = self.entered_provider
        if provider is None:
            self.show_error(err("text_provider_url_invalid"))
            return

        self.name = name
        self.provider = provider
        super().accept()

    @property
    def entered_provider(self) -> TextProvider | None:
        try:
            return TextProvider.model_validate(
                {
                    "base_url": self.url_edit.text().strip(),
                    "api_key": self.key_edit.text().strip(),
                }
            )
        except ValidationError:
            return None

    @Slot()
    def check_connection(self) -> None:
        provider = self.entered_provider
        if provider is None:
            self.show_error(err("text_provider_url_invalid"))
            return

        self.request_id += 1
        self.check_button.setEnabled(False)
        self.show_status(ui("Checking connection..."))
        self.models_loader.start(self.request_id, provider)

    @Slot(int, object)
    def on_connection_checked(self, request_id: int, models: list[str] | None) -> None:
        if request_id != self.request_id:
            return

        self.check_button.setEnabled(True)

        if models is None:
            self.show_error(err("text_provider_connection_failed"))
        else:
            self.show_status(
                ui("Connection successful"), QStyle.StandardPixmap.SP_DialogApplyButton
            )

    def reset_connection_status(self) -> None:
        self.request_id += 1
        self.check_button.setEnabled(True)
        self.show_status("")

    def show_error(self, message: str) -> None:
        self.show_status(message, QStyle.StandardPixmap.SP_MessageBoxWarning)

    def show_status(
        self, message: str, icon: QStyle.StandardPixmap | None = None
    ) -> None:
        if icon is None:
            self.status_icon.clear()
        else:
            pixmap = self.style().standardIcon(icon).pixmap(self.status_icon.width())
            self.status_icon.setPixmap(pixmap)

        self.status_label.setText(message)
