from contextlib import ExitStack
from pathlib import Path

from loguru import logger
from PySide6.QtCore import QIODevice, QSaveFile

from config.preferences.main import PreferencesConfig
from config.preferences.sections.types import TextProvider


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
        try:
            previous_providers = list(self.load().model.text_providers.values())
        except (OSError, ValueError):
            previous_providers = []

        updated = preferences.model_copy(deep=True)
        providers = updated.model.text_providers

        with ExitStack() as rollback:
            for provider in providers.values():
                if provider.save_api_key():
                    rollback.callback(self._delete_api_key, provider)

            self._write(updated)
            rollback.pop_all()

        preferences.model.text_providers = providers

        active_key_ids = {provider.api_key_id for provider in providers.values()}
        for provider in previous_providers:
            if (
                provider.api_key_id is not None
                and provider.api_key_id not in active_key_ids
            ):
                self._delete_api_key(provider)

    def _write(self, preferences: PreferencesConfig) -> None:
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
