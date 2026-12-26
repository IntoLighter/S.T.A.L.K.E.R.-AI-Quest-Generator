from app.config.preferences.sections.types import TextProvider
from app.generation.engines.text.main import TextEngine


def create_text_engine(provider: TextProvider) -> TextEngine:
    return TextEngine(
        model=provider.model,
        base_url=str(provider.base_url),
        api_key=provider.api_key or "unused",
    )
