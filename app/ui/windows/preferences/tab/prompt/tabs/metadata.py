from config.constants.main import constants_config
from config.preferences.sections.types import TextOption
from PySide6.QtWidgets import QVBoxLayout
from utils.translation import ui

from ui.widgets.text_option import TextOptionEditor
from ui.windows.preferences.tab.base import PreferencesTab


class MetadataTab(PreferencesTab):
    def __init__(self, metadata_prompt: TextOption, id_prompt: TextOption) -> None:
        super().__init__()
        self.main_layout = QVBoxLayout(self)

        self.metadata_editor = TextOptionEditor(
            label=ui("Metadata"),
            option=metadata_prompt,
            size=constants_config.ui.metadata_editor_size,
        )
        self.main_layout.addWidget(self.metadata_editor)

        self.id_editor = TextOptionEditor(
            label="ID",
            option=id_prompt,
            size=constants_config.ui.id_editor_size,
        )
        self.main_layout.addWidget(self.id_editor)
