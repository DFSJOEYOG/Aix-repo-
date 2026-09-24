# AI Creator Studio

Two connected projects: the evolving modular photo/video editor and a virtual-influencer business using it. See [Product roadmap](PRODUCT_ROADMAP.md) for the full scope and update process, and [Creator studio brief](CREATOR_STUDIO_BRIEF.md) for the additional identity/content requirements.

Current integration branch: **`codex/runtime-connection`**. See [Claude/Codex handoff](HANDOFF_CLAUDE_RUNTIME.md) for file ownership and the Kaggle worker contract. On Windows, `Check-AIX-PC.cmd` creates a hardware report; `Start-AIX.cmd` launches the local editor with Python 3.11+. Follow [model connection setup](HIDREAM_LOCAL_SETUP.md) to connect a tested ComfyUI worker.

The private hosted browser edition is mirrored in [`web/`](web/) and described in [WEB_HOSTING.md](WEB_HOSTING.md). Its tools are browser based; it does not run AI models. [HIDREAM_LOCAL_SETUP.md](HIDREAM_LOCAL_SETUP.md) describes the new local HiDream-E1.1 editing path, its installation requirements and the model test still needed.


A local first prompt to image studio. This milestone provides a working browser → API → ComfyUI → image path, with a persistent job history. No model, GPU, or ComfyUI is bundled.

## Photo editor

The front page now has a top command helper, photo upload, enhancement, manual color brush, lighting controls, center crop, resize, comparison, download and saved history. Select **Use result for next edit** to chain edits. See [PHOTO_EDITOR_STATUS.md](PHOTO_EDITOR_STATUS.md) for exact capabilities, tests and limitations. The local server front page routes natural-language photo edit instructions to HiDream E1.1 when a CUDA model is configured; otherwise it explains why AI editing is unavailable. Manual image commands work independently. The hosted static site has only browser tools. Generation and GPU photo editing are also available at `/generation` on the local server.

## Try enhancement now (no GPU or ComfyUI needed)

Use branch `codex/img2img-preview`. In its directory run:

```powershell
py -m pip install -r requirements.txt
py -m studio
```

Open http://127.0.0.1:8765 on that computer. Choose **Enhance HD / 4K**, select up to 20 photos, choose output size and sharpness, then click Enhance photos. Each result has an original/result toggle and PNG download. Keep the page open for the bulk queue.

This is CPU Lanczos resizing plus unsharp masking, not AI detail restoration. HD/4K means 1920/3840 pixels on the longest edge, preserving proportions, including downscaling larger inputs. Inputs are PNG/JPEG up to 10 MB, 4096 pixels per edge and 16 megapixels. Outputs omit photo metadata. History and original inputs stay on the host in `data/`.

Phone access still requires a private connection; there is no hosted phone URL yet.

## Run AI generation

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

Run image-to-image against real ComfyUI with a compatible checkpoint, compare the generated result with the input, and test the phone UI in a browser. Then build masked inpainting and model-based detail restoration as separate tools. See [HANDOFF.md](HANDOFF.md).
