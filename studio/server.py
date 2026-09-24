"""Loopback HTTP server and JSON API. CPU enhancement and optional ComfyUI generation."""
import json
import secrets
import urllib.parse
from io import BytesIO
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .comfy import ComfyClient
from .jobs import JobStore, start_job
from .images import decode_image
from .hidream import HiDreamEditor
from .tools import REGISTRY, load_site

PAGE = Path(__file__).parent / "static" / "index.html"
STATIC = PAGE.parent


def validate(body):
    if not isinstance(body, dict):
        raise ValueError("Expected a JSON object")
    mode = body.get("mode", "txt2img")
    if mode not in ("txt2img", "img2img", "ai_edit", "enhance", "adjust"):
        raise ValueError("This tool is not implemented")
    if mode == "adjust":
        from .enhance import read_photo
        from .adjust import validate_adjust
        raw, _, _, extension = decode_image(body.get("init_image"))
        photo = read_photo(raw)
        values = validate_adjust(body, photo.size)
        values.update(mode=mode, prompt="Photo " + values["action"], engine="cpu-photo-adjust",
                      width=photo.width, height=photo.height, input_extension=extension)
        return values, (raw, extension)
    if mode == "enhance":
        from .enhance import read_photo
        raw, width, height, extension = decode_image(body.get("init_image"))
        photo = read_photo(raw)
        width, height = photo.size
        target = body.get("target", 1920)
        strength = body.get("strength", 0.5)
        if type(target) is not int or target not in (1920, 3840):
            raise ValueError("Target must be 1920 or 3840 pixels")
        if type(strength) not in (int, float) or not 0 <= strength <= 1:
            raise ValueError("Strength must be between 0 and 1")
        return {"mode": mode, "prompt": "Enhance photo", "target": target,
                "strength": strength, "width": width, "height": height,
                "input_extension": extension, "engine": "cpu-lanczos-unsharp"}, (raw, extension)
    prompt = body.get("prompt")
    negative = body.get("negative_prompt", "")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 2000:
        raise ValueError("Prompt must contain 1–2000 characters")
    if not isinstance(negative, str) or len(negative) > 2000:
        raise ValueError("Negative prompt must be at most 2000 characters")
    values = {"mode": mode, "prompt": prompt.strip(), "negative_prompt": negative}
    input_image = None
    if mode in ("img2img", "ai_edit"):
        raw, width, height, extension = decode_image(body.get("init_image"))
        if mode == "ai_edit":
            from .enhance import read_photo
            photo = read_photo(raw).convert("RGB")
            width, height = photo.size
            # Apply camera orientation before inference and reject truncated
            # files now, rather than claiming a queued edit for bad input.
            clean = BytesIO()
            photo.info.clear()
            photo.save(clean, format="PNG")
            raw, extension = clean.getvalue(), ".png"
            seed = body.get("seed", 3)
            if type(seed) is not int or not 0 <= seed < 2**32:
                raise ValueError("Seed must be a 32-bit unsigned integer")
            values.update({"width": width, "height": height, "seed": seed,
                           "input_extension": extension, "engine": "HiDream-E1.1"})
            return values, (raw, extension)
        denoise = body.get("denoise", 0.6)
        if type(denoise) not in (int, float) or not 0.05 <= denoise <= 1:
            raise ValueError("Denoise must be between 0.05 and 1")
        values.update({"width": width, "height": height, "denoise": float(denoise), "input_extension": extension})
        input_image = (raw, extension)
    for key, default, low, high in (("width", 512, 256, 1536), ("height", 512, 256, 1536), ("steps", 20, 1, 80)):
        if mode == "img2img" and key in ("width", "height"):
            continue
        value = body.get(key, default)
        if type(value) is not int or not low <= value <= high or key in ("width", "height") and value % 64:
            raise ValueError(f"Invalid {key}")
        values[key] = value
    seed = body.get("seed", secrets.randbelow(2**32))
    if type(seed) is not int or not 0 <= seed < 2**64:
        raise ValueError("Invalid seed")
    values["seed"] = seed
    cfg = body.get("cfg", 7.0)
    if type(cfg) not in (int, float) or not 1 <= cfg <= 20:
        raise ValueError("CFG must be between 1 and 20")
    values["cfg"] = float(cfg)
    return values, input_image


