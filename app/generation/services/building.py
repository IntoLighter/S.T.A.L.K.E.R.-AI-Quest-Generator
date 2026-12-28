import re
from collections.abc import Iterator
from functools import lru_cache

from jinja2 import DictLoader, Environment

from app.config.constants.main import constants_config
from app.generation.entities.dialogs import (
    Dialog,
    DialogData,
    DialogExchange,
    DialogPhrase,
    DialogQuestState,
    DialogSpeaker,
    PlannedDialog,
)
from app.generation.entities.metadata import Metadata, QuestData

TASK_TEMPLATE = "task.xml.j2"
ARTICLE_TEMPLATE = "article.xml.j2"
INFOPORTIONS_TEMPLATE = "infoportions.xml.j2"
DIALOGS_TEMPLATE = "dialogs.xml.j2"
DIALOG_STRINGS_TEMPLATE = "dialog_strings.xml.j2"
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
        quest_id=quest_id,
        task=task,
        article=article,
        infoportions=infoportions,
        has_encoding_replacements=(
            task_replaced or article_replaced or infoportions_replaced
        ),
    )


def create_dialog_data(
    planned: PlannedDialog,
    dialog: Dialog,
    quest_data: QuestData | None,
    *,
    json_text: str,
) -> DialogData:
    starts_with_npc = planned.scene.first_speaker is DialogSpeaker.NPC

    if starts_with_npc:
        phrases = list(_generate_phrases("0", dialog.npc_opening, dialog.replies))
    else:
        opening = dialog.replies[0]
        phrases = [
            DialogPhrase("0", opening.player_line, ("1",), DialogSpeaker.PLAYER),
            *_generate_phrases("1", opening.npc_line, opening.replies),
        ]

    has_info, lacks_info = _dialog_conditions(planned.scene.quest_state, quest_data)
    gameplay, gameplay_replaced = _render(
        DIALOGS_TEMPLATE,
        dialog_id=planned.id,
        phrases=phrases,
        has_info=has_info,
        lacks_info=lacks_info,
    )
    strings, strings_replaced = _render(
        DIALOG_STRINGS_TEMPLATE, dialog_id=planned.id, phrases=phrases
    )

    tag = "start_dialog" if starts_with_npc else "actor_dialog"
    return DialogData(
        id=planned.id,
        phrases=phrases,
        json_text=json_text,
        gameplay=gameplay,
        strings=strings,
        start_record=f"<{tag}>{planned.id}</{tag}>",
        has_encoding_replacements=gameplay_replaced or strings_replaced,
    )


def _dialog_conditions(
    state: DialogQuestState, quest_data: QuestData | None
) -> tuple[list[str], list[str]]:
    if quest_data is None:
        return [], []

    started = f"{quest_data.quest_id}_start_info"
    completed = f"{quest_data.quest_id}_done_info"
    match state:
        case DialogQuestState.BEFORE_START:
            return [], [started, completed]
        case DialogQuestState.IN_PROGRESS:
            return [started], [completed]
        case DialogQuestState.COMPLETED:
            return [completed], []
        case DialogQuestState.ANY:
            return [], []


def _generate_phrases(
    phrase_id: str, npc_line: str, replies: list[DialogExchange]
) -> Iterator[DialogPhrase]:
    reply_ids = _generate_reply_ids(phrase_id, len(replies))
    yield DialogPhrase(phrase_id, npc_line, reply_ids, DialogSpeaker.NPC)

    for reply_id, reply in zip(reply_ids, replies, strict=True):
        npc_id = f"{reply_id}1"
        yield DialogPhrase(reply_id, reply.player_line, (npc_id,), DialogSpeaker.PLAYER)
        yield from _generate_phrases(npc_id, reply.npc_line, reply.replies)


def _generate_reply_ids(phrase_id: str, count: int) -> tuple[str, ...]:
    prefix = "" if phrase_id == "0" else phrase_id
    width = len(str(count))
    return tuple(f"{prefix}{index:0{width}d}" for index in range(1, count + 1))


def _render(template_name: str, **context: object) -> tuple[str, bool]:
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
                DIALOGS_TEMPLATE: resources.dialogs_template,
                DIALOG_STRINGS_TEMPLATE: resources.dialog_strings_template,
            }
        ),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=False,
    )
