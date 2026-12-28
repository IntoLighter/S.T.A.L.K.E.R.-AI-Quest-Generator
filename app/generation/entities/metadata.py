from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, field_validator

from app.generation.entities.common import NonBlankText


class Objective(BaseModel):
    model_config = ConfigDict(json_schema_extra={"additionalProperties": False})

    title: NonBlankText
    description: NonBlankText


class Metadata(BaseModel):
    model_config = ConfigDict(json_schema_extra={"additionalProperties": False})

    title: NonBlankText
    description: NonBlankText
    objectives: list[Objective]

    @field_validator("objectives")
    @classmethod
    def validate_objectives(cls, objectives: list[Objective]) -> list[Objective]:
        if not objectives:
            message = "At least one objective is required"
            raise ValueError(message)

        return objectives


@dataclass
class QuestData:
    quest_id: str
    task: str
    article: str
    infoportions: str
    has_encoding_replacements: bool = False
