from pydantic import BaseModel


class EndpointsConfig(BaseModel):
    comfyui_base_url: str = "http://127.0.0.1:8188"
