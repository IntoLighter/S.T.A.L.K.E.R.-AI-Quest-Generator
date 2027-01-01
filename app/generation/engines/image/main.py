import random
from io import BytesIO
from pathlib import PurePath
from typing import Any, Self

import requests
from PIL import Image

from app.config.constants.main import constants_config
from app.config.preferences.main import PreferencesConfig
from app.generation.engines.comfyui import ComfyUIClient, ComfyUIError
from app.generation.errors import ImageGenerationError
from app.utils.translation import err


class ImageEngine:
    def __init__(self, workflow: str, comfyui_url: str) -> None:
        self.workflow = workflow
        self.client = ComfyUIClient(comfyui_url)

    @classmethod
    def from_preferences(cls, preferences_config: PreferencesConfig) -> Self:
        return cls(
            workflow=preferences_config.model.icon_workflow.value,
            comfyui_url=constants_config.endpoints.comfyui_base_url,
        )

    def generate(self, prompt: str) -> Image.Image:
        seed = random.randrange(constants_config.generation.icon_seed_limit)
        timeout = constants_config.generation.icon_workflow_timeout

        try:
            workflow = self.client.import_workflow(
                self.workflow, {"prompt": prompt, "seed": seed}
            )
            outputs = self.client.run_workflow(workflow, timeout=timeout)
        except (TimeoutError, requests.Timeout) as e:
            msg = err("icon_workflow_timed_out").format(seconds=timeout)
            raise ImageGenerationError(msg) from e
        except (ComfyUIError, requests.RequestException) as e:
            raise ImageGenerationError(str(e)) from e

        file = self._first_image(outputs)

        try:
            content = self.client.download_file(
                file,
                timeout=constants_config.generation.icon_download_timeout,
            )
            image = Image.open(BytesIO(content))
            image.load()
        except (requests.RequestException, OSError) as e:
            msg = f"Failed to download icon: {e}"
            raise ImageGenerationError(msg) from e

        return image

    @staticmethod
    def _first_image(outputs: dict[str, Any]) -> dict[str, Any]:
        extensions = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff"}

        for output in outputs.values():
            if not isinstance(output, dict):
                continue

            for key in ("images", "gifs", "audio"):
                files = output.get(key)

                if not isinstance(files, list):
                    continue

                for file in files:
                    match file:
                        case {"filename": str(filename)} if (
                            PurePath(filename).suffix.lower() in extensions
                        ):
                            return file

        msg = "ComfyUI returned no images"
        raise ImageGenerationError(msg)
