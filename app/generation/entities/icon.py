from dataclasses import dataclass

from PIL import Image


@dataclass
class IconRecords:
    icon: Image.Image
    icon_game: Image.Image
