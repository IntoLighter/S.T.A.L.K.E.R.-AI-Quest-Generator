import enum
from uuid import UUID, uuid4

import keyring
from keyring.errors import PasswordDeleteError
from pydantic import AnyHttpUrl, BaseModel, Field, PrivateAttr

from app.config.constants.main import constants_config
from app.config.utils.mixins import CodeDefaultOptionMixin


class Language(enum.StrEnum):
    RU = "ru"
    EN = "en"


class InterfaceTheme(enum.StrEnum):
    DARK = "dark"
    LIGHT = "light"


class ValueSource(enum.StrEnum):
    SYSTEM = "system"
    CUSTOM = "custom"


class TextOption(CodeDefaultOptionMixin, BaseModel):
    source: ValueSource = ValueSource.SYSTEM
    system: str = Field(exclude=True)
    custom: str = ""

    @property
    def value(self) -> str:
        return self.system if self.source is ValueSource.SYSTEM else self.custom


class LocalizedPromptOption(TextOption):
    system_ru: str = Field(exclude=True)

    def system_for(self, language: Language) -> str:
        return self.system_ru if language is Language.RU else self.system

    def value_for(self, language: Language) -> str:
        return (
            self.system_for(language)
            if self.source is ValueSource.SYSTEM
            else self.custom
        )


class TextProvider(BaseModel):
    base_url: AnyHttpUrl
    api_key_id: UUID | None = None
    model: str = ""
    _pending_api_key: str = PrivateAttr(default="")

    @property
    def api_key(self) -> str:
        if self._pending_api_key:
            return self._pending_api_key

        if self.api_key_id is None:
            return ""

        service = f"{constants_config.app.name}:{self.api_key_id}"
        return keyring.get_password(service, "api_key") or ""

    def stage_api_key(self, value: str) -> None:
        self._pending_api_key = value

    def save_api_key(self) -> bool:
        if not self._pending_api_key:
            return False

        key_id = uuid4()
        service = f"{constants_config.app.name}:{key_id}"

        try:
            keyring.set_password(service, "api_key", self._pending_api_key)
        except Exception as error:
            raise OSError(type(error).__name__) from None

        self.api_key_id = key_id
        self._pending_api_key = ""
        return True

    def delete_api_key(self) -> None:
        if self.api_key_id is None:
            return

        service = f"{constants_config.app.name}:{self.api_key_id}"

        try:
            keyring.delete_password(service, "api_key")
        except PasswordDeleteError:
            if keyring.get_password(service, "api_key") is not None:
                raise

        self.api_key_id = None
