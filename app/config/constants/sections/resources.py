from pydantic import BaseModel

from app.utils.resource import read_resource


class ResourcesConfig(BaseModel):
    default_concept_prompt_en: str = read_resource(":/prompts/en/concept.txt")
    default_concept_prompt_ru: str = read_resource(":/prompts/ru/concept.txt")
    default_metadata_prompt_en: str = read_resource(":/prompts/en/metadata.txt")
    default_metadata_prompt_ru: str = read_resource(":/prompts/ru/metadata.txt")
    default_id_prompt: str = read_resource(":/prompts/id.txt")
    default_icon_prompt: str = read_resource(":/prompts/icon.txt")
    dialog_plan_prompt_en: str = read_resource(":/prompts/en/dialog_plan.txt")
    dialog_plan_prompt_ru: str = read_resource(":/prompts/ru/dialog_plan.txt")
    dialog_prompt_en: str = read_resource(":/prompts/en/dialog.txt")
    dialog_prompt_ru: str = read_resource(":/prompts/ru/dialog.txt")

    icon_path: str = ":/icon.ico"

    default_icon_workflow: str = read_resource(":/workflows/icon.json")

    task_template: str = read_resource(":/templates/quest_data/task.xml.j2")
    article_template: str = read_resource(":/templates/quest_data/article.xml.j2")
    infoportions_template: str = read_resource(
        ":/templates/quest_data/infoportions.xml.j2"
    )
    dialogs_template: str = read_resource(":/templates/quest_data/dialogs.xml.j2")
    dialog_strings_template: str = read_resource(
        ":/templates/quest_data/dialog_strings.xml.j2"
    )
