"""Equalizer magnitude response computed with the processor's own peaking filter."""
import math

from .profiles import FREQUENCIES

Q = 1.35  # matches the processor's peaking filter
# The two effect knobs that are also peaking filters, as the processor tunes them:
# knob key, centre in Hz, and dB of boost per knob step (0 to 10).
TONE_KNOBS = (("Bass", 95, 0.85), ("Clarity", 3400, 0.7))


def band_db(gain, centre, frequency, rate):
    """Magnitude in dB of one RBJ peaking filter, as the processor tunes it, at a frequency."""
    if not gain:
        return 0.0
    w0 = 2 * math.pi * min(centre, rate * 0.46) / rate
    a, alpha = 10 ** (gain / 40), math.sin(w0) / (2 * Q)
    b0, b1, b2 = 1 + alpha * a, -2 * math.cos(w0), 1 - alpha * a
    a0, a2 = 1 + alpha / a, 1 - alpha / a
    w = 2 * math.pi * frequency / rate
    cos1, cos2, sin1, sin2 = math.cos(w), math.cos(2 * w), math.sin(w), math.sin(2 * w)
    num = (b0 + b1 * cos1 + b2 * cos2) ** 2 + (b1 * sin1 + b2 * sin2) ** 2
    den = (a0 + b1 * cos1 + a2 * cos2) ** 2 + (b1 * sin1 + a2 * sin2) ** 2
    return 10 * math.log10(num / den)


def response_db(gains, frequency, rate=48000, knobs=None):
    """Combined response in dB at a frequency of the ten bands with the given gains, plus the
    Bass and Clarity filters when `knobs` maps their keys to knob positions."""
    total = sum(band_db(g, hz, frequency, rate) for g, hz in zip(gains, FREQUENCIES))
    for key, centre, per_step in TONE_KNOBS:
        total += band_db((knobs or {}).get(key, 0) * per_step, centre, frequency, rate)
    return total
