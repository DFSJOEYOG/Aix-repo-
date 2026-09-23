# Handoff / verified scope

## Architecture

`studio/server.py` serves the browser UI and JSON API. `studio/comfy.py` owns ComfyUI protocol and workflow node IDs. `studio/jobs.py` persists jobs and runs the polling worker. SQLite and generated PNGs live under `STUDIO_DATA_DIR` (default `data/`). No dependency install is needed.

## Local proof

Run `python -m unittest discover -s tests -v`. The integration test starts a fake ComfyUI and the real studio HTTP server, submits through HTTP, waits for completion, and checks the image bytes. This does **not** prove a model actually generated an image.

## Real machine acceptance

Set the exact `CHECKPOINT_FILENAME` installed in ComfyUI. Check `/api/health` reports `comfyui.reachable: true` and `checkpoint.configured: true`. Generate an image, verify the gallery returns actual PNG bytes, then restart the studio and verify the history remains. Capture ComfyUI's error if the checkpoint or sampler differs. No real GPU is available in this container.

## Integration notes

Keep this branch separate from Claude's branch. If Claude replaces this backend with FastAPI/Next.js, preserve the API contract (`POST /api/jobs`, `GET /api/jobs/{id}`, `GET /api/jobs`, `GET /api/health`, `GET /api/images/{id}`) and carry the integration test forward. Frontend features have to trace to a completed job and real output. Review limitations before remote deployment: authentication, rate limits, content type hardening, concurrency, quota and storage cleanup.
