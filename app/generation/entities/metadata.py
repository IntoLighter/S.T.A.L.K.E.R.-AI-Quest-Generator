from dataclasses import dataclass
from typing import Self

from pydantic import BaseModel, ConfigDict, field_validator

from app.generation.entities.common import NonBlankText
from app.generation.services.rendering import (
    ARTICLE_TEMPLATE,
    INFOPORTIONS_TEMPLATE,
    TASK_TEMPLATE,
    render_xml,
)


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

    @classmethod
    def from_metadata(cls, metadata: Metadata, quest_id: str) -> Self:
        task, task_replaced = render_xml(
            TASK_TEMPLATE,
            title_id=quest_id,
            title=metadata.title,
            objectives=[objective.title for objective in metadata.objectives],
        )

        article, article_replaced = render_xml(
            ARTICLE_TEMPLATE,
            title_id=quest_id,
            description=metadata.description,
        )

        infoportions, infoportions_replaced = render_xml(
            INFOPORTIONS_TEMPLATE, title_id=quest_id
        )

        return cls(
            quest_id=quest_id,
            task=task,
            article=article,
            infoportions=infoportions,
            has_encoding_replacements=(
                task_replaced or article_replaced or infoportions_replaced
            ),
        )
