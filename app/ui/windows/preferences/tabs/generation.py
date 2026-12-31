from PySide6.QtWidgets import QFormLayout, QGroupBox, QSpinBox, QVBoxLayout

from app.config.preferences.sections.generation import (
    MAX_VALIDATION_RETRIES,
    GenerationConfig,
)
from app.ui.utils.layout import add_checkbox_row
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.utils.translation import ui


class GenerationTab(PreferencesTab):
    def __init__(self, generation_config: GenerationConfig) -> None:
        super().__init__()
        self.generation_config = generation_config
        layout = QVBoxLayout(self)

        options = QGroupBox(ui("Options"))
        form = QFormLayout(options)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint)

        self.validation_retries_editor = QSpinBox()
        self.validation_retries_editor.setRange(0, MAX_VALIDATION_RETRIES)
        self.validation_retries_editor.setValue(generation_config.validation_retries)
        form.addRow(
            ui("Retries after validation failure"), self.validation_retries_editor
        )
        layout.addWidget(options)

        artifacts = QGroupBox(ui("Generated artifacts"))
        artifacts_layout = QFormLayout(artifacts)
        artifacts_layout.setFieldGrowthPolicy(
            QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint
        )

        self.should_generate_concept_editor = add_checkbox_row(
            artifacts_layout,
            ui("Generate concept"),
            checked=generation_config.should_generate_concept,
        )
        self.should_generate_metadata_editor = add_checkbox_row(
            artifacts_layout,
            ui("Generate metadata"),
            checked=generation_config.should_generate_metadata,
        )
        self.should_generate_icon_editor = add_checkbox_row(
            artifacts_layout,
            ui("Generate icon"),
            checked=generation_config.should_generate_icon,
        )
        self.should_generate_dialogs_editor = add_checkbox_row(
            artifacts_layout,
            ui("Generate dialogs"),
            checked=generation_config.should_generate_dialogs,
        )

        layout.addWidget(artifacts)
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
        generation.validation_retries = self.validation_retries_editor.value()
