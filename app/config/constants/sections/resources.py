from pydantic import BaseModel

from app.utils.resource import read_resource


class ResourcesConfig(BaseModel):
    default_concept_prompt: str = read_resource(":/prompts/concept.txt")
    default_metadata_prompt: str = read_resource(":/prompts/metadata.txt")
    default_id_prompt: str = read_resource(":/prompts/id.txt")
    default_icon_prompt: str = read_resource(":/prompts/icon.txt")
    generation_language_prompt: str = read_resource(":/prompts/language.txt")

    icon_path: str = ":/icon.ico"

    default_icon_workflow: str = read_resource(":/workflows/icon.json")

    task_template: str = read_resource(":/templates/quest_data/task.xml.j2")
    article_template: str = read_resource(":/templates/quest_data/article.xml.j2")
    infoportions_template: str = read_resource(
        ":/templates/quest_data/infoportions.xml.j2"
    )
