from pydantic_settings import BaseSettings

from config.constants.sections.app import AppConfig
from config.constants.sections.endpoints import EndpointsConfig
from config.constants.sections.generation import GenerationConfig
from config.constants.sections.logging import LoggingConfig
from config.constants.sections.paths import PathsConfig
from config.constants.sections.resources import ResourcesConfig
from config.constants.sections.ui import UIConfig


class ConstantsConfig(BaseSettings):
    app: AppConfig = AppConfig()
    endpoints: EndpointsConfig = EndpointsConfig()
    generation: GenerationConfig = GenerationConfig()
    logging: LoggingConfig = LoggingConfig()
    paths: PathsConfig = PathsConfig()
    resources: ResourcesConfig = ResourcesConfig()
    ui: UIConfig = UIConfig()


constants_config = ConstantsConfig()
