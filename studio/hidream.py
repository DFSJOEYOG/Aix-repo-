"""Local HiDream-E1.1 adapter. The official model code and weights stay external."""
import importlib
import io
import os
import sys
import threading
from pathlib import Path


class HiDreamError(RuntimeError):
    pass


class HiDreamEditor:
    def __init__(self, checkout=None, model_directory=None):
        self.checkout = Path(checkout).expanduser().resolve() if checkout else None
        self.model_directory = Path(model_directory).expanduser().resolve() if model_directory else None
        self.lock = threading.Lock()
        self.module = None

    def availability(self):
        if not self.checkout or not (self.checkout / "inference_e1_1.py").is_file():
            return "Set HIDREAM_E1_DIR to a checkout of the official HiDream-E1 repository"
        if not self.model_directory or not (self.model_directory / "transformer" / "diffusion_pytorch_model.safetensors.index.json").is_file():
            return "Set HIDREAM_E1_MODEL_DIR to the downloaded HiDream-E1.1 model directory"
        try:
            import torch
            if not torch.cuda.is_available():
                return "HiDream-E1.1 requires a CUDA GPU in this configuration"
        except ImportError:
            return "Install the official HiDream-E1 requirements in this Python environment"
        return None

    def edit(self, raw, prompt, seed=3):
        issue = self.availability()
        if issue:
            raise HiDreamError(issue)
        # The upstream pipeline stores its weights in module globals and switches
        # between editing/refinement during inference. Serialize all calls.
        with self.lock:
            if self.module is None:
                sys.path.insert(0, str(self.checkout))
                try:
                    module = importlib.import_module("inference_e1_1")
                    module.HIDREAM_E1_PATH = str(self.model_directory)
                    module.init_models()
                    self.module = module
                except Exception as exc:
                    raise HiDreamError(f"HiDream-E1.1 model initialization failed: {exc}") from exc
                finally:
                    sys.path.remove(str(self.checkout))
            from tempfile import TemporaryDirectory
            try:
                with TemporaryDirectory(prefix="aix-hidream-") as directory:
                    photo = Path(directory) / "input.png"
                    # decode_image already validated the uploaded PNG/JPEG.
                    photo.write_bytes(raw)
                    output, _ = self.module.edit_image(str(photo), prompt, seed=seed)
                    result = io.BytesIO()
                    output.convert("RGB").save(result, format="PNG")
                    return result.getvalue()
            except Exception as exc:
                raise HiDreamError(f"HiDream-E1.1 editing failed: {exc}") from exc
