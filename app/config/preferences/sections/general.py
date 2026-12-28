from pathlib import Path

from pydantic import BaseModel
from PySide6.QtCore import QLocale

from app.config.preferences.sections.types import InterfaceTheme, Language

DEFAULT_LANGUAGE = (
    Language.RU
    if QLocale.system().language() == QLocale.Language.Russian
    else Language.EN
)


class GeneralConfig(BaseModel):
    interface_theme: InterfaceTheme = InterfaceTheme.DARK
    interface_language: Language = DEFAULT_LANGUAGE
    generation_language: Language = DEFAULT_LANGUAGE
    show_notifications: bool = True
    save_path: Path | None = None
