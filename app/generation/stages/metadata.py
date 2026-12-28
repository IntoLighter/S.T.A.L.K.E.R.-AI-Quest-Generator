from app.generation.entities.metadata import Metadata
from app.generation.errors import InvalidQuestIdError
from app.generation.stages.base import JsonStreamingStage, TextGenerationStage
from app.generation.utils.id import is_valid_id


class MetadataTextStage(JsonStreamingStage[Metadata]):
    pass


class IdStage(TextGenerationStage):
    def _generate(self, title: str, /) -> str:
        quest_id = super()._generate(title).strip()

        if not is_valid_id(quest_id):
            msg = f"Invalid quest ID: {quest_id!r}"
            raise InvalidQuestIdError(msg)

        return quest_id
