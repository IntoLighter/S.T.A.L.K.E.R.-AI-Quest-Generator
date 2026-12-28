import json
import re
from collections.abc import Callable

from app.config.constants.main import constants_config
from app.generation.engines.text.main import TextEngine
from app.generation.entity import Metadata
from app.generation.errors import InvalidQuestIdError, MetadataParseError
from app.generation.stages.base import TextGenerationStage, TextStreamingStage

ID_PATTERN = re.compile(r"[a-z](?:[a-z0-9_]*[a-z0-9])?")

# fmt: off
TRANSLITERATION = str.maketrans(
    {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e",
        "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m",
        "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
        "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "shch",
        "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
    }
)
# fmt: on


class MetadataTextStage(TextStreamingStage):
    schema = Metadata

    def __init__(
        self,
        text_engine: TextEngine | None,
        system_prompt: str,
        emit_chunk: Callable[[str], None],
        emit_metadata_ready: Callable[[str], None],
        emit_status: Callable[[str], None],
        status_message: str,
    ) -> None:
        super().__init__(
            text_engine,
            system_prompt,
            emit_chunk,
            emit_status,
            status_message,
        )
        self.emit_metadata_ready = emit_metadata_ready

    def _generate(self, concept: str, /) -> str:
        metadata = super()._generate(concept)

        formatted = self._format(metadata)

        if formatted is None:
            return metadata

        self.emit_metadata_ready(formatted)
        return formatted

    def _format(self, metadata: str) -> str | None:
        try:
            parsed = json.loads(metadata)
            return json.dumps(parsed, ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            return None


def parse_metadata(metadata_text: str) -> Metadata:
    try:
        return Metadata.model_validate_json(metadata_text)
    except Exception as e:
        raise MetadataParseError(e) from e


class IdStage(TextGenerationStage):
    def _generate(self, title: str, /) -> str:
        quest_id = super()._generate(title).strip()

        if not is_valid_id(quest_id):
            msg = f"Invalid quest ID: {quest_id!r}"
            raise InvalidQuestIdError(msg)

        return quest_id


def is_valid_id(value: str) -> bool:
    return (
        len(value) <= constants_config.generation.quest_id_max_length
        and ID_PATTERN.fullmatch(value) is not None
    )


def create_fallback_id(title: str, fallback: str) -> str:
    max_length = constants_config.generation.quest_id_max_length

    transliterated = title.lower().translate(TRANSLITERATION)
    slug = re.sub(r"[^a-z0-9]+", "_", transliterated).strip("_")
    slug = slug[:max_length].rstrip("_")

    if not slug:
        return fallback

    if not slug[0].isalpha():
        slug = f"{fallback}_{slug}"[:max_length].rstrip("_")

    return slug
