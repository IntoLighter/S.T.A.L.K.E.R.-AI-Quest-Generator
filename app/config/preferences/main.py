from pydantic_settings import BaseSettings, SettingsConfigDict

from config.preferences.sections.configurator import ConfiguratorConfig
from config.preferences.sections.general import GeneralConfig
from config.preferences.sections.generation import GenerationConfig
from config.preferences.sections.model import ModelConfig
from config.preferences.sections.prompt import PromptConfig


class PreferencesConfig(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        hide_input_in_errors=True,
    )

    general: GeneralConfig = GeneralConfig()
    generation: GenerationConfig = GenerationConfig()
    model: ModelConfig = ModelConfig()
    prompt: PromptConfig = PromptConfig()
    configurator: ConfiguratorConfig = ConfiguratorConfig()
