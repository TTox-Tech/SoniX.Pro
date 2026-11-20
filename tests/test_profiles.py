import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sonix.profiles import FACTORY, FLAT, preset_dir, read_preset, save_preset


class PresetTest(unittest.TestCase):
    def test_round_trip_and_failure_preserve_original(self):
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            saved = dict(FLAT, EQ5=-6, Ambience=2)
            save_preset("Dialogue", saved)
            dest = preset_dir() / "Dialogue.json"
            self.assertEqual(read_preset(dest), saved)
            with self.assertRaises(ValueError):
                save_preset("Dialogue", FLAT)
            with patch("os.link", side_effect=OSError("disk full")), self.assertRaises(OSError):
                save_preset("Second", FLAT)
            self.assertEqual(list(preset_dir().iterdir()), [dest])
            self.assertEqual(read_preset(dest), saved)

    def test_invalid_input(self):
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            for name in ("", "../escape", *FACTORY):
                with self.assertRaises(ValueError):
                    save_preset(name, FLAT)
            for value in (float("nan"), float("inf"), True, 50):
                with self.assertRaises(ValueError):
                    save_preset("Invalid", dict(FLAT, Master=value))
            self.assertFalse(list(Path(root).rglob("*.json")))
