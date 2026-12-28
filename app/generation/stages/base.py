import json
from abc import ABC, abstractmethod
from collections.abc import Callable, Iterator, Mapping

from loguru import logger
from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel

from app.generation.engines.text.main import TextEngine
from app.generation.errors import GenerationValidationError, TextGenerationError
from app.utils.logging import log_execution
from app.utils.translation import err


class TextStage(ABC):
    def __init__(
        self,
        text_engine: TextEngine | None,
        system_prompt: str,
        emit_status: Callable[[str], None],
        status_message: str,
    ) -> None:
        self._text_engine = text_engine
        self.system_prompt = system_prompt
        self.emit_status = emit_status
        self.status_message = status_message

    @property
    def text_engine(self) -> TextEngine:
        if self._text_engine is None:
            raise TextGenerationError(err("generation_text_model_not_set"))

        return self._text_engine

    @log_execution
    def __call__(self, user_content: str, /) -> str:
        return self._generate(user_content)

    @abstractmethod
    def _generate(self, user_content: str, /) -> str:
        raise NotImplementedError

    def _build_messages(self, user_content: str) -> list[ChatCompletionMessageParam]:
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]


class TextStreamingStage(TextStage):
    def __init__(
        self,
        text_engine: TextEngine | None,
        system_prompt: str,
        emit_chunk: Callable[[str], None],
        emit_status: Callable[[str], None],
        status_message: str,
    ) -> None:
        super().__init__(text_engine, system_prompt, emit_status, status_message)
        self.emit_chunk = emit_chunk

    def _generate(self, user_content: str, /) -> str:
        self.emit_status(self.status_message)

        text = ""

        for token in self._stream(self._build_messages(user_content)):
            text += token
            self.emit_chunk(token)

        return text

    def _stream(self, messages: list[ChatCompletionMessageParam]) -> Iterator[str]:
        return self.text_engine.stream(messages)


class TextGenerationStage(TextStage):
    def _generate(self, user_content: str, /) -> str:
        self.emit_status(self.status_message)
        return self.text_engine.generate(self._build_messages(user_content))


class JsonStreamingStage[T: BaseModel](TextStreamingStage):
    def __init__(
        self,
        text_engine: TextEngine | None,
        system_prompt: str,
        emit_chunk: Callable[[str], None],
        emit_status: Callable[[str], None],
        status_message: str,
        emit_formatted: Callable[[str], None],
        schema: type[T],
        parse_error: type[GenerationValidationError],
        validation_retries: int,
        is_interrupted: Callable[[], bool],
        on_retry: Callable[[GenerationValidationError, int, int], None],
    ) -> None:
        super().__init__(
            text_engine, system_prompt, emit_chunk, emit_status, status_message
        )
        self.emit_formatted = emit_formatted
        self.schema = schema
        self.parse_error = parse_error
        self.validation_retries = validation_retries
        self.is_interrupted = is_interrupted
        self.on_retry = on_retry

    def _stream(self, messages: list[ChatCompletionMessageParam]) -> Iterator[str]:
        return self.text_engine.stream(messages, schema=self.schema)

    def generate_json(
        self, user_content: str, *, context: Mapping[str, object] | None = None
    ) -> tuple[str, T]:
        retries = 0
        while True:
            text = self(user_content)
            try:
                return text, self.parse_and_format(text, context=context)
            except self.parse_error as error:
                if retries >= self.validation_retries or self.is_interrupted():
                    raise

                retries += 1
                logger.warning(
                    "{} validation failed. Retry {}/{}",
                    self.schema.__name__,
                    retries,
                    self.validation_retries,
                )
                self.on_retry(error, retries, self.validation_retries)
                self.emit_formatted("")

    def parse_and_format(
        self, text: str, *, context: Mapping[str, object] | None = None
    ) -> T:
        try:
            data = self.schema.model_validate_json(text, context=context)
            formatted = json.dumps(json.loads(text), ensure_ascii=False, indent=2)
        except ValueError as error:
            raise self.parse_error(error, text) from error

        if formatted != text:
            self.emit_formatted(formatted)

        return data
