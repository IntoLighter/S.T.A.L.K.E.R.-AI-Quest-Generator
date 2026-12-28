from dataclasses import dataclass


@dataclass
class ConfiguratorParameters:
    should_generate_concept: bool
    should_generate_metadata: bool
    should_generate_icon: bool
    should_generate_dialogs: bool

    prompt: str
    concept: str
    metadata: str
    icon_prompt: str

    @property
    def requires_text_model(self) -> bool:
        return (
            (self.should_generate_concept and not self.concept)
            or self.should_generate_metadata
            or bool(self.metadata)
            or (self.should_generate_icon and not self.icon_prompt)
            or self.should_generate_dialogs
        )
