import struct
import unittest

import fixtures
from dsp import RENDER, amplitude, db, render

# The output ceiling as the processor holds it, in single precision.
CEILING = struct.unpack("<f", struct.pack("<f", 0.98))[0]


@unittest.skipUnless(RENDER.exists(), "build/sonix-render is not built; run make check")
class StereoBlockTest(unittest.TestCase):
    def test_neutral_chain_passes_impulse_and_channels_unchanged(self):
        for rate in fixtures.RATES:
            for name in ("impulse", "channel-id"):
                left, right = fixtures.fixtures(rate)[name]
                left, right = [fixtures.quantize(x) for x in left], [fixtures.quantize(x) for x in right]
                out_l, out_r, _ = render(left, right, rate)
                error = max(abs(a - b) for a, b in zip(out_l + out_r, left + right))
                self.assertLess(error, 1e-6, (name, rate))

    def test_preamp_changes_a_tone_by_the_requested_gain(self):
        for rate in fixtures.RATES:
            left, right = fixtures.fixtures(rate)["level-steps"]
            step = round(fixtures.STEP_SECONDS * rate)
            segment = slice(2 * step + step // 4, 3 * step - step // 4)  # the -20 dBFS step
            for gain in (-20, -6, 6, 12):
                out_l, out_r, _ = render(left, right, rate, f"Master={gain}")
                for source, out in ((left, out_l), (right, out_r)):
                    change = db(amplitude(out[segment], 1000, rate) / amplitude(source[segment], 1000, rate))
                    self.assertAlmostEqual(change, gain, delta=0.01, msg=(rate, gain))

    def test_each_equalizer_band_meets_the_centre_tolerance(self):
        for rate in fixtures.RATES:
            left, right = fixtures.fixtures(rate)["band-steps"]
            step = round(fixtures.BAND_SECONDS * rate)
            for band, hz in enumerate(fixtures.BANDS):
                segment = slice(band * step + step // 2, (band + 1) * step - step // 8)
                for gain in (3, -3, 12, -12):
                    out_l, out_r, _ = render(left, right, rate, f"EQ{band}={gain}")
                    for source, out in ((left, out_l), (right, out_r)):
                        change = db(amplitude(out[segment], hz, rate) / amplitude(source[segment], hz, rate))
                        self.assertAlmostEqual(change, gain, delta=0.25, msg=(rate, hz, gain, change))

    def test_control_jumps_are_smoothed(self):
        rate = 48000
        tone = [fixtures.quantize(x) for x in fixtures.tone(1000, -20, 1.0, rate)]
        change = rate // 2
        for control, value in (("Master", 12), ("Master", -20), ("EQ5", 12), ("EQ0", -12),
                               ("Bass", 10), ("Clarity", 10), ("Width", 10), ("Ambience", 10), ("Dynamics", 10)):
            out, _, _ = render(tone, tone, rate, f"@{change}:{control}={value}")
            curve = [abs(a - 2 * b + c) for a, b, c in zip(out, out[1:], out[2:])]
            settled = max(curve[change + rate // 4:change + rate // 2])
            before = max(curve[change - rate // 4:change - 8])
            jump = max(curve[change - 8:change + rate // 4])
            # A sudden gain step shows as a spike far above a sine's own curvature.
            self.assertLess(jump, 1.5 * max(settled, before), (control, value, jump, settled, before))

    def test_limiter_holds_the_sample_peak_ceiling(self):
        for rate in fixtures.RATES:
            left, right = fixtures.fixtures(rate)["level-steps"]  # peaks reach -3 dBFS
            out_l, out_r, report = render(left, right, rate, "Master=12", "EQ5=12", "Dynamics=10")
            self.assertLessEqual(max(map(abs, out_l + out_r)), CEILING)
            self.assertLessEqual(max(report["output_peak"]), CEILING)
            # -3 dBFS raised by 12 dB master, 12 dB EQ at 1 kHz and 2.6x drive, pulled down to 0.98.
            expected = db(10 ** (-3 / 20) * 10 ** (24 / 20) * 2.6 / 0.98)
            self.assertAlmostEqual(report["reduction_db"], expected, delta=0.3)
            _, _, quiet = render(left, right, rate)
            self.assertEqual(quiet["reduction_db"], 0)


if __name__ == "__main__":
    unittest.main()
