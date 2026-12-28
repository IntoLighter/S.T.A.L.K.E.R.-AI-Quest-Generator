from app.generation.entities.dialogs import Dialog, DialogPlan, PlannedDialog
from app.generation.stages.base import JsonStreamingStage


class DialogPlanStage(JsonStreamingStage[DialogPlan]):
    pass


class DialogStage(JsonStreamingStage[Dialog]):
    pass


def build_planned_dialogs(plan: DialogPlan, quest_id: str) -> list[PlannedDialog]:
    return [
        PlannedDialog(
            id=f"{quest_id}_{character.id}_{scene.id}",
            character_id=character.id,
            character_name=character.name,
            scene=scene,
        )
        for character in plan.characters
        for scene in character.dialogs
    ]
