from collections.abc import Iterator
from typing import Self

from loguru import logger
from openai import Omit, OpenAI, omit
from openai.types.chat import ChatCompletionMessageParam
from openai.types.shared_params import ResponseFormatJSONSchema
from pydantic import BaseModel

from app.config.constants.main import constants_config
from app.config.preferences.sections.types import TextProvider
from app.generation.errors import TextGenerationError
from app.utils.translation import err


class TextEngine:
    def __init__(self, model: str, base_url: str, api_key: str) -> None:
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    @classmethod
    def from_provider(cls, provider: TextProvider) -> Self:
        return cls(
            model=provider.model,
            base_url=str(provider.base_url),
            api_key=provider.api_key or "unused",
        )

    def generate(
        self,
        messages: list[ChatCompletionMessageParam],
        schema: type[BaseModel] | None = None,
        retries: int = 2,
    ) -> str:
        response = self.client.with_options(
            max_retries=retries
        ).chat.completions.create(
            model=self.model,
            messages=messages,
            reasoning_effort=constants_config.generation.text_reasoning_effort,
            response_format=self._response_format(schema),
        )

        if not response.choices:
            raise TextGenerationError(err("text_response_empty"))

        choice = response.choices[0]
        if choice.message.refusal:
            raise TextGenerationError(err("text_response_refused"))

        text = choice.message.content or ""
        self._validate_response(choice.finish_reason, has_text=bool(text.strip()))
        return text

    def stream(
        self,
        messages: list[ChatCompletionMessageParam],
        schema: type[BaseModel] | None = None,
        retries: int = 2,
    ) -> Iterator[str]:
        stream = self.client.with_options(max_retries=retries).chat.completions.create(
            model=self.model,
            messages=messages,
            stream=True,
            reasoning_effort=constants_config.generation.text_reasoning_effort,
            response_format=self._response_format(schema),
        )

        finish_reason = None
        has_text = False

        with stream:
            for response in stream:
                if not response.choices:
                    continue

                choice = response.choices[0]
                if choice.delta.refusal:
                    raise TextGenerationError(err("text_response_refused"))

                token = choice.delta.content
                if token:
                    has_text = has_text or bool(token.strip())
                    yield token

                if choice.finish_reason is not None:
                    finish_reason = choice.finish_reason
                    break

        self._validate_response(finish_reason, has_text=has_text)

    @staticmethod
    def _validate_response(finish_reason: str | None, *, has_text: bool) -> None:
        match finish_reason:
            case "stop" if has_text:
                return
            case "stop" | None if not has_text:
                message = err("text_response_empty")
            case "length":
                message = err("text_response_truncated")
            case None:
                message = err("text_response_incomplete")
            case _:
                message = err("text_response_unexpected_finish").format(
                    reason=finish_reason
                )

        raise TextGenerationError(message)

    @staticmethod
    def _response_format(
        schema: type[BaseModel] | None,
    ) -> ResponseFormatJSONSchema | Omit:
        if not schema:
            return omit

        return {
            "type": "json_schema",
            "json_schema": {
                "name": schema.__name__,
                "strict": True,
                "schema": schema.model_json_schema(),
            },
        }

    def get_models(self, retries: int = 0) -> list[str] | None:
        try:
            return [
                model.id
                for model in self.client.with_options(
                    max_retries=retries,
                    timeout=constants_config.generation.text_models_list_timeout,
                )
                .models.list()
                .data
            ]
        except Exception as e:
            logger.warning(
                "Failed to fetch text models from {}: {!r}", self.client.base_url, e
            )
            return None
