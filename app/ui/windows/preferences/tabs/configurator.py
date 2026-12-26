from PySide6.QtWidgets import QLabel

from app.config.constants.main import constants_config
from app.config.preferences.sections.configurator import ConfiguratorConfig
from app.ui.utils.layout import add_text_editor, get_layout_with_scroll
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui


class ConfiguratorTab(PreferencesTab):
    def __init__(self, configurator_config: ConfiguratorConfig) -> None:
        super().__init__()
        self.configurator_config = configurator_config
        self.main_layout = get_layout_with_scroll(self)

        self.main_layout.addWidget(QLabel(ui("Concept")))
        self.concept_editor = add_text_editor(
            self.main_layout,
            configurator_config.concept,
            constants_config.ui.concept_editor_size,
        )

        self.main_layout.addWidget(QLabel(ui("Metadata")))
        self.metadata_editor = add_text_editor(
            self.main_layout,
            configurator_config.metadata,
            constants_config.ui.metadata_editor_size,
        )

        self.main_layout.addWidget(QLabel(ui("Icon prompt")))
        self.icon_prompt_editor = add_text_editor(
            self.main_layout,
            configurator_config.icon_prompt,
            constants_config.ui.icon_prompt_editor_size,
        )

    def save(self) -> None:
        self.configurator_config.concept = self.concept_editor.toPlainText()
        self.configurator_config.metadata = self.metadata_editor.toPlainText()
        self.configurator_config.icon_prompt = self.icon_prompt_editor.toPlainText()
