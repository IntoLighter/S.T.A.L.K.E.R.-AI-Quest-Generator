from contextlib import ExitStack
from pathlib import Path

from loguru import logger
from pydantic import ValidationError
from PySide6.QtCore import QIODevice, QSaveFile

from app.config.preferences.main import PreferencesConfig
from app.config.preferences.sections.types import TextProvider


class PreferencesRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> tuple[PreferencesConfig, Path | None, str | None]:
        preferences, backup, details = self._read_with_backup()
        if backup is not None:
            self._write(self.path, preferences.model_dump_json(indent=2).encode())
            logger.warning("Recreated preferences and saved a backup to {}", backup)
        return preferences, backup, details

    def _read_with_backup(self) -> tuple[PreferencesConfig, Path | None, str | None]:
        try:
            data = self.path.read_bytes()
        except FileNotFoundError:
            return PreferencesConfig(), None, None

        try:
            return PreferencesConfig.model_validate_json(data), None, None
        except ValidationError as error:
            details = str(error)

        preferences = PreferencesConfig()
        backup = self.path.with_name(f"{self.path.name}.bak")
        suffix = 1
        while backup.exists(follow_symlinks=False):
            backup = self.path.with_name(f"{self.path.name}.{suffix}.bak")
            suffix += 1

        self._write(backup, data)
        return preferences, backup, details

    def save(self, preferences: PreferencesConfig) -> None:
        previous, _, _ = self._read_with_backup()
        previous_providers = previous.model.text_providers.values()

        updated = preferences.model_copy(deep=True)
        providers = updated.model.text_providers

        with ExitStack() as rollback:
            for provider in providers.values():
                if provider.save_api_key():
                    rollback.callback(self._delete_api_key, provider)

            self._write(self.path, updated.model_dump_json(indent=2).encode())
            rollback.pop_all()

        preferences.model.text_providers = providers

        active_key_ids = {provider.api_key_id for provider in providers.values()}
        for provider in previous_providers:
            if (
                provider.api_key_id is not None
                and provider.api_key_id not in active_key_ids
            ):
                self._delete_api_key(provider)

    @staticmethod
    def _write(path: Path, data: bytes) -> None:
        file = QSaveFile(str(path))

        if not file.open(QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(file.errorString())

        file.write(data)
        if not file.commit():
            raise OSError(file.errorString())

    @staticmethod
    def _delete_api_key(provider: TextProvider) -> None:
        try:
            provider.delete_api_key()
        except Exception as error:
            logger.warning(
                "Failed to delete API key {}: {}",
                provider.api_key_id,
                type(error).__name__,
            )
