import enum

from pydantic import AnyHttpUrl, BaseModel, Field

from config.utils.mixins import CodeDefaultOptionMixin


class Language(enum.StrEnum):
    RU = "ru"
    EN = "en"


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


class TextProvider(BaseModel):
    base_url: AnyHttpUrl
    api_key: str = ""
    model: str = ""
