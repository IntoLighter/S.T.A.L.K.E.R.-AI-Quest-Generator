from loguru import logger
from PySide6.QtWidgets import (
    QMessageBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.config.preferences.main import PreferencesConfig
from app.config.preferences.repository import PreferencesRepository
from app.ui.dialog import AcceptCancelDialog
from app.ui.theme import apply_theme
from app.ui.utils.tabs import get_tabs
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.ui.windows.preferences.tabs.configurator import ConfiguratorTab
from app.ui.windows.preferences.tabs.general import GeneralTab
from app.ui.windows.preferences.tabs.generation import GenerationTab
from app.ui.windows.preferences.tabs.model.main import ModelTab
from app.ui.windows.preferences.tabs.prompt.main import PromptTab
from app.utils.translation import err, set_language, ui


class PreferencesDialog(AcceptCancelDialog):
    def __init__(
        self,
        parent: QWidget,
        preferences_config: PreferencesConfig,
        preferences_repository: PreferencesRepository,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(ui("Settings"))
        self.preferences_config = preferences_config
        self.draft = preferences_config.model_copy(deep=True)
        self.preferences_repository = preferences_repository
        logger.info("Window 'Settings' opened")

        self.main_layout = QVBoxLayout(self)
        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)

        self.general_tab = GeneralTab(self.draft.general)
        self.tab_widget.addTab(self.general_tab, ui("General"))

        self.generation_tab = GenerationTab(self.draft.generation)
        self.tab_widget.addTab(self.generation_tab, ui("Generation"))

        self.model_tab = ModelTab(self.draft.model)
        self.tab_widget.addTab(self.model_tab, ui("Models"))

        self.prompt_tab = PromptTab(
            self.draft.prompt, self.draft.general.generation_language
        )
        self.tab_widget.addTab(self.prompt_tab, ui("Prompts"))

        self.configurator_tab = ConfiguratorTab(self.draft.configurator)
        self.tab_widget.addTab(self.configurator_tab, ui("Configurator"))

        self.add_accept_cancel_buttons(self.main_layout, ui("OK"))

    def accept(self) -> None:
        previous_general = self.preferences_config.general

        for tab in get_tabs(self.tab_widget, PreferencesTab):
            tab.save()

        try:
            self.preferences_repository.save(self.draft)
        except OSError as error:
            logger.exception("Failed to save preferences")
            dialog = QMessageBox(
                QMessageBox.Icon.Warning,
                ui("Preferences file error"),
                err("preferences_write_failed"),
                parent=self,
                detailedText=str(error),
            )
            dialog.exec()
            dialog.deleteLater()
            return

        self.preferences_config.general = self.draft.general
        self.preferences_config.generation = self.draft.generation
        self.preferences_config.model = self.draft.model
        self.preferences_config.prompt = self.draft.prompt
        self.preferences_config.configurator = self.draft.configurator
        logger.info("Window 'Settings' accepted")
        super().accept()

        if self.draft.general.interface_theme != previous_general.interface_theme:
            apply_theme(self.draft.general.interface_theme)

        if self.draft.general.interface_language != previous_general.interface_language:
            set_language(self.draft.general.interface_language)

    def reject(self) -> None:
        logger.info("Window 'Settings' rejected")
        super().reject()
