from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, ValidationInfo, model_validator

from app.generation.entities.common import NonBlankText
from app.generation.entities.metadata import QuestData
from app.generation.services.rendering import (
    DIALOG_STRINGS_TEMPLATE,
    DIALOGS_TEMPLATE,
    render_xml,
)
from app.generation.utils.id import is_valid_id


class DialogSpeaker(StrEnum):
    PLAYER = "player"
    NPC = "npc"


class DialogQuestState(StrEnum):
    ANY = "any"
    BEFORE_START = "before_start"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"

    def conditions(self, quest_data: QuestData | None) -> tuple[list[str], list[str]]:
        if quest_data is None:
            return [], []

        started = f"{quest_data.quest_id}_start_info"
        completed = f"{quest_data.quest_id}_done_info"

        match self:
            case DialogQuestState.BEFORE_START:
                return [], [started, completed]
            case DialogQuestState.IN_PROGRESS:
                return [started], [completed]
            case DialogQuestState.COMPLETED:
                return [completed], []
            case DialogQuestState.ANY:
                return [], []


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

    @classmethod
    def from_plan(cls, plan: DialogPlan, quest_id: str) -> list[Self]:
        return [
            cls(
                id=f"{quest_id}_{character.id}_{scene.id}",
                character_id=character.id,
                character_name=character.name,
                scene=scene,
            )
            for character in plan.characters
            for scene in character.dialogs
        ]


@dataclass
class DialogPhrase:
    id: str
    text: str
    next_phrases: tuple[str, ...]
    speaker: DialogSpeaker

    @classmethod
    def from_dialog(cls, dialog: Dialog, first_speaker: DialogSpeaker) -> list[Self]:
        if first_speaker is DialogSpeaker.NPC:
            return list(cls._iter_phrases("0", dialog.npc_opening, dialog.replies))

        opening = dialog.replies[0]
        return [
            cls("0", opening.player_line, ("1",), DialogSpeaker.PLAYER),
            *cls._iter_phrases("1", opening.npc_line, opening.replies),
        ]

    @classmethod
    def _iter_phrases(
        cls, phrase_id: str, npc_line: str, replies: list[DialogExchange]
    ) -> Iterator[Self]:
        reply_ids = cls._reply_ids(phrase_id, len(replies))
        yield cls(phrase_id, npc_line, reply_ids, DialogSpeaker.NPC)

        for reply_id, reply in zip(reply_ids, replies, strict=True):
            npc_id = f"{reply_id}1"
            yield cls(reply_id, reply.player_line, (npc_id,), DialogSpeaker.PLAYER)
            yield from cls._iter_phrases(npc_id, reply.npc_line, reply.replies)

    @staticmethod
    def _reply_ids(phrase_id: str, count: int) -> tuple[str, ...]:
        prefix = "" if phrase_id == "0" else phrase_id
        width = len(str(count))
        return tuple(f"{prefix}{index:0{width}d}" for index in range(1, count + 1))


@dataclass(frozen=True)
class DialogData:
    id: str
    phrases: list[DialogPhrase]
    json_text: str
    gameplay: str
    strings: str
    start_record: str
    has_encoding_replacements: bool

    @classmethod
    def from_dialog(
        cls,
        planned: PlannedDialog,
        dialog: Dialog,
        quest_data: QuestData | None,
        *,
        json_text: str,
    ) -> Self:
        scene = planned.scene
        phrases = DialogPhrase.from_dialog(dialog, scene.first_speaker)
        has_info, lacks_info = scene.quest_state.conditions(quest_data)

        gameplay, gameplay_replaced = render_xml(
            DIALOGS_TEMPLATE,
            dialog_id=planned.id,
            phrases=phrases,
            has_info=has_info,
            lacks_info=lacks_info,
        )
        strings, strings_replaced = render_xml(
            DIALOG_STRINGS_TEMPLATE, dialog_id=planned.id, phrases=phrases
        )

        tag = (
            "start_dialog"
            if scene.first_speaker is DialogSpeaker.NPC
            else "actor_dialog"
        )
        return cls(
            id=planned.id,
            phrases=phrases,
            json_text=json_text,
            gameplay=gameplay,
            strings=strings,
            start_record=f"<{tag}>{planned.id}</{tag}>",
            has_encoding_replacements=gameplay_replaced or strings_replaced,
        )
