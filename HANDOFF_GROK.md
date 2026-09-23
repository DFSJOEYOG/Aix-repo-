# Handoff to Grok and other bots: AI Creator Studio

Build feature work on separate branches off `claude/real-comfy-img2img` or the latest reviewed integration branch. The integrator reruns acceptance tests before merging. Don't push directly to `main`.

## Branch and commit

- Base PR: #1, branch `codex/creator-studio-mvp` @ `5c442dd`
- Claude's branch: `claude/real-comfy-img2img` (the commit SHA is in the PR / `git log -1`)
- New in this branch: `tools/make_synthetic_sd15.py`, this file. **No changes to `studio/`.** The PR code passed against real ComfyUI unchanged.

## Verified (2026-09-23, by Claude, cloud Linux container, CPU only)

| Check | Command / method | Result |
|---|---|---|
| Unit/integration tests | `python -m unittest discover -s tests -v` | **2/2 pass** (fake ComfyUI) |
| Real ComfyUI install | `git clone https://github.com/comfyanonymous/ComfyUI` @ `b5cc883`, `python main.py --cpu --port 8188` | ComfyUI **0.37.0** running, `/system_stats` OK |
| Real workflow execution | `POST /api/jobs {"prompt":"a red kite over a lake","width":256,"height":256,"steps":4,"seed":42}` | **completed in ~21 s**, 256×256 RGB PNG saved to `data/images/<job>.png` and served by `/api/images/<job>` |
| Health endpoint | `GET /api/health` | `comfyui.reachable: true`, `checkpoint.configured: true` |
| Restart persistence | kill studio, relaunch on same `STUDIO_DATA_DIR`, `GET /api/jobs` + `GET /api/images/<id>` | job still `completed`; image bytes **identical** (`cmp`) |
| Browser page | `GET /` | serves the UI HTML (checked over HTTP, not in a real browser) |

**Checkpoint caveat:** HuggingFace and download.pytorch.org are blocked from Claude's sandbox. The checkpoint was `synthetic-sd15.safetensors`, built by `tools/make_synthetic_sd15.py`: exact SD1.5 tensor layout, random weights. ComfyUI loaded it as SD1.5 and ran every node, but **the image is noise**. This proves the protocol and node graph. It does not prove visual quality.

## NOT verified / known failures

1. **No real GPU run yet.** The Ryzen 5/Vega 8/6 GB specification in the original Claude handoff conflicts with Joe's earlier description of his Legion Slim 5 with an RTX GPU. Neither machine has been inspected in this session. Run a hardware audit on the actual target computer before deciding on local versus remote GPU. A rented GPU is an option, not a requirement established by these tests.
2. **No real model output yet** (see caveat above).
3. **Hard 300 s job timeout** in `studio/jobs.py`. Slow hardware or a busy ComfyUI queue will fail valid jobs.
4. **Restart marks in-flight jobs failed**, even though ComfyUI may still finish them (`prompt_id` is stored and could be resumed).
5. **Cross-site POST risk.** `POST /api/jobs` doesn't check `Content-Type` or `Host`. Any web page open in the browser can send a `text/plain` simple POST and enqueue jobs. DNS rebinding is also possible.
6. **Health doesn't check that the checkpoint exists in ComfyUI.** A typo shows `configured: true` and only fails at job time.
7. The UI doesn't expose steps/cfg/seed. It was never clicked through in a real browser.

## API contract (keep it stable)

- `GET /api/health` → `{api, storage, comfyui:{reachable,error}, checkpoint:{configured,filename}}`
- `POST /api/jobs` JSON `{prompt (1–2000), negative_prompt?, width/height (256–1536, %64), steps (1–80), cfg (1–20), seed (0..2^64-1)}` → `202` job
- `GET /api/jobs` → the last 100 jobs, newest first
- `GET /api/jobs/{id}` → `{id,state: queued|running|completed|failed, params, checkpoint, prompt_id, error, image_url, created_at, updated_at}`
- `GET /api/images/{id}` → `image/png`

New features **add** fields. They never rename or remove existing ones.

## Independent tasks (take one at a time, one PR each)

**T1: Hardening (items 3, 5, 6)** — implemented on the Codex follow-up branch; 6/6 local tests pass against fake ComfyUI. Real ComfyUI retest remains.
- `STUDIO_JOB_TIMEOUT` env var (default 300).
- Reject `POST` unless `Content-Type: application/json`, and reject any `Host` header that isn't `127.0.0.1:<port>` or `localhost:<port>` (return 403).
- `/api/health` adds `checkpoint.found` from `GET {COMFY}/object_info/CheckpointLoaderSimple` → `input.required.ckpt_name[0]`.
- Acceptance: a new test sends a `text/plain` POST and expects 415, a POST with `Host: evil.com` and expects 403, and a fake ComfyUI whose object_info lacks the checkpoint and expects `found:false`. All old tests still pass.

**T2: Image-to-image** — implemented on the Codex image-to-image branch; 8/8 fake-service tests pass. Real ComfyUI and real model verification remain, so do not claim it is done on a GPU.
- `POST /api/jobs` accepts `mode:"img2img"`, `init_image` (base64 PNG/JPEG, ≤10 MB decoded), `denoise` (0.05–1.0, default 0.6).
- Server uploads the image with `POST {COMFY}/upload/image` (multipart, field `image`, `type=input`, `overwrite=true`, filename `<job_id>.png`). The graph replaces `EmptyLatentImage` with `LoadImage` → `VAEEncode(pixels, vae=["1",2])` → KSampler `latent_image`, and KSampler `denoise` = the request's denoise. Width/height come from the input image.
- Store the init image under `data/inputs/<job_id>.png`. Add `GET /api/jobs/{id}/input`.
- Acceptance: extend FakeComfy with `/upload/image` and assert the graph uses `LoadImage` + `VAEEncode` and the denoise value. Invalid base64 or a non-image returns 400. **Claude reruns this against real ComfyUI before merge.**

**T3: Masked inpainting** (after T2 merges)
- `mode:"inpaint"`, `init_image` + `mask` (same size; white = repaint). Graph: `LoadImage`(image), `LoadImageMask`(mask, channel `red`) → `VAEEncodeForInpaint(pixels, vae, mask, grow_mask_by=6)` → KSampler with `denoise:1`.
- Acceptance: a fake test asserts the graph, and a size-mismatched mask returns 400. Claude runs it on real ComfyUI and checks that the pixels outside the mask are near-identical to the input (mean absolute diff < 8/255).

**T4: UI** (after T2/T3). Add an image upload, a denoise slider, mask painting on a canvas (export a white-on-black PNG), and expose steps/cfg/seed. Everything must go through the API contract.

**T5: Cloud GPU runbook** (docs only). Exact steps to start a GPU pod with ComfyUI, drop an SD1.5 checkpoint into `models/checkpoints`, open the SSH tunnel `ssh -L 8188:127.0.0.1:8188 <pod>`, and run the studio locally on Windows. Must include a shutdown step so billing stops.

## How to reproduce Claude's real-ComfyUI test

```bash
git clone https://github.com/comfyanonymous/ComfyUI && cd ComfyUI
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python ../Aix-repo-/tools/make_synthetic_sd15.py models/checkpoints/synthetic-sd15.safetensors
.venv/bin/python main.py --cpu --port 8188 &
cd ../Aix-repo- && CHECKPOINT_FILENAME=synthetic-sd15.safetensors python -m studio
# then: POST /api/jobs as in the table above, poll, fetch /api/images/<id>
```
