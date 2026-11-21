import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sonix.profiles import FLAT
from sonix.session import Session, eligible

SINKS = json.loads((Path(__file__).with_name("data") / "routing" / "sinks.json").read_text())


class EndpointTest(unittest.TestCase):
    def test_same_name_devices_keep_distinct_ids_and_labels(self):
        found = eligible(SINKS)
        self.assertEqual(found["dev"], "Speakers")
        self.assertEqual(found["usb_left_copy"], "USB Headphones · usb_left_copy")
        self.assertEqual(found["usb_right_copy"], "USB Headphones · usb_right_copy")
        self.assertEqual(len(set(found.values())), len(found))

    def test_own_virtual_output_and_non_stereo_sinks_are_excluded(self):
        found = eligible(SINKS)
        self.assertNotIn("sonix_pro_0123", found)
        self.assertNotIn("mono_out", found)
        self.assertNotIn("auto_null", eligible([dict(SINKS[0], name="auto_null")]))


class RebuildTest(unittest.TestCase):
    def test_failed_rebuild_restores_owned_default_and_can_retry(self):
        class Library:
            def sonix_open(self, _):
                return 1

            def sonix_close(self, _):
                pass

        for override in (False, True):
            with self.subTest(user_changes_default=override):
                session = Session()
                session.library = Library()
                session.target = session.previous = "speakers"
                session.values = FLAT.copy()
                session.wanted = True
                session.link = lambda: None
                session.graph_state = lambda: (1, True)
                default = ["speakers"]

                def command(*args):
                    if args == ("pactl", "get-default-sink"):
                        return default[0]
                    if args[:2] == ("pactl", "set-default-sink"):
                        default[0] = args[2]
                        return ""
                    raise AssertionError(args)

                def fail(step):
                    if step == "default":
                        if override:
                            default[0] = "headphones"
                        raise RuntimeError("injected rebuild failure")

                session.checkpoint = fail
                with TemporaryDirectory() as root, \
                     patch("sonix.session.state_file", return_value=Path(root) / "route.json"), \
                     patch("sonix.session.command", side_effect=command), \
                     patch("sonix.session.devices", return_value={"speakers": "Speakers"}):
                    self.assertEqual(session.reconcile(), "waiting")
                    self.assertIsNone(session.handle)
                    self.assertTrue(session.wanted)
                    self.assertEqual(default[0], "headphones" if override else "speakers")


if __name__ == "__main__":
    unittest.main()
