from app.generation.entities.icon import IconRecords
from app.generation.entities.result import GenerationResult
from app.generation.workers.base import BaseWorker


class NormalWorker(BaseWorker):
    @property
    def should_generate_dialogs(self) -> bool:
        return self.preferences_config.generation.should_generate_dialogs

    def build_concept(self) -> str | None:
        return self.concept_stage(self.quest_prompt)

    def build_metadata(self, concept: str, result: GenerationResult) -> None:
        if self.preferences_config.generation.should_generate_metadata:
            self._generate_metadata(concept, result)

    def build_icon_prompt(self, concept: str) -> str | None:
        return self._build_artifact(
            self.icon_prompt_stage,
            concept,
            should_generate=self.preferences_config.generation.should_generate_icon,
        )

    def build_icon_records(self, icon_prompt: str) -> IconRecords | None:
        return self._build_artifact(
            self.icon_records_stage,
            icon_prompt,
            should_generate=self.preferences_config.generation.should_generate_icon,
        )
