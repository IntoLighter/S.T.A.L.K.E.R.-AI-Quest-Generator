from dataclasses import dataclass, field

from app.generation.entities.dialogs import DialogData
from app.generation.entities.icon import IconRecords
from app.generation.entities.metadata import Metadata, QuestData


@dataclass
class GenerationResult:
    concept: str | None = None
    metadata_text: str | None = None
    metadata: Metadata | None = None
    quest_data: QuestData | None = None
    icon_prompt: str | None = None
    icon_records: IconRecords | None = None
    dialogs: list[DialogData] = field(default_factory=list)
