import base64
from io import BytesIO
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
import urllib.request
import urllib.error
from PIL import Image, ImageDraw
from studio.enhance import enhance
from studio.server import create_server


def photo():
    image = Image.new('RGB', (160, 90), '#777777')
    ImageDraw.Draw(image).rectangle((40, 20, 120, 70), fill='#999999')
    out = BytesIO()
    image.save(out, format='PNG')
    return out.getvalue()


class EnhanceTest(unittest.TestCase):
    def test_dimensions_and_strength_change_pixels(self):
        raw = photo()
        low = Image.open(BytesIO(enhance(raw, 1920, 0)))
        high = Image.open(BytesIO(enhance(raw, 1920, 1)))
        self.assertEqual(low.size, (1920, 1080))
        self.assertTrue(low.tobytes() != high.tobytes(), "Strength should change edge pixels")
        self.assertEqual(Image.open(BytesIO(enhance(raw, 3840, .5))).size, (3840, 2160))

    def test_orientation_and_transparency(self):
        image = Image.new('RGB', (80, 40), 'red')
        exif = Image.Exif(); exif[274] = 6
        out = BytesIO(); image.save(out, format='JPEG', exif=exif)
        result = Image.open(BytesIO(enhance(out.getvalue(), 1920, .5)))
        self.assertEqual(result.size, (960, 1920))
        self.assertNotIn(274, result.getexif())
        image = Image.new('RGBA', (20, 10), (255, 0, 0, 100))
        out = BytesIO(); image.save(out, format='PNG')
        result = Image.open(BytesIO(enhance(out.getvalue(), 1920, 1)))
        self.assertEqual(result.getpixel((10, 10))[3], 100)

    def test_real_api_without_comfy_and_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            server = create_server(port=0, data_dir=Path(directory), comfy_url='http://127.0.0.1:1')
            threading.Thread(target=server.serve_forever, daemon=True).start()
            base = f'http://127.0.0.1:{server.server_port}'
            def get(path):
                with urllib.request.urlopen(base + path) as response:
                    return response.read()
            def post(payload):
                req = urllib.request.Request(base+'/api/jobs', json.dumps(payload).encode(), {'Content-Type':'application/json'})
                with urllib.request.urlopen(req) as response:
                    return json.load(response)
            payload = {'mode':'enhance', 'init_image':base64.b64encode(photo()).decode(), 'target':1920, 'strength':.5}
            try:
                for invalid in ({'strength':float('nan')}, {'target':99999}, {'init_image':base64.b64encode(photo()[:33]).decode()}):
                    with self.assertRaises(urllib.error.HTTPError) as caught:
                        post({**payload, **invalid})
                    self.assertEqual(caught.exception.code, 400)
                self.assertEqual(json.loads(get('/api/jobs')), [])
                ids = [post(payload)['id'] for _ in range(2)]
                for job_id in ids:
                    for _ in range(200):
                        job = json.loads(get('/api/jobs/'+job_id))
                        if job['state'] in ('completed','failed'): break
                        time.sleep(.03)
                    self.assertEqual(job['state'], 'completed', job['error'])
                    self.assertEqual(get(job['input_url']), photo())
                    output = get(job['image_url'])
                    self.assertEqual(Image.open(BytesIO(output)).size, (1920,1080))
            finally:
                server.shutdown(); server.server_close()
            server = create_server(port=0, data_dir=Path(directory))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            base = f'http://127.0.0.1:{server.server_port}'
            try:
                self.assertEqual(get(job['image_url']), output)
                self.assertEqual(len(json.loads(get('/api/jobs'))), 2)
            finally:
                server.shutdown(); server.server_close()
