from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QPixmap, QResizeEvent
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout

from app.config.constants.main import constants_config
from app.generation.entities.icon import IconRecords
from app.generation.workers.base import BaseWorker
from app.ui.utils.image import get_pixmap
from app.ui.windows.main.tabs.base import GenerationTab
from app.utils.translation import ui


class OriginalPreview(QLabel):
    def __init__(self) -> None:
        super().__init__()
        self.original = QPixmap()
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def set_image(self, pixmap: QPixmap) -> None:
        self.original = pixmap
        self.update_preview()

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self.update_preview()

    def update_preview(self) -> None:
        width = self.contentsRect().width()
        if 0 < width < self.original.width():
            self.setPixmap(
                self.original.scaledToWidth(
                    width, Qt.TransformationMode.SmoothTransformation
                )
            )
        else:
            self.setPixmap(self.original)


class IconTab(GenerationTab):
    def __init__(self) -> None:
        super().__init__(scrollable=True)

        self.icon_prompt_label, self.icon_prompt_editor = self.create_plain_text_editor(
            constants_config.ui.icon_prompt_editor_size,
        )

        previews = QHBoxLayout()
        previews.setSpacing(constants_config.ui.generation_tab_spacing)
        self.main_layout.addLayout(previews)

        game_preview = QVBoxLayout()
        previews.addLayout(game_preview)
        self.icon_game_editor = QLabel()
        self.icon_game_label = self.create_image_preview(
            game_preview, self.icon_game_editor
        )
        self.icon_game_editor.setMinimumSize(100, 84)

        original_preview = QVBoxLayout()
        previews.addLayout(original_preview, stretch=1)
        self.icon_editor = OriginalPreview()
        self.icon_label = self.create_image_preview(original_preview, self.icon_editor)
        self.retranslate_ui()

    def retranslate_ui(self) -> None:
        self.icon_prompt_label.setText(ui("Prompt"))
        self.icon_game_label.setText(ui("Game"))
        self.icon_label.setText(ui("Original"))

    def bind_worker(self, worker: BaseWorker) -> None:
        worker.icon_prompt_chunk_ready.connect(self.show_icon_prompt_chunk)
        worker.icon_ready.connect(self.show_icon)

    @Slot(str)
    def show_icon_prompt_chunk(self, chunk: str) -> None:
        self.append_chunk(self.icon_prompt_editor, chunk)

    @Slot(IconRecords)
    def show_icon(self, icon_records: IconRecords) -> None:
        self.icon_editor.set_image(get_pixmap(icon_records.icon))
        self.icon_game_editor.setPixmap(get_pixmap(icon_records.icon_game))

    def clear(self) -> None:
        self.icon_prompt_editor.clear()
        self.icon_game_editor.clear()
        self.icon_editor.set_image(QPixmap())
