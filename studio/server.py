"""Loopback HTTP server and JSON API. No external Python packages required."""
import json
import os
import secrets
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .comfy import ComfyClient
from .jobs import JobStore, start_job

PAGE = Path(__file__).parent / "static" / "index.html"


def validate(body):
    if not isinstance(body, dict):
        raise ValueError("Expected a JSON object")
    prompt = body.get("prompt")
    negative = body.get("negative_prompt", "")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 2000:
        raise ValueError("Prompt must contain 1–2000 characters")
    if not isinstance(negative, str) or len(negative) > 2000:
        raise ValueError("Negative prompt must be at most 2000 characters")
    values = {"prompt": prompt.strip(), "negative_prompt": negative}
    for key, default, low, high in (("width", 512, 256, 1536), ("height", 512, 256, 1536), ("steps", 20, 1, 80)):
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
    return values


def create_server(host="127.0.0.1", port=8765, data_dir=Path("data"), comfy_url="http://127.0.0.1:8188", checkpoint=""):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("Studio only supports loopback binding")
    store = JobStore(data_dir)
    comfy = ComfyClient(comfy_url)

    class Handler(BaseHTTPRequestHandler):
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
            path = urllib.parse.urlsplit(self.path).path
            if path == "/":
                return self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if path == "/api/health":
                try:
                    stats = comfy.status()
                    reachable, error = bool(stats), None
                except Exception as exc:
                    reachable, error = False, str(exc)
                return self.send(200, {"api": "ready", "storage": "ready", "comfyui": {"reachable": reachable, "error": error},
                                       "checkpoint": {"configured": bool(checkpoint), "filename": checkpoint or None}})
            if path == "/api/jobs":
                return self.send(200, store.list())
            parts = path.split("/")
            if len(parts) == 4 and parts[1:3] == ["api", "jobs"]:
                job = store.get(parts[3])
                return self.send(200, job) if job else self.send(404, {"error": "Job not found"})
            if len(parts) == 4 and parts[1:3] == ["api", "images"]:
                try:
                    image = store.image(parts[3])
                except (OSError, ValueError):
                    image = None
                return self.send(200, image, "image/png") if image else self.send(404, {"error": "Image not found"})
            return self.send(404, {"error": "Not found"})

        def do_POST(self):
            if self.path != "/api/jobs":
                return self.send(404, {"error": "Not found"})
            if not checkpoint:
                return self.send(503, {"error": "Set CHECKPOINT_FILENAME before generation"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 16_384:
                    raise ValueError("Request must be 1–16384 bytes")
                params = validate(json.loads(self.rfile.read(length)))
            except (ValueError, json.JSONDecodeError) as exc:
                return self.send(400, {"error": str(exc)})
            return self.send(202, start_job(store, comfy, checkpoint, params))

    return ThreadingHTTPServer((host, port), Handler)
