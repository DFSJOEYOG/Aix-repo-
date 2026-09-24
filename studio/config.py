"""Small local configuration file; environment variables take precedence."""
import json
import os
from pathlib import Path

DEFAULTS = {"COMFYUI_URL": "http://127.0.0.1:8188", "COMFYUI_API_KEY": None, "CHECKPOINT_FILENAME": "",
            "STUDIO_PORT": 8765, "STUDIO_DATA_DIR": "data", "STUDIO_JOB_TIMEOUT": 600,
            "STUDIO_SITE_CONFIG": None, "STUDIO_AI_WORKFLOW": None,
            "HIDREAM_E1_DIR": None, "HIDREAM_E1_MODEL_DIR": None}
PATH_KEYS = {"STUDIO_DATA_DIR", "STUDIO_SITE_CONFIG", "STUDIO_AI_WORKFLOW", "HIDREAM_E1_DIR", "HIDREAM_E1_MODEL_DIR"}


def load_config(path=None):
    config_path = Path(path or "studio.local.json").resolve()
    data = {}
    if config_path.is_file():
        data = json.loads(config_path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict) or set(data) - DEFAULTS.keys():
            raise ValueError("Local config must contain only documented STUDIO/COMFYUI/HIDREAM settings")
    elif path:
        raise ValueError(f"Configuration file does not exist: {config_path}")
    values = {key: os.environ.get(key, data.get(key, default)) for key, default in DEFAULTS.items()}
    for key, value in values.items():
        if value is not None and type(value) not in (str, int):
            raise ValueError(f"Invalid configuration value for {key}")
    for key in PATH_KEYS:
        if values[key]:
            value = Path(values[key]).expanduser()
            values[key] = str(value if value.is_absolute() else config_path.parent / value)
    values["STUDIO_PORT"] = int(values["STUDIO_PORT"])
    if not 1 <= values["STUDIO_PORT"] <= 65535:
        raise ValueError("STUDIO_PORT must be between 1 and 65535")
    values["STUDIO_JOB_TIMEOUT"] = int(values["STUDIO_JOB_TIMEOUT"])
    return values
