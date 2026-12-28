from PySide6.QtCore import Slot
from PySide6.QtWidgets import QLabel, QLineEdit, QPlainTextEdit, QTabWidget

from app.config.constants.main import constants_config
from app.generation.entity import DialogData, PlannedDialog
from app.generation.workers.base import BaseWorker
from app.ui.windows.main.tabs.base import GenerationTab
from app.utils.translation import ui


class DialogPreview(GenerationTab):
    def __init__(self) -> None:
        super().__init__()
        size = constants_config.ui.editor_size
        self.json_label, self.json_editor = self.create_plain_text_editor(size)
        self.dialog_label, self.dialog_editor = self.create_plain_text_editor(size)
        self.strings_label, self.strings_editor = self.create_plain_text_editor(size)

        self.start_label = QLabel()
        self.main_layout.addWidget(self.start_label)
        self.start_editor = QLineEdit()
        self.start_editor.setReadOnly(True)
        self.main_layout.addWidget(self.start_editor)

        self.failed = False
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.json_label.setText(ui("Dialog JSON"))
        self.dialog_label.setText(ui("Dialog XML"))
        self.strings_label.setText(ui("Dialog string table"))
        self.start_label.setText(ui("Dialog start record"))
        if self.failed:
            self.json_editor.setPlaceholderText(ui("Dialog generation failed."))

    def set_dialog(self, data: DialogData) -> None:
        self.json_editor.setPlainText(data.json_text)
        self.dialog_editor.setPlainText(data.gameplay)
        self.strings_editor.setPlainText(data.strings)
        self.start_editor.setText(data.start_record)

    def show_failure(self) -> None:
        self.failed = True
        self.retranslate_ui()


class DialogsTab(GenerationTab):
    def __init__(self) -> None:
        super().__init__()
        self.tabs = QTabWidget()
        self.main_layout.addWidget(self.tabs)

        self.plan_editor = QPlainTextEdit()
        self.plan_editor.setReadOnly(True)
        self.plan_editor.setMinimumHeight(
            constants_config.ui.concept_editor_size.height
        )
        self.tabs.addTab(self.plan_editor, "")

        self.previews: dict[str, DialogPreview] = {}
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.tabs.setTabText(0, ui("Plan"))

    def bind_worker(self, worker: BaseWorker) -> None:
        worker.dialog_plan_ready.connect(self.show_plan)
        worker.dialogs_planned.connect(self.show_planned_dialogs)
        worker.dialog_ready.connect(self.show_dialog)
        worker.dialog_failed.connect(self.show_failure)

    @Slot(str)
    def show_plan(self, plan_text: str) -> None:
        self.plan_editor.setPlainText(plan_text)

    @Slot(object)
    def show_planned_dialogs(self, planned_dialogs: list[PlannedDialog]) -> None:
        tabs_by_character: dict[str, QTabWidget] = {}
        for planned in planned_dialogs:
            if planned.character_id not in tabs_by_character:
                tabs = QTabWidget()
                tabs_by_character[planned.character_id] = tabs
                self.tabs.addTab(tabs, planned.character_name)

            preview = DialogPreview()
            self.previews[planned.id] = preview
            tabs = tabs_by_character[planned.character_id]
            title = planned.scene.title
            index = tabs.addTab(preview, title.replace("&", "&&"))
            tabs.setTabToolTip(index, title)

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
