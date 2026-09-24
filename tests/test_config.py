import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from studio.config import load_config


class ConfigTest(unittest.TestCase):
    def test_file_paths_are_relative_to_config_and_environment_wins(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            path = Path(directory) / "studio.local.json"
            path.write_text(json.dumps({"STUDIO_PORT": 9999, "STUDIO_AI_WORKFLOW": "workflows/edit.json"}))
            with patch.dict(os.environ, {"STUDIO_PORT": "8766"}):
                config = load_config(path)
            self.assertEqual(config["STUDIO_PORT"], 8766)
            self.assertEqual(config["STUDIO_AI_WORKFLOW"], str(Path(directory) / "workflows/edit.json"))

    def test_typo_and_invalid_port_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {}, clear=True):
            path = Path(directory) / "studio.local.json"
            path.write_text('{"STUDO_PORT": 1234}')
            with self.assertRaises(ValueError):
                load_config(path)
            path.write_text('{"STUDIO_PORT": -1}')
            with self.assertRaises(ValueError):
                load_config(path)
