from PySide6.QtWidgets import QTabWidget

from app.config.preferences.sections.prompt import PromptConfig
from app.config.preferences.sections.types import Language
from app.ui.utils.layout import get_layout_with_scroll
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.ui.windows.preferences.tabs.prompt.tabs.concept import ConceptTab
from app.ui.windows.preferences.tabs.prompt.tabs.dialogs import DialogsTab
from app.ui.windows.preferences.tabs.prompt.tabs.icon import IconTab
from app.ui.windows.preferences.tabs.prompt.tabs.metadata import MetadataTab
from app.utils.translation import ui


class PromptTab(PreferencesTab):
    def __init__(self, prompt_config: PromptConfig, language: Language) -> None:
        super().__init__()
        self.main_layout = get_layout_with_scroll(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)

        self.concept_tab = ConceptTab(prompt_config.concept)
        self.concept_tab.editor.set_system_text(
            prompt_config.concept.system_for(language)
        )
        self.tab_widget.addTab(self.concept_tab, ui("Concept"))

        self.metadata_tab = MetadataTab(prompt_config.metadata, prompt_config.id)
        self.metadata_tab.metadata_editor.set_system_text(
            prompt_config.metadata.system_for(language)
        )
        self.tab_widget.addTab(self.metadata_tab, ui("Metadata"))

        self.icon_tab = IconTab(prompt_config.icon)
        self.tab_widget.addTab(self.icon_tab, ui("Icon"))

        self.dialogs_tab = DialogsTab(prompt_config.dialog_plan, prompt_config.dialog)
        self.dialogs_tab.plan_editor.set_system_text(
            prompt_config.dialog_plan.system_for(language)
        )
        self.dialogs_tab.dialog_editor.set_system_text(
            prompt_config.dialog.system_for(language)
        )
        self.tab_widget.addTab(self.dialogs_tab, ui("Dialogs"))
