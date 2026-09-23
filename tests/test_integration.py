import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from studio.server import create_server


PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000b49444154789c636000020000050001a5f645400000000049454e44ae426082")


class FakeComfy(BaseHTTPRequestHandler):
    workflow = None

    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path == "/system_stats":
            return self.send({"system": {"devices": []}})
        if self.path.startswith("/history/"):
            return self.send({"prompt-1": {"status": {"completed": True}, "outputs": {"7": {"images": [
                {"filename": "result.png", "subfolder": "", "type": "output"}]}}}})
        if self.path.startswith("/view?"):
            self.send_response(200)
            self.send_header("Content-Length", str(len(PNG)))
            self.end_headers()
            return self.wfile.write(PNG)
        self.send_error(404)

    def do_POST(self):
        FakeComfy.workflow = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send({"prompt_id": "prompt-1"})

    def send(self, payload):
        data = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class IntegrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.fake = ThreadingHTTPServer(("127.0.0.1", 0), FakeComfy)
        self.studio = create_server(port=0, data_dir=Path(self.tmp.name),
                                    comfy_url=f"http://127.0.0.1:{self.fake.server_port}",
                                    checkpoint="test-model.safetensors")
        for server in (self.fake, self.studio):
            threading.Thread(target=server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.studio.server_port}"

    def tearDown(self):
        for server in (self.studio, self.fake):
            server.shutdown()
            server.server_close()
        self.tmp.cleanup()

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as r:
            return json.load(r)

    def test_prompt_to_saved_image_and_history(self):
        health = self.get("/api/health")
        self.assertTrue(health["comfyui"]["reachable"])
        self.assertTrue(health["checkpoint"]["configured"])
        body = json.dumps({"prompt": "a red kite", "width": 512, "height": 512, "seed": 42}).encode()
        req = urllib.request.Request(self.base + "/api/jobs", body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            self.assertEqual(r.status, 202)
            job_id = json.load(r)["id"]
        for _ in range(100):
            job = self.get("/api/jobs/" + job_id)
            if job["state"] in ("completed", "failed"):
                break
            time.sleep(.03)
        self.assertEqual(job["state"], "completed", job["error"])
        self.assertEqual(job["params"]["seed"], 42)
        self.assertEqual(FakeComfy.workflow["prompt"]["1"]["inputs"]["ckpt_name"], "test-model.safetensors")
        self.assertEqual(FakeComfy.workflow["prompt"]["2"]["inputs"]["text"], "a red kite")
        with urllib.request.urlopen(self.base + job["image_url"]) as r:
            self.assertEqual(r.read(), PNG)
        self.assertEqual(self.get("/api/jobs")[0]["id"], job_id)
        self.assertEqual(len(list((Path(self.tmp.name) / "images").glob("*.png"))), 1)

    def test_invalid_input_does_not_enqueue(self):
        body = json.dumps({"prompt": "", "width": 512}).encode()
        req = urllib.request.Request(self.base + "/api/jobs", body, {"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as raised:
            urllib.request.urlopen(req)
        self.assertEqual(raised.exception.code, 400)
        self.assertEqual(self.get("/api/jobs"), [])


if __name__ == "__main__":
    unittest.main()
