from pathlib import Path
from typing import override

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QMessageBox

from app.utils.translation import err, ui


class PreferencesRecoveryDialog(QMessageBox):
    def __init__(self, folder: Path, backup: Path | None, details: str) -> None:
        message = (
            err("preferences_recovered").format(backup=backup.name)
            if backup is not None
            else err("preferences_recovery_failed")
        )

        super().__init__(
            QMessageBox.Icon.Warning,
            ui("Preferences file error"),
            message,
            buttons=QMessageBox.StandardButton.Ok,
            detailedText=details,
        )
        self.folder = folder
        self.setOption(QMessageBox.Option.DontUseNativeDialog)
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.addButton(QMessageBox.StandardButton.Open).setText(ui("Open folder"))
        self.setDefaultButton(QMessageBox.StandardButton.Ok)
        self.setEscapeButton(QMessageBox.StandardButton.Ok)

    @override
    def done(self, result: int) -> None:
        if result == QMessageBox.StandardButton.Open.value:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.folder)))
            return

        super().done(result)
