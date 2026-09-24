# AIX: Claude / Codex runtime handoff

## Shared goal

Build a photo editor that performs real edits from an uploaded image and a chat-style instruction. First acceptance target: upload a portrait, submit “change the hair color to red,” receive a real model result in the editor, compare before/after, save job history, and download the PNG. Then test background object removal, expression changes, subtle proportion edits, and model enhancement/bulk processing. Phone access follows a working authenticated model connection.

Existing HD/4K enhancement is resize and sharpen. It is not model-based detail restoration. Unit tests do not establish output quality or customer readiness.

## Branches and ownership

- Shared starting commit: `dfc0b8cae7f94a7918e645f816bf933c9bb6045d` on `codex/img2img-preview`.
- Codex owns `codex/runtime-connection`: `studio/`, `studio/static/`, application `tests/`, Windows launch/diagnostic scripts, and the sample `workflows/hidream-e1-1.json`.
- Claude should create `claude/kaggle-worker` from the latest `codex/runtime-connection`. Own `runtime/kaggle/`, `workflows/kaggle-edit.json`, and `KAGGLE_RUNTIME_STATUS.md`.
- Do not force-push shared branches, merge to main, or deploy the phone site during integration. Send proposed contract changes before editing the other owner's files. Return the notebook/runtime branch's commit SHA or PR.

## Codex changes in this branch

- A ComfyUI image-editing adapter loads a trusted API workflow config and substitutes explicit image/prompt/seed bindings. The generic SD checkpoint workflow is not reused for HiDream.
- Workflow/node/model availability checks, image upload, job submission, polling, selected-output retrieval and saved PNG delivery.
- Remote Bearer authentication across JSON requests, multipart uploads, polling and downloads; authenticated remote URLs require HTTPS and redirects are blocked.
- UI fixes: disabled AI cannot accidentally run the previously selected CPU tool; the AI connection can be refreshed; incomplete hair-color instructions ask for a color.
- Uploaded AI images are decoded, EXIF-oriented and normalized before enqueueing. Corrupt headers are rejected before a GPU job.
- `studio.local.json` config, `Start-AIX.cmd` launcher, and `Check-AIX-PC.cmd` diagnostic. Private config/reports are ignored by Git.
- Tests use real local HTTP servers with fake Comfy responses. Real model output remains unverified. Windows scripts have not been run on Windows here.

## Claude owns: Kaggle worker

1. Measure the assigned GPU, VRAM, RAM, free disk, framework version, network availability and runtime/session constraints.
2. Load a model that fits the runtime and performs instruction-based image edits. E1.1 is the existing sample; if another model is needed, keep the outer API contract and supply a new workflow config.
3. Run a real input image; save input, output, workflow, model identifiers/versions, seed, elapsed time and relevant errors.
4. Establish a supported, authenticated way for Joe's editor server to reach the worker. GitHub sync alone does not create an inference connection. If Kaggle cannot support it, report the actual constraint and an alternative plan before changing the app architecture.
5. Create a reproducible notebook/setup in `runtime/kaggle/`. Store credentials in notebook secrets/environment, not repository files or handoff text. Do not commit weights or private user photos.

## Worker contract

Use the standard ComfyUI HTTP API:

- `GET /object_info`: node schemas and installed model filename choices.
- `GET /system_stats`: runtime health.
- `POST /upload/image`: multipart `image`, `type=input`, `overwrite=false`; return a safe root input filename in `name`.
- `POST /prompt`: JSON `{ "prompt": <API graph>, "client_id": <UUID> }`; return `prompt_id` or an explicit error.
- `GET /history/{prompt_id}`: pending, completed output metadata, or explicit execution error.
- `GET /view?filename=...&subfolder=...&type=output`: final image bytes.
- `POST /queue` with `{ "delete": ["prompt-id"] }`: remove a timed-out queued job. The editor does not globally interrupt another job.

For remote access, enforce `Authorization: Bearer <token>` on every route. Provide a direct HTTPS base URL; the editor refuses authenticated redirects. Joe sets the token locally with `COMFYUI_API_KEY`; do not paste it into the handoff.

The workflow file contains `name`, `graph`, `bindings.image`, `bindings.prompt`, `bindings.seed`, and `output_node`. A binding is `["node-id", "input-field"]`. `output_node` must identify a `SaveImage` node. Use API graph format, not canvas UI format. See the E1.1 sample.

## Return to Codex

- Branch and commit SHA or PR link.
- Actual GPU/VRAM/RAM and installed runtime version.
- Model identifiers, precision and workflow config path.
- A real input/output pair demonstrating the intended edit, timing and dimensions.
- Connection method, base URL, authentication header contract, and where Joe sets the secret (not its value).
- What is verified, what failed, and what remains untested.

Next joint test: Joe submits one real edit from AIX; trace the same job through upload, inference, history, display and download. Then broaden the tool list.
