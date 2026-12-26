from pydantic_settings import BaseSettings

from app.config.constants.sections.app import AppConfig
from app.config.constants.sections.endpoints import EndpointsConfig
from app.config.constants.sections.generation import GenerationConfig
from app.config.constants.sections.logging import LoggingConfig
from app.config.constants.sections.paths import PathsConfig
from app.config.constants.sections.resources import ResourcesConfig
from app.config.constants.sections.ui import UIConfig


class ConstantsConfig(BaseSettings):
    app: AppConfig = AppConfig()
    endpoints: EndpointsConfig = EndpointsConfig()
    generation: GenerationConfig = GenerationConfig()
    logging: LoggingConfig = LoggingConfig()
    paths: PathsConfig = PathsConfig()
    resources: ResourcesConfig = ResourcesConfig()
    ui: UIConfig = UIConfig()


constants_config = ConstantsConfig()
