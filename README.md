# SoniX.Pro

SoniX.Pro is an open-source Linux desktop audio enhancer in development. The proposed GUI starts on CachyOS, with separate qualification planned for Ubuntu, Kali, Parrot OS and a multimedia AppVM on Qubes OS. The current prototype provides command-line file processing and live Linux playback through FFmpeg.

## Requirements

Install Python 3.9 or newer and put FFmpeg on PATH. Linux live mode requires `pactl`, a running PulseAudio or PipeWire-Pulse session, and an FFmpeg build with Pulse input and output. Install FFmpeg separately.

## Offline rendering

From the repository root:

```sh
python3 -m sonix render track.flac enhanced.wav --preset warm --gain 2
```

The renderer exports the first audio stream to a 24-bit PCM WAV and refuses to overwrite an existing file.

## Live audio on Linux

```sh
python3 -m sonix live --preset voice
```

Select **SoniX.Pro** as the output for the apps you want to enhance in your desktop mixer. Playback goes to the output selected when the command starts. To specify it explicitly, run `pactl list short sinks` and pass the sink name via `--sink`. Use Ctrl+C to remove the temporary sink.

## Presets

| Preset | Effects |
| --- | --- |
| `neutral` | Gain and peak limiting |
| `warm` | Bass lift and softer highs |
| `voice` | Low-frequency cut and presence boost |
| `late-night` | Dynamic range compression |

Both modes apply optional gain and a final peak limiter.

## Development status

Offline rendering and manual live playback were exercised on a Linux PipeWire session. GUI milestones and distribution support are subject to the qualification gates in the project plans.

## Project planning

- [Source audit and measurements](docs/CODEBASE-AUDIT.md) · [Source atlas](docs/audit/source-atlas.html) (open the HTML locally to search)
- [Inventory of 433 upstream issues](docs/audit/FXSOUND-ISSUES.md)
- [Product requirements](docs/PRD.md)
- [Phase and sprint development plan](docs/DEVELOPMENT-PLAN.md)

## Contributing

Start with the milestone table, then use the issue and pull request guidance to propose a change or share measurements from your Linux setup. [Contributor guide](CONTRIBUTING.md)

**TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
