import base64
from io import BytesIO
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
import urllib.request
from PIL import Image
from studio.adjust import adjust, validate_adjust, selection
from studio.server import create_server, validate


def fixture():
    image=Image.new('RGBA',(120,80),(120,140,160,170))
    image.putpixel((0,0),(40,50,60,0))
    out=BytesIO(); image.save(out,format='PNG'); return out.getvalue()


class AdjustTest(unittest.TestCase):
    def test_color_only_changes_selected_pixels_and_keeps_alpha(self):
        raw=fixture(); original=Image.open(BytesIO(raw))
        params={'action':'color','color':'#e03040','opacity':1,'strokes':[{'size':.2,'points':[[.5,.5],[.6,.5]]}]}
        result=Image.open(BytesIO(adjust(raw,params)))
        mask=selection(original.size,params['strokes'])
        self.assertNotEqual(result.getpixel((60,40)),original.getpixel((60,40)))
        self.assertEqual(result.getchannel('A').tobytes(),original.getchannel('A').tobytes())
        for y in range(80):
            for x in range(120):
                if not mask.getpixel((x,y)):
                    self.assertEqual(result.getpixel((x,y)),original.getpixel((x,y)))

    def test_crop_resize_and_tone(self):
        raw=fixture()
        cropped=Image.open(BytesIO(adjust(raw,{'action':'crop','ratio':'1:1'})))
        self.assertEqual(cropped.size,(80,80))
        self.assertEqual(Image.open(BytesIO(adjust(raw,{'action':'resize','edge':60}))).size,(60,40))
        toned=Image.open(BytesIO(adjust(raw,{'action':'tone','brightness':1.4,'contrast':1,'saturation':0})))
        r,g,b,a=toned.getpixel((20,20)); self.assertEqual(r,g);self.assertEqual(g,b);self.assertEqual(a,170)
        self.assertGreater(r,140)

    def test_bad_parameters(self):
        for params in ({'action':'tone','brightness':float('nan')},{'action':'resize','edge':True},{'action':'crop','ratio':'0:0'},{'action':'color','color':'red','strokes':[]},{'action':'color','color':'#ffffff','strokes':[{'size':.1,'points':[[float('inf'),.5]]}]}):
            with self.assertRaises(ValueError):validate_adjust(params,(120,80))

    def test_real_adjustment_api_without_gpu(self):
        with tempfile.TemporaryDirectory() as directory:
            server=create_server(port=0,data_dir=Path(directory),comfy_url='http://127.0.0.1:1')
            threading.Thread(target=server.serve_forever,daemon=True).start()
            base=f'http://127.0.0.1:{server.server_port}'
            def get(path):
                with urllib.request.urlopen(base+path) as response:return response.read()
            try:
                for action in ({'action':'crop','ratio':'1:1'},{'action':'resize','edge':240},{'action':'tone','brightness':1.2},{'action':'color','color':'#e03040','strokes':[{'size':.2,'points':[[.5,.5]]}]}):
                    body={'mode':'adjust','init_image':base64.b64encode(fixture()).decode(),**action}
                    req=urllib.request.Request(base+'/api/jobs',json.dumps(body).encode(),{'Content-Type':'application/json'})
                    with urllib.request.urlopen(req) as response:job=json.load(response)
                    for _ in range(100):
                        job=json.loads(get('/api/jobs/'+job['id']))
                        if job['state'] in ('completed','failed'):break
                        time.sleep(.03)
                    self.assertEqual(job['state'],'completed',job['error'])
                    output=Image.open(BytesIO(get(job['image_url'])))
                    self.assertEqual(get(job['input_url']),fixture())
                    self.assertEqual(output.size,(80,80) if action['action']=='crop' else (240,160) if action['action']=='resize' else (120,80))
                for path in ('/','/editor.js','/editor.css','/commands.js','/generation'):
                    self.assertTrue(get(path))
            finally:server.shutdown();server.server_close()
