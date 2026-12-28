import json
import re
from dataclasses import dataclass
from functools import lru_cache

from jinja2 import DictLoader, Environment

from app.config.constants.main import constants_config
from app.generation.entity import (
    Dialog,
    DialogData,
    DialogExchange,
    DialogQuestState,
    DialogSpeaker,
    Metadata,
    PlannedDialog,
    QuestData,
)

TASK_TEMPLATE = "task.xml.j2"
ARTICLE_TEMPLATE = "article.xml.j2"
INFOPORTIONS_TEMPLATE = "infoportions.xml.j2"
DIALOGS_TEMPLATE = "dialogs.xml.j2"
DIALOG_STRINGS_TEMPLATE = "dialog_strings.xml.j2"
INVALID_XML_CHARACTERS = re.compile(
    r"[^\t\n\r\x20-\uD7FF\uE000-\uFFFD\U00010000-\U0010FFFF]"
)


@dataclass
class _Phrase:
    text: str
    next_phrases: list[int]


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
    planned: PlannedDialog, dialog: Dialog, quest_data: QuestData | None
) -> DialogData:
    starts_with_npc = planned.scene.first_speaker is DialogSpeaker.NPC
    phrases: list[_Phrase] = []
    if starts_with_npc:
        phrases.append(_Phrase(dialog.npc_opening, []))

    for reply in dialog.replies:
        if starts_with_npc:
            phrases[0].next_phrases.append(len(phrases))
        _append_exchange(reply, phrases)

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
    json_text = json.dumps(
        {
            "id": planned.id,
            "scene_id": planned.scene.id,
            "character_id": planned.character_id,
            "character_name": planned.character_name,
            **planned.scene.model_dump(mode="json", exclude={"id"}),
            **dialog.model_dump(mode="json"),
        },
        ensure_ascii=False,
        indent=2,
    )
    return DialogData(
        id=planned.id,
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


def _append_exchange(exchange: DialogExchange, phrases: list[_Phrase]) -> None:
    npc_phrase = _Phrase(exchange.npc_line, [])
    phrases.extend((_Phrase(exchange.player_line, [len(phrases) + 1]), npc_phrase))

    for reply in exchange.replies:
        npc_phrase.next_phrases.append(len(phrases))
        _append_exchange(reply, phrases)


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
