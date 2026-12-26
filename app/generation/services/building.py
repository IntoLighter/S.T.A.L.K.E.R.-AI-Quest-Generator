import re
from functools import lru_cache

from jinja2 import DictLoader, Environment

from app.config.constants.main import constants_config
from app.generation.entity import Metadata, QuestData

TASK_TEMPLATE = "task.xml.j2"
ARTICLE_TEMPLATE = "article.xml.j2"
INFOPORTIONS_TEMPLATE = "infoportions.xml.j2"
INVALID_XML_CHARACTERS = re.compile(
    r"[^\t\n\r\x20-\uD7FF\uE000-\uFFFD\U00010000-\U0010FFFF]"
)


def create_quest_data(metadata: Metadata, quest_id: str) -> QuestData:
    task, task_replaced = _render(
        TASK_TEMPLATE,
        title_id=quest_id,
        title=metadata.title,
        objectives=[objective.title for objective in metadata.objectives],
    )

    article, article_replaced = _render(
        ARTICLE_TEMPLATE,
        title_id=quest_id,
        description=metadata.description,
    )

    infoportions, infoportions_replaced = _render(
        INFOPORTIONS_TEMPLATE, title_id=quest_id
    )

    return QuestData(
        task=task,
        article=article,
        infoportions=infoportions,
        has_encoding_replacements=(
            task_replaced or article_replaced or infoportions_replaced
        ),
    )


def _render(template_name: str, **context: str | list[str]) -> tuple[str, bool]:
    xml = _get_environment().get_template(template_name).render(**context)
    xml = INVALID_XML_CHARACTERS.sub("", xml)
    encoding = constants_config.generation.game_encoding

    game_xml = xml.encode(encoding, errors="replace").decode(encoding)
    return game_xml, game_xml != xml


@lru_cache
def _get_environment() -> Environment:
    resources = constants_config.resources
    return Environment(
        loader=DictLoader(
            {
                TASK_TEMPLATE: resources.task_template,
                ARTICLE_TEMPLATE: resources.article_template,
                INFOPORTIONS_TEMPLATE: resources.infoportions_template,
            }
        ),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=False,
    )
