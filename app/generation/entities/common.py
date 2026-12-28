from typing import Annotated

from pydantic import AfterValidator


def _validate_non_blank_text(value: str) -> str:
    if not value.strip():
        message = "Text must contain a non-whitespace character"
        raise ValueError(message)

    return value


NonBlankText = Annotated[str, AfterValidator(_validate_non_blank_text)]
