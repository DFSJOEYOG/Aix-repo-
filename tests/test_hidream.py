"""Verify the real API/job plumbing without pretending a model is installed."""
import base64
import io
import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

from PIL import Image
from studio.server import create_server


class FakeEditor:
    def __init__(self, available=True):
        self.available = available
        self.calls = []

    def availability(self):
        return None if self.available else "No CUDA GPU"

    def edit(self, raw, prompt, seed):
        self.calls.append((raw, prompt, seed))
        image = Image.open(io.BytesIO(raw)).convert("RGB")
        image.putpixel((0, 0), (251, 4, 9))
        result = io.BytesIO()
        image.save(result, "PNG")
        return result.getvalue()


class HiDreamAPITest(unittest.TestCase):
    def test_real_api_queue_with_injected_editor(self):
        with tempfile.TemporaryDirectory() as directory:
            model = FakeEditor()
            from pathlib import Path
            config = Path(directory) / "site.json"
            config.write_text(json.dumps({"title": "AI Edit", "tools": ["ai_edit"]}))
            server = create_server(port=0, data_dir=directory, hidream=model, site_config=config)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                image = io.BytesIO()
                Image.new("RGB", (64, 64), "blue").save(image, "PNG")
                payload = {"mode": "ai_edit", "prompt": "change the hair color to red", "seed": 42,
                           "init_image": base64.b64encode(image.getvalue()).decode()}
                def submit():
                    request = urllib.request.Request(base + "/api/jobs", json.dumps(payload).encode(),
                                                     {"Content-Type": "application/json", "Host": f"127.0.0.1:{server.server_port}"})
                    return json.load(urllib.request.urlopen(request))
                with self.assertRaises(urllib.error.HTTPError) as blocked:
                    model.available = False
                    submit()
                self.assertEqual(blocked.exception.code, 503)
                model.available = True
                job = submit()
                for _ in range(100):
                    current = json.load(urllib.request.urlopen(base + "/api/jobs/" + job["id"]))
                    if current["state"] != "queued" and current["state"] != "running":
                        break
                    time.sleep(.02)
                self.assertEqual(current["state"], "completed", current.get("error"))
                output = urllib.request.urlopen(base + current["image_url"]).read()
                self.assertEqual(Image.open(io.BytesIO(output)).getpixel((0, 0)), (251, 4, 9))
                self.assertEqual(model.calls[0][1:], (payload["prompt"], 42))
            finally:
                server.shutdown()
                server.server_close()
                thread.join()

    def test_no_local_model_reports_unavailable(self):
        from studio.hidream import HiDreamEditor
        self.assertIn("HIDREAM_E1_DIR", HiDreamEditor().availability())
