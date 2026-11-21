import json
from pathlib import Path
import unittest

from sonix.session import eligible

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


if __name__ == "__main__":
    unittest.main()
