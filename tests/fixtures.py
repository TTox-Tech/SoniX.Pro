"""Generate the deterministic stereo reference fixtures.

Usage: python3 tests/fixtures.py OUTPUT_DIR

Every fixture is a two-channel 32-bit float WAV written at 44.1 kHz and
48 kHz. Samples are rounded to the 24-bit grid (multiples of 2**-23), so each
value is exact in float32 and in 24-bit PCM. The SHA-256 of each file is
recorded in tests/fixtures.sha256. TTox.Tech · contact@ttox.tech · www.ttox.tech
"""
import hashlib
import math
from pathlib import Path
import struct
import sys

RATES = (44100, 48000)
GRID = 1 << 23
FADE = 0.002  # seconds of raised-cosine ramp at each tone edge
TONE_DB = -20.0
LEVEL_STEPS = (-60.0, -40.0, -20.0, -10.0, -6.0, -3.0)
STEP_SECONDS = 0.5
BAND_SECONDS = 0.25
# The ten equalizer centres, matching sonix.profiles.FREQUENCIES.
BANDS = (31, 62, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)
CHANNEL_HZ = (1000, 2000)  # left tone, then right tone
IMPULSE_AT = 0.1  # seconds
IMPULSE_LEVEL = 0.5


def amplitude(db):
    return 10 ** (db / 20)


def quantize(value):
    return round(value * GRID) / GRID


def ramp(index, frames, rate):
    edge = max(1, round(FADE * rate))
    distance = min(index, frames - 1 - index)
    if distance >= edge:
        return 1.0
    return 0.5 - 0.5 * math.cos(math.pi * distance / edge)


def tone(frequency, level, seconds, rate):
    frames = round(seconds * rate)
    peak = amplitude(level)
    return [peak * ramp(i, frames, rate) * math.sin(2 * math.pi * frequency * i / rate)
            for i in range(frames)]


def silence(seconds, rate):
    return [0.0] * round(seconds * rate)


def both(samples):
    return samples, list(samples)


def fixtures(rate):
    """Return {name: (left, right)} for one sample rate."""
    impulse = silence(1.0, rate)
    impulse[round(IMPULSE_AT * rate)] = IMPULSE_LEVEL
    left_hz, right_hz = CHANNEL_HZ
    left = tone(left_hz, TONE_DB, 0.5, rate) + silence(0.5, rate)
    right = silence(0.5, rate) + tone(right_hz, TONE_DB, 0.5, rate)
    return {
        "silence": both(silence(1.0, rate)),
        "impulse": both(impulse),
        "level-steps": both([x for db in LEVEL_STEPS for x in tone(1000, db, STEP_SECONDS, rate)]),
        "band-steps": both([x for hz in BANDS for x in tone(hz, TONE_DB, BAND_SECONDS, rate)]),
        "channel-id": (left, right),
    }


def wav(left, right, rate):
    """Encode stereo samples as WAVE_FORMAT_IEEE_FLOAT."""
    if len(left) != len(right):
        raise ValueError("Channels differ in length.")
    data = b"".join(struct.pack("<ff", quantize(a), quantize(b)) for a, b in zip(left, right))
    fmt = struct.pack("<HHIIHHH", 3, 2, rate, rate * 8, 8, 32, 0)
    fact = struct.pack("<I", len(left))
    body = (b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt
            + b"fact" + struct.pack("<I", len(fact)) + fact
            + b"data" + struct.pack("<I", len(data)) + data)
    return b"RIFF" + struct.pack("<I", len(body)) + body


def read_wav(path):
    """Decode a fixture written by wav(); return (rate, left, right)."""
    blob = Path(path).read_bytes()
    if blob[:4] != b"RIFF" or blob[8:12] != b"WAVE":
        raise ValueError("Not a WAV file.")
    chunks, offset = {}, 12
    while offset + 8 <= len(blob):
        tag, size = blob[offset:offset + 4], struct.unpack_from("<I", blob, offset + 4)[0]
        chunks[tag] = blob[offset + 8:offset + 8 + size]
        offset += 8 + size + (size & 1)
    tag, channels, rate, _, align, bits = struct.unpack_from("<HHIIHH", chunks[b"fmt "])
    if (tag, channels, align, bits) != (3, 2, 8, 32):
        raise ValueError("Expected stereo 32-bit float samples.")
    values = struct.unpack(f"<{len(chunks[b'data']) // 4}f", chunks[b"data"])
    return rate, list(values[0::2]), list(values[1::2])


def write_all(directory):
    """Write every fixture and return {file name: sha256}."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    sums = {}
    for rate in RATES:
        for name, (left, right) in fixtures(rate).items():
            file = f"{name}-{rate}.wav"
            blob = wav(left, right, rate)
            (directory / file).write_bytes(blob)
            sums[file] = hashlib.sha256(blob).hexdigest()
    return sums


def manifest():
    """Return the recorded {file name: sha256}."""
    lines = (Path(__file__).with_name("fixtures.sha256").read_text().splitlines())
    return {name: digest for digest, name in (line.split("  ", 1) for line in lines if line)}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 tests/fixtures.py OUTPUT_DIR")
    for file, digest in sorted(write_all(sys.argv[1]).items()):
        print(f"{digest}  {file}")
