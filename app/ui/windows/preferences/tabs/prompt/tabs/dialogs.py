from PySide6.QtWidgets import QVBoxLayout

from app.config.constants.main import constants_config
from app.config.preferences.sections.types import TextOption
from app.ui.widgets.text_option import TextOptionEditor
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui


class DialogsTab(PreferencesTab):
    def __init__(self, plan_prompt: TextOption, dialog_prompt: TextOption) -> None:
        super().__init__()
        self.main_layout = QVBoxLayout(self)
        size = constants_config.ui.metadata_editor_size

        self.plan_editor = TextOptionEditor(
            label=ui("Dialog plan"),
            option=plan_prompt,
            size=size,
        )
        self.main_layout.addWidget(self.plan_editor)

        self.dialog_editor = TextOptionEditor(
            label=ui("Dialog generation"),
            option=dialog_prompt,
            size=size,
        )
        self.main_layout.addWidget(self.dialog_editor)
