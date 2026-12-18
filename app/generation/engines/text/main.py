from collections.abc import Iterator

from config.constants.main import constants_config
from loguru import logger
from openai import Omit, OpenAI, omit
from openai.types.chat import ChatCompletionMessageParam
from openai.types.shared_params import ResponseFormatJSONSchema
from pydantic import BaseModel


class TextEngine:
    def __init__(self, model: str, base_url: str, api_key: str) -> None:
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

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

        return response.choices[0].message.content or ""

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

        for response in stream:
            if response.choices:
                yield response.choices[0].delta.content or ""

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

    def get_models(self, retries: int = 0) -> list[str]:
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
            # Expected while the server is down or the URL is being typed,
            # so no traceback
            logger.warning(
                "Failed to fetch text models from {}: {!r}", self.client.base_url, e
            )
            return []
