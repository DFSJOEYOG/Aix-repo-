# Free cloud ComfyUI on Kaggle

Joey's laptop (Ryzen 5 3500U, 6 GB RAM, no NVIDIA GPU) can't run ComfyUI at usable speed. This notebook runs ComfyUI on Kaggle's free GPU (T4 x2, 30 hrs/week) and exposes it through a free Cloudflare quick-tunnel link.

## Run it
1. Kaggle → File → Import Notebook → `comfyui_kaggle_free.ipynb` (or open the `Photoaix` notebook on Kaggle).
2. Settings → Accelerator → **GPU T4 x2**. Internet must be **on** (needs a phone-verified Kaggle account).
3. Run All. Cell 3 prints `>>> OPEN COMFYUI HERE: https://xxxx.trycloudflare.com`.

## Cells
1. Install ComfyUI + ComfyUI-Manager.
2. Download models: edit the `MODELS` list (url, models subfolder, filename). Default: SDXL base 1.0 (`sd_xl_base_1.0.safetensors`). Civitai links: set `CIVITAI_TOKEN`.
3. Launch ComfyUI on 127.0.0.1:8188 + Cloudflare tunnel.

## Use it with AI Creator Studio (untested with a remote URL yet)
```powershell
$env:COMFYUI_URL = 'https://xxxx.trycloudflare.com'   # link printed by cell 3
$env:CHECKPOINT_FILENAME = 'sd_xl_base_1.0.safetensors'
py -m studio
```

## Notes
- The tunnel link is public and changes every session. Don't share it.
- Everything on Kaggle is wiped when the session ends. Download outputs first.
- ComfyUI has no built-in content filter; output depends on the model loaded.
