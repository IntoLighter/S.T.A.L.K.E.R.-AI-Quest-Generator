from app.generation.entities.dialogs import Dialog, DialogPlan
from app.generation.stages.base import JsonStreamingStage


class DialogPlanStage(JsonStreamingStage[DialogPlan]):
    pass


class DialogStage(JsonStreamingStage[Dialog]):
    pass
