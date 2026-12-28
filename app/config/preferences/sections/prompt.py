from pydantic import BaseModel

from app.config.constants.main import constants_config
from app.config.preferences.sections.types import LocalizedPromptOption, TextOption
from app.config.utils.mixins import CodeDefaultSectionMixin


class PromptConfig(CodeDefaultSectionMixin, BaseModel):
    concept: LocalizedPromptOption = LocalizedPromptOption(
        system=constants_config.resources.default_concept_prompt_en,
        system_ru=constants_config.resources.default_concept_prompt_ru,
    )
    metadata: LocalizedPromptOption = LocalizedPromptOption(
        system=constants_config.resources.default_metadata_prompt_en,
        system_ru=constants_config.resources.default_metadata_prompt_ru,
    )
    id: TextOption = TextOption(system=constants_config.resources.default_id_prompt)
    icon: TextOption = TextOption(system=constants_config.resources.default_icon_prompt)
    dialog_plan: LocalizedPromptOption = LocalizedPromptOption(
        system=constants_config.resources.dialog_plan_prompt_en,
        system_ru=constants_config.resources.dialog_plan_prompt_ru,
    )
    dialog: LocalizedPromptOption = LocalizedPromptOption(
        system=constants_config.resources.dialog_prompt_en,
        system_ru=constants_config.resources.dialog_prompt_ru,
    )
