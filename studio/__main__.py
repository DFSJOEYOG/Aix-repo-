import argparse
import threading
import webbrowser
from pathlib import Path

from .server import create_server
from .hidream import HiDreamEditor
from .config import load_config


def main():
    parser = argparse.ArgumentParser(description="Run the local AIX photo studio")
    parser.add_argument("--config", help="Local JSON configuration file")
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()
    config = load_config(args.config)
    direct = None if config["STUDIO_AI_WORKFLOW"] else HiDreamEditor(config["HIDREAM_E1_DIR"], config["HIDREAM_E1_MODEL_DIR"])
    server = create_server(
        host="127.0.0.1",
        port=config["STUDIO_PORT"],
        data_dir=Path(config["STUDIO_DATA_DIR"]),
        comfy_url=config["COMFYUI_URL"],
        checkpoint=config["CHECKPOINT_FILENAME"],
        job_timeout=config["STUDIO_JOB_TIMEOUT"],
        site_config=config["STUDIO_SITE_CONFIG"],
        hidream=direct,
        ai_workflow=config["STUDIO_AI_WORKFLOW"],
        comfy_api_key=config["COMFYUI_API_KEY"],
    )
    print(f"Studio running at http://127.0.0.1:{server.server_port}", flush=True)
    if args.open_browser:
        threading.Thread(target=webbrowser.open, args=(f"http://127.0.0.1:{server.server_port}",), daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
