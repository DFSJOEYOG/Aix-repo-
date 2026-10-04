import json
import base64
import struct
import zlib
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from studio.server import create_server
from studio.tools import load_site


PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000b49444154789c636000020000050001a5f645400000000049454e44ae426082")


def test_png():
    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 256, 256, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress((b"\0" + b"\x7f\x30\x30" * 256) * 256)) + chunk(b"IEND", b""))


class FakeComfy(BaseHTTPRequestHandler):
    workflow = None
    checkpoints = ["test-model.safetensors"]
    upload = None

    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path == "/system_stats":
            return self.send({"system": {"devices": []}})
        if self.path == "/object_info/CheckpointLoaderSimple":
            return self.send({"CheckpointLoaderSimple": {"input": {"required": {
                "ckpt_name": [FakeComfy.checkpoints]}}}})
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
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/upload/image":
            FakeComfy.upload = body
            return self.send({"name": "uploaded-photo.png", "subfolder": "", "type": "input"})
        FakeComfy.workflow = json.loads(body)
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
        FakeComfy.checkpoints = ["test-model.safetensors"]
        FakeComfy.upload = None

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
        self.assertTrue(health["checkpoint"]["found"])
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

    def test_rejects_wrong_content_type_and_host(self):
        body = b'{"prompt":"a kite"}'
        wrong_type = urllib.request.Request(self.base + "/api/jobs", body, {"Content-Type": "text/plain"})
        with self.assertRaises(urllib.error.HTTPError) as raised:
            urllib.request.urlopen(wrong_type)
        self.assertEqual(raised.exception.code, 415)
        wrong_host = urllib.request.Request(self.base + "/api/jobs", body,
                                            {"Content-Type": "application/json", "Host": "evil.com"})
        with self.assertRaises(urllib.error.HTTPError) as raised:
            urllib.request.urlopen(wrong_host)
        self.assertEqual(raised.exception.code, 403)
        self.assertEqual(self.get("/api/jobs"), [])

    def test_health_reports_missing_checkpoint(self):
        FakeComfy.checkpoints = ["different.safetensors"]
        health = self.get("/api/health")
        self.assertTrue(health["comfyui"]["reachable"])
        self.assertTrue(health["checkpoint"]["configured"])
        self.assertFalse(health["checkpoint"]["found"])

    def test_tool_listing_and_phone_manifest(self):
        tools = self.get("/api/tools")
        self.assertEqual([t["id"] for t in tools["tools"]], ["enhance", "adjust", "txt2img", "img2img", "ai_edit"])
        with urllib.request.urlopen(self.base + "/manifest.webmanifest") as response:
            self.assertEqual(response.headers.get_content_type(), "application/manifest+json")
            self.assertEqual(json.load(response)["display"], "standalone")
        with urllib.request.urlopen(self.base + "/icon.svg") as response:
            self.assertIn(b"<svg", response.read())

    def test_unimplemented_tool_rejected(self):
        config = Path(self.tmp.name) / "site.json"
        config.write_text('{"title":"Test","tools":["inpaint"]}')
        with self.assertRaisesRegex(ValueError, "implemented tool IDs"):
            load_site(config)

    def test_img2img_upload_workflow_and_saved_input(self):
        image = test_png()
        payload = {"mode": "img2img", "prompt": "a blue kite", "init_image": base64.b64encode(image).decode(),
                   "denoise": 0.35, "seed": 9}
        req = urllib.request.Request(self.base + "/api/jobs", json.dumps(payload).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as response:
            job_id = json.load(response)["id"]
        for _ in range(100):
            job = self.get("/api/jobs/" + job_id)
            if job["state"] in ("completed", "failed"):
                break
            time.sleep(.03)
        self.assertEqual(job["state"], "completed", job["error"])
        self.assertEqual((job["params"]["width"], job["params"]["height"]), (256, 256))
        self.assertNotIn("init_image", job["params"])
        self.assertIn(image, FakeComfy.upload)
        graph = FakeComfy.workflow["prompt"]
        self.assertEqual(graph["4"]["class_type"], "LoadImage")
        self.assertEqual(graph["4"]["inputs"]["image"], "uploaded-photo.png")
        self.assertEqual(graph["8"]["class_type"], "VAEEncode")
        self.assertEqual(graph["5"]["inputs"]["latent_image"], ["8", 0])
        self.assertEqual(graph["5"]["inputs"]["denoise"], 0.35)
        with urllib.request.urlopen(self.base + job["input_url"]) as response:
            self.assertEqual(response.read(), image)

    def test_bad_starting_images_rejected(self):
        for encoded in ("%not-base64", base64.b64encode(b"not-an-image").decode()):
            body = json.dumps({"mode": "img2img", "prompt": "kite", "init_image": encoded}).encode()
            req = urllib.request.Request(self.base + "/api/jobs", body, {"Content-Type": "application/json"})
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(req)
            self.assertEqual(raised.exception.code, 400)
        self.assertEqual(self.get("/api/jobs"), [])


if __name__ == "__main__":
    unittest.main()
