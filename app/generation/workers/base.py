import json
import traceback
from collections.abc import Callable
from functools import partial
from pathlib import Path

import openai
from loguru import logger
from PySide6.QtCore import QObject, Signal, Slot

from app.config.constants.main import constants_config
from app.config.preferences.main import PreferencesConfig
from app.generation.engines.image.main import ImageEngine
from app.generation.engines.text.main import TextEngine
from app.generation.entities.dialogs import Dialog, DialogData, DialogPlan
from app.generation.entities.icon import IconRecords
from app.generation.entities.metadata import Metadata, QuestData
from app.generation.entities.result import GenerationResult
from app.generation.errors import (
    DialogParseError,
    DialogPlanParseError,
    GenerationValidationError,
    ImageGenerationError,
    MetadataParseError,
    TextGenerationError,
)
from app.generation.services.building import create_dialog_data, create_quest_data
from app.generation.services.saving import QuestSaver
from app.generation.stages.concept import ConceptStage
from app.generation.stages.dialogs import (
    DialogPlanStage,
    DialogStage,
    build_planned_dialogs,
)
from app.generation.stages.icon import IconPromptStage, IconRecordsStage
from app.generation.stages.metadata import IdStage, MetadataTextStage
from app.generation.utils.id import create_fallback_id
from app.utils.error import ErrorInfo
from app.utils.translation import err, ui