def create_server(host="127.0.0.1", port=8765, data_dir=Path("data"), comfy_url="http://127.0.0.1:8188", checkpoint="", job_timeout=300, site_config=None, hidream=None, ai_workflow=None, comfy_api_key=None):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("Studio only supports loopback binding")
    if not isinstance(job_timeout, int) or not 1 <= job_timeout <= 86400:
        raise ValueError("STUDIO_JOB_TIMEOUT must be 1–86400 seconds")
    store = JobStore(data_dir)
    comfy = ComfyClient(comfy_url, api_key=comfy_api_key)
    if hidream is None and ai_workflow:
        from .workflow_editor import ComfyWorkflowEditor
        hidream = ComfyWorkflowEditor(comfy_url, ai_workflow, timeout=job_timeout, api_key=comfy_api_key)
    hidream = hidream or HiDreamEditor()
    site = load_site(site_config)

    def ai_health():
        issue = hidream.availability() if "ai_edit" in site["tools"] else "AI editing is disabled in this site configuration"
        return {"ready": issue is None, "error": issue,
                "provider": getattr(hidream, "provider", "hidream-direct"),
                "name": getattr(hidream, "name", "HiDream E1.1"),
                "model_loaded": getattr(hidream, "module", None) is not None if isinstance(hidream, HiDreamEditor) else None}

    class Handler(BaseHTTPRequestHandler):
        def trusted_host(self):
            allowed = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
            return self.headers.get("Host", "") in allowed

        def send(self, code, body, mime="application/json"):
            if mime == "application/json":
                body = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self.trusted_host():
                return self.send(403, {"error": "Untrusted Host"})
            path = urllib.parse.urlsplit(self.path).path
            if path == "/":
                return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if path == "/generation":
                return self.send(200, (STATIC / "generation.html").read_bytes(), "text/html; charset=utf-8")
            if path in ("/editor.js", "/editor.css", "/commands.js"):
                return self.send(200, (STATIC / path[1:]).read_bytes(), "text/css" if path.endswith(".css") else "text/javascript")
            if path == "/manifest.webmanifest":
                return self.send(200, (STATIC / "manifest.webmanifest").read_bytes(), "application/manifest+json")
            if path == "/icon.svg":
                return self.send(200, (STATIC / "icon.svg").read_bytes(), "image/svg+xml")
            if path == "/api/ai/health":
                return self.send(200, ai_health())
            if path == "/api/health":
                try:
                    stats = comfy.status()
                    reachable, error = bool(stats), None
                    try:
                        found = checkpoint in comfy.checkpoints() if checkpoint else False
                    except Exception:
                        found = False
                except Exception as exc:
                    reachable, error, found = False, str(exc), False
                editor = ai_health()
                return self.send(200, {"api": "ready", "storage": "ready", "comfyui": {"reachable": reachable, "error": error},
                                       "checkpoint": {"configured": bool(checkpoint), "filename": checkpoint or None, "found": found},
                                       "hidream": editor, "ai_editor": editor})
            if path == "/api/jobs":
                return self.send(200, store.list())
            if path == "/api/tools":
                return self.send(200, {"title": site["title"], "tools": [REGISTRY[t].public() for t in site["tools"]]})
            parts = path.split("/")
            if len(parts) == 4 and parts[1:3] == ["api", "jobs"]:
                job = store.get(parts[3])
                return self.send(200, job) if job else self.send(404, {"error": "Job not found"})
            if len(parts) == 5 and parts[1:3] == ["api", "jobs"] and parts[4] == "input":
                try:
                    image = store.input_image(parts[3])
                except (OSError, ValueError):
                    image = None
                if not image:
                    return self.send(404, {"error": "Starting image not found"})
                raw, extension = image
                return self.send(200, raw, "image/jpeg" if extension == ".jpg" else "image/png")
            if len(parts) == 4 and parts[1:3] == ["api", "images"]:
                try:
                    image = store.image(parts[3])
                except (OSError, ValueError):
                    image = None
                return self.send(200, image, "image/png") if image else self.send(404, {"error": "Image not found"})
            return self.send(404, {"error": "Not found"})

        def do_POST(self):
            if not self.trusted_host():
                return self.send(403, {"error": "Untrusted Host"})
            if self.path != "/api/jobs":
                return self.send(404, {"error": "Not found"})
            if self.headers.get("Content-Type", "").split(";", 1)[0].lower() != "application/json":
                return self.send(415, {"error": "Content-Type must be application/json"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 14_100_000:
                    raise ValueError("Request must be 1–14100000 bytes")
                params, input_image = validate(json.loads(self.rfile.read(length)))
            except (ValueError, json.JSONDecodeError) as exc:
                return self.send(400, {"error": str(exc)})
            if params["mode"] not in site["tools"]:
                return self.send(403, {"error": "Requested tool is not enabled"})
            if params["mode"] == "ai_edit":
                issue = hidream.availability()
                if issue:
                    return self.send(503, {"error": issue})
                params["engine"] = getattr(hidream, "name", "HiDream-E1.1")
            if params["mode"] not in ("enhance", "adjust", "ai_edit") and not checkpoint:
                return self.send(503, {"error": "Set CHECKPOINT_FILENAME before generation"})
            return self.send(202, start_job(store, comfy, checkpoint, params, job_timeout, input_image, hidream))

    return ThreadingHTTPServer((host, port), Handler)
