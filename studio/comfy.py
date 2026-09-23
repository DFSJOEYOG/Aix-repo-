"""Small ComfyUI API adapter. Workflow IDs never leave this module."""
import json
import urllib.parse
import urllib.request


class ComfyError(Exception):
    pass


class ComfyClient:
    def __init__(self, base_url, timeout=10):
        parsed = urllib.parse.urlparse(base_url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError("COMFYUI_URL must be an HTTP(S) URL")
        # Never use user supplied URLs; this base comes only from server configuration.
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(self, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(self.base_url + path, data=data,
                                         headers={"Content-Type": "application/json"} if data else {})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.read()
        except Exception as exc:
            raise ComfyError(f"ComfyUI request failed: {exc}") from exc

    def status(self):
        return json.loads(self.request("/system_stats"))

    def checkpoints(self):
        info = json.loads(self.request("/object_info/CheckpointLoaderSimple"))
        return info["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]

    def submit(self, params, checkpoint, client_id):
        graph = workflow(params, checkpoint)
        response = json.loads(self.request("/prompt", {"prompt": graph, "client_id": client_id}))
        if response.get("node_errors"):
            raise ComfyError(f"Workflow rejected: {response['node_errors']}")
        if not isinstance(response.get("prompt_id"), str):
            raise ComfyError(f"Missing prompt_id in ComfyUI response: {response}")
        return response["prompt_id"]

    def history(self, prompt_id):
        value = json.loads(self.request("/history/" + urllib.parse.quote(prompt_id, safe="")))
        return value.get(prompt_id)

    def output(self, image):
        if image.get("type") != "output":
            raise ComfyError("Unexpected output type")
        query = urllib.parse.urlencode({"filename": image["filename"],
                                        "subfolder": image.get("subfolder", ""), "type": "output"})
        return self.request("/view?" + query)


def workflow(params, checkpoint):
    """ComfyUI core-node API graph (no custom nodes)."""
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": checkpoint}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": params["prompt"], "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": params["negative_prompt"], "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": params["width"], "height": params["height"], "batch_size": 1}},
        "5": {"class_type": "KSampler", "inputs": {"seed": params["seed"], "steps": params["steps"],
              "cfg": params["cfg"], "sampler_name": "euler", "scheduler": "normal", "denoise": 1,
              "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "Studio", "images": ["6", 0]}},
    }
