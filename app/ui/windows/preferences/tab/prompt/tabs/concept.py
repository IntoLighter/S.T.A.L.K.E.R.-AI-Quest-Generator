from config.constants.main import constants_config
from config.preferences.sections.types import TextOption
from PySide6.QtWidgets import QVBoxLayout
from utils.translation import ui

from ui.widgets.text_option import TextOptionEditor
from ui.windows.preferences.tab.base import PreferencesTab


class ConceptTab(PreferencesTab):
    def __init__(self, concept_prompt: TextOption) -> None:
        super().__init__()
        self.main_layout = QVBoxLayout(self)

        self.editor = TextOptionEditor(
            label=ui("Concept"),
            option=concept_prompt,
            size=constants_config.ui.concept_editor_size,
        )
        self.main_layout.addWidget(self.editor)
