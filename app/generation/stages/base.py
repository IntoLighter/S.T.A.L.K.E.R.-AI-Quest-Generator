from abc import ABC, abstractmethod
from collections.abc import Callable

from openai.types.chat import ChatCompletionMessageParam
from pydantic import BaseModel

from app.generation.engines.text.main import TextEngine
from app.generation.errors import TextGenerationError
from app.utils.logging import log_execution
from app.utils.translation import err


class TextStage(ABC):
    schema: type[BaseModel] | None = None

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

        for token in self.text_engine.stream(
            self._build_messages(user_content), schema=self.schema
        ):
            text += token
            self.emit_chunk(token)

        return text


class TextGenerationStage(TextStage):
    def _generate(self, user_content: str, /) -> str:
        self.emit_status(self.status_message)

        return self.text_engine.generate(
            self._build_messages(user_content), schema=self.schema
        )
