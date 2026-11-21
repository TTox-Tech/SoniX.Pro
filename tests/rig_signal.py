"""Test signal and live-versus-offline comparison for tests/rig-check.sh.

  rig_signal.py write OUT.wav
  rig_signal.py compare SENT.wav RECORDED.wav PRESET.json
TTox.Tech · contact@ttox.tech · www.ttox.tech
"""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics  # noqa: E402
from sonix.profiles import read_preset  # noqa: E402

RATE = metrics.RATE


def signal():
    """A click to find the delay, then pink noise at a moderate level, then a 1 kHz tone."""
    click = np.zeros((RATE // 2, 2))
    click[RATE // 4] = 0.5
    return np.vstack([click, metrics.pink(4, -20, seed=11), metrics.stereo(metrics.tone(1000, -12, 1.5))])


def wav_any(path):
    """Read a float32 or 16/24/32-bit PCM WAV as frames x 2 floats."""
    blob = Path(path).read_bytes()
    fmt = blob.index(b"fmt ") + 8
    tag, channels = int.from_bytes(blob[fmt:fmt + 2], "little"), int.from_bytes(blob[fmt + 2:fmt + 4], "little")
    bits = int.from_bytes(blob[fmt + 14:fmt + 16], "little")
    data = blob[blob.index(b"data") + 8:]
    if tag == 3 or (tag == 0xFFFE and bits == 32 and len(data) % 4 == 0 and channels):
        x = np.frombuffer(data[:len(data) // 4 * 4], dtype="<f4").astype(np.float64)
    elif bits == 16:
        x = np.frombuffer(data[:len(data) // 2 * 2], dtype="<i2") / 32768.0
    else:
        raise SystemExit(f"unsupported recording format: tag {tag}, {bits} bits")
    return x[:len(x) // channels * channels].reshape(-1, channels)[:, :2]


def compare(sent, recorded, preset):
    values = read_preset(Path(preset))
    expected, report = metrics.render(sent, *[f"{k}={v}" for k, v in values.items()])
    live = wav_any(recorded)
    # Find the click in the recording; the offline render already carries the limiter delay.
    start = int(np.argmax(np.abs(live[:, 0]) > 0.5 * np.max(np.abs(expected[:RATE // 2, 0]))))
    at = int(np.argmax(np.abs(expected[:RATE // 2, 0]) > 0.5 * np.max(np.abs(expected[:RATE // 2, 0]))))
    offset = start - at
    live = live[offset:offset + len(expected)]
    if offset < 0 or len(live) < len(expected):
        raise SystemExit("the recording does not hold the whole test signal; pause other audio and retry")
    body = slice(RATE // 2, len(expected))
    residual = live[body] - expected[body]
    worst = float(np.max(np.abs(residual)))
    ratio = float(np.sqrt(np.mean(residual ** 2) / np.mean(expected[body] ** 2)))
    gaps = int(np.sum(np.abs(residual[:, 0]) > 0.1))
    print(f"== live vs offline: graph delay {offset / RATE * 1000:.1f} ms before the click, "
          f"engine look-ahead {report['latency']} frames")
    print(f"worst sample difference {metrics.db(worst):.1f} dBFS, residual {metrics.db(ratio):.1f} dB "
          f"below the signal, {gaps} samples off by more than 0.1")
    print("PASS: the live engine plays the offline maths" if metrics.db(ratio) < -60 and gaps == 0 else
          "CHECK: live output differs; a sample-rate change, another app or OS volume on the monitor can cause it")


if __name__ == "__main__":
    if sys.argv[1] == "write":
        metrics.wav(sys.argv[2], signal(), RATE)
    else:
        compare(wav_any(sys.argv[2]), sys.argv[3], sys.argv[4])
