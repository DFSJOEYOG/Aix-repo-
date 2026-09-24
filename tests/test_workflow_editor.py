import base64
import io
import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image
from studio.server import create_server, validate
from studio.workflow_editor import ComfyWorkflowEditor


def png(color="blue"):
    result = io.BytesIO()
    Image.new("RGB", (64, 64), color).save(result, "PNG")
    return result.getvalue()


class WorkflowIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = {"name": "Test photo editor", "output_node": "9",
                       "bindings": {"image": ["1", "image"], "prompt": ["2", "text"], "seed": ["3", "noise_seed"]},
                       "graph": {"1": {"class_type": "LoadImage", "inputs": {"image": "placeholder.png"}},
                                 "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "placeholder"}},
                                 "3": {"class_type": "RandomNoise", "inputs": {"noise_seed": 0}},
                                 "4": {"class_type": "UNETLoader", "inputs": {"unet_name": "model.safetensors"}},
                                 "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "AIX"}}}}
        self.config_path = Path(self.tmp.name) / "workflow.json"
        self.config_path.write_text(json.dumps(self.config))
        self.submitted = None
        self.uploaded = None
        self.history_calls = 0
        self.failure = False
        self.never_complete = False
        self.deleted = None
        self.available_models = ["model.safetensors"]
        self.missing_node = None
        self.authorizations = []
        self.redirect = False
        fixture = self

        class FakeComfy(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def reply(self, data):
                raw = json.dumps(data).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                fixture.authorizations.append(self.headers.get("Authorization"))
                if fixture.redirect:
                    self.send_response(302)
                    self.send_header("Location", "/redirected")
                    self.end_headers()
                    return
                if self.path == "/object_info":
                    info = {node["class_type"]: {"input": {"required": {}}} for node in fixture.config["graph"].values()}
                    info["UNETLoader"]["input"]["required"]["unet_name"] = [fixture.available_models]
                    info.pop(fixture.missing_node, None)
                    return self.reply(info)
                if self.path.startswith("/history/"):
                    fixture.history_calls += 1
                    if fixture.never_complete:
                        return self.reply({})
                    if fixture.failure:
                        return self.reply({"test-job": {"status": {"status_str": "error", "messages": ["out of memory"]}}})
                    if fixture.history_calls == 1:
                        return self.reply({"test-job": {"status": {"completed": False}}})
                    return self.reply({"test-job": {"status": {"completed": True}, "outputs": {
                        "0": {"images": [{"filename": "wrong.png", "type": "output"}]},
                        "9": {"images": [{"filename": "right.png", "type": "output"}]}}}})
                if self.path.startswith("/view?"):
                    fixture.assertIn("right.png", self.path)
                    raw = png("red")
                    self.send_response(200)
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    return self.wfile.write(raw)
                self.send_error(404)

            def do_POST(self):
                fixture.authorizations.append(self.headers.get("Authorization"))
                raw = self.rfile.read(int(self.headers["Content-Length"]))
                if self.path == "/upload/image":
                    fixture.uploaded = raw
                    return self.reply({"name": "uploaded.png"})
                if self.path == "/queue":
                    fixture.deleted = json.loads(raw)
                    return self.reply({})
                fixture.submitted = json.loads(raw)
                return self.reply({"prompt_id": "test-job"})

        self.comfy = ThreadingHTTPServer(("127.0.0.1", 0), FakeComfy)
        threading.Thread(target=self.comfy.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.comfy.server_port}"

    def tearDown(self):
        self.comfy.shutdown()
        self.comfy.server_close()
        self.tmp.cleanup()

    def editor(self, timeout=2):
        return ComfyWorkflowEditor(self.url, self.config_path, timeout=timeout, poll_interval=.01)

    def test_actual_http_workflow_upload_poll_and_selected_output(self):
        editor = self.editor()
        result = editor.edit(png(), "Change the hair color to red", 42)
        self.assertEqual(Image.open(io.BytesIO(result)).getpixel((0, 0)), (255, 0, 0))
        self.assertIn(png(), self.uploaded)
        graph = self.submitted["prompt"]
        self.assertEqual(graph["1"]["inputs"]["image"], "uploaded.png")
        self.assertEqual(graph["2"]["inputs"]["text"], "Change the hair color to red")
        self.assertEqual(graph["3"]["inputs"]["noise_seed"], 42)
        self.assertEqual(editor.config["graph"]["2"]["inputs"]["text"], "placeholder")
        self.assertEqual(self.history_calls, 2)

    def test_missing_models_and_nodes_rejected_before_upload(self):
        self.available_models = []
        self.assertIn("model.safetensors", self.editor().availability())
        self.available_models = ["model.safetensors"]
        self.missing_node = "CLIPTextEncode"
        with self.assertRaisesRegex(Exception, "Missing ComfyUI node"):
            self.editor().edit(png(), "red hair")
        self.assertIsNone(self.uploaded)

    def test_backend_error_and_timeout_are_not_success(self):
        self.failure = True
        with self.assertRaisesRegex(Exception, "out of memory"):
            self.editor().edit(png(), "red hair")
        self.failure = False
        self.never_complete = True
        with self.assertRaisesRegex(Exception, "timed out"):
            self.editor(timeout=.08).edit(png(), "red hair")
        self.assertEqual(self.deleted, {"delete": ["test-job"]})

    def test_worker_auth_covers_upload_poll_and_result_without_redirect(self):
        editor = ComfyWorkflowEditor(self.url, self.config_path, poll_interval=.01, api_key="test-only-key")
        editor.edit(png(), "red hair")
        self.assertGreaterEqual(len(self.authorizations), 6)
        self.assertEqual(set(self.authorizations), {"Bearer test-only-key"})
        self.authorizations.clear()
        self.redirect = True
        editor = ComfyWorkflowEditor(self.url, self.config_path, api_key="test-only-key")
        self.assertIn("may not redirect", editor.availability())
        self.assertEqual(len(self.authorizations), 1)

    def test_remote_credentials_require_https(self):
        with self.assertRaisesRegex(ValueError, "requires HTTPS"):
            ComfyWorkflowEditor("http://worker.example", self.config_path, api_key="test-only-key")

    def test_studio_uses_workflow_without_checkpoint_or_local_torch(self):
        server = create_server(port=0, data_dir=Path(self.tmp.name) / "data", hidream=self.editor())
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            health = json.load(urllib.request.urlopen(base + "/api/ai/health"))
            self.assertTrue(health["ready"])
            self.assertEqual(health["provider"], "comfyui-workflow")
            body = {"mode": "ai_edit", "prompt": "change the hair color to red", "init_image": base64.b64encode(png()).decode()}
            req = urllib.request.Request(base + "/api/jobs", json.dumps(body).encode(), {"Content-Type": "application/json"})
            job = json.load(urllib.request.urlopen(req))
            for _ in range(100):
                current = json.load(urllib.request.urlopen(base + "/api/jobs/" + job["id"]))
                if current["state"] in ("completed", "failed"):
                    break
                time.sleep(.02)
            self.assertEqual(current["state"], "completed", current.get("error"))
            self.assertEqual(current["params"]["engine"], "Test photo editor")
        finally:
            server.shutdown()
            server.server_close()

    def test_invalid_graph_bindings_are_rejected(self):
        self.config["bindings"]["prompt"] = ["404", "text"]
        self.config_path.write_text(json.dumps(self.config))
        with self.assertRaisesRegex(ValueError, "absent node"):
            self.editor()

    def test_ai_input_is_decoded_and_oriented_before_enqueue(self):
        # A PNG header alone used to pass validation and fail deep in the GPU job.
        encoded = base64.b64encode(png()[:33]).decode()
        with self.assertRaises(ValueError):
            validate({"mode": "ai_edit", "prompt": "red hair", "init_image": encoded})
        source = Image.new("RGB", (30, 40), "blue")
        exif = Image.Exif()
        exif[274] = 6
        raw = io.BytesIO()
        source.save(raw, "JPEG", exif=exif)
        params, (data, extension) = validate({"mode": "ai_edit", "prompt": "red hair", "init_image": base64.b64encode(raw.getvalue()).decode()})
        self.assertEqual((params["width"], params["height"]), (40, 30))
        self.assertEqual(extension, ".png")
        self.assertFalse(Image.open(io.BytesIO(data)).getexif())
