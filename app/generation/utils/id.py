import re

from app.config.constants.main import constants_config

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

ID_PATTERN = re.compile(r"[a-z](?:[a-z0-9_]*[a-z0-9])?")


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
