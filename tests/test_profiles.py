import json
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


class SchemaTest(unittest.TestCase):
    """S06.01: the portable versioned preset document."""

    def document(self, **change):
        from sonix.profiles import encode
        values = dict(FLAT, Master=-3, Bass=4, EQ0=6, EQ9=-4.5)
        data = encode(values, "Test")
        data.update(change)
        return values, data

    def test_round_trip_keeps_positive_and_negative_gains(self):
        from sonix.profiles import decode
        values, data = self.document()
        self.assertEqual(data["version"], 2)
        self.assertEqual([b["frequency_hz"] for b in data["bands"]][:2], [31, 62])
        self.assertEqual(decode(json.loads(json.dumps(data))), values)

    def test_rejects_bad_numbers_ranges_bands_and_future_versions(self):
        from sonix.profiles import decode, parse
        _, good = self.document()
        band = good["bands"][0]
        cases = {
            "gain above range": {"bands": [dict(band, gain_db=12.5)] + good["bands"][1:]},
            "gain below range": {"bands": [dict(band, gain_db=-13)] + good["bands"][1:]},
            "boolean gain": {"bands": [dict(band, gain_db=True)] + good["bands"][1:]},
            "zero Q": {"bands": [dict(band, q=0)] + good["bands"][1:]},
            "other Q": {"bands": [dict(band, q=2.0)] + good["bands"][1:]},
            "negative frequency": {"bands": [dict(band, frequency_hz=-31)] + good["bands"][1:]},
            "other frequency": {"bands": [dict(band, frequency_hz=40)] + good["bands"][1:]},
            "missing band": {"bands": good["bands"][1:]},
            "unknown effect": {"effects": dict(good["effects"], Reverb=1)},
            "effect out of range": {"effects": dict(good["effects"], Bass=11)},
            "master out of range": {"master_db": 13},
            "future version": {"version": 3},
            "text version": {"version": "2"},
            "other format": {"format": "something-else"},
        }
        for case, change in cases.items():
            with self.subTest(case), self.assertRaises(ValueError):
                decode({**good, **change})
        for text in ('{"version": 2, "master_db": NaN}', '{"master_db": Infinity}', "not json", "[]"):
            with self.subTest(text), self.assertRaises(ValueError):
                parse(text)
        with self.assertRaisesRegex(ValueError, "newer SoniX.Pro"):
            decode({**good, "version": 3})

    def test_reads_the_first_format(self):
        from sonix.profiles import decode
        values = dict(FLAT, EQ5=-6, Ambience=2)
        self.assertEqual(decode({"version": 1, "controls": values}), values)


class AtomicSaveTest(unittest.TestCase):
    """S06.02: a failed save keeps the previous preset, leaves no stray file and can be retried."""

    def test_injected_failures_preserve_the_previous_preset(self):
        from sonix.profiles import PresetExists
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            first, edit = dict(FLAT, EQ3=2), dict(FLAT, EQ3=-7, Width=3)
            save_preset("Night", first)
            dest = preset_dir() / "Night.json"
            with self.assertRaises(PresetExists):
                save_preset("Night", edit)
            failures = {
                "open": patch("tempfile.mkstemp", side_effect=OSError(28, "No space left on device")),
                "write": patch("json.dump", side_effect=OSError(5, "Input/output error")),
                "close": patch("os.fsync", side_effect=OSError(5, "Input/output error")),
                "replace": patch("os.replace", side_effect=OSError(13, "Permission denied")),
            }
            for step, failure in failures.items():
                with self.subTest(step), failure, self.assertRaisesRegex(OSError, "Could not save Night"):
                    save_preset("Night", edit, replace=True)
                self.assertEqual(read_preset(dest), first, step)
                self.assertEqual(sorted(p.name for p in preset_dir().iterdir()), ["Night.json"], step)
            save_preset("Night", edit, replace=True)  # the retry succeeds
            self.assertEqual(read_preset(dest), edit)
            self.assertEqual(sorted(p.name for p in preset_dir().iterdir()), ["Night.json"])


