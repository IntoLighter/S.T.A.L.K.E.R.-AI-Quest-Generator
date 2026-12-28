class TextGenerationError(Exception):
    pass


class ImageGenerationError(Exception):
    pass


class GenerationValidationError(Exception):
    def __init__(self, error: ValueError, text: str) -> None:
        super().__init__(error)
        self.text = text


class MetadataParseError(GenerationValidationError):
    pass


class DialogPlanParseError(GenerationValidationError):
    pass


class DialogParseError(GenerationValidationError):
    pass


class InvalidQuestIdError(Exception):
    pass
