from pydantic import BaseModel


class GenerationConfig(BaseModel):
    should_generate_concept: bool = True
    should_generate_metadata: bool = True
    should_generate_icon: bool = True
    should_generate_dialogs: bool = True
