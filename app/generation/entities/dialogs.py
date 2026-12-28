from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, ValidationInfo, model_validator

from app.generation.entities.common import NonBlankText
from app.generation.utils.id import is_valid_id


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

    @model_validator(mode="after")
    def validate_ids(self) -> Self:
        character_ids: set[str] = set()
        dialog_ids: set[str] = set()
        for character in self.characters:
            if not is_valid_id(character.id):
                message = (
                    f"Invalid character ID {character.id!r} for {character.name!r}"
                )
                raise ValueError(message)

            if character.id in character_ids:
                message = (
                    f"Duplicate character ID {character.id!r} for {character.name!r}"
                )
                raise ValueError(message)

            character_ids.add(character.id)
            for scene in character.dialogs:
                if not is_valid_id(scene.id):
                    message = f"Invalid dialog ID {scene.id!r} for {character.name!r}"
                    raise ValueError(message)

                dialog_id = f"{character.id}_{scene.id}"
                if dialog_id in dialog_ids:
                    message = (
                        f"Duplicate dialog ID {dialog_id!r} for {character.name!r}"
                    )
                    raise ValueError(message)

                dialog_ids.add(dialog_id)

        return self


class DialogExchange(BaseModel):
    model_config = ConfigDict(extra="forbid")

    player_line: NonBlankText
    npc_line: NonBlankText
    replies: list["DialogExchange"]


class Dialog(BaseModel):
    model_config = ConfigDict(extra="forbid")

    npc_opening: str
    replies: list[DialogExchange]

    @model_validator(mode="after")
    def validate_opening(self, info: ValidationInfo) -> Self:
        speaker = (
            info.context.get("first_speaker")
            if isinstance(info.context, Mapping)
            else None
        )
        if speaker is DialogSpeaker.NPC and not self.npc_opening.strip():
            message = "A dialog started by the NPC requires an opening line"
            raise ValueError(message)

        if speaker is DialogSpeaker.PLAYER and (
            self.npc_opening.strip() or len(self.replies) != 1
        ):
            message = (
                "A dialog started by the player requires exactly one opening exchange"
            )
            raise ValueError(message)

        return self


@dataclass(frozen=True)
class PlannedDialog:
    id: str
    character_id: str
    character_name: str
    scene: DialogScene


@dataclass
class DialogPhrase:
    id: str
    text: str
    next_phrases: tuple[str, ...]
    speaker: DialogSpeaker


@dataclass(frozen=True)
class DialogData:
    id: str
    phrases: list[DialogPhrase]
    json_text: str
    gameplay: str
    strings: str
    start_record: str
    has_encoding_replacements: bool
