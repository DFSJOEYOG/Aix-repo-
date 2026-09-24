import os
from pathlib import Path

from .server import create_server
from .hidream import HiDreamEditor


def main():
    server = create_server(
        host="127.0.0.1",
        port=int(os.getenv("STUDIO_PORT", "8765")),
        data_dir=Path(os.getenv("STUDIO_DATA_DIR", "data")),
        comfy_url=os.getenv("COMFYUI_URL", "http://127.0.0.1:8188"),
        checkpoint=os.getenv("CHECKPOINT_FILENAME", ""),
        job_timeout=int(os.getenv("STUDIO_JOB_TIMEOUT", "300")),
        site_config=os.getenv("STUDIO_SITE_CONFIG"),
        hidream=HiDreamEditor(os.getenv("HIDREAM_E1_DIR"), os.getenv("HIDREAM_E1_MODEL_DIR")),
    )
    print(f"Studio running at http://127.0.0.1:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
