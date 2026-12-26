from pydantic import BaseModel, Field

from app.config.constants.main import constants_config
from app.config.preferences.sections.types import TextOption, TextProvider
from app.config.utils.mixins import CodeDefaultSectionMixin


class ModelConfig(CodeDefaultSectionMixin, BaseModel):
    selected_text_provider_name: str = ""
    text_providers: dict[str, TextProvider] = Field(default_factory=dict)
    icon_workflow: TextOption = TextOption(
        system=constants_config.resources.default_icon_workflow
    )

    @property
    def selected_text_provider(self) -> TextProvider | None:
        return self.text_providers.get(self.selected_text_provider_name)

    @property
    def selected_text_model(self) -> str:
        provider = self.selected_text_provider
        return provider.model if provider is not None else ""
