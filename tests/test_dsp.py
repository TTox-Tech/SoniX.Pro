import unittest

import fixtures
from dsp import RENDER, render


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


if __name__ == "__main__":
    unittest.main()
