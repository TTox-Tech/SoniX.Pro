"""Measure the SoniX.Pro processor with numbers, so a listening test can be checked against maths.

Usage: python3 tests/metrics.py [--json] [PRESET.json ...]
With preset files (exported from the app), it also reports each preset's loudness change and true peak.
Needs build/sonix-render (make build/sonix-render) and NumPy. Every signal is synthetic and fixed,
so two runs on any machine print the same report. TTox.Tech · contact@ttox.tech · www.ttox.tech
"""
import json
import math
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / "build" / "sonix-render"
sys.path.insert(0, str(ROOT))
from sonix.profiles import FACTORY, FREQUENCIES  # noqa: E402
from sonix.response import response_db  # noqa: E402

RATE = 48000


def wav(path, stereo, rate):
    data = np.ascontiguousarray(stereo, dtype="<f4").tobytes()
    head = (b"RIFF" + (36 + len(data)).to_bytes(4, "little") + b"WAVEfmt " + (16).to_bytes(4, "little")
            + (3).to_bytes(2, "little") + (2).to_bytes(2, "little") + rate.to_bytes(4, "little")
            + (rate * 8).to_bytes(4, "little") + (8).to_bytes(2, "little") + (32).to_bytes(2, "little")
            + b"data" + len(data).to_bytes(4, "little"))
    Path(path).write_bytes(head + data)


def read(path):
    blob = Path(path).read_bytes()
    at = blob.index(b"data") + 8
    return np.frombuffer(blob[at:], dtype="<f4").reshape(-1, 2).astype(np.float64)


def render(stereo, *controls, rate=RATE):
    """Return the processed stereo signal (frames x 2) and the renderer's report."""
    with TemporaryDirectory() as root:
        source, out = Path(root) / "in.wav", Path(root) / "out.wav"
        wav(source, stereo, rate)
        done = subprocess.run([str(RENDER), str(source), str(out), *controls],
                              capture_output=True, text=True, check=True)
        return read(out), json.loads(done.stdout)


def db(x):
    return 20 * math.log10(max(x, 1e-30))


def f32(x):
    """Round to the float32 samples the renderer reads, so a null test compares like with like."""
    return np.asarray(x, dtype=np.float32).astype(np.float64)


def tone(hz, level_db, seconds, rate=RATE, phase=0.0):
    n = np.arange(round(seconds * rate))
    return f32(10 ** (level_db / 20) * np.sin(2 * np.pi * hz * n / rate + phase))


def pink(seconds, rms_db, seed=7, rate=RATE):
    """Stereo pink noise (independent channels) at a given RMS level."""
    rng = np.random.default_rng(seed)
    n = round(seconds * rate)
    spectrum = rng.standard_normal((2, n // 2 + 1)) + 1j * rng.standard_normal((2, n // 2 + 1))
    f = np.fft.rfftfreq(n, 1 / rate)
    spectrum *= np.where(f > 20, 1 / np.sqrt(np.maximum(f, 1)), 0)
    x = np.fft.irfft(spectrum, n).T
    return f32(x * 10 ** (rms_db / 20) / np.sqrt(np.mean(x ** 2)))


def stereo(mono):
    return np.column_stack([mono, mono])


def true_peak(x, factor=4):
    """Peak of the signal reconstructed at `factor` times the rate (band-limited interpolation)."""
    worst = 0.0
    for ch in x.T:
        n = len(ch)
        spectrum = np.fft.rfft(ch)
        up = np.fft.irfft(spectrum, n * factor) * factor
        worst = max(worst, float(np.max(np.abs(up))))
    return worst


def lufs(x, rate=RATE):
    """Integrated loudness, ITU-R BS.1770-4 with gating, for 48 kHz stereo."""
    assert rate == 48000
    def biquad(b, a, s):
        y = np.zeros_like(s)
        z1 = z2 = 0.0
        for i, v in enumerate(s):
            out = b[0] * v + z1
            z1 = b[1] * v - a[1] * out + z2
            z2 = b[2] * v - a[2] * out
            y[i] = out
        return y
    try:
        from scipy.signal import lfilter
        def biquad(b, a, s):  # noqa: F811
            return lfilter(b, a, s)
    except ImportError:
        pass
    shelf = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585])
    high = ([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621])
    weighted = [biquad(*high, biquad(*shelf, ch)) for ch in x.T]
    block, hop = int(0.4 * rate), int(0.1 * rate)
    powers = np.array([sum(np.mean(ch[i:i + block] ** 2) for ch in weighted)
                       for i in range(0, len(weighted[0]) - block + 1, hop)])
    loud = -0.691 + 10 * np.log10(np.maximum(powers, 1e-30))
    gated = powers[loud > -70]
    relative = -0.691 + 10 * np.log10(np.mean(gated)) - 10
    gated = powers[(loud > -70) & (loud > relative)]
    return -0.691 + 10 * np.log10(np.mean(gated))


