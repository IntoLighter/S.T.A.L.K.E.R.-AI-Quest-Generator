import signal
import sys
import traceback
import types
from pathlib import Path

from loguru import logger
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

# Running this file directly puts app/ on the import path instead of its parent.
if not __package__ and not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config.constants.main import constants_config
from app.config.preferences.main import PreferencesConfig
from app.config.preferences.repository import PreferencesRepository
from app.config.prompt_templates.repository import PromptTemplateRepository
from app.ui.theme import apply_theme
from app.ui.windows.exception.main import ExceptionDialog
from app.ui.windows.main.window import MainWindow
from app.ui.windows.preferences.recovery import PreferencesRecoveryDialog
from app.utils.logging import log_environment, log_unhandled_exception, setup_logging
from app.utils.translation import set_language


def exception_hook(
    exc_type: type[BaseException],
    exc_value: BaseException,
    exc_traceback: types.TracebackType | None,
) -> None:
    log_unhandled_exception(exc_type, exc_value, exc_traceback)
    stacktrace = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    dialog = ExceptionDialog(stacktrace=stacktrace, parent=QApplication.activeWindow())
    dialog.exec()


def on_app_stopped() -> None:
    logger.info("Application closed")


def create_preferences_config(repository: PreferencesRepository) -> PreferencesConfig:
    try:
        preferences_config, backup, details = repository.load()
    except OSError as error:
        logger.error("Failed to load preferences, falling back to defaults: {}", error)
        preferences_config = PreferencesConfig()
        backup = None
        details = str(error)

    apply_theme(preferences_config.general.interface_theme)
    set_language(preferences_config.general.interface_language)

    if details is not None:
        dialog = PreferencesRecoveryDialog(repository.path.parent, backup, details)
        dialog.exec()

    return preferences_config


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    sys.excepthook = exception_hook

    app = QApplication(sys.argv)
    app.setApplicationName(constants_config.app.name)
    app.setStyle("Fusion")
    font = app.font()
    font.setPointSize(10)
    app.setFont(font)

    setup_logging()
    log_environment()

    app.setWindowIcon(QIcon(constants_config.resources.icon_path))
    app.aboutToQuit.connect(on_app_stopped)

    preferences_repository = PreferencesRepository(
        constants_config.paths.preferences_path
    )
    preferences_config = create_preferences_config(preferences_repository)

    logger.debug("Config path: {}", constants_config.paths.config_path)
    logger.debug("Local data path: {}", constants_config.paths.local_data_path)
    logger.debug("Save path: {}", preferences_config.general.save_path)

    window = MainWindow(
        preferences_config=preferences_config,
        preferences_repository=preferences_repository,
        prompt_template_repository=PromptTemplateRepository(
            constants_config.paths.prompt_templates_path
        ),
    )
    window.show()

    logger.info("Application started")
    sys.exit(app.exec())
