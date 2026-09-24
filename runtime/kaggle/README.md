# AIX Kaggle worker

Runs ComfyUI + FLUX.1 Kontext dev (fp8) on a Kaggle GPU and exposes the standard ComfyUI
HTTP API to the AIX editor over HTTPS with `Authorization: Bearer <token>` on every route.

```
AIX editor ──HTTPS + Bearer──▶ https://<random>.trycloudflare.com
                                   │ (Cloudflare quick tunnel, cloudflared in the notebook)
                                   ▼
                          auth_proxy.py 127.0.0.1:8189   ← rejects anything without the token (401)
                                   │ strips Authorization, no redirects followed
                                   ▼
                          ComfyUI 127.0.0.1:8188          ← never exposed directly
```

## Files
| File | What |
|---|---|
| `aix_kaggle_worker.ipynb` | The notebook. Generated — edit the .py files, then `python runtime/kaggle/build_notebook.py`. |
| `build_notebook.py` | Embeds the files below into the notebook via `%%writefile` so Kaggle needs no repo access. |
| `probe_runtime.py` | GPU/VRAM/RAM/disk/CPU/torch/network probe → `results/runtime_probe.json`. |
| `auth_proxy.py` | aiohttp Bearer-auth reverse proxy (constant-time compare, 64 MB body cap, token ≥16 chars or it refuses to start). |
| `smoke_test.py` | Stdlib client that runs the exact editor contract against the public URL (401 checks, object_info, upload, prompt, history, view, queue delete). |
| `../../workflows/kaggle-edit.json` | API-format workflow + bindings for the editor. |

## Run it (Joe)
1. Kaggle → notebook `aix-kaggle-worker` (private). Settings: **GPU T4 x2**, **Internet on**.
2. Add-ons → Secrets → add **`AIX_WORKER_TOKEN`** (any long random string, ≥16 chars) and attach it to this notebook.
   Put the **same value** in `COMFYUI_API_KEY` on the PC running AIX. Never commit it.
3. Run All. Section 6 prints `AIX worker base URL: https://….trycloudflare.com`.
4. In AIX `studio.local.json`: ComfyUI base URL = that URL, workflow = `workflows/kaggle-edit.json`.
5. Leave the last cell running (keep-alive). Stop it + stop the session when done to save GPU quota.

The URL changes every session (quick tunnel). For a fixed URL use a named Cloudflare tunnel
(needs a Cloudflare account + domain; token would go in a second Kaggle secret).

## Constraints that shape this design
- Kaggle gives **1 interactive GPU session at a time**, 30 h/week GPU quota (shown in Settings), 12 h max session.
- No inbound ports → a tunnel is the only way in. The worker dies when the session ends.
- ComfyUI has no request auth → it binds to localhost; only the proxy is tunnelled.
- Models (~17.5 GB) download to `/kaggle/temp` each session (not `/kaggle/working`, which is saved output).
