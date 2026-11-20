import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sonix.probe import CHAIN_MODULE, GRAPH_PLUGIN, classify, lv2_filter

DATA = Path(__file__).with_name("data") / "probe"


def info(name):
    return json.loads((DATA / f"{name}-info.json").read_text())


class SessionProbeTest(unittest.TestCase):
    def test_pipewire_session(self):
        report = classify(info("pipewire"), lv2=True)
        self.assertEqual((report["backend"], report["version"]), ("pipewire", "1.0.5"))
        self.assertEqual(report["sample_spec"], "float32le 2ch 48000Hz")
        self.assertTrue(report["supported"])

    def test_pipewire_without_lv2_or_tools_is_not_supported(self):
        self.assertFalse(classify(info("pipewire"), lv2=False)["supported"])
        self.assertIn("cannot load LV2", classify(info("pipewire"), lv2=False)["summary"])
        self.assertFalse(classify(info("pipewire"), lv2=None)["supported"])
        missing = classify(info("pipewire"), lv2=True, missing=["pw-dump"])
        self.assertFalse(missing["supported"])
        self.assertIn("pw-dump", missing["summary"])

    def test_standalone_pulseaudio(self):
        report = classify(info("pulseaudio"), lv2=True)
        self.assertEqual((report["backend"], report["version"]), ("pulseaudio", "16.1"))
        self.assertFalse(report["supported"])
        self.assertIn("Standalone PulseAudio", report["summary"])

    def test_unavailable_session(self):
        # pactl exits non-zero with this message when no server answers.
        self.assertIn("Connection refused", (DATA / "unavailable.stderr").read_text())
        report = classify(None, lv2=True, missing=[])
        self.assertEqual((report["backend"], report["version"]), ("unavailable", None))
        self.assertFalse(report["supported"])

    def test_unknown_server(self):
        report = classify(dict(info("pulseaudio"), server_name="other"), lv2=True)
        self.assertEqual(report["backend"], "unknown")
        self.assertFalse(report["supported"])

    def test_report_excludes_local_identity(self):
        text = json.dumps(classify(info("pipewire"), lv2=True))
        for field in ("listener", "workstation", "/run/user", "cookie"):
            self.assertNotIn(field, text)

    def test_lv2_filter_detection(self):
        with TemporaryDirectory() as root:
            root = Path(root)
            self.assertIsNone(lv2_filter([root]))
            chain = root / CHAIN_MODULE
            chain.parent.mkdir(parents=True)
            chain.write_bytes(b"\x7fELF libpipewire-0.3.so.0")
            self.assertFalse(lv2_filter([root]))
            chain.write_bytes(b"\x7fELF liblilv-0.so.0")
            self.assertTrue(lv2_filter([root]))
            chain.write_bytes(b"\x7fELF")
            plugin = root / GRAPH_PLUGIN
            plugin.parent.mkdir(parents=True)
            plugin.write_bytes(b"\x7fELF")
            self.assertTrue(lv2_filter([root]))


if __name__ == "__main__":
    unittest.main()
