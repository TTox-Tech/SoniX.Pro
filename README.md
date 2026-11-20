# SoniX.Pro

SoniX.Pro is an open-source audio enhancer for Windows and Linux. It has a command-line interface for live playback and offline audio processing, with shared FFmpeg filters. The project is inspired by FxSound and uses independently written SoniX.Pro code.

## Requirements

Install Python 3.9 or newer and put FFmpeg on PATH. Linux live mode requires `pactl`, a running PulseAudio or PipeWire-Pulse session, and an FFmpeg build with Pulse input and output. Windows live mode requires FFmpeg with DirectShow input, `ffplay`, and an installed virtual audio cable. FFmpeg and virtual audio cable software are installed separately.

## Offline rendering

From the repository root:

```sh
python3 -m sonix render track.flac enhanced.wav --preset warm --gain 2
```

On Windows, use `py -3` in place of `python3`. The renderer exports the first audio stream to a 24-bit PCM WAV and refuses to overwrite an existing file.

## Live audio on Linux

```sh
python3 -m sonix live --preset voice
```

Select **SoniX.Pro** as the output for the apps you want to enhance in your desktop mixer. Playback goes to the output selected when the command starts. To specify it explicitly, run `pactl list short sinks` and pass the sink name via `--sink`. Use Ctrl+C to remove the temporary sink.

## Live audio on Windows

Keep your speakers or headphones as the default Windows playback device. In Windows Volume Mixer, assign the apps you want to enhance to the virtual cable's playback endpoint. List DirectShow capture devices:

```powershell
ffmpeg -list_devices true -f dshow -i dummy
```

Use the cable's recording endpoint name exactly as printed:

```powershell
py -3 -m sonix live --capture "CABLE Output (VB-Audio Virtual Cable)" --preset voice
```

## Presets

| Preset | Effects |
| --- | --- |
| `neutral` | Gain and peak limiting |
| `warm` | Bass lift and softer highs |
| `voice` | Low-frequency cut and presence boost |
| `late-night` | Dynamic range compression |

Both modes apply optional gain and a final peak limiter.

## Development status

Offline and live playback were exercised on a Linux PipeWire environment. Target installs on CachyOS, Kali and Ubuntu, along with Windows live playback, still need validation. The next milestones are a desktop UI with real-time EQ and meters, device hot-plug handling, per-output presets, and installers.
