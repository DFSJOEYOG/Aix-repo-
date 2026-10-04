"""Small ComfyUI API adapter. Workflow IDs never leave this module."""
import json
import uuid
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

    def upload_image(self, image, filename):
        boundary = "Studio" + uuid.uuid4().hex
        parts = []
        for key, value in (("type", "input"), ("overwrite", "false")):
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{key}\"\r\n\r\n{value}\r\n".encode())
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{filename}\"\r\nContent-Type: image/{'jpeg' if filename.endswith('.jpg') else 'png'}\r\n\r\n".encode())
        parts.extend((image, f"\r\n--{boundary}--\r\n".encode()))
        request = urllib.request.Request(self.base_url + "/upload/image", data=b"".join(parts),
                                         headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                uploaded = json.load(response)
        except Exception as exc:
            raise ComfyError(f"ComfyUI image upload failed: {exc}") from exc
        name = uploaded.get("name")
        if not isinstance(name, str) or not name or "/" in name or "\\" in name:
            raise ComfyError("ComfyUI upload did not return a safe image name")
        return name

    def submit(self, params, checkpoint, client_id, input_filename=None):
        graph = workflow(params, checkpoint, input_filename)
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


def workflow(params, checkpoint, input_filename=None):
    """ComfyUI core-node API graph (no custom nodes)."""
    graph = {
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
    if params.get("mode") == "img2img":
        if not input_filename:
            raise ComfyError("Image-to-image job has no uploaded starting image")
        graph["4"] = {"class_type": "LoadImage", "inputs": {"image": input_filename}}
        graph["8"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["4", 0], "vae": ["1", 2]}}
        graph["5"]["inputs"]["latent_image"] = ["8", 0]
        graph["5"]["inputs"]["denoise"] = params["denoise"]
    return graph
