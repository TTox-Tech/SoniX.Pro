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
    print(f"== recording: {len(live) / RATE:.1f} s, peak {metrics.db(float(np.max(np.abs(live)))):.1f} dBFS "
          f"(expected {len(expected) / RATE:.1f} s, peak {metrics.db(float(np.max(np.abs(expected)))):.1f} dBFS)")
    if np.max(np.abs(live)) < 1e-6:
        raise SystemExit("the recording is silent: the device monitor gave no audio. Check that SoniX.Pro "
                         "plays to this device, then retry")
    # Align by cross-correlation of the left channel, so level or a missing click cannot break it.
    n = 1 << int(np.ceil(np.log2(len(live) + len(expected))))
    xc = np.fft.irfft(np.fft.rfft(live[:, 0], n) * np.conj(np.fft.rfft(expected[:, 0], n)), n)
    offset = int(np.argmax(xc[:len(live)]))
    live = live[offset:offset + len(expected)]
    if len(live) < len(expected):
        raise SystemExit(f"the recording stops {(len(expected) - len(live)) / RATE:.2f} s too early; retry")
    body = slice(RATE // 2, len(expected))
    want, got = expected[body], live[body]
    gain = float(np.sum(got * want) / np.sum(want * want))  # OS volume on the monitor shows up here
    residual = got - want
    scaled = got - gain * want
    ratio = float(np.sqrt(np.mean(residual ** 2) / np.mean(want ** 2)))
    ratio_scaled = float(np.sqrt(np.mean(scaled ** 2) / np.mean(want ** 2)))
    print(f"== live vs offline: recording starts {offset / RATE * 1000:.1f} ms before the signal, "
          f"engine look-ahead {report['latency']} frames")
    print(f"level difference {metrics.db(gain):+.2f} dB; residual {metrics.db(ratio):.1f} dB below the signal, "
          f"{metrics.db(ratio_scaled):.1f} dB after removing the level difference")
    if metrics.db(ratio) < -60:
        print("PASS: the live engine plays the offline maths")
    elif metrics.db(ratio_scaled) < -60:
        print("PASS with a level difference: the shape matches; the monitor applies a volume")
    else:
        print("CHECK: live output differs from the maths (another app playing, a sample-rate change "
              "or a dropout); the files are kept in build/rig-check")


if __name__ == "__main__":
    if sys.argv[1] == "write":
        metrics.wav(sys.argv[2], signal(), RATE)
    else:
        compare(wav_any(sys.argv[2]), sys.argv[3], sys.argv[4])
