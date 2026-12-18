from config.preferences.main import PreferencesConfig
from PySide6.QtWidgets import QVBoxLayout
from utils.translation import ui

from ui.utils.layout import add_checkbox_row
from ui.windows.preferences.tab.base import PreferencesTab


class GenerationTab(PreferencesTab):
    def __init__(self, preferences_config: PreferencesConfig) -> None:
        super().__init__()
        self.preferences_config = preferences_config
        layout = QVBoxLayout(self)
        generation = self.preferences_config.generation

        self.should_generate_concept_editor = add_checkbox_row(
            layout,
            ui("Generate concept"),
            checked=generation.should_generate_concept,
        )
        self.should_generate_metadata_editor = add_checkbox_row(
            layout,
            ui("Generate metadata"),
            checked=generation.should_generate_metadata,
        )
        self.should_generate_icon_editor = add_checkbox_row(
            layout,
            ui("Generate icon"),
            checked=generation.should_generate_icon,
        )
        layout.addStretch()

    def save(self) -> None:
        generation = self.preferences_config.generation
        generation.should_generate_concept = (
            self.should_generate_concept_editor.isChecked()
        )
        generation.should_generate_metadata = (
            self.should_generate_metadata_editor.isChecked()
        )
        generation.should_generate_icon = self.should_generate_icon_editor.isChecked()
