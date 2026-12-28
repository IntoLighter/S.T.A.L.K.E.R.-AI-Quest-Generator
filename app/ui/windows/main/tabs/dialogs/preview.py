from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import QLineEdit, QPushButton

from app.config.constants.main import constants_config
from app.generation.entities.dialogs import DialogData, PlannedDialog
from app.ui.windows.main.tabs.base import GenerationTab
from app.ui.windows.main.tabs.dialogs.graph import DialogGraph
from app.utils.translation import ui


class DialogPreview(GenerationTab):
    def __init__(self, planned: PlannedDialog) -> None:
        super().__init__(scrollable=True)
        self.planned = planned
        self.data: DialogData | None = None
        self.graph_button = QPushButton()
        self.graph_button.setStyleSheet(
            f"margin-left: {constants_config.ui.field_label_left_margin}px;"
        )
        self.graph_button.setEnabled(False)
        self.graph_button.clicked.connect(self.show_graph)
        self.main_layout.addWidget(
            self.graph_button, alignment=Qt.AlignmentFlag.AlignLeft
        )

        size = constants_config.ui.dialog_editor_size
        self.json_label, self.json_editor = self.create_plain_text_editor(size)
        self.dialog_label, self.dialog_editor = self.create_plain_text_editor(size)
        self.strings_label, self.strings_editor = self.create_plain_text_editor(
            constants_config.ui.dialog_strings_editor_size
        )

        self.start_label = self.add_field_label(self.main_layout)

        self.start_editor = QLineEdit()
        self.start_editor.setReadOnly(True)
        self.main_layout.addWidget(self.start_editor)

        self.failed = False
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.graph_button.setText(ui("Graph"))
        self.json_label.setText(
            ui("Dialog generation failed.") if self.failed else ui("Dialog JSON")
        )
        self.dialog_label.setText(ui("Dialog XML"))
        self.strings_label.setText(ui("Dialog string table"))
        self.start_label.setText(ui("Dialog start record"))

    def show_json_chunk(self, chunk: str) -> None:
        self.append_chunk(self.json_editor, chunk)

    def set_dialog(self, data: DialogData) -> None:
        self.data = data
        self.graph_button.setEnabled(True)
        self.dialog_editor.setPlainText(data.gameplay)
        self.strings_editor.setPlainText(data.strings)
        self.start_editor.setText(data.start_record)

    @Slot()
    def show_graph(self) -> None:
        if self.data:
            graph = DialogGraph(self.planned, self.data.phrases, self)
            graph.exec()
            graph.deleteLater()

    def show_failure(self) -> None:
        self.failed = True
        self.retranslate_ui()
