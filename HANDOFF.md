# Handoff / verified scope

## Architecture

`studio/server.py` serves the browser UI and JSON API. `studio/comfy.py` owns ComfyUI protocol and workflow node IDs. `studio/jobs.py` persists jobs and runs the polling worker. SQLite and generated PNGs live under `STUDIO_DATA_DIR` (default `data/`). No dependency install is needed.

## Local proof

Run `python -m unittest discover -s tests -v`. The integration tests start a fake ComfyUI and the real studio HTTP server, submit text-to-image and image-to-image requests through HTTP, wait for completion, and check output and uploaded source bytes. These tests do **not** prove a model actually generated or edited an image.

## Real machine acceptance

Set the exact `CHECKPOINT_FILENAME` installed in ComfyUI. Check `/api/health` reports `comfyui.reachable: true` and `checkpoint.found: true`. Generate an image, then upload a real PNG/JPEG using the Edit photo control with a 0.35 denoise setting. Verify the new result differs from the source appropriately, that both images remain after a restart, and that the UI works on a phone browser. Capture ComfyUI's error if the checkpoint or node format differs. No real GPU is available in this container.

## Integration notes

If replacing the backend with FastAPI/Next.js, preserve the API contract (`POST /api/jobs`, `GET /api/jobs/{id}`, `GET /api/jobs/{id}/input`, `GET /api/jobs`, `GET /api/health`, `GET /api/tools`, `GET /api/images/{id}`) and carry the integration tests forward. Frontend features have to trace to a completed job and real output. Review limitations before remote deployment: authentication, rate limits, concurrency, quota and storage cleanup.
