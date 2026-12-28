from PySide6.QtWidgets import QVBoxLayout

from app.config.preferences.sections.generation import GenerationConfig
from app.ui.utils.layout import add_checkbox_row
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui


class GenerationTab(PreferencesTab):
    def __init__(self, generation_config: GenerationConfig) -> None:
        super().__init__()
        self.generation_config = generation_config
        layout = QVBoxLayout(self)

        self.should_generate_concept_editor = add_checkbox_row(
            layout,
            ui("Generate concept"),
            checked=generation_config.should_generate_concept,
        )
        self.should_generate_metadata_editor = add_checkbox_row(
            layout,
            ui("Generate metadata"),
            checked=generation_config.should_generate_metadata,
        )
        self.should_generate_icon_editor = add_checkbox_row(
            layout,
            ui("Generate icon"),
            checked=generation_config.should_generate_icon,
        )
        self.should_generate_dialogs_editor = add_checkbox_row(
            layout,
            ui("Generate dialogs"),
            checked=generation_config.should_generate_dialogs,
        )
        layout.addStretch()

    def save(self) -> None:
        generation = self.generation_config
        generation.should_generate_concept = (
            self.should_generate_concept_editor.isChecked()
        )
        generation.should_generate_metadata = (
            self.should_generate_metadata_editor.isChecked()
        )
        generation.should_generate_icon = self.should_generate_icon_editor.isChecked()
        generation.should_generate_dialogs = (
            self.should_generate_dialogs_editor.isChecked()
        )
