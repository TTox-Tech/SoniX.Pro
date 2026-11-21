import unittest

import fixtures
from dsp import RENDER, amplitude, db, render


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


if __name__ == "__main__":
    unittest.main()
