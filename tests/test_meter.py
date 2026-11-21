import unittest

from sonix.meter import Ballistics, dbfs, text


class BallisticsTest(unittest.TestCase):
    def test_rises_instantly_and_releases_at_twenty_db_per_second(self):
        meter = Ballistics()
        meter.update(-6.0, 0.05)
        self.assertEqual(meter.level, -6.0)
        for _ in range(10):  # half a second of silence
            meter.update(float("-inf"), 0.05)
        self.assertAlmostEqual(meter.level, -16.0)

    def test_holds_the_peak_for_one_and_a_half_seconds(self):
        meter = Ballistics()
        meter.update(-3.0, 0.05)
        for _ in range(29):  # 1.45 s
            meter.update(-30.0, 0.05)
        self.assertEqual(meter.hold, -3.0)
        meter.update(-30.0, 0.05)  # 1.5 s
        self.assertLess(meter.hold, -3.0)

    def test_clip_latches_until_reset(self):
        meter = Ballistics()
        meter.update(0.0, 0.05)
        meter.update(-40.0, 5.0)
        self.assertTrue(meter.clipped)
        meter.reset()
        self.assertFalse(meter.clipped)
        self.assertEqual(meter.level, float("-inf"))

    def test_quiet_levels_fall_to_silence(self):
        meter = Ballistics()
        meter.update(-58.0, 0.05)
        meter.update(float("-inf"), 0.5)
        self.assertEqual(meter.level, float("-inf"))

    def test_readout_text(self):
        self.assertEqual(text(dbfs(0.5)), "-6.0 dBFS")
        self.assertEqual(text(float("-inf")), "−∞ dBFS")


if __name__ == "__main__":
    unittest.main()
