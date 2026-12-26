from PySide6.QtCore import QSignalBlocker, Slot
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from app.config.constants.main import constants_config
from app.config.preferences.sections.model import ModelConfig
from app.ui.utils.layout import get_layout_with_scroll
from app.ui.widgets.text_option import TextOptionEditor
from app.ui.windows.preferences.tabs.base import PreferencesTab
from app.ui.windows.preferences.tabs.model.loader import ModelsLoader
from app.ui.windows.preferences.tabs.model.provider import ProviderDialog
from app.utils.translation import err, ui


class ModelTab(PreferencesTab):
    def __init__(self, model_config: ModelConfig) -> None:
        super().__init__()
        self.model_config = model_config
        layout = get_layout_with_scroll(self)

        self.request_id = 0
        self.models_loader = ModelsLoader()
        self.models_loader.loaded.connect(self.on_models_loaded)

        text_group = QGroupBox(ui("Text"))
        form = QFormLayout(text_group)
        layout.addWidget(text_group)

        provider_row = QHBoxLayout()
        form.addRow(ui("Provider"), provider_row)

        self.provider_dropdown = QComboBox()
        self.provider_dropdown.setPlaceholderText(ui("No provider selected"))
        self.provider_dropdown.addItems(list(self.model_config.text_providers))
        self.provider_dropdown.setCurrentIndex(
            self.provider_dropdown.findText(
                self.model_config.selected_text_provider_name
            )
        )
        self.provider_dropdown.currentIndexChanged.connect(self.load_models)
        provider_row.addWidget(self.provider_dropdown, stretch=1)

        add_button = QPushButton(ui("Add"))
        add_button.clicked.connect(self.add_provider)
        provider_row.addWidget(add_button)

        self.remove_button = QPushButton(ui("Remove"))
        self.remove_button.clicked.connect(self.remove_provider)
        provider_row.addWidget(self.remove_button)

        model_row = QHBoxLayout()
        form.addRow(ui("Model"), model_row)

        self.model_dropdown = QComboBox()
        self.model_dropdown.setPlaceholderText(ui("Select a model"))
        self.model_dropdown.currentTextChanged.connect(self.select_model)
        model_row.addWidget(self.model_dropdown, stretch=1)

        self.refresh_button = QPushButton(ui("Refresh"))
        self.refresh_button.clicked.connect(self.load_models)
        model_row.addWidget(self.refresh_button)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        form.addRow("", self.status_label)

        images_group = QGroupBox(ui("Images"))
        images_layout = QVBoxLayout(images_group)
        layout.addWidget(images_group)

        self.icon_workflow_editor = TextOptionEditor(
            label=ui("Workflow"),
            option=self.model_config.icon_workflow,
            size=constants_config.ui.icon_workflow_editor_size,
        )
        images_layout.addWidget(self.icon_workflow_editor)

        self.load_models()

    @Slot()
    def add_provider(self) -> None:
        dialog = ProviderDialog(self, self.model_config.text_providers.keys())
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return

            name, provider = dialog.name, dialog.provider
        finally:
            dialog.deleteLater()

        self.model_config.text_providers[name] = provider

        with QSignalBlocker(self.provider_dropdown):
            self.provider_dropdown.addItem(name)
            self.provider_dropdown.setCurrentIndex(self.provider_dropdown.count() - 1)

        self.load_models()

    @Slot()
    def remove_provider(self) -> None:
        provider_name = self.model_config.selected_text_provider_name
        if provider_name not in self.model_config.text_providers:
            return

        del self.model_config.text_providers[provider_name]

        with QSignalBlocker(self.provider_dropdown):
            self.provider_dropdown.removeItem(self.provider_dropdown.currentIndex())

        self.load_models()

    @Slot()
    def load_models(self) -> None:
        self.request_id += 1
        self.model_config.selected_text_provider_name = (
            self.provider_dropdown.currentText()
        )

        provider = self.model_config.selected_text_provider
        with QSignalBlocker(self.model_dropdown):
            self.model_dropdown.clear()
        self.model_dropdown.setEnabled(False)
        self.remove_button.setEnabled(provider is not None)
        self.refresh_button.setEnabled(False)
        self.status_label.setVisible(provider is not None)

        if provider is not None:
            self.status_label.setText(ui("Loading models..."))
            self.models_loader.start(self.request_id, provider)

    @Slot(int, object)
    def on_models_loaded(self, request_id: int, models: list[str] | None) -> None:
        provider = self.model_config.selected_text_provider
        if request_id != self.request_id or provider is None:
            return

        status = ""
        if models is None:
            status = err("text_provider_models_unavailable")
        elif not models:
            status = ui("No models")

        self.status_label.setText(status)
        self.status_label.setVisible(bool(status))

        available_models = list(dict.fromkeys(models or []))
        if provider.model and provider.model not in available_models:
            available_models.insert(0, provider.model)

        with QSignalBlocker(self.model_dropdown):
            self.model_dropdown.addItems(available_models)
            self.model_dropdown.setCurrentIndex(
                self.model_dropdown.findText(provider.model)
            )
        self.model_dropdown.setEnabled(bool(available_models))
        self.refresh_button.setEnabled(True)

    @Slot(str)
    def select_model(self, model: str) -> None:
        provider = self.model_config.selected_text_provider
        if provider is not None:
            provider.model = model
