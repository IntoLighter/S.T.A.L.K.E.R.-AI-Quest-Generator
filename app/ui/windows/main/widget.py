from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.config.preferences.main import PreferencesConfig
from app.config.prompt_templates.repository import PromptTemplateRepository
from app.generation.engines.image.factory import create_image_engine
from app.generation.engines.text.factory import create_text_engine
from app.generation.engines.text.main import TextEngine
from app.generation.entities.configurator import ConfiguratorParameters
from app.generation.entities.metadata import QuestData
from app.generation.workers.base import BaseWorker
from app.generation.workers.configurator import ConfiguratorWorker
from app.generation.workers.normal import NormalWorker
from app.ui.utils.message import show_generation_start_error
from app.ui.utils.retranslate import RetranslateMixin
from app.ui.utils.tabs import get_tabs
from app.ui.widgets.prompt.main import PromptEditor
from app.ui.windows.exception.main import ExceptionDialog
from app.ui.windows.main.banner import WorkspaceBanner
from app.ui.windows.main.tabs.base import GenerationTab
from app.ui.windows.main.tabs.concept import ConceptTab
from app.ui.windows.main.tabs.dialogs.main import DialogsTab
from app.ui.windows.main.tabs.icon import IconTab
from app.ui.windows.main.tabs.metadata import MetadataTab
from app.utils.error import (
    ErrorInfo,
)
from app.utils.translation import err, ui