class ExportTest(unittest.TestCase):
    """S06.04: an exported file holds the sound and nothing about this computer."""

    def test_export_holds_only_the_portable_schema(self):
        from sonix.profiles import export_preset, parse
        values = dict(FLAT, EQ2=3, Clarity=4)
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            path = Path(root) / "shared.json"
            export_preset(values, "Shared", path)
            text = path.read_text()
        data = json.loads(text)
        self.assertEqual(set(data), {"format", "version", "name", "master_db", "effects", "bands"})
        self.assertTrue(all(set(b) == {"frequency_hz", "gain_db", "q"} for b in data["bands"]))
        for local in ("alsa", "bluez", "output", "device", "serial", "/home", root):
            self.assertNotIn(local, text.lower() if local != root else text)
        self.assertEqual(parse(text), values)


class ImportTest(unittest.TestCase):
    """S06.05: import keeps the response, renames on a clash, and refuses bad files untouched."""

    def test_round_trip_and_name_clashes(self):
        from sonix.profiles import export_preset, import_preset
        values = dict(FLAT, Master=-2, EQ0=5, EQ8=-3, Bass=6)
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            path = Path(root) / "from-a-friend.json"
            export_preset(values, "Late night", path)
            self.assertEqual(import_preset(path), "Late night")
            self.assertEqual(read_preset(preset_dir() / "Late night.json"), values)
            self.assertEqual(import_preset(path), "Late night 2")
            export_preset(values, "Flat", path)
            self.assertEqual(import_preset(path), "Flat (imported)")

    def test_invalid_files_change_nothing(self):
        from sonix.profiles import import_preset
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            save_preset("Kept", FLAT)
            before = {p.name: p.read_bytes() for p in preset_dir().iterdir()}
            bad = {
                "not json": "{oops", "future": '{"version": 9}', "nan": '{"version": 2, "master_db": NaN}',
                "range": json.dumps({"version": 1, "controls": dict(FLAT, Master=40)}),
                "too large": " " * (70 * 1024) + "{}", "binary": "\udcff",
            }
            for case, text in bad.items():
                path = Path(root) / f"{case}.json"
                path.write_bytes(text.encode("utf-8", "surrogateescape"))
                with self.subTest(case), self.assertRaises(ValueError):
                    import_preset(path)
            self.assertEqual({p.name: p.read_bytes() for p in preset_dir().iterdir()}, before)


class OutputBindingTest(unittest.TestCase):
    """S06.06: the preset chosen for an output is kept by its node name across restarts."""

    def test_bindings_survive_a_restart_and_damage(self):
        from sonix.profiles import bind_output, output_presets, outputs_file
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            self.assertEqual(output_presets(), {})
            bind_output("alsa_output.usb-dac.analog-stereo", "Warm")
            bind_output("bluez_output.AA_BB.1", "Speech")
            bind_output("alsa_output.usb-dac.analog-stereo", "Cinema")
            self.assertEqual(output_presets(), {"alsa_output.usb-dac.analog-stereo": "Cinema",
                                                "bluez_output.AA_BB.1": "Speech"})
            outputs_file().write_text("{broken")
            self.assertEqual(output_presets(), {})  # a damaged file is ignored, not fatal


class MigrationTest(unittest.TestCase):
    """S06.07: a preset saved by the first release is upgraded with its values and response intact."""

    FIXTURE = Path(__file__).parent / "data" / "presets" / "Evening (format 1).json"

    def test_upgrade_keeps_values_response_and_a_backup(self):
        from sonix.profiles import upgrade_presets
        from sonix.response import response_db
        original = json.loads(self.FIXTURE.read_text())["controls"]
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            preset_dir().mkdir(parents=True)
            path = preset_dir() / "Evening.json"
            path.write_bytes(self.FIXTURE.read_bytes())
            (preset_dir() / "Damaged.json").write_text('{"version": 1, "controls": {"Master": 99}}')
            self.assertEqual(upgrade_presets(), ["Evening"])
            data = json.loads(path.read_text())
            self.assertEqual((data["version"], data["name"]), (2, "Evening"))
            upgraded = read_preset(path)
            self.assertEqual(upgraded, original)
            gains = lambda v: [v[f"EQ{i}"] for i in range(10)]
            for hz in (31, 95, 440, 1000, 3400, 12000):
                self.assertEqual(response_db(gains(upgraded), hz, 48000, upgraded),
                                 response_db(gains(original), hz, 48000, original))
            self.assertEqual(json.loads((preset_dir() / "Evening.json.v1").read_text())["controls"], original)
            self.assertIn("99", (preset_dir() / "Damaged.json").read_text())  # left alone, not lost
            self.assertEqual(upgrade_presets(), [])  # a second start has nothing to do
