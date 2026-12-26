import traceback
from collections.abc import Callable
from pathlib import Path

import openai
from loguru import logger
from PySide6.QtCore import QObject, Signal, Slot

from app.config.preferences.main import PreferencesConfig
from app.generation.engines.image.main import ImageEngine
from app.generation.engines.text.main import TextEngine
from app.generation.entity import GenerationResult, IconRecords, QuestData
from app.generation.errors import (
    ImageGenerationError,
    MetadataParseError,
    TextGenerationError,
)
from app.generation.services.building import create_quest_data
from app.generation.services.language import add_generation_language
from app.generation.services.saving import QuestSaver
from app.generation.stages.concept import ConceptStage
from app.generation.stages.icon import IconPromptStage, IconRecordsStage
from app.generation.stages.metadata import (
    IdStage,
    MetadataTextStage,
    parse_metadata,
)
from app.utils.error import ErrorInfo
from app.utils.translation import err, ui


class BaseWorker(QObject):
    concept_chunk_ready = Signal(str)
    metadata_chunk_ready = Signal(str)
    metadata_ready = Signal(str)
    quest_data_ready = Signal(QuestData)
    icon_prompt_chunk_ready = Signal(str)
    icon_ready = Signal(IconRecords)
    status_update = Signal(str)
    error_occurred = Signal(ErrorInfo)
    unknown_error_occurred = Signal(str)
    quest_saved = Signal(Path)
    finished = Signal()

    def __init__(
        self,
        preferences_config: PreferencesConfig,
        text_engine: TextEngine | None,
        image_engine: ImageEngine,
        prompt: str,
    ) -> None:
        super().__init__()
        self.preferences_config = preferences_config.model_copy(deep=True)
        self.text_engine = text_engine
        self.image_engine = image_engine
        self.quest_prompt = prompt
        self._is_interruption_requested = False

        generation_language = self.preferences_config.general.generation_language
        prompt_config = self.preferences_config.prompt

        self.concept_stage = ConceptStage(
            text_engine=text_engine,
            system_prompt=add_generation_language(
                prompt_config.concept.value, generation_language
            ),
            emit_chunk=self.concept_chunk_ready.emit,
            emit_status=self.status_update.emit,
            status_message=ui("Generating concept"),
        )
        self.metadata_text_stage = MetadataTextStage(
            text_engine=text_engine,
            system_prompt=add_generation_language(
                prompt_config.metadata.value, generation_language
            ),
            emit_chunk=self.metadata_chunk_ready.emit,
            emit_metadata_ready=self.metadata_ready.emit,
            emit_status=self.status_update.emit,
            status_message=ui("Generating metadata"),
        )
        self.id_stage = IdStage(
            text_engine=text_engine,
            system_prompt=prompt_config.id.value,
            emit_status=self.status_update.emit,
            status_message=ui("Generating quest ID"),
        )
        self.icon_prompt_stage = IconPromptStage(
            text_engine=text_engine,
            system_prompt=add_generation_language(
                prompt_config.icon.value, generation_language
            ),
            emit_chunk=self.icon_prompt_chunk_ready.emit,
            emit_status=self.status_update.emit,
            status_message=ui("Generating icon prompt"),
        )
        self.icon_records_stage = IconRecordsStage(
            image_engine=self.image_engine,
            emit_status=self.status_update.emit,
            emit_icon_ready=self.icon_ready.emit,
            status_message=ui("Generating icon"),
        )

    def request_interruption(self) -> None:
        logger.info("Generation cancellation requested")
        self._is_interruption_requested = True

    def _is_interrupted(self) -> bool:
        return self._is_interruption_requested

    @Slot()
    def run(self) -> None:
        worker_name = type(self).__name__

        if self.text_engine is None:
            logger.info("{} started", worker_name)
        else:
            logger.info(
                "{} started with text model {}", worker_name, self.text_engine.model
            )

        try:
            result = self.perform_work()
            self.save_on_disk(result)
        except Exception as e:
            self.handle_unknown_exception(e)
        finally:
            if self._is_interrupted():
                logger.info("{} finished after a cancellation request", worker_name)
            else:
                logger.info("{} finished", worker_name)
            self.status_update.emit("")
            self.finished.emit()

    def perform_work(self) -> GenerationResult:
        result = GenerationResult()

        try:
            result.concept = self.build_concept()
        except Exception as e:
            self.handle_stage_exception(e)
            return result

        if self._is_interrupted():
            return result

        concept = result.concept or ""

        try:
            result.metadata_text = self.build_metadata_text(concept)

            if result.metadata_text is not None:
                result.metadata = parse_metadata(result.metadata_text)

            if result.metadata and not self._is_interrupted():
                quest_id = self.create_quest_id(result.metadata.title)
                result.quest_data = create_quest_data(result.metadata, quest_id)
                self.quest_data_ready.emit(result.quest_data)
        except Exception as e:
            self.handle_stage_exception(e)

        if self._is_interrupted():
            return result

        try:
            result.icon_prompt = self.build_icon_prompt(concept)

            if self._is_interrupted():
                return result

            result.icon_records = self.build_icon_records(result.icon_prompt or "")
        except Exception as e:
            self.handle_stage_exception(e)

        return result

    def build_concept(self) -> str | None:
        raise NotImplementedError

    def build_metadata_text(self, concept: str) -> str | None:
        raise NotImplementedError

    def build_icon_prompt(self, concept: str) -> str | None:
        raise NotImplementedError

    def build_icon_records(self, icon_prompt: str) -> IconRecords | None:
        raise NotImplementedError

    def _build_artifact[T](
        self,
        stage: Callable[[str], T | None],
        user_content: str,
        *,
        should_generate: bool,
    ) -> T | None:
        if should_generate:
            return stage(user_content)

        return None

    def create_quest_id(self, title: str) -> str:
        if self.text_engine is None:
            raise TextGenerationError(err("generation_text_model_not_set"))

        try:
            return self.id_stage(title)
        except Exception as e:
            self.handle_exception(e, err("quest_id_generation_failed"))

        quest_id = self.id_stage.create_fallback(title)
        logger.info("Using fallback quest ID")
        return quest_id

    def handle_stage_exception(self, e: Exception) -> None:
        match e:
            case openai.APIConnectionError():
                self.handle_exception(
                    e,
                    err("text_server_connection_failed"),
                )
            case openai.APIError():
                self.handle_exception(
                    e,
                    err("text_generation_failed"),
                )
            case TextGenerationError():
                self.handle_exception(e, str(e))
            case MetadataParseError():
                self.handle_exception(
                    e,
                    err("metadata_json_invalid"),
                )
            case ImageGenerationError():
                self.handle_exception(e, err("image_generation_failed"), str(e))
            case _:
                self.handle_unknown_exception(e)

    def handle_exception(
        self, e: Exception, msg: str, details: str | None = None
    ) -> None:
        if not details:
            details = "".join(traceback.format_exception(e))
        logger.opt(exception=e).error("Generation step failed: {}", msg)
        self.error_occurred.emit(ErrorInfo(msg=msg, details=details))

    def handle_unknown_exception(self, e: Exception) -> None:
        logger.opt(exception=e).error("Unexpected generation error")
        self.unknown_error_occurred.emit("".join(traceback.format_exception(e)))

    def handle_save_errors(self, errors: list[Exception]) -> None:
        msg = err("files_saving_failed")
        details = "\n\n".join(
            "".join(traceback.format_exception_only(error)).rstrip() for error in errors
        )
        self.error_occurred.emit(ErrorInfo(msg=msg, details=details))

    def save_on_disk(self, result: GenerationResult) -> None:
        save_path = self.preferences_config.general.save_path

        if not save_path:
            logger.debug("Skipping quest save because no save directory is configured")
            return

        self.status_update.emit(ui("Saving data"))

        saver = QuestSaver(
            save_path=save_path,
            quest_prompt=self.quest_prompt,
        )
        errors = saver.save(result)

        if saver.quest_path is not None:
            if errors:
                logger.warning(
                    "Quest save incomplete in {} ({} file errors)",
                    saver.quest_path,
                    len(errors),
                )
            else:
                logger.info("Quest saved to {}", saver.quest_path)
            self.quest_saved.emit(saver.quest_path)

        if errors:
            self.handle_save_errors(errors)
