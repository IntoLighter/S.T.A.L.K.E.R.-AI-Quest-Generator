from pydantic import BaseModel


class LoggingConfig(BaseModel):
    console_level: str = "DEBUG"
    file_level: str = "INFO"
    # Third-party libraries log through stdlib logging; their DEBUG/INFO output
    # (e.g. openai request dumps with prompts) is too noisy for the log file
    stdlib_level: str = "WARNING"
    rotation: str = "5 MB"
    retention: int = 2
    format: str = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "{thread.name} | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )
