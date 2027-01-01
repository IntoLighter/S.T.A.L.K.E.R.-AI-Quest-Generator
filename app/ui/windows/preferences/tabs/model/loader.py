from functools import partial

from loguru import logger
from PySide6.QtCore import QObject, QThreadPool, Signal

from app.config.preferences.sections.types import TextProvider
from app.generation.engines.text.main import TextEngine


class ModelsLoader(QObject):
    loaded = Signal(int, object)

    def start(self, request_id: int, provider: TextProvider) -> None:
        QThreadPool.globalInstance().start(partial(self.run, request_id, provider))

    def run(self, request_id: int, provider: TextProvider) -> None:
        try:
            models = TextEngine.from_provider(provider).get_models()
        except Exception as error:
            logger.warning("Failed to initialize text engine: {}", type(error).__name__)
            models = None

        self.loaded.emit(request_id, models)
