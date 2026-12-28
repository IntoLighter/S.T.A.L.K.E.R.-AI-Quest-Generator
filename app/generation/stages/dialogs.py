from pydantic import ValidationError

from app.generation.entity import Dialog, DialogPlan, DialogSpeaker, PlannedDialog
from app.generation.errors import DialogParseError
from app.generation.stages.base import TextGenerationStage
from app.generation.stages.metadata import is_valid_id


class DialogPlanStage(TextGenerationStage):
    schema = DialogPlan


class DialogStage(TextGenerationStage):
    schema = Dialog


def parse_dialog_plan(text: str) -> DialogPlan:
    try:
        plan = DialogPlan.model_validate_json(text)
    except ValidationError as error:
        raise DialogParseError(error) from error

    character_ids: set[str] = set()
    for character in plan.characters:
        if not is_valid_id(character.id):
            message = f"Invalid character ID {character.id!r} for {character.name!r}"
            raise DialogParseError(message)

        if character.id in character_ids:
            message = f"Duplicate character ID {character.id!r} for {character.name!r}"
            raise DialogParseError(message)

        character_ids.add(character.id)

        for scene in character.dialogs:
            if not is_valid_id(scene.id):
                message = f"Invalid dialog ID {scene.id!r} for {character.name!r}"
                raise DialogParseError(message)

    return plan


def parse_dialog(text: str, speaker: DialogSpeaker) -> Dialog:
    try:
        dialog = Dialog.model_validate_json(text)
    except ValidationError as error:
        raise DialogParseError(error) from error

    if speaker is DialogSpeaker.NPC and not dialog.npc_opening.strip():
        message = "A dialog started by the NPC requires an opening line"
        raise DialogParseError(message)

    if speaker is DialogSpeaker.PLAYER and (
        dialog.npc_opening.strip() or len(dialog.replies) != 1
    ):
        message = "A dialog started by the player requires exactly one opening exchange"
        raise DialogParseError(message)

    return dialog


def assign_dialog_ids(plan: DialogPlan, quest_id: str) -> list[PlannedDialog]:
    dialogs: list[PlannedDialog] = []
    dialog_ids: set[str] = set()
    for character in plan.characters:
        for scene in character.dialogs:
            dialog_id = f"{quest_id}_{character.id}_{scene.id}"
            if dialog_id in dialog_ids:
                message = f"Duplicate dialog ID {dialog_id!r} for {character.name!r}"
                raise DialogParseError(message)

            dialog_ids.add(dialog_id)
            dialogs.append(
                PlannedDialog(
                    id=dialog_id,
                    character_id=character.id,
                    character_name=character.name,
                    scene=scene,
                )
            )

    return dialogs