class MainWidget(RetranslateMixin, QWidget):
    status_update_signal = Signal(str)
    generation_started = Signal()
    generation_completed = Signal(object)  # Path | None

    def __init__(
        self,
        preferences_config: PreferencesConfig,
        prompt_template_repository: PromptTemplateRepository,
    ) -> None:
        super().__init__()
        self.preferences_config = preferences_config
        self.worker: BaseWorker | None = None
        self.saved_quest_path: Path | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)
        layout.addWidget(WorkspaceBanner())

        workspace = QHBoxLayout()
        workspace.setSpacing(14)
        layout.addLayout(workspace, stretch=1)

        brief = QFrame()
        brief.setObjectName("questBrief")
        brief_layout = QVBoxLayout(brief)
        brief_layout.setContentsMargins(14, 14, 14, 14)
        brief_layout.setSpacing(12)
        workspace.addWidget(brief, stretch=3)

        self.prompt_editor = PromptEditor(prompt_template_repository)
        brief_layout.addWidget(self.prompt_editor, stretch=1)

        self.generate_button = QPushButton()
        self.generate_button.setObjectName("generateQuest")
        self.generate_button.clicked.connect(self.on_generate_button_clicked)
        brief_layout.addWidget(self.generate_button)

        results = QFrame()
        results.setObjectName("questResults")
        results_layout = QVBoxLayout(results)
        results_layout.setContentsMargins(14, 17, 14, 14)
        results_layout.setSpacing(12)
        workspace.addWidget(results, stretch=8)

        self.results_heading = QLabel()
        self.results_heading.setObjectName("resultsHeading")
        results_layout.addWidget(self.results_heading)

        self.tab_widget = QTabWidget()
        self.tab_widget.setObjectName("resultTabs")
        results_layout.addWidget(self.tab_widget, stretch=1)

        self.add_tabs()
        self.retranslate_ui()
        self.prompt_editor.setFocus()

    def retranslate_ui(self) -> None:
        self.update_generate_button_text()
        self.results_heading.setText(ui("Results"))
        self.tab_widget.setTabText(
            self.tab_widget.indexOf(self.concept_tab), ui("Concept")
        )
        self.tab_widget.setTabText(
            self.tab_widget.indexOf(self.metadata_tab), ui("Metadata")
        )
        self.tab_widget.setTabText(self.tab_widget.indexOf(self.icon_tab), ui("Icon"))
        self.tab_widget.setTabText(
            self.tab_widget.indexOf(self.dialogs_tab), ui("Dialogs")
        )

    @property
    def is_generating(self) -> bool:
        return self.worker is not None

    def update_generate_button_text(self) -> None:
        if self.is_generating:
            self.generate_button.setText(ui("Stop quest generation"))
        else:
            self.generate_button.setText(ui("Generate quest"))

        if self.generate_button.property("running") != self.is_generating:
            self.generate_button.setProperty("running", self.is_generating)
            style = self.generate_button.style()
            style.unpolish(self.generate_button)
            style.polish(self.generate_button)

    @Slot()
    def on_generate_button_clicked(self) -> None:
        if self.is_generating:
            self.stop_generate()
        else:
            self.generate_quest_normal()

    def generate_quest_normal(self) -> None:
        if not self.preferences_config.model.selected_text_model:
            show_generation_start_error(
                self,
                err("generation_text_model_not_set"),
            )
            return

        if not self.preferences_config.generation.should_generate_concept:
            show_generation_start_error(
                self,
                err("generation_concept_disabled"),
            )
            return

        worker = NormalWorker(
            preferences_config=self.preferences_config,
            text_engine=self.text_engine,
            image_engine=create_image_engine(self.preferences_config),
            prompt=self.prompt_editor.prompt,
        )
        self.generate_quest(worker)

    def generate_quest_configurator(self, parameters: ConfiguratorParameters) -> None:
        worker = ConfiguratorWorker(
            preferences_config=self.preferences_config,
            text_engine=(self.text_engine if parameters.requires_text_model else None),
            image_engine=create_image_engine(self.preferences_config),
            prompt=parameters.prompt,
            parameters=parameters,
        )
        self.generate_quest(worker)

    @property
    def text_engine(self) -> TextEngine | None:
        provider = self.preferences_config.model.selected_text_provider

        if provider is None or not provider.model:
            return None

        return create_text_engine(provider)

    def generate_quest(self, worker: BaseWorker) -> None:
        if self.is_generating:
            return

        self.worker = worker
        self.saved_quest_path = None
        self.update_generate_button_text()
        self.generation_started.emit()
        for tab in get_tabs(self.tab_widget, GenerationTab):
            tab.clear()

        worker_thread = QThread(self)
        worker.moveToThread(worker_thread)

        for tab in get_tabs(self.tab_widget, GenerationTab):
            tab.bind_worker(worker)

        worker.quest_data_ready.connect(self.show_xml_encoding_notice)
        worker.dialog_encoding_replaced.connect(self.show_dialog_xml_encoding_notice)
        worker.status_update.connect(self.status_update_signal)
        worker.error_occurred.connect(self.show_generation_error)
        worker.unknown_error_occurred.connect(self.show_generation_unknown_error)
        worker.quest_saved.connect(self.on_quest_saved)

        worker_thread.started.connect(worker.run)
        worker.finished.connect(worker_thread.quit)
        worker.finished.connect(worker.deleteLater)
        worker_thread.finished.connect(worker_thread.deleteLater)
        worker_thread.finished.connect(self.thread_complete)

        worker_thread.start()

    def stop_generate(self) -> None:
        if self.worker is None:
            return

        self.worker.request_interruption()
        self.generate_button.setEnabled(False)

    @Slot(QuestData)
    def show_xml_encoding_notice(self, quest_data: QuestData) -> None:
        if not quest_data.has_encoding_replacements:
            return

        self.show_encoding_notice(
            ui(
                "Characters outside Windows-1251 were replaced with '?' in "
                "the game XML. The original text is available in the Metadata tab."
            )
        )

    @Slot()
    def show_dialog_xml_encoding_notice(self) -> None:
        self.show_encoding_notice(
            ui(
                "Characters outside Windows-1251 were replaced with '?' in "
                "the dialog XML. The original text is available in the dialog JSON."
            )
        )

    def show_encoding_notice(self, message: str) -> None:
        dialog = QMessageBox(
            QMessageBox.Icon.Information,
            ui("Information"),
            message,
            buttons=QMessageBox.StandardButton.Ok,
            parent=self,
        )
        dialog.setModal(False)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.show()

    @Slot(ErrorInfo)
    def show_generation_error(self, error_result: ErrorInfo) -> None:
        dialog = QMessageBox(
            QMessageBox.Icon.Warning,
            ui("Error"),
            error_result.msg,
            parent=self,
            detailedText=error_result.details,
        )
        dialog.setModal(False)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        dialog.show()

    @Slot(str)
    def show_generation_unknown_error(self, stacktrace: str) -> None:
        dialog = ExceptionDialog(stacktrace=stacktrace, parent=self)
        dialog.show()

    @Slot(Path)
    def on_quest_saved(self, path: Path) -> None:
        self.saved_quest_path = path

    @Slot()
    def thread_complete(self) -> None:
        self.worker = None
        self.generate_button.setEnabled(True)
        self.update_generate_button_text()
        self.generation_completed.emit(self.saved_quest_path)

    def add_tabs(self) -> None:
        self.concept_tab = ConceptTab()
        self.tab_widget.addTab(self.concept_tab, "")

        self.metadata_tab = MetadataTab()
        self.tab_widget.addTab(self.metadata_tab, "")

        self.icon_tab = IconTab()
        self.tab_widget.addTab(self.icon_tab, "")

        self.dialogs_tab = DialogsTab()
        self.tab_widget.addTab(self.dialogs_tab, "")
