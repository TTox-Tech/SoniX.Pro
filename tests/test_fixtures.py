import hashlib
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import fixtures
from sonix.profiles import FREQUENCIES


def peak_db(samples):
    return 20 * math.log10(max(abs(x) for x in samples))


class ReferenceFixtureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = TemporaryDirectory()
        cls.sums = fixtures.write_all(cls.root.name)

    @classmethod
    def tearDownClass(cls):
        cls.root.cleanup()

    def load(self, name, rate):
        found, left, right = fixtures.read_wav(Path(self.root.name) / f"{name}-{rate}.wav")
        self.assertEqual(found, rate)
        return left, right

    def test_checksums_match_the_recorded_manifest(self):
        self.assertEqual(self.sums, fixtures.manifest())
        for file, digest in self.sums.items():
            blob = (Path(self.root.name) / file).read_bytes()
            self.assertEqual(hashlib.sha256(blob).hexdigest(), digest)

    def test_samples_sit_on_the_24_bit_grid(self):
        for rate in fixtures.RATES:
            for name in fixtures.fixtures(rate):
                for channel in self.load(name, rate):
                    self.assertTrue(all(abs(x) < 1 and x * fixtures.GRID == int(x * fixtures.GRID)
                                        for x in channel), name)

    def test_silence_and_impulse(self):
        for rate in fixtures.RATES:
            for channel in self.load("silence", rate):
                self.assertEqual((len(channel), set(channel)), (rate, {0.0}))
            for channel in self.load("impulse", rate):
                at = round(fixtures.IMPULSE_AT * rate)
                self.assertEqual(channel[at], fixtures.IMPULSE_LEVEL)
                self.assertEqual(sum(1 for x in channel if x), 1)

    def test_level_steps_reach_their_nominal_peaks(self):
        for rate in fixtures.RATES:
            left, right = self.load("level-steps", rate)
            self.assertEqual(left, right)
            step = round(fixtures.STEP_SECONDS * rate)
            for index, db in enumerate(fixtures.LEVEL_STEPS):
                self.assertAlmostEqual(peak_db(left[index * step:(index + 1) * step]), db, delta=0.01)

    def test_band_steps_follow_the_equalizer_centres(self):
        self.assertEqual(fixtures.BANDS, FREQUENCIES)
        for rate in fixtures.RATES:
            left, _ = self.load("band-steps", rate)
            step = round(fixtures.BAND_SECONDS * rate)
            for index, hz in enumerate(fixtures.BANDS):
                segment = left[index * step:(index + 1) * step]
                rising = sum(1 for a, b in zip(segment, segment[1:]) if a <= 0 < b)
                # Positive-going zero crossings count whole cycles within one cycle.
                self.assertLessEqual(abs(rising - hz * fixtures.BAND_SECONDS), 1, hz)

    def test_channel_ids_never_overlap(self):
        for rate in fixtures.RATES:
            left, right = self.load("channel-id", rate)
            half = rate // 2
            self.assertFalse(any(left[half:]) or any(right[:half]))
            self.assertAlmostEqual(peak_db(left), fixtures.TONE_DB, delta=0.01)
            self.assertAlmostEqual(peak_db(right), fixtures.TONE_DB, delta=0.01)


if __name__ == "__main__":
    unittest.main()
