from collections.abc import Callable

from app.generation.engines.image.main import ImageEngine
from app.generation.entities.icon import IconRecords
from app.generation.stages.base import TextStreamingStage
from app.utils.logging import log_execution


class IconPromptStage(TextStreamingStage):
    pass


class IconRecordsStage:
    def __init__(
        self,
        image_engine: ImageEngine,
        emit_status: Callable[[str], None],
        emit_icon_ready: Callable[[IconRecords], None],
        status_message: str,
    ) -> None:
        self.image_engine = image_engine
        self.emit_status = emit_status
        self.emit_icon_ready = emit_icon_ready
        self.status_message = status_message

    @log_execution
    def __call__(self, icon_prompt: str) -> IconRecords | None:
        self.emit_status(self.status_message)
        icon = self.image_engine.generate(icon_prompt)
        icon_records = IconRecords.from_icon(icon)
        self.emit_icon_ready(icon_records)
        return icon_records
