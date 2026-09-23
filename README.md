# AI Creator Studio

A local first prompt to image studio. This milestone provides a working browser → API → ComfyUI → image path, with a persistent job history. No model, GPU, or ComfyUI is bundled.

## Run

1. Install and start ComfyUI on your own machine; put a compatible checkpoint in `ComfyUI/models/checkpoints/`.
2. In this directory set `COMFYUI_URL=http://127.0.0.1:8188` and `CHECKPOINT_FILENAME` to the exact checkpoint filename listed in ComfyUI.
3. Run `python -m studio` and open `http://127.0.0.1:8765`.

For Windows PowerShell:

```powershell
$env:COMFYUI_URL = 'http://127.0.0.1:8188'
$env:CHECKPOINT_FILENAME = 'your-model.safetensors'
py -m studio
```

Only bind this development service to loopback. It has no accounts or remote access controls. Keep generated media and models private; `data/` is gitignored.

## What works

- Submit a text prompt or a PNG/JPEG plus prompt and receive an asynchronous job ID.
- Poll actual ComfyUI history; save real output bytes locally and display them in the browser.
- Keep job state, generation parameters, provider errors, and output paths in SQLite across restarts.
- Report ComfyUI reachability and checkpoint configuration separately from API availability.
- Test end to end against a fake ComfyUI server without a GPU: `python -m unittest discover -s tests -v`.
- Configure small sites from registered modules with `STUDIO_SITE_CONFIG=site.example.json`; see [TOOL_CONTRACT.md](TOOL_CONTRACT.md). Image-to-image is in preview pending a real model run.

**Hardware boundary:** This build environment is a Linux container with no NVIDIA GPU and no installed ComfyUI. Claude separately reported running the text-to-image protocol against a real ComfyUI installation and a synthetic noise checkpoint. Image-to-image has not been tested against real ComfyUI or a real checkpoint. The fake service tests verify protocol and image delivery, not visual quality or model compatibility.

## Next milestone for Claude

Run image-to-image against real ComfyUI with a compatible checkpoint, compare the generated result with the input, and test the phone UI in a browser. Then build masked inpainting and enhancement as separate tools. See [HANDOFF.md](HANDOFF.md).