def latency(report):
    return report["latency"]


def response_from_impulse(controls, rate=RATE):
    """Magnitude response in dB on a frequency grid, from a low-level impulse through the chain."""
    n = 1 << 16
    x = np.zeros((n, 2))
    x[1000] = 0.01  # well under the limiter ceiling at any setting
    y, report = render(x, *controls, rate=rate)
    h = y[1000 + report["latency"]:1000 + report["latency"] + n // 2, 0] / 0.01
    f = np.fft.rfftfreq(len(h), 1 / rate)
    return f, 20 * np.log10(np.maximum(np.abs(np.fft.rfft(h)), 1e-12))


def thd(y, hz, rate=RATE, harmonics=10):
    """THD (ratio) of a steady tone measured over whole cycles with a least-squares fit."""
    cycles = int(len(y) * hz / rate)
    y = y[:round(cycles * rate / hz)]
    n = np.arange(len(y))
    def amp(f):
        s, c = np.sin(2 * np.pi * f * n / rate), np.cos(2 * np.pi * f * n / rate)
        m = np.column_stack([s, c])
        coef, *_ = np.linalg.lstsq(m, y, rcond=None)
        return math.hypot(*coef)
    base = amp(hz)
    over = [amp(k * hz) for k in range(2, harmonics + 1) if k * hz < rate / 2]
    return math.sqrt(sum(a * a for a in over)) / base


def requested_curve(gains, f):
    """What a graphic EQ promises: the slider gains joined on a log-frequency axis."""
    return np.interp(np.log2(f), np.log2(FREQUENCIES), gains)


def section(title):
    print(f"\n== {title}")


def main():
    results = {}
    eq = [f"EQ{i}" for i in range(10)]

    section("1. Neutral chain and bypass (null tests)")
    music = pink(6, -14)
    y, rep = render(music)
    late = latency(rep)
    residual = y[late:] - music[:len(music) - late]
    results["neutral_null_db"] = db(np.max(np.abs(residual)))
    print(f"latency: {late} frames = {late / RATE * 1000:.2f} ms at 48 kHz")
    print(f"neutral (all controls 0) vs input, aligned: worst residual {results['neutral_null_db']:.1f} dBFS")
    y, _ = render(music, "EQ5=12", "Dynamics=10", f"@{RATE}:Dry=1")
    after = slice(RATE + RATE // 50, None)
    results["bypass_null_db"] = db(np.max(np.abs(y[after] - music[after])))
    print(f"bypass after engaged chain: worst residual {results['bypass_null_db']:.1f} dBFS (-600 = bit exact)")
    hot = pink(6, -8)
    hot = f32(hot / np.max(np.abs(hot)) * 10 ** (-0.1 / 20))  # a modern master peaking at -0.1 dBFS
    y, rep = render(hot)
    results["neutral_hot_master_reduction_db"] = rep["reduction_db"]
    print(f"neutral chain on a master peaking at -0.1 dBFS: limiter still takes {rep['reduction_db']:.2f} dB "
          f"(ceiling 0.98 = -0.18 dBFS), so 'flat' is not bit-transparent for hot masters")

    section("2. EQ accuracy against the curve the sliders promise")
    f, h = response_from_impulse(["EQ5=3"])
    at = np.argmin(np.abs(f - 1000))
    print(f"single band +3 dB at 1 kHz: {h[at]:+.2f} dB (spec ±0.25)")
    band = (f >= 25) & (f <= 18000)
    cases = {"all +6 (should be a flat +6)": [6] * 10,
             "all +12": [12] * 10,
             "alternate +6/-6": [6, -6] * 5,
             "smile 6,4,2,0,0,0,0,2,4,6": [6, 4, 2, 0, 0, 0, 0, 2, 4, 6],
             "Bass shelf 6,6,6,0...": [6, 6, 6, 0, 0, 0, 0, 0, 0, 0]}
    results["eq"] = {}
    for name, gains in cases.items():
        f, h = response_from_impulse([f"{k}={g}" for k, g in zip(eq, gains)])
        want = requested_curve(gains, f[band])
        err = h[band] - want
        centres = [float(h[np.argmin(np.abs(f - c))]) for c in FREQUENCIES]
        results["eq"][name] = {"max_error_db": float(np.max(np.abs(err))), "peak_db": float(np.max(h[band])),
                               "centres_db": [round(c, 2) for c in centres]}
        print(f"{name:30s} max error {np.max(np.abs(err)):5.2f} dB, peak {np.max(h[band]):+6.2f} dB, "
              f"centres {' '.join(f'{c:+.1f}' for c in centres)}")
    for rate in (44100, 48000):
        f, h = response_from_impulse(["EQ9=12"], rate=rate)
        pk = f[(f > 5000)][np.argmax(h[f > 5000])]
        at20 = h[np.argmin(np.abs(f - 20000))]
        model = response_db([0] * 9 + [12], 16000, rate)
        print(f"16 kHz band +12 at {rate} Hz: peak at {pk:.0f} Hz, {h[np.argmin(np.abs(f - 16000))]:+.2f} dB at 16 kHz "
              f"(drawn {model:+.2f}), {at20:+.2f} dB at 20 kHz")

    section("3. Limiter: sample peak vs true peak (intersample overs)")
    results["true_peak"] = {}
    for name, x, ctl in (
        ("fs/4 sine at 45 deg, Master +6", stereo(tone(12000, -3, 2, phase=math.pi / 4)), ["Master=6"]),
        ("pink master at -0.1 dBFS, Master +6", hot, ["Master=6"]),
        ("pink master, Dynamics 10", hot, ["Dynamics=10"]),
        ("Warm preset on hot master", hot, [f"{k}={v}" for k, v in FACTORY["Warm"].items()]),
    ):
        y, rep = render(x, *ctl)
        sp, tp = float(np.max(np.abs(y))), true_peak(y[RATE // 2:])
        results["true_peak"][name] = {"sample_peak_dbfs": db(sp), "true_peak_dbtp": db(tp)}
        print(f"{name:38s} sample peak {db(sp):+.2f} dBFS, true peak {db(tp):+.2f} dBTP")

    section("4. Limiter distortion while limiting 12 dB (steady bass tones)")
    results["limiter_thd"] = {}
    for hz in (20, 25, 31, 40, 60, 100, 1000):
        x = stereo(tone(hz, -6, 2))
        y, rep = render(x, "Master=18")
        d = thd(y[RATE:RATE + RATE // 2, 0], hz)
        results["limiter_thd"][hz] = d
        print(f"{hz:5d} Hz: THD {d * 100:.3f} % ({db(d):.1f} dB), reduction {rep['reduction_db']:.1f} dB")
    # Intermodulation: a loud 50 Hz kick-like tone limits and modulates a quiet 3 kHz tone.
    x = stereo(tone(50, -3, 2) + tone(3000, -20, 2))
    y, _ = render(x, "Master=12")
    seg = y[RATE:RATE + RATE // 2, 0]
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg), 1 / RATE)
    carrier = spec[np.argmin(np.abs(fr - 3000))]
    sides = max(spec[np.argmin(np.abs(fr - (3000 + k)))] for k in (-100, 100, -200, 200))
    results["imd_sidebands_db"] = db(sides / carrier)
    print(f"50 Hz + 3 kHz, limited by 12 dB: modulation sidebands at 3 kHz ± 100/200 Hz are "
          f"{db(sides / carrier):.1f} dB below the 3 kHz tone")

    section("5. Loudness change per factory preset (why ears prefer the enhanced side)")
    results["preset_loudness_lu"] = {}
    base = pink(10, -20, seed=3)
    ref = lufs(base)
    for name, values in FACTORY.items():
        y, rep = render(base, *[f"{k}={v}" for k, v in values.items()])
        change = lufs(y[latency(rep):]) - ref
        results["preset_loudness_lu"][name] = change
        print(f"{name:8s} {change:+.2f} LU vs bypass")
    for ctl in ("Dynamics=10", "Bass=10", "Clarity=10", "Width=10", "Ambience=10"):
        y, rep = render(base, ctl)
        print(f"{ctl:12s} alone: {lufs(y[latency(rep):]) - ref:+.2f} LU")

    section("6. What each effect knob really is")
    f, h = response_from_impulse(["Ambience=10"])
    mid = (f > 200) & (f < 2000)
    print(f"Ambience 10 on a mono (L=R) signal: response ripple {np.min(h[mid]):+.2f} to {np.max(h[mid]):+.2f} dB, "
          f"comb teeth every {1 / 0.041:.1f} Hz (41 ms cross-delay, feedback 0.24)")
    crest_in = db(np.max(np.abs(hot)) / np.sqrt(np.mean(hot ** 2)))
    y, rep = render(hot, "Dynamics=10")
    y = y[latency(rep):]
    crest_out = db(np.max(np.abs(y)) / np.sqrt(np.mean(y ** 2)))
    results["dynamics_crest_change_db"] = crest_out - crest_in
    print(f"Dynamics 10: +{db(2.6):.1f} dB drive into the limiter; crest factor {crest_in:.1f} -> {crest_out:.1f} dB "
          f"(dynamics are reduced, not added)")

    section("7. Noise and silence")
    y, _ = render(np.zeros((RATE, 2)), "EQ0=12", "Bass=10", "Ambience=10")
    print(f"digital silence in, every boost on: output peak {db(float(np.max(np.abs(y)))):.0f} dBFS")
    x = stereo(tone(1000, -90, 2))
    y, rep = render(x, "Master=0")
    resid = y[late:, 0] - x[:len(x) - late, 0]
    print(f"-90 dBFS tone: residual {db(float(np.max(np.abs(resid)))):.0f} dBFS (float32 output; "
          f"the 16-bit UMC22 floor is about -98 dBFS, set by PipeWire's conversion, not by this code)")

    files = [a for a in sys.argv[1:] if a != "--json"]
    if files:
        from sonix.profiles import read_preset
        section("8. Your presets")
        for name in files:
            values = read_preset(Path(name))
            controls = [f"{k}={v}" for k, v in values.items()]
            y, rep = render(base, *controls)
            change = lufs(y[latency(rep):]) - ref
            y, rep = render(hot, *controls)
            gains = [values[f"EQ{i}"] for i in range(10)]
            f, h = response_from_impulse(controls)
            print(f"{Path(name).stem}: {change:+.2f} LU vs bypass on pink noise; on a hot master the limiter takes "
                  f"{rep['reduction_db']:.1f} dB and the true peak is {db(true_peak(y[RATE // 2:])):+.2f} dBTP; "
                  f"tone boost peaks at {np.max(h[(f > 25) & (f < 18000)]) - values['Master']:+.1f} dB "
                  f"(highest EQ slider {max(gains):+.1f} dB, plus Bass/Clarity and band overlap)")
            results.setdefault("presets", {})[Path(name).stem] = change

    if "--json" in sys.argv:
        print(json.dumps(results, indent=1, default=float))


if __name__ == "__main__":
    main()
