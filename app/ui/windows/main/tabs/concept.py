from PySide6.QtCore import Slot

from app.config.constants.main import constants_config
from app.generation.workers.base import BaseWorker
from app.ui.utils.layout import add_text_editor
from app.ui.windows.main.tabs.base import GenerationTab


class ConceptTab(GenerationTab):
    def __init__(self) -> None:
        super().__init__()
        self.concept_editor = add_text_editor(
            self.main_layout, "", constants_config.ui.editor_size
        )
        self.concept_editor.setReadOnly(True)
        self.retranslate_ui()

    def bind_worker(self, worker: BaseWorker) -> None:
        worker.concept_chunk_ready.connect(self.show_concept_chunk)

    @Slot(str)
    def show_concept_chunk(self, chunk: str) -> None:
        self.append_chunk(self.concept_editor, chunk)

    def clear(self) -> None:
        self.concept_editor.clear()