class BaseWorker(QObject):
    concept_chunk_ready = Signal(str)
    metadata_chunk_ready = Signal(str)
    metadata_preview_replaced = Signal(str)
    quest_data_ready = Signal(QuestData)
    icon_prompt_chunk_ready = Signal(str)
    icon_ready = Signal(IconRecords)
    dialog_plan_chunk_ready = Signal(str)
    dialog_plan_preview_replaced = Signal(str)
    dialogs_planned = Signal(object)
    dialog_chunk_ready = Signal(str, str)
    dialog_preview_replaced = Signal(str, str)
    dialog_ready = Signal(DialogData)
    dialog_failed = Signal(str)
    dialog_encoding_replaced = Signal()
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
            system_prompt=prompt_config.concept.value_for(generation_language),
            emit_chunk=self.concept_chunk_ready.emit,
            emit_status=self.status_update.emit,
            status_message=ui("Generating concept"),
        )
        self.metadata_text_stage = MetadataTextStage(
            text_engine=text_engine,
            system_prompt=prompt_config.metadata.value_for(generation_language),
            emit_chunk=self.metadata_chunk_ready.emit,
            emit_status=self.status_update.emit,
            status_message=ui("Generating metadata"),
            emit_formatted=self.metadata_preview_replaced.emit,
            schema=Metadata,
            parse_error=MetadataParseError,
            validation_retries=self.preferences_config.generation.validation_retries,
            is_interrupted=self._is_interrupted,
            on_retry=self.show_validation_error,
        )
        self.id_stage = IdStage(
            text_engine=text_engine,
            system_prompt=prompt_config.id.value,
            emit_status=self.status_update.emit,
            status_message=ui("Generating quest ID"),
        )
        self.icon_prompt_stage = IconPromptStage(
            text_engine=text_engine,
            system_prompt=prompt_config.icon.value,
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
        self.dialog_plan_stage = DialogPlanStage(
            text_engine=text_engine,
            system_prompt=prompt_config.dialog_plan.value_for(generation_language),
            emit_chunk=self.dialog_plan_chunk_ready.emit,
            emit_status=self.status_update.emit,
            status_message=ui("Planning dialogs"),
            emit_formatted=self.dialog_plan_preview_replaced.emit,
            schema=DialogPlan,
            parse_error=DialogPlanParseError,
            validation_retries=self.preferences_config.generation.validation_retries,
            is_interrupted=self._is_interrupted,
            on_retry=self.show_validation_error,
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
            self.build_quest_data(concept, result)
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

        if self._is_interrupted():
            return result

        if self.should_generate_dialogs:
            try:
                self.build_dialogs(concept, result)
            except Exception as e:
                self.handle_stage_exception(e)

        return result

    def build_quest_data(self, concept: str, result: GenerationResult) -> None:
        self.build_metadata(concept, result)
        if result.metadata is None or self._is_interrupted():
            return

        quest_id = self.create_quest_id(result.metadata.title)
        result.quest_data = create_quest_data(result.metadata, quest_id)
        self.quest_data_ready.emit(result.quest_data)

    def _generate_metadata(self, concept: str, result: GenerationResult) -> None:
        try:
            result.metadata_text, result.metadata = (
                self.metadata_text_stage.generate_json(concept)
            )
        except MetadataParseError as error:
            result.metadata_text = error.text
            raise

    @property
    def should_generate_dialogs(self) -> bool:
        raise NotImplementedError

    def build_dialogs(self, concept: str, result: GenerationResult) -> None:
        if not concept.strip():
            raise TextGenerationError(err("dialogs_without_concept"))

        _, plan = self.dialog_plan_stage.generate_json(concept)

        if self._is_interrupted() or not any(
            character.dialogs for character in plan.characters
        ):
            return

        quest_id = (
            result.quest_data.quest_id
            if result.quest_data
            else self.create_quest_id(plan.quest_title)
        )
        if self._is_interrupted():
            return

        planned_dialogs = build_planned_dialogs(plan, quest_id)
        self.dialogs_planned.emit(planned_dialogs)

        dialog_prompt = self.preferences_config.prompt.dialog.value_for(
            self.preferences_config.general.generation_language
        )
        for planned in planned_dialogs:
            if self._is_interrupted():
                break

            scene = planned.scene
            dialog_input = {
                "concept": concept,
                "selected": {
                    "character": planned.character_name,
                    "title": scene.title,
                    "purpose": scene.purpose,
                    "availability": scene.availability,
                    "first_speaker": scene.first_speaker,
                },
            }
            try:
                dialog_stage = DialogStage(
                    text_engine=self.text_engine,
                    system_prompt=dialog_prompt,
                    emit_chunk=partial(self.dialog_chunk_ready.emit, planned.id),
                    emit_status=self.status_update.emit,
                    status_message=ui("Generating dialog"),
                    emit_formatted=partial(
                        self.dialog_preview_replaced.emit, planned.id
                    ),
                    schema=Dialog,
                    parse_error=DialogParseError,
                    validation_retries=self.preferences_config.generation.validation_retries,
                    is_interrupted=self._is_interrupted,
                    on_retry=partial(self.show_validation_error, dialog_id=planned.id),
                )
                text, dialog = dialog_stage.generate_json(
                    json.dumps(dialog_input, ensure_ascii=False),
                    context={"first_speaker": scene.first_speaker},
                )
                data = create_dialog_data(
                    planned, dialog, result.quest_data, json_text=text
                )
            except Exception as e:
                e.add_note(planned.id)
                self.handle_stage_exception(e)
                self.dialog_failed.emit(planned.id)
                continue

            result.dialogs.append(data)
            self.dialog_ready.emit(data)

        if any(dialog.has_encoding_replacements for dialog in result.dialogs):
            self.dialog_encoding_replaced.emit()

    def build_concept(self) -> str | None:
        raise NotImplementedError

    def build_metadata(self, concept: str, result: GenerationResult) -> None:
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

        quest_id = create_fallback_id(
            title, constants_config.generation.quest_id_fallback
        )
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
            case GenerationValidationError():
                self.show_validation_error(e)
            case ImageGenerationError():
                self.handle_exception(e, err("image_generation_failed"), str(e))
            case _:
                self.handle_unknown_exception(e)

    def show_validation_error(
        self,
        error: GenerationValidationError,
        retry: int = 0,
        limit: int = 0,
        **notes: str,
    ) -> None:
        match error:
            case MetadataParseError():
                message = err("metadata_json_invalid")
            case DialogPlanParseError():
                message = err("dialog_plan_json_invalid")
            case DialogParseError():
                message = err("dialog_json_invalid")
            case _:
                self.handle_unknown_exception(error)
                return

        for name, value in notes.items():
            error.add_note(f"{name}={value}")

        if retry:
            notice = err("json_validation_retry").format(retry=retry, limit=limit)
            message = f"{message}\n\n{notice}"

        self.handle_exception(error, message)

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
