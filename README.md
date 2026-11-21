# SoniX.Pro

SoniX.Pro is a native Linux stereo playback enhancer. Its first desktop build runs GTK 4 controls and an original C++ audio processor inside a client-owned PipeWire filter. CachyOS is the initial development platform.

## Run the desktop studio

From the repository root, run:

```sh
make run
```

Build dependencies are GNU Make, a C/C++17 toolchain, pkg-config, PipeWire development headers and LV2 headers. Runtime dependencies are Python 3.9+, PyGObject with GTK 4, PipeWire with its LV2 filter-graph plugin, WirePlumber, PipeWire-Pulse, `pw-cli`, `pw-dump` and `pactl`. For the CachyOS/Arch package names:

```sh
sudo pacman -S --needed base-devel pipewire pipewire-audio pipewire-pulse wireplumber lv2 gtk4 python-gobject libpulse
```

Run `python3 -m sonix probe` to check the session first. It reports whether PipeWire, standalone PulseAudio or no server answers, the server version and default format, whether PipeWire's filter-chain can load LV2 plugins, and any missing command-line tools. It exits 0 only when the studio can run. Add `--json` for a machine-readable report. The report leaves out user, host and socket details. For example, Ubuntu 24.04 ships PipeWire 1.0.5 without LV2 filter support, so the probe reports the studio as unsupported there.

The window has two scenes. **Routing** lists your stereo outputs. Choose one and pick **Pin** (stay on that output; if it disconnects, playback pauses instead of falling back to your speakers) or **Follow** (move with the output you choose in your system settings). Press **Power** (Ctrl+E). SoniX.Pro registers a stereo sink and makes it the session default after both playback channels are connected. Default-following players move while running. If a player pins its own output, select SoniX.Pro in that player's audio settings. **Bypass** (B) keeps the route and plays the original samples. Pressing Power again, or **Quit**, releases the route and restores the previous default if SoniX.Pro still owns it. The status line shows ACTIVE, OFF, WAITING, BYPASSED or OFFLINE, and offers Retry when the audio server or output was not available.

**Sound** shows everything you shape at once. The equalizer draws its live response curve, computed with the processor's own filter, above ten vertical faders from 31 Hz to 16 kHz (±12 dB). Five knobs set Clarity, Ambience, Width, Dynamics and Bass from 0 to 10. The Output module holds the Master knob (−20 to +12 dB, digital gain that leaves the system volume alone) and the L/R meter, which reads the processor's actual output peaks in dBFS with peak hold and a CLIP latch. The enhanced path has a sample-peak ceiling of 0.98, held by a look-ahead limiter that lowers peaks smoothly over 1.5 ms instead of bending them, so the enhanced path plays 1.5 ms later than the original; bypass plays the original with no delay. Faders and knobs take drag, scroll, arrow keys (Shift for 0.1 steps), Home to reset and typed values; press **?** for every shortcut. The theme follows the desktop's dark, light or high-contrast setting. Named user presets are stored in `$XDG_CONFIG_HOME/sonix-pro/presets` (normally `~/.config/sonix-pro/presets`) and saved atomically, so a failed save never damages the previous one. Each output remembers the preset last chosen for it. **Menu > Export preset** writes a portable file holding only the sound (bands with frequency and Q, effects, master), and **Import preset** checks a file completely before adding it. Presets from the first release are upgraded on start, with the original kept as `NAME.json.v1`.

For a menu entry, run `make install` as your normal user (default prefix `~/.local`, no root needed) and make sure `~/.local/bin` is on the desktop session PATH. SoniX.Pro then appears in the application menu with its own icon; `make uninstall` removes it. On CachyOS or Arch, `make arch` builds a pacman package from the committed tree (`packaging/arch/PKGBUILD`); install it with `sudo pacman -U packaging/arch/sonix-pro-*.pkg.tar.zst`. To run from an existing build use `python3 -m sonix studio`.

## Audio verification

Run `make check` to exercise preset storage, the DSP and the desktop audio session. `bash tests/console-session.sh` drives the whole window against a scripted audio system and needs only GTK 4 and `gtk4-broadwayd`. The desktop test can also be run alone with `bash tests/studio-session.sh` after building. The test starts private PipeWire, PipeWire-Pulse, WirePlumber policy and GTK Broadway sessions. It plays stereo tones before activation, measures output from the target monitor, drives GUI controls, saves and reloads a preset, checks bypass and Quit, and kills an active engine to check cleanup. It requires the test tools `dbus-run-session`, `gtk4-broadwayd`, `pacat`, `parec` and `timeout`.

`make fixtures` writes the deterministic stereo reference fixtures to `build/fixtures` and checks them against `tests/fixtures.sha256`. Each file is a two-channel 32-bit float WAV at 44.1 kHz and 48 kHz: silence, a −6 dBFS impulse at 100 ms, 1 kHz level steps from −60 to −3 dBFS, −20 dBFS tones at the ten equalizer centres, and a channel-identity signal with a left-only 1 kHz tone followed by a right-only 2 kHz tone. Samples lie on the 24-bit grid so the checksums stay stable across Python versions.

Hardware latency, Bluetooth and suspend/resume behaviour, desktop accessibility and qualification on Ubuntu, Kali, Parrot and Qubes AppVM remain open. Per-app routing rules, advanced EQ layouts and additional preset-library tools are future milestones.

## CLI requirements

The existing command-line renderer and manual live mode use FFmpeg on PATH. CLI live mode also requires `pactl`, a running PulseAudio or PipeWire-Pulse session and an FFmpeg build with Pulse input and output.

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

Offline rendering and manual live playback were exercised on a Linux PipeWire session. The native studio has additional isolated end-to-end tests. See the project plans for distribution qualification.

## Project planning

- [Source audit and measurements](docs/CODEBASE-AUDIT.md) · [Source atlas](docs/audit/source-atlas.html) (open the HTML locally to search)
- [Inventory of 433 upstream issues](docs/audit/FXSOUND-ISSUES.md)
- [Product requirements](docs/PRD.md)
- [Phase and sprint development plan](docs/DEVELOPMENT-PLAN.md)

## Contributing

Start with the milestone table, then use the issue and pull request guidance to propose a change or share measurements from your Linux setup. [Contributor guide](CONTRIBUTING.md)

**TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
