from PySide6.QtWidgets import QVBoxLayout

from app.config.constants.main import constants_config
from app.config.preferences.sections.types import TextOption
from app.ui.widgets.text_option import TextOptionEditor
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui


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
