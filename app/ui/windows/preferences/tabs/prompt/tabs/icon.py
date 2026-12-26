from PySide6.QtWidgets import QVBoxLayout

from app.config.constants.main import constants_config
from app.config.preferences.sections.types import TextOption
from app.ui.widgets.text_option import TextOptionEditor
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui


class IconTab(PreferencesTab):
    def __init__(self, icon_prompt: TextOption) -> None:
        super().__init__()
        self.main_layout = QVBoxLayout(self)

        self.editor = TextOptionEditor(
            label=ui("Icon"),
            option=icon_prompt,
            size=constants_config.ui.icon_prompt_editor_size,
        )
        self.main_layout.addWidget(self.editor)
