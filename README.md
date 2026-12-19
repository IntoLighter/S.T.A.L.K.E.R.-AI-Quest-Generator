# Getting Started

![Text logo](docs/image/text_logo.jpg)

A quest generator for S.T.A.L.K.E.R. that helps mod makers develop story mods by
generating quest ideas and code artifacts.

This guide walks you through the first-time setup of the generator. You need to
configure **two independent parts**:

1. [Text generation](#1-text-generation) uses an OpenAI-compatible API.
2. [Icon generation](#2-icon-generation): local (ComfyUI)

## Contents

- [1. Text Generation](#1-text-generation)
- [2. Icon Generation](#2-icon-generation)
- [3. Done](#3-done)

---

## 1. Text Generation

### Configure a provider

1. Open **Settings → Models** and click **Add** in the **Provider** row.
2. Enter a name, the API base URL, and an API key if the endpoint requires one.
3. Click **Test connection**, then **OK** to add the provider. Select a model and
   click **OK** again to save.

| Provider | API base URL | API key |
|---|---|---|
| [llama-server (llama.cpp)](https://github.com/ggml-org/llama.cpp) | `http://127.0.0.1:9931/v1` | Required if configured on the server |
| [Ollama](https://ollama.com/) | `http://localhost:11434/v1` | Leave blank for a local Ollama instance |
| [LM Studio](https://lmstudio.ai/) | `http://localhost:1234/v1` | Required if authentication is enabled |
| [Polza.ai](https://polza.ai/) | `https://polza.ai/api/v1` | Required |
| [OpenRouter](https://openrouter.ai/) | `https://openrouter.ai/api/v1` | Required |

For local providers, start the server and use its configured port. For example,
use `http://127.0.0.1:8080/v1` if llama-server is listening on port `8080`.

---

## 2. Icon Generation

Icons are generated locally using [ComfyUI](https://www.comfy.org/download).

> **Tested hardware:** the diffusion model was tested on a GPU with **8 GB of VRAM**.

### 1. Install ComfyUI

Download and install it from [comfy.org/download](https://www.comfy.org/download).
Version **0.41.0** or later is required.

### 2. Download the models

The models are gated: sign in to Hugging Face and accept the license on
[black-forest-labs/flux-3-image-klein-comfy][flux-3-image-klein-comfy] first.

[flux-3-image-klein-comfy]: https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy

Put each file into the matching folder:

| Type | Folder | File |
|---|---|---|
| Diffusion model | `ComfyUI/models/diffusion_models/` | [flux3-image-klein-int8-convrot.safetensors](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/resolve/main/diffusion_models/flux3-image-klein-int8-convrot.safetensors) |
| Text encoder | `ComfyUI/models/text_encoders/` | [qwen3vl_4b_int8_convrot.safetensors](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/resolve/main/text_encoders/qwen3vl_4b_int8_convrot.safetensors) |
| VAE | `ComfyUI/models/vae/` | [flux2-vae.safetensors](https://huggingface.co/black-forest-labs/flux-3-image-klein-comfy/resolve/main/vae/flux2-vae.safetensors) |

Expected structure:

```text
📂 ComfyUI/
└── 📂 models/
    ├── 📂 diffusion_models/
    │   └── flux3-image-klein-int8-convrot.safetensors
    ├── 📂 text_encoders/
    │   └── qwen3vl_4b_int8_convrot.safetensors
    └── 📂 vae/
        └── flux2-vae.safetensors
```

### 3. Add startup arguments

- `--disable-smart-memory`: by default ComfyUI keeps models in VRAM after
  generation. This flag makes it unload the model once the work is done, freeing
  VRAM for the LLM.
- `--cache-none`: by default ComfyUI caches node outputs between runs. This flag
  disables the cache to reduce RAM usage, at the cost of re-executing every node
  on each run.

**4. Restart ComfyUI** so it picks up the new models and startup arguments.

---

## 3. Done

Setup is complete. Make sure that:

- [ ] The text model is configured in settings.
- [ ] The LLM engine is running.
- [ ] ComfyUI is running with all three models in place and startup arguments.

Now you can launch the generator!
