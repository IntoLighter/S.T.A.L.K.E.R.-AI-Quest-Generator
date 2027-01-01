from dataclasses import dataclass
from typing import Self

from PIL import Image, ImageOps

from app.config.constants.main import constants_config


@dataclass
class IconRecords:
    icon: Image.Image
    icon_game: Image.Image

    @classmethod
    def from_icon(cls, icon: Image.Image) -> Self:
        generation = constants_config.generation
        icon_game = ImageOps.fit(
            icon, generation.icon_game_size, generation.icon_game_resampling
        ).filter(generation.icon_game_sharpen)

        return cls(icon=icon, icon_game=icon_game)
