"""Tool contracts for composing small sites from independently implemented tools.

Register a tool only after its UI, API, workflow, storage and tests work.
"""
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Tool:
    id: str
    label: str
    description: str
    input_kind: str
    output_kind: str

    def public(self):
        return {"id": self.id, "label": self.label, "description": self.description,
                "input_kind": self.input_kind, "output_kind": self.output_kind}


REGISTRY = {
    "adjust": Tool("adjust", "Photo adjustments", "Color brush, lighting, center crop and resize", "image", "image/png"),
    "enhance": Tool("enhance", "Enhance HD / 4K", "CPU resize and sharpen; single or bulk photos", "image", "image/png"),
    "txt2img": Tool("txt2img", "Generate", "Create an image from a prompt", "prompt", "image/png"),
    "img2img": Tool("img2img", "Edit photo (preview)", "Change an uploaded image with a prompt; real model test pending", "image+prompt", "image/png"),
    "ai_edit": Tool("ai_edit", "HiDream-E1.1 edit (GPU)", "Prompt driven image edit on a local CUDA GPU", "image+prompt", "image/png"),
}


def load_site(path=None):
    if path is None:
        return {"title": "AI Creator Studio", "tools": ["enhance", "adjust", "txt2img", "img2img", "ai_edit"]}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("Site config needs a nonempty title")
    ids = data.get("tools")
    if not isinstance(ids, list) or not ids or any(not isinstance(t, str) for t in ids) or len(ids) != len(set(ids)) or any(t not in REGISTRY for t in ids):
        raise ValueError("Site config tools must be unique implemented tool IDs")
    return {"title": data["title"].strip(), "tools": ids}
