"""Offline helpers for DSP checks: render fixtures through build/sonix-render and measure them."""
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import fixtures

RENDER = Path(__file__).resolve().parents[1] / "build" / "sonix-render"


def render(left, right, rate, *controls, block=256):
    """Return (left, right, report) after processing the samples with the given controls."""
    with TemporaryDirectory() as root:
        source, destination = Path(root) / "in.wav", Path(root) / "out.wav"
        source.write_bytes(fixtures.wav(left, right, rate))
        result = subprocess.run([str(RENDER), str(source), str(destination), "--block", str(block), *controls],
                                capture_output=True, text=True, check=True)
        _, out_l, out_r = fixtures.read_wav(destination)
    return out_l, out_r, json.loads(result.stdout)


def amplitude(samples, frequency, rate):
    """Least-squares amplitude of a sinusoid at a known frequency."""
    w = 2 * math.pi * frequency / rate
    ss = sc = cc = ys = yc = 0.0
    for n, y in enumerate(samples):
        s, c = math.sin(w * n), math.cos(w * n)
        ss += s * s
        sc += s * c
        cc += c * c
        ys += y * s
        yc += y * c
    det = ss * cc - sc * sc
    a, b = (ys * cc - yc * sc) / det, (yc * ss - ys * sc) / det
    return math.hypot(a, b)


def db(ratio):
    return 20 * math.log10(ratio)


def distortion(samples, frequency, rate, harmonics=10):
    """Total harmonic distortion of a tone, as a ratio of the harmonics to the fundamental.
    Only whole cycles are measured, so the fundamental cannot leak into the harmonics."""
    cycles = int(len(samples) * frequency / rate)
    samples = samples[:round(cycles * rate / frequency)]
    fundamental = amplitude(samples, frequency, rate)
    overtones = [amplitude(samples, k * frequency, rate) for k in range(2, harmonics + 1)
                 if k * frequency < rate / 2]
    return math.sqrt(sum(a * a for a in overtones)) / fundamental
