# Connect the local editor to a model worker

The editor and the GPU worker may run on different computers. This branch uses ComfyUI's API and an explicit image-editing workflow. PyTorch is not required inside the editor's Python environment.

## Local Windows editor

1. Open this repository from branch `codex/runtime-connection`.
2. Double-click `Check-AIX-PC.cmd` to create `reports/aix-pc-report.json`. It reports hardware and checks local ComfyUI ports; it installs nothing.
3. With Python 3.11+ installed, double-click `Start-AIX.cmd`. It creates an isolated editor environment, installs the editor requirements, and opens the local studio. It does not download AI models.
4. Once the model worker has been tested, copy `studio.local.example.json` to `studio.local.json`, set its ComfyUI URL and workflow filename, and restart the editor.

The Windows scripts still need a Windows run; they were written in a Linux development environment. Keep error text if startup fails.

## HiDream E1.1 workflow

`workflows/hidream-e1-1.json` is an API graph converted from the [official Comfy workflow](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/hidream_e1_1.json), with its source blob SHA recorded in the file. It uses separate UNET, four text encoders and VAE loaders, plus image conditioning.

Use the [official Comfy E1.1 instructions](https://docs.comfy.org/tutorials/image/hidream/hidream-e1) for models and locations. The documented diffusion file alone is 34.2 GB. The official page reports full precision memory failures even on a 24 GB 4090D and uses FP8 in the example. File size is not a precise VRAM requirement. Choose model and precision after identifying the worker GPU and RAM.

If Kaggle tests require another model, export that tested workflow in API format and wrap it with `name`, `graph`, `bindings` and `output_node`. A binding is `["node-id", "input-field"]`; the required binding keys are `image`, `prompt` and `seed`. `output_node` identifies a `SaveImage` node. The shipped E1.1 file shows the full structure. The canvas UI JSON (`nodes`/`links`) cannot be used directly as an API graph.

## Remote worker authentication

`COMFYUI_URL` is set on the editor server. A remote authenticated worker must use a direct HTTPS URL and enforce `Authorization: Bearer <token>` for all API routes. Stock ComfyUI does not acquire authentication just because the client sends a token; the worker owner must configure it.

Set `COMFYUI_API_KEY` in the process environment or ignored `studio.local.json`. Authenticated requests refuse redirects. Keep tokens and notebook secret files out of Git.

## Evidence required before calling AI editing working

- `/api/ai/health` checks workflow nodes and model filenames; it does not prove GPU memory fit or inference quality.
- Submit a real image and instruction from the editor. The saved job must complete with an output from the configured `SaveImage` node.
- Compare the output with the input for the requested edit and unintended changes. Record GPU, model versions, dimensions, elapsed time and failures.
- Current development tests use fake ComfyUI HTTP responses and real PNG encoding. No real HiDream or Kaggle generation has been verified here.

The older direct `HIDREAM_E1_DIR` / `HIDREAM_E1_MODEL_DIR` adapter remains available when `STUDIO_AI_WORKFLOW` is unset. It imports the upstream Python pipeline and requires its full dependencies/resources. The ComfyUI path supports a separately configured worker.
