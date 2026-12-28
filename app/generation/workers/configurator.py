from app.config.preferences.main import PreferencesConfig
from app.generation.engines.image.main import ImageEngine
from app.generation.engines.text.main import TextEngine
from app.generation.entities.configurator import ConfiguratorParameters
from app.generation.entities.icon import IconRecords
from app.generation.entities.result import GenerationResult
from app.generation.stages.base import TextStreamingStage
from app.generation.workers.base import BaseWorker


class ConfiguratorWorker(BaseWorker):
    def __init__(
        self,
        preferences_config: PreferencesConfig,
        text_engine: TextEngine | None,
        image_engine: ImageEngine,
        prompt: str,
        parameters: ConfiguratorParameters,
    ) -> None:
        super().__init__(
            preferences_config=preferences_config,
            text_engine=text_engine,
            image_engine=image_engine,
            prompt=prompt,
        )
        self.parameters = parameters

    @property
    def should_generate_dialogs(self) -> bool:
        return self.parameters.should_generate_dialogs

    def build_concept(self) -> str | None:
        return self._build_text(
            self.parameters.concept,
            self.concept_stage,
            self.quest_prompt,
            should_generate=self.parameters.should_generate_concept,
        )

    def build_metadata(self, concept: str, result: GenerationResult) -> None:
        if self.parameters.metadata:
            self.metadata_chunk_ready.emit(self.parameters.metadata)
            result.metadata_text = self.parameters.metadata
            result.metadata = self.metadata_text_stage.parse_and_format(
                result.metadata_text
            )
        elif self.parameters.should_generate_metadata:
            self._generate_metadata(concept, result)

    def build_icon_prompt(self, concept: str) -> str | None:
        return self._build_text(
            self.parameters.icon_prompt,
            self.icon_prompt_stage,
            concept,
            should_generate=self.parameters.should_generate_icon,
        )

    def build_icon_records(self, icon_prompt: str) -> IconRecords | None:
        return self._build_artifact(
            self.icon_records_stage,
            icon_prompt,
            should_generate=self.parameters.should_generate_icon,
        )

    def _build_text(
        self,
        value: str,
        stage: TextStreamingStage,
        user_content: str,
        *,
        should_generate: bool,
    ) -> str | None:
        if value:
            stage.emit_chunk(value)
            return value

        return self._build_artifact(
            stage, user_content, should_generate=should_generate
        )
