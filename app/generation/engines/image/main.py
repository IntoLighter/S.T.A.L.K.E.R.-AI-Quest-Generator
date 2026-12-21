import asyncio
import json
import random
from io import BytesIO

import requests
from comfykit import ComfyKit
from config.constants.main import constants_config
from PIL import Image
from utils.translation import err

from generation.errors import ImageGenerationError


class ImageEngine:
    def __init__(self, workflow: str, comfyui_url: str) -> None:
        self.workflow = workflow
        self.comfyui_url = comfyui_url
        self.kit = ComfyKit(comfyui_url=self.comfyui_url)

    def generate(self, prompt: str) -> Image.Image:
        try:
            workflow = json.loads(self.workflow)
        except json.JSONDecodeError as e:
            msg = f"Invalid icon workflow JSON: {e}"
            raise ImageGenerationError(msg) from e

        seed = random.randrange(constants_config.generation.icon_seed_limit)
        timeout = constants_config.generation.icon_workflow_timeout

        try:
            result = asyncio.run(
                asyncio.wait_for(
                    self.kit.execute_json(workflow, {"prompt": prompt, "seed": seed}),
                    timeout=timeout,
                )
            )
        except TimeoutError as e:
            msg = err("icon_workflow_timed_out").format(seconds=timeout)
            raise ImageGenerationError(msg) from e

        if result.status in {"error", "timeout"}:
            raise ImageGenerationError(result.msg)

        if not result.images:
            msg = "ComfyUI returned no images"
            raise ImageGenerationError(msg)

        try:
            response = requests.get(
                result.images[0],
                timeout=constants_config.generation.icon_download_timeout,
            )
            response.raise_for_status()
            return Image.open(BytesIO(response.content))
        except (requests.RequestException, OSError) as e:
            msg = f"Failed to download icon: {e}"
            raise ImageGenerationError(msg) from e
