"""Run an administrator-configured ComfyUI image-editing API workflow."""
import copy
import json
import threading
import time
import uuid
from pathlib import Path

from .comfy import ComfyClient, ComfyError
from .enhance import read_photo


class ComfyWorkflowEditor:
    provider = "comfyui-workflow"

    def __init__(self, base_url, config_path, timeout=600, poll_interval=.75, api_key=None):
        self.client = ComfyClient(base_url, api_key=api_key)
        self.timeout = timeout
        self.poll_interval = poll_interval
        self.lock = threading.Lock()
        self.config = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self._validate_config()
        self.name = self.config.get("name", "ComfyUI photo edit")
        self._last_check = 0
        self._issue = "ComfyUI has not been checked"

    def _validate_config(self):
        if not isinstance(self.config, dict):
            raise ValueError("AI workflow configuration must be an object")
        graph = self.config.get("graph")
        if not isinstance(graph, dict) or not graph or len(graph) > 200:
            raise ValueError("AI workflow requires an API graph with 1–200 nodes")
        for key, node in graph.items():
            if not isinstance(node, dict) or not isinstance(node.get("class_type"), str) or not isinstance(node.get("inputs"), dict):
                raise ValueError(f"Invalid API workflow node {key}")
        bindings = self.config.get("bindings", {})
        if not isinstance(bindings, dict) or not {"image", "prompt", "seed"} <= bindings.keys():
            raise ValueError("AI workflow needs image, prompt and seed bindings")
        for name, binding in bindings.items():
            if not isinstance(binding, list) or len(binding) != 2:
                raise ValueError(f"Invalid workflow binding: {name}")
            node_id, input_name = binding
            if not isinstance(node_id, str) or node_id not in graph or input_name not in graph[node_id]["inputs"]:
                raise ValueError(f"Workflow binding {name} references an absent node/input")
        output = self.config.get("output_node")
        if not isinstance(output, str) or output not in graph or graph[output]["class_type"] != "SaveImage":
            raise ValueError("AI workflow output_node must reference a SaveImage node")

    def availability(self):
        if time.monotonic() - self._last_check < 5:
            return self._issue
        try:
            info = self.client.object_info()
            issues = []
            for node in self.config["graph"].values():
                kind = node["class_type"]
                if kind not in info:
                    issues.append(f"Missing ComfyUI node: {kind}")
                    continue
                schema = info[kind].get("input", {})
                fields = {**schema.get("required", {}), **schema.get("optional", {})}
                # Check model filenames/enumerated settings using ComfyUI's own
                # input schema. Dynamic uploads are supplied during submission.
                for name, value in node["inputs"].items():
                    spec = fields.get(name)
                    if kind == "LoadImage" and name == "image":
                        continue
                    if isinstance(value, str) and spec and isinstance(spec[0], list) and value not in spec[0]:
                        issues.append(f"{kind}.{name} is unavailable: {value}")
            self._issue = "; ".join(dict.fromkeys(issues)) or None
        except Exception as exc:
            self._issue = f"Cannot connect to the configured ComfyUI workflow: {exc}"
        self._last_check = time.monotonic()
        return self._issue

    def edit(self, raw, prompt, seed=3):
        issue = self.availability()
        if issue:
            raise ComfyError(issue)
        # One model job at a time avoids loading multiple large models for a
        # rapid sequence of button presses. The deadline includes queue time.
        deadline = time.monotonic() + self.timeout
        if not self.lock.acquire(timeout=self.timeout):
            raise ComfyError("AI edit timed out while waiting for the previous edit")
        try:
            client_id = str(uuid.uuid4())
            filename = self.client.upload_image(raw, client_id + ".png")
            graph = copy.deepcopy(self.config["graph"])
            for name, value in {"image": filename, "prompt": prompt, "seed": seed}.items():
                node_id, field = self.config["bindings"][name]
                graph[node_id]["inputs"][field] = value
            prompt_id = self.client.submit_graph(graph, client_id)
            while time.monotonic() < deadline:
                history = self.client.history(prompt_id)
                if history:
                    status = history.get("status", {})
                    if status.get("status_str") == "error":
                        raise ComfyError(f"ComfyUI edit failed: {status.get('messages', [])}")
                    if status.get("completed") is not False:
                        output = history.get("outputs", {}).get(self.config["output_node"], {})
                        images = [item for item in output.get("images", []) if item.get("type") == "output"]
                        if not images:
                            raise ComfyError("ComfyUI finished without the configured output image")
                        raw_output = self.client.output(images[0])
                        photo = read_photo(raw_output)
                        # Re-encode so file extensions, metadata and actual bytes agree.
                        from io import BytesIO
                        result = BytesIO()
                        photo.info.clear()
                        photo.save(result, format="PNG")
                        return result.getvalue()
                time.sleep(min(self.poll_interval, max(0, deadline - time.monotonic())))
            try:
                self.client.request("/queue", {"delete": [prompt_id]})
            except ComfyError:
                pass
            raise ComfyError("AI edit timed out. A queued job was removed; an already running ComfyUI job may still finish.")
        finally:
            self.lock.release()
