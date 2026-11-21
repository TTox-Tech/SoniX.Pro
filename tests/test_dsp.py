import struct
import unittest

import fixtures
from dsp import RENDER, amplitude, db, distortion, render
from sonix.meter import Meters, dbfs, text
from sonix.response import response_db

# The output ceiling as the processor holds it, in single precision.
CEILING = struct.unpack("<f", struct.pack("<f", 0.98))[0]


def error(a, b):
    """Largest sample difference between two equal-length signals."""
    return max(abs(x - y) for x, y in zip(a, b, strict=True))


@unittest.skipUnless(RENDER.exists(), "build/sonix-render is not built; run make check")
class StereoBlockTest(unittest.TestCase):
    def test_neutral_chain_passes_impulse_and_channels_unchanged(self):
        for rate in fixtures.RATES:
            for name in ("impulse", "channel-id"):
                left, right = fixtures.fixtures(rate)[name]
                left, right = [fixtures.quantize(x) for x in left], [fixtures.quantize(x) for x in right]
                out_l, out_r, report = render(left, right, rate)
                late = report["latency"]  # the limiter's look-ahead delays the enhanced path
                self.assertLessEqual(late / rate, 0.002, rate)
                error = max(abs(a - b) for a, b in zip(out_l[late:] + out_r[late:],
                                                         left[:len(left) - late] + right[:len(right) - late]))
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

    def test_limiting_a_loud_tone_adds_almost_no_distortion(self):
        # 12 dB over the ceiling. Bending each peak at the ceiling measured 4.4 % at 31 Hz,
        # 1.5 % at 100 Hz and 0.17 % at 1 kHz; the look-ahead ramp keeps every band under 0.05 %.
        for rate in fixtures.RATES:
            for hz in (31, 100, 1000, 8000):
                tone = fixtures.tone(hz, -6, 1.0, rate)
                out, _, report = render(tone, tone, rate, "Master=18")
                self.assertGreater(report["reduction_db"], 10.5, (rate, hz))  # sample peaks of 8 kHz fall short of the true peak
                thd = distortion(out[rate // 2:rate // 2 + rate // 4], hz, rate)
                self.assertLess(thd, 0.0005, (rate, hz, thd))

    def test_dry_bypass_returns_the_input_sample_for_sample(self):
        engaged = ("EQ5=12", "Master=-6", "Dynamics=10")  # limiter working before the switch
        for rate in fixtures.RATES:
            left, right = (list(map(fixtures.quantize, ch)) for ch in fixtures.fixtures(rate)["level-steps"])
            switch, settle = 2 * rate, round(0.010 * rate)  # the bypass crossfade lasts 5 ms
            out_l, out_r, report = render(left, right, rate, *engaged, f"@{switch}:Dry=1")
            self.assertGreater(report["reduction_db"], 3, rate)  # the -10 dBFS step is limited
            self.assertGreater(error(out_l[:switch], left[:switch]), 0.1, rate)
            self.assertEqual(error(out_l[switch + settle:] + out_r[switch + settle:],
                                   left[switch + settle:] + right[switch + settle:]), 0, rate)

    def test_repeated_bypass_toggles_keep_processing(self):
        engaged = ("EQ5=12", "Master=-6", "Dynamics=10")
        rate = 48000
        left, right = (list(map(fixtures.quantize, ch)) for ch in fixtures.fixtures(rate)["level-steps"])
        # Twenty toggles, ending with processing on; then bypass once more near the end.
        toggles = [f"@{rate // 4 + n * rate // 20}:Dry={1 - n % 2}" for n in range(20)]
        late = 2 * rate + rate // 2
        out_l, out_r, _ = render(left, right, rate, *engaged, *toggles, f"@{late}:Dry=1")
        processed_l, processed_r, _ = render(left, right, rate, *engaged)
        on = slice(2 * rate, late)  # 750 ms after the last toggle back on
        self.assertLess(error(out_l[on] + out_r[on], processed_l[on] + processed_r[on]), 1e-4)
        self.assertLessEqual(max(map(abs, out_l[on] + out_r[on])), CEILING)
        bypass = slice(late + rate // 100, None)
        self.assertEqual(error(out_l[bypass] + out_r[bypass], left[bypass] + right[bypass]), 0)

    def test_peak_readings_match_calibrated_fixtures_in_dbfs(self):
        for rate in fixtures.RATES:
            silence = fixtures.fixtures(rate)["silence"]
            _, _, report = render(*silence, rate)
            for reading in report["input_peak"] + report["output_peak"]:
                self.assertEqual(dbfs(reading), float("-inf"))
                self.assertEqual(text(dbfs(reading)), "−∞ dBFS")
            for level in fixtures.LEVEL_STEPS:
                tone = fixtures.tone(1000, level, fixtures.STEP_SECONDS, rate)
                _, _, report = render(tone, tone, rate)
                # A 1 kHz sine's highest sample sits within 0.03 dB of its crest at these rates.
                for reading in report["input_peak"] + report["output_peak"]:
                    self.assertAlmostEqual(dbfs(reading), level, delta=0.05, msg=(rate, level))
            left, right = fixtures.fixtures(rate)["channel-id"]
            _, _, report = render(left, right, rate, "Master=-6")
            for side in (0, 1):
                self.assertAlmostEqual(dbfs(report["input_peak"][side]), fixtures.TONE_DB, delta=0.05)
                self.assertAlmostEqual(dbfs(report["output_peak"][side]), fixtures.TONE_DB - 6, delta=0.05)
            self.assertEqual(text(-20.004), "-20.0 dBFS")

    def test_drawn_response_matches_the_rendered_equalizer(self):
        gains = (4, 1.9, 0, 0, -1.5, -1.5, 0, 1.5, 2.5, 1)
        controls = [f"EQ{i}={g}" for i, g in enumerate(gains)]
        between = (45, 90, 700, 3000, 11000)  # points between the band centres
        for rate in fixtures.RATES:
            left, right = fixtures.fixtures(rate)["band-steps"]
            step = round(fixtures.BAND_SECONDS * rate)
            out_l, _, _ = render(left, right, rate, *controls)
            for band, hz in enumerate(fixtures.BANDS):
                segment = slice(band * step + step // 2, (band + 1) * step - step // 8)
                measured = db(amplitude(out_l[segment], hz, rate) / amplitude(left[segment], hz, rate))
                self.assertAlmostEqual(response_db(gains, hz, rate), measured, delta=0.25, msg=(rate, hz))
            for hz in between:
                tone = fixtures.tone(hz, fixtures.TONE_DB, 0.5, rate)
                out, _, _ = render(tone, tone, rate, *controls)
                segment = slice(rate // 4, rate // 2 - rate // 20)
                measured = db(amplitude(out[segment], hz, rate) / amplitude(tone[segment], hz, rate))
                self.assertAlmostEqual(response_db(gains, hz, rate), measured, delta=0.25, msg=(rate, hz))

    def test_drawn_response_includes_the_bass_and_clarity_knobs(self):
        gains, knobs = (0, 0, 2, 0, 0, 0, -1, 0, 0, 0), {"Bass": 6, "Clarity": 4}
        controls = [f"EQ{i}={g}" for i, g in enumerate(gains)] + [f"{k}={v}" for k, v in knobs.items()]
        rate = 48000
        for hz in (60, 95, 250, 1500, 3400, 6000):
            tone = fixtures.tone(hz, fixtures.TONE_DB - 12, 0.5, rate)
            out, _, _ = render(tone, tone, rate, *controls)
            segment = slice(rate // 4, rate // 2 - rate // 20)
            measured = db(amplitude(out[segment], hz, rate) / amplitude(tone[segment], hz, rate))
            self.assertAlmostEqual(response_db(gains, hz, rate, knobs), measured, delta=0.25, msg=hz)

    def test_a_saved_preset_renders_the_response_it_stores(self):
        # S06.03: save, read back as a fresh start would, render, and measure against the stored values.
        import os
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from sonix.profiles import FLAT, preset_dir, read_preset, save_preset
        with TemporaryDirectory() as root, patch.dict(os.environ, XDG_CONFIG_HOME=root):
            save_preset("Measured", dict(FLAT, Master=-4, Bass=5, Clarity=3, EQ1=4, EQ4=-3.5, EQ7=2.5, EQ9=-6))
            values = read_preset(preset_dir() / "Measured.json")
        gains = [values[f"EQ{i}"] for i in range(10)]
        controls = [f"{key}={value}" for key, value in values.items()]
        rate = 48000
        for hz in (62, 95, 500, 3400, 4000, 16000):
            tone = fixtures.tone(hz, fixtures.TONE_DB - 6, 0.5, rate)
            out, _, _ = render(tone, tone, rate, *controls)
            segment = slice(rate // 4, rate // 2 - rate // 20)
            measured = db(amplitude(out[segment], hz, rate) / amplitude(tone[segment], hz, rate))
            expected = values["Master"] + response_db(gains, hz, rate, values)
            self.assertAlmostEqual(expected, measured, delta=0.25, msg=hz)

    def test_silence_after_playback_costs_no_more_than_silence(self):
        # Filter and echo states must not decay into slow subnormal numbers once audio stops.
        import time
        rate = 48000
        tone = fixtures.tone(1000, -6, 1, rate) + [0.0] * (rate * 20)
        timings = {}
        for name, signal in (("after", tone), ("quiet", [0.0] * len(tone))):
            start = time.monotonic()
            render(signal, signal, rate, "EQ0=6", "Bass=5", "Ambience=5")
            timings[name] = time.monotonic() - start
        self.assertLess(timings["after"], 1.8 * timings["quiet"], timings)


class MeterLibraryTest(unittest.TestCase):
    LIBRARY = RENDER.parent / "lv2" / "sonix.lv2" / "stereo.so"

    @unittest.skipUnless(LIBRARY.exists(), "the processor is not built; run make check")
    def test_meters_bind_to_the_processor_and_start_idle(self):
        meters = Meters(self.LIBRARY)
        for channel in (0, 1):
            self.assertEqual(meters.input(channel), float("-inf"))
            self.assertEqual(meters.output(channel), float("-inf"))
        self.assertEqual(meters.reduction(), 0)


if __name__ == "__main__":
    unittest.main()
