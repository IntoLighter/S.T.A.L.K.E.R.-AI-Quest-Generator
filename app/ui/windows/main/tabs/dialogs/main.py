from PySide6.QtCore import Slot
from PySide6.QtWidgets import QPlainTextEdit, QTabWidget

from app.config.constants.main import constants_config
from app.generation.entities.dialogs import DialogData, PlannedDialog
from app.generation.workers.base import BaseWorker
from app.ui.windows.main.tabs.base import GenerationTab
from app.ui.windows.main.tabs.dialogs.preview import DialogPreview
from app.utils.translation import ui


class DialogsTab(GenerationTab):
    def __init__(self) -> None:
        super().__init__()
        self.tabs = QTabWidget()
        self.main_layout.addWidget(self.tabs)

        self.plan_editor = QPlainTextEdit()
        self.plan_editor.setReadOnly(True)
        self.plan_editor.setMinimumHeight(constants_config.ui.editor_size.height)
        self.tabs.addTab(self.plan_editor, "")

        self.previews: dict[str, DialogPreview] = {}
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.tabs.setTabText(0, ui("Plan"))

    def bind_worker(self, worker: BaseWorker) -> None:
        worker.dialog_plan_chunk_ready.connect(self.show_plan_chunk)
        worker.dialog_plan_preview_replaced.connect(self.replace_plan_preview)
        worker.dialogs_planned.connect(self.show_planned_dialogs)
        worker.dialog_chunk_ready.connect(self.show_dialog_chunk)
        worker.dialog_preview_replaced.connect(self.replace_dialog_preview)
        worker.dialog_ready.connect(self.show_dialog)
        worker.dialog_failed.connect(self.show_failure)

    @Slot(str)
    def show_plan_chunk(self, chunk: str) -> None:
        self.append_chunk(self.plan_editor, chunk)

    @Slot(str)
    def replace_plan_preview(self, text: str) -> None:
        self.plan_editor.setPlainText(text)

    @Slot(object)
    def show_planned_dialogs(self, planned_dialogs: list[PlannedDialog]) -> None:
        tabs_by_character: dict[str, QTabWidget] = {}
        for planned in planned_dialogs:
            if planned.character_id not in tabs_by_character:
                tabs = QTabWidget()
                tabs_by_character[planned.character_id] = tabs
                self.tabs.addTab(tabs, planned.character_name.replace("&", "&&"))

            preview = DialogPreview(planned)
            self.previews[planned.id] = preview
            tabs = tabs_by_character[planned.character_id]
            title = planned.scene.title
            index = tabs.addTab(preview, title.replace("&", "&&"))
            tabs.setTabToolTip(index, title)

    @Slot(str, str)
    def show_dialog_chunk(self, dialog_id: str, chunk: str) -> None:
        self.previews[dialog_id].show_json_chunk(chunk)

    @Slot(str, str)
    def replace_dialog_preview(self, dialog_id: str, text: str) -> None:
        self.previews[dialog_id].json_editor.setPlainText(text)

    @Slot(DialogData)
    def show_dialog(self, data: DialogData) -> None:
        self.previews[data.id].set_dialog(data)

    @Slot(str)
    def show_failure(self, dialog_id: str) -> None:
        self.previews[dialog_id].show_failure()

    def clear(self) -> None:
        self.plan_editor.clear()
        self.previews.clear()
        for index in reversed(range(1, self.tabs.count())):
            page = self.tabs.widget(index)
            self.tabs.removeTab(index)
            if page is not None:
                page.deleteLater()
