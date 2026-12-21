from pathlib import Path

from PySide6.QtCore import QIODevice, QSaveFile

from config.preferences.main import PreferencesConfig


class PreferencesRepository:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> PreferencesConfig:
        if not self._path.exists():
            return PreferencesConfig()

        return PreferencesConfig.model_validate_json(
            self._path.read_text(encoding="utf-8")
        )

    def save(self, preferences: PreferencesConfig) -> None:
        data = preferences.model_dump_json(indent=2).encode("utf-8")
        file = QSaveFile(str(self._path))

        if not file.open(QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(file.errorString())

        if file.write(data) != len(data):
            message = file.errorString()
            file.cancelWriting()
            raise OSError(message)

        if not file.commit():
            raise OSError(file.errorString())
