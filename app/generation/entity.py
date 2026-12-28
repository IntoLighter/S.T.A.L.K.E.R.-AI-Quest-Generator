from dataclasses import dataclass, field
from enum import StrEnum
from typing import Annotated

from PIL import Image
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    field_validator,
)


def _validate_non_blank_text(value: str) -> str:
    if not value.strip():
        message = "Text must contain a non-whitespace character"
        raise ValueError(message)

    return value


NonBlankText = Annotated[str, AfterValidator(_validate_non_blank_text)]


class Objective(BaseModel):
    model_config = ConfigDict(json_schema_extra={"additionalProperties": False})

    title: NonBlankText
    description: NonBlankText


class DialogSpeaker(StrEnum):
    PLAYER = "player"
    NPC = "npc"


class DialogQuestState(StrEnum):
    ANY = "any"
    BEFORE_START = "before_start"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class DialogScene(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: NonBlankText
    title: NonBlankText
    purpose: NonBlankText
    availability: NonBlankText
    quest_state: DialogQuestState
    first_speaker: DialogSpeaker


class DialogCharacter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: NonBlankText
    name: NonBlankText
    dialogs: list[DialogScene]


class DialogPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    quest_title: NonBlankText
    characters: list[DialogCharacter]


class DialogExchange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    player_line: NonBlankText
    npc_line: NonBlankText
    replies: list["DialogExchange"]


class Dialog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    npc_opening: str
    replies: list[DialogExchange]


class Metadata(BaseModel):
    model_config = ConfigDict(json_schema_extra={"additionalProperties": False})

    title: NonBlankText
    description: NonBlankText
    objectives: list[Objective]

    @field_validator("objectives")
    @classmethod
    def validate_objectives(cls, objectives: list[Objective]) -> list[Objective]:
        if not objectives:
            message = "At least one objective is required"
            raise ValueError(message)

        return objectives


@dataclass(frozen=True)
class PlannedDialog:
    id: str
    character_id: str
    character_name: str
    scene: DialogScene


@dataclass(frozen=True)
class DialogData:
    id: str
    json_text: str
    gameplay: str
    strings: str
    start_record: str
    has_encoding_replacements: bool


@dataclass
class QuestData:
    quest_id: str
    task: str
    article: str
    infoportions: str
    has_encoding_replacements: bool = False


@dataclass
class IconRecords:
    icon: Image.Image
    icon_game: Image.Image


@dataclass
class GenerationResult:
    concept: str | None = None
    metadata_text: str | None = None
    metadata: Metadata | None = None
    quest_data: QuestData | None = None
    icon_prompt: str | None = None
    icon_records: IconRecords | None = None
    dialogs: list[DialogData] = field(default_factory=list)


@dataclass
class ConfiguratorParameters:
    should_generate_concept: bool
    should_generate_metadata: bool
    should_generate_icon: bool
    should_generate_dialogs: bool

    prompt: str
    concept: str
    metadata: str
    icon_prompt: str

    @property
    def requires_text_model(self) -> bool:
        return (
            (self.should_generate_concept and not self.concept)
            or self.should_generate_metadata
            or bool(self.metadata)
            or (self.should_generate_icon and not self.icon_prompt)
            or self.should_generate_dialogs
        )
