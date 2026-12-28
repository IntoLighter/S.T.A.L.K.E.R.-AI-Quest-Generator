from pydantic import BaseModel, Field

MAX_VALIDATION_RETRIES = 2**31 - 1


class GenerationConfig(BaseModel):
    should_generate_concept: bool = True
    should_generate_metadata: bool = True
    should_generate_icon: bool = True
    should_generate_dialogs: bool = True
    validation_retries: int = Field(default=2, ge=0, le=MAX_VALIDATION_RETRIES)
