from loguru import logger
from PySide6.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QWidget,
)

from app.config.constants.main import constants_config
from app.config.preferences.main import PreferencesConfig
from app.config.prompt_templates.repository import PromptTemplateRepository
from app.generation.entity import ConfiguratorParameters
from app.ui.dialog import BaseDialog
from app.ui.utils.layout import (
    add_checkbox_row,
    add_text_editor,
    get_layout_with_scroll,
)
from app.ui.utils.message import show_generation_start_error
from app.ui.widgets.prompt.main import PromptEditor
from app.utils.translation import err, ui


class ConfiguratorDialog(BaseDialog):
    def __init__(
        self,
        parent: QWidget,
        preferences_config: PreferencesConfig,
        prompt_template_repository: PromptTemplateRepository,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(ui("Configurator"))
        self.preferences_config = preferences_config
        logger.info("Window 'Configurator' created")

        layout = QVBoxLayout(self)
        content = QWidget()
        layout.addWidget(content, stretch=1)
        self.main_layout = get_layout_with_scroll(content)

        self.prompt_editor = PromptEditor(prompt_template_repository)
        self.main_layout.addWidget(self.prompt_editor)

        generation = self.preferences_config.generation
        configurator = self.preferences_config.configurator

        self.main_layout.addWidget(QLabel(ui("Concept")))
        self.should_generate_concept_editor = add_checkbox_row(
            self.main_layout,
            ui("Generate concept"),
            checked=generation.should_generate_concept,
        )
        self.concept_editor = add_text_editor(
            self.main_layout,
            configurator.concept,
            constants_config.ui.concept_editor_size,
        )

        self.main_layout.addWidget(QLabel(ui("Metadata")))
        self.should_generate_metadata_editor = add_checkbox_row(
            self.main_layout,
            ui("Generate metadata"),
            checked=generation.should_generate_metadata,
        )
        self.metadata_editor = add_text_editor(
            self.main_layout,
            configurator.metadata,
            constants_config.ui.metadata_editor_size,
        )

        self.main_layout.addWidget(QLabel(ui("Icon prompt")))
        self.should_generate_icon_editor = add_checkbox_row(
            self.main_layout,
            ui("Generate icon"),
            checked=generation.should_generate_icon,
        )
        self.icon_prompt_editor = add_text_editor(
            self.main_layout,
            configurator.icon_prompt,
            constants_config.ui.icon_prompt_editor_size,
        )

        self.should_generate_dialogs_editor = add_checkbox_row(
            self.main_layout,
            ui("Generate dialogs"),
            checked=generation.should_generate_dialogs,
        )

        self.add_close_buttons(layout, ui("Generate"))

    def accept(self) -> None:
        parameters = self.parameters

        if not (
            parameters.should_generate_concept
            or parameters.should_generate_metadata
            or parameters.should_generate_icon
            or parameters.should_generate_dialogs
        ):
            show_generation_start_error(self, err("generation_empty"))
            return

        if (
            parameters.should_generate_metadata
            and not parameters.metadata
            and not (parameters.should_generate_concept or parameters.concept)
        ):
            show_generation_start_error(self, err("metadata_without_concept"))
            return

        if (
            parameters.should_generate_icon
            and not parameters.icon_prompt
            and not (parameters.should_generate_concept or parameters.concept)
        ):
            show_generation_start_error(self, err("icon_prompt_without_concept"))
            return

        if parameters.should_generate_dialogs and not (
            parameters.should_generate_concept
            or parameters.concept
            or parameters.prompt
        ):
            show_generation_start_error(self, err("dialogs_without_context"))
            return

        if (
            parameters.requires_text_model
            and not self.preferences_config.model.selected_text_model
        ):
            show_generation_start_error(self, err("generation_text_model_not_set"))
            return

        logger.info("Window 'Configurator' accepted")
        super().accept()

    @property
    def parameters(self) -> ConfiguratorParameters:
        return ConfiguratorParameters(
            should_generate_concept=self.should_generate_concept_editor.isChecked(),
            should_generate_metadata=self.should_generate_metadata_editor.isChecked(),
            should_generate_icon=self.should_generate_icon_editor.isChecked(),
            should_generate_dialogs=self.should_generate_dialogs_editor.isChecked(),
            prompt=self.prompt_editor.prompt,
            concept=self.concept_editor.toPlainText().strip(),
            metadata=self.metadata_editor.toPlainText().strip(),
            icon_prompt=self.icon_prompt_editor.toPlainText().strip(),
        )

    def reject(self) -> None:
        logger.info("Window 'Configurator' rejected")
        super().reject()
