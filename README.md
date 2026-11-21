<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/logo-lockup-dark.svg">
  <img src="docs/images/logo-lockup-light.svg" alt="SoniX.Pro" width="420">
</picture>

**A studio-grade playback enhancer for Linux desktops.**<br>
Shape what you hear, choose exactly where it plays, and prove every change with a number.

[![Licence: MIT](https://img.shields.io/badge/licence-MIT-62D6EE?style=flat-square)](LICENSE)
[![Platform: Linux](https://img.shields.io/badge/platform-Linux-1b2228?style=flat-square&logo=linux&logoColor=white)](#-quick-start)
[![Audio: PipeWire](https://img.shields.io/badge/audio-PipeWire-1b2228?style=flat-square)](https://pipewire.org)
[![Status: alpha](https://img.shields.io/badge/status-0.1.0%20alpha-F5A524?style=flat-square)](docs/STATE.md)
[![UI: GTK 4](https://img.shields.io/badge/UI-GTK%204-1b2228?style=flat-square)](docs/design/STUDIO-CONSOLE.md)
[![DSP: C%2B%2B17](https://img.shields.io/badge/DSP-C%2B%2B17-1b2228?style=flat-square)](native/processor.cpp)

<img src="docs/images/console-tour.gif" alt="SoniX.Pro console: Sound scene, Routing scene, light theme and high-contrast theme" width="800">

<sub>The real app on CachyOS: Sound scene → Routing scene → light theme → high contrast.</sub>

</div>

---

## Contents

| For everyone | For builders | For assurance |
|---|---|---|
| [What it is](#-what-sonixpro-is) · [Why it is different](#-why-it-is-different) · [Features](#-features) · [Quick start](#-quick-start) | [How it works](#-how-it-works) · [Developers](#developer) · [DevOps](#devops) · [Repository map](#-repository-map) | [Quality gates](#-quality-gates) · [Test engineers](#test-engineer) · [Red team](#red-team) · [Blue team](#blue-team) |
| [Roadmap](#-roadmap) · [Product](#product-manager-and-product-owner) | [CTO and system design](#cto-and-system-designer) · [R&D](#rd) | [Documentation map](#-documentation-map) · [Status](docs/STATE.md) |

## ✦ What SoniX.Pro is

SoniX.Pro sits between your apps and your speakers or headphones. Open it while music, a video or a game is already playing, press **Power**, and everything that follows the system output runs through a measured processing chain: a ten-band equalizer with a live response curve, character controls, master gain and a look-ahead limiter. It then goes to the exact device you chose. Press **Bypass** to hear the original. Press **Quit**, and your system is exactly as it was.

| | |
|---|---|
| **Who it is for** | Laptop listeners switching between speakers and headphones, gamers and callers on USB headsets, keyboard and screen-reader users, people with several Linux installs, and Qubes OS users. |
| **Where it runs** | CachyOS first (alpha), then Ubuntu LTS, Kali, Parrot OS and a Qubes multimedia AppVM. Each platform gets its own qualification. |
| **What it needs** | A PipeWire session with WirePlumber, GTK 4 and a normal user account. It never needs root. |
| **Who makes it** | [TTox.Tech](https://www.ttox.tech) · contact@ttox.tech · MIT licence |

## ✦ Why it is different

| Promise | How SoniX.Pro keeps it | Evidence |
|---|---|---|
| **Your route, your device** | The app owns one sink inside its own process. **Pin** keeps a device: if it unplugs, playback *pauses* instead of leaking to the speakers. **Follow** moves once with your system choice. | Routing session test, S02–S03 |
| **Nothing left behind** | Quit, a crash or a kill removes the sink. The next launch restores the previous default if SoniX.Pro still held it. | `recover()`, R04 tests |
| **OS volume stays yours** | Processing gain is digital and separate. Device volume and mute are never touched. | 20-switch volume test (S03.07) |
| **The curve you see is the sound you get** | The console draws the response with the engine's own filter formula. | Curve vs fixture within ±0.25 dB (S05.12) |
| **Loudness never fools you** | Fair compare plays processed and original at matched loudness. | ≤1 LU target (S07.04) |
| **Presets survive** | Versioned schema, atomic saves, validated import, per-device recall, automatic upgrade with a backup. | S06 tests |
| **Every claim has a test** | Each feature ships only with a measurable gate on fixtures and the reference rig. | [Quality gates](#-quality-gates) |

<details>
<summary><b>How it compares</b> (feature presence, checked against public pages on 21 Nov 2026)</summary>

| | SoniX.Pro | FxSound | EasyEffects |
|---|---|---|---|
| Platform | Linux (PipeWire) | Windows only | Linux (PipeWire) |
| Licence | MIT | AGPL-3.0 | GPL-3.0-or-later |
| Owned, recoverable route with pin/follow | ✔ | — | Uses its own virtual devices |
| True-peak limiter, LUFS normalization | Approved (Linux v1) | Not stated | Limiter, Loudness, Autogain stages |
| Headphone correction | Approved (AutoEQ file + OPRA list) | Not stated | Equalizer import |
| Effect count | Focused, measured chain | Equalizer, effects and presets | 30+ effects |

Sources and caveats: [feature research](docs/research/FEATURE-RESEARCH.md#competitor-capability-audit-from-plan-v20).
</details>

## ✦ Features

### In the alpha today

<table>
<tr>
<td width="50%"><img src="docs/images/console-sound.png" alt="Sound scene"></td>
<td width="50%"><img src="docs/images/console-routing.png" alt="Routing scene"></td>
</tr>
<tr>
<td><b>Sound</b>: the live response curve over ten faders (31 Hz–16 kHz, ±12 dB); Clarity, Ambience, Width, Dynamics and Bass knobs (0–10); Master (−20 to +12 dB) with L/R peak meters, peak hold and a CLIP latch.</td>
<td><b>Routing</b>: every stereo output, telling apart devices that share a name; Pin or Follow; Retry when the server or device is missing.</td>
</tr>
<tr>
<td><img src="docs/images/console-light.png" alt="Light theme"></td>
<td><img src="docs/images/console-contrast.png" alt="High-contrast theme"></td>
</tr>
<tr>
<td><b>Themes</b> follow the desktop: dark, light, and…</td>
<td>…<b>high contrast</b>. One accent colour means "live", amber means caution, and red means clip.</td>
</tr>
</table>

| Area | Delivered |
|---|---|
| Engine | C++ LV2 processor in a client-owned PipeWire filter. 10-band RBJ EQ (Q 1.35), bass and clarity tone filters, mid/side width, ambience, drive, master, a **look-ahead limiter** (1.5 ms look-ahead, 20 ms hold, 90 ms release, −0.18 dBFS ceiling), and a click-free dry bypass |
| Routing | Owned sink, channel-exact links, default switching, moving active streams, pin/follow, waiting state, reconcile after server restart, crash recovery |
| Console | GTK 4, two scenes, no tabs; drag, scroll, keys (Shift for fine steps), typed values, Home to reset; **?** shows every shortcut |
| Presets | Format 2 with bands, Q, effects and master; atomic saves; import and export; per-output recall; v1 upgrade with a `.v1` backup |
| Packaging | `make install` (no root), app menu entry and icon, `make arch` pacman package |
| CLI | `sonix probe`, `sonix render`, `sonix live`, `sonix studio` |

### Approved and coming

Thirty requirements (R15–R44) were approved on 21 November 2026 and are built bottom to top. The highlights:

| Linux v1 | Advanced |
|---|---|
| True-peak limiter (dBTP) and headroom cap · LUFS meter · loudness normalization · per-output ear guard · latency and CPU readout · background mode, restore on launch, tray · Bluetooth codec display · global hotkeys · measurement cards | AutoEQ + OPRA headphone correction · layered presets · parametric EQ editor · spectrum analyser and phase scope · multiband dynamics · dynamic EQ · de-esser · harmonic bass and clarity · soft clip · centred-bass width · crossfeed · convolution · linear-phase music mode · Speech and Night presets · curated preset library · first-run guide |

The full list, with acceptance cases, is in the [PRD](docs/PRD.md#approved-additions-r15r44).

## ✦ Quick start

**1. Install dependencies** (CachyOS / Arch):

```sh
sudo pacman -S --needed base-devel pipewire pipewire-audio pipewire-pulse wireplumber lv2 gtk4 python-gobject libpulse
```

**2. Check your session.** This exits 0 only when the studio can run here:

```sh
python3 -m sonix probe          # add --json for a machine-readable report
```

**3. Run, install or package:**

| Goal | Command |
|---|---|
| Run from the source tree | `make run` |
| Add to the app menu (no root, `~/.local`) | `make install` · remove with `make uninstall` |
| Build a pacman package | `make arch` then `sudo pacman -U packaging/arch/sonix-pro-*.pkg.tar.zst` |

**4. Use it.** In **Routing**, choose an output and **Pin** or **Follow**. Press **Power** (Ctrl+E) and shape the sound in **Sound**. **B** toggles bypass, **Ctrl+1/2** switch scenes, and **?** lists every shortcut.

> Ubuntu 24.04 ships PipeWire 1.0.5 without LV2 filter support, so `probe` reports the studio as unsupported there. Ubuntu qualification is sprint S09.

<details>
<summary><b>Command-line tools</b> (render files, manual live mode)</summary>

```sh
python3 -m sonix render track.flac enhanced.wav --preset warm --gain 2   # 24-bit WAV; never overwrites
python3 -m sonix live --preset voice                                     # temporary sink; Ctrl+C removes it
```

CLI presets: `neutral` (gain and peak limiting), `warm` (bass lift, softer highs), `voice` (low cut, presence), `late-night` (compression). These modes need FFmpeg on PATH. `live` also needs `pactl` and a PipeWire-Pulse or PulseAudio session.
</details>

## ✦ How it works

```mermaid
flowchart LR
    A["Apps<br/>browser · player · game"] --> S["SoniX.Pro sink<br/>(session default)"]
    S --> E["LV2 engine<br/>EQ → character → master → limiter"]
    E --> O["Owned output<br/>FL→FL · FR→FR"]
    O --> D["Your device<br/>speakers · USB · BT · HDMI"]
    U["GTK 4 console"] -- "controls" --> E
    E -. "peaks · reduction" .-> U
    U -- "pin / follow · default · recovery" --> R["Route owner<br/>session.py"]
    R -. "pw-dump · pw-link · pactl" .-> S
```

The app loads PipeWire's `filter-chain` module **inside its own process** (`native/session.c`), and that module hosts the C++ LV2 processor (`native/processor.cpp`). The route therefore lives and dies with the app. Python runs the window, presets and routing decisions and never touches audio samples. The real-time path is pure C++ with bounded work, no allocation, smoothed parameters and denormal flushing.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Off
    Off --> Starting: Power
    Starting --> Active: linked + default taken
    Starting --> Off: failure → rollback
    Active --> Bypassed: B
    Bypassed --> Active: B
    Active --> Waiting: pinned device gone
    Waiting --> Active: device returns
    Active --> Off: Power / Quit → restore default
```

Full design: [ARCHITECTURE.md](docs/ARCHITECTURE.md).

## ✦ Quality gates

Every row in the plan is one commit with its own observable check. These are the product-level budgets ([PRD](docs/PRD.md#proposed-quality-gates)):

| Gate | Target | Method |
|---|---|---|
| Added wired latency | p95 ≤ 20 ms (opt-in music modes excepted and shown) | 100 impulses at 48 kHz, enhanced vs direct |
| Continuity | 0 extra xruns, 0 unexpected route changes | 30 min, 100 EQ moves, 10 unrelated hotplugs |
| Recovery | 0 wrong-speaker leaks; ≤ 3 s back | 10× quit, kill, unplug, suspend |
| Idle cost | ≤ 1 % of one core | 10 min silence, window hidden |
| EQ accuracy | +3 dB band = +3 dB ± 0.25 dB | Fixture tones at 44.1 and 48 kHz |
| Bypass | Bit-exact dry after alignment | Fixture null test |
| Fair compare | ≤ 1 LU difference | Integrated loudness on reference excerpts |
| Accessibility | Full journey by keyboard and Orca | Launch → select → enable → EQ → save → bypass → quit |

**Precision outlook.** Of the 32 researched features, about 25 have fully objective gates, about 6 are objective in part (for example, room measurements depend on the microphone), and 1, genre auto-EQ, has none and stays an investigation.

## ✦ Roadmap

```mermaid
flowchart TB
    classDef done fill:#12352d,stroke:#3ecf8e,color:#e6edf3
    classDef now fill:#3a2a0a,stroke:#F5A524,color:#e6edf3
    classDef next fill:#1b2228,stroke:#62D6EE,color:#e6edf3
    subgraph P1["Built"]
        direction LR
        S01["S01–S05<br/>routing · DSP · console"]:::done --> S06["S06 presets · package<br/>rig run pending"]:::now
    end
    subgraph P2["Daily use → Linux v1"]
        direction LR
        S07[S07 effects · A/B]:::next --> S14[S14 true-peak · LUFS]:::next --> S17[S17 DSP base · latency]:::next --> S18[S18 loudness · ear guard]:::next
        S18 --> S13[S13 background · tray]:::next --> S16[S16 BT · hotkeys · cards]:::next --> S08[S08 a11y · endurance]:::next --> V1(["S09–S10 Linux v1"]):::next
    end
    subgraph P3["Advanced and sound-quality expansion"]
        direction LR
        S11[S11 per-app]:::next --> S12[S12 L/R · import]:::next --> S15[S15 AutoEQ · OPRA]:::next --> G(["S19–S24<br/>dynamics · harmonics · imaging<br/>precision EQ · convolution"]):::next
    end
    P1 --> P2 --> P3
```

| Phase | Sprints | Exit |
|---|---|---|
| A · Feasibility and routing | S01–S03 | Independent stereo route, cleanup, pin/follow recovery |
| B · CachyOS alpha | S04–S06 | Installed alpha changes live sound, saves presets, returns control on Quit |
| C · Daily use | S07, S14, S17, S18, S13, S16, S08 | Effects, true-peak, loudness, background mode, accessibility and endurance gates |
| D · Linux v1 | S09–S10 | Tested support matrix: CachyOS, Ubuntu, Kali, Parrot, Qubes AppVM |
| E · Advanced | S11, S12, S15 | Per-app paths, L/R EQ, headphone correction |
| G · Sound quality | S19–S24 | Dynamics, harmonics, headphone imaging, precision EQ, convolution, measurement |

Live status and the event log: [STATE.md](docs/STATE.md).

## ✦ Guides by role

### Product manager and product owner

- **The contract:** [PRD](docs/PRD.md). It covers personas, journeys, R01–R44 with acceptance cases, quality budgets and release boundaries.
- **Why these features:** [feature research](docs/research/FEATURE-RESEARCH.md). It covers 32 ideas with method, cost, risk, gate, licence and sources.
- **Evidence from users:** 433 upstream FxSound issues sorted by topic ([inventory](docs/audit/FXSOUND-ISSUES.md)). Routing and recovery is the largest group, with 78 reports.
- **What is decided and what is open:** the *Decisions* table and log in [STATE.md](docs/STATE.md).
- **Success measures:** a first-time user enables processing on a playing browser within one minute of install, and a preset moves between two distros with an identical response.

### CTO and system designer

- **Architecture:** [ARCHITECTURE.md](docs/ARCHITECTURE.md). It covers the components, threads, real-time rules, telemetry, data, the stage model, the single parameter registry and preset format 3.
- **Key decisions:** in-process filter-chain (the route cannot outlive the app); C++ for samples and Python for everything else; MIT code only, with GPL/AGPL used as behaviour references only; no network, no root.
- **Scaling the engine:** about 80 new parameters come from one `params.json`, which generates the LV2 ports, the C++ header and the Python limits. Variable data (FIRs, impulse responses, AutoEQ filters) loads through a lock-free triple buffer.
- **Risks to watch:** the Flatpak sandbox and PipeWire permissions, a Qubes backend that might be standalone PulseAudio only, and the linear-phase latency exception.

### Developer

```sh
git clone https://github.com/TTox-Tech/SoniX.Pro && cd SoniX.Pro
make            # build session.so + LV2 bundle
make run        # open the console
make check      # full suite (see Test engineer for what runs where)
```

- **Rules:** [AGENTS.md](AGENTS.md) applies to people and coding agents alike. One plan row per commit, its test in the same commit, a draft PR from a topic branch, and STATE.md updated in the same PR.
- **Where to add code:** the implementation table in [ARCHITECTURE.md §7](docs/ARCHITECTURE.md#7-implementation-guide-for-each-approved-requirement) names the files, engine change, UI module and test for every requirement.
- **Commit format:** `type(scope): imperative subject` + `Sprint:` `Requirement:` `Verification:` lines + `Signed-off-by` and `Project-Website` trailers ([policy](docs/DEVELOPMENT-PLAN.md#commit-attribution-and-integration-policy)).

### DevOps

| Need | How |
|---|---|
| Build deps | GNU Make, C/C++17, pkg-config, PipeWire and LV2 headers |
| Runtime deps | Python ≥ 3.9, PyGObject + GTK 4, PipeWire with LV2 filter-chain, WirePlumber, PipeWire-Pulse, `pw-cli`, `pw-dump`, `pactl` |
| Test-only deps | `dbus-run-session`, `gtk4-broadwayd`, `pacat`, `parec`, `timeout`, FFmpeg |
| Artefacts | `make dist` (source tarball from `git archive`), `make arch` (pacman) · Debian in S09 · Flatpak spike in S24 |
| Install layout | `~/.local/lib/sonix-pro`, `~/.local/bin/sonix-pro`, `.desktop` file and icon |
| User data | `~/.config/sonix-pro/{presets,outputs.json}`, `~/.local/state/sonix-pro/route.json` |
| CI | None yet. The cloud-capable checks (unit, processor, console, install, routing) are ready to wire into a PR workflow |

### Test engineer

| Suite | Command | Runs in the cloud | Needs the rig |
|---|---|---|---|
| Unit (presets, DSP maths, meters, probe, routing logic) | `python3 -m unittest discover -s tests -p 'test_*.py'` | ✔ | |
| Processor | `build/processor-test` (built by `make check`) | ✔ | |
| Console, 58 checks against a scripted backend | `bash tests/console-session.sh` | ✔ | |
| Install and uninstall | `bash tests/install-check.sh` | ✔ | |
| Routing on a private PipeWire | `bash tests/routing-session.sh` | ✔ | |
| Studio live vs offline (real LV2) | `bash tests/studio-session.sh` | | ✔ |
| Physical: unplug, suspend, Bluetooth, latency | Plan rows S01.04, S03, S06.10 | | ✔ |

**Fixtures:** `make fixtures` writes 32-bit float stereo WAVs at 44.1 and 48 kHz: silence, a −6 dBFS impulse, 1 kHz steps from −60 to −3 dBFS, the ten EQ centres at −20 dBFS, and a channel-identity signal. All are checksum-locked. **Offline reference:** `build/sonix-render IN.wav OUT.wav [@FRAME:]CONTROL=VALUE…` runs the exact engine block by block. **Reference rig:** CachyOS with Audio-Technica ATH-M50x headphones and a Behringer U-PHORIA UMC22 interface. Its output-to-input loopback gives latency, response and THD measurements.

### Red team

Try to break the edges:
- **Importers:** fuzz preset JSON (NaN, ±inf, huge exponents, deep nesting, future versions). Fuzz WAV impulse responses and AutoEQ text when they land.
- **Graph:** try to make SoniX.Pro link a capture node, create a feedback loop, or leave a default sink behind. Kill it at each start-up checkpoint (`filter`, `linked`, `default`).
- **Controls:** drive every parameter to its limits and beyond through `sonix-render`.
- **Privacy:** confirm that exports and diagnostics never contain `$HOME`, hostnames, device serials or app titles.

The threat model and planned controls are in [ARCHITECTURE.md §8](docs/ARCHITECTURE.md#8-security-and-privacy-model).

### Blue team

- No daemon, no network, no root, no system config changes. Everything lives in one user process and the XDG directories above.
- Signals: the status line (ACTIVE / WAITING / BYPASSED / OFFLINE, device, format), the planned diagnostics export (S08.05) with timing and xrun counters, and `route.json` while a route holds the default.
- Recovery: launching again runs `recover()`, which restores the previous default if a dead SoniX.Pro route still held it.

### R&D

- **Method and sources:** [feature research](docs/research/FEATURE-RESEARCH.md). It covers BS.1770 and EBU R 128 loudness, RBJ filters, bs2b crossfeed, Farina sweeps, partitioned convolution, psychoacoustic bass and STOI. Each idea lists its references, split into sources *read and checked* and papers *cited from background*.
- **Open investigations:** virtual speakers with HRTFs (R37, using KEMAR or SADIE II data), spectral-balance assist (R39), and sink dither (R35). PipeWire already offers `shaped5` and `wannamaker3`.
- **Licensing guardrails:** permissive code only (KissFFT, FFTConvolver, libbs2b, libebur128 for tests), and data with attribution (OPRA CC BY-SA, KEMAR, SADIE II Apache-2.0).

## ✦ Repository map

```text
SoniX.Pro/
├── native/            C/C++ engine: processor.cpp (LV2 DSP), session.c (PipeWire host), metadata.py (LV2 ports)
├── sonix/             Python app: studio.py · widgets.py · theme.py (console), session.py (routing),
│                      profiles.py (presets), meter.py, response.py, probe.py, audio.py + __main__.py (CLI)
├── tests/             unit tests, processor_test.cpp, render.cpp (offline engine), *-session.sh suites, fixtures
├── data/icons/        symbolic SVG icon set
├── desktop/           launcher script, .desktop file, app icon
├── packaging/arch/    PKGBUILD
└── docs/              PRD · plan · architecture · state · research · design · audit · images
```

## ✦ Documentation map

| Question | Document |
|---|---|
| Where are we right now? | [STATE.md](docs/STATE.md): status, rig evidence, open checks, decisions, timestamped log |
| What must the product do? | [PRD.md](docs/PRD.md): R01–R44 and acceptance |
| In what order and which commits? | [DEVELOPMENT-PLAN.md](docs/DEVELOPMENT-PLAN.md): sprints, rows, gates, build order |
| How is it built and how do I add a feature? | [ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| What does the window look like and why? | [STUDIO-CONSOLE.md](docs/design/STUDIO-CONSOLE.md) |
| Why this algorithm, and what are the sources? | [FEATURE-RESEARCH.md](docs/research/FEATURE-RESEARCH.md) |
| What did we learn from FxSound? | [CODEBASE-AUDIT.md](docs/CODEBASE-AUDIT.md) · [issue inventory](docs/audit/FXSOUND-ISSUES.md) |
| How do I contribute? | [CONTRIBUTING.md](CONTRIBUTING.md) · [AGENTS.md](AGENTS.md) |

## ✦ Licence and contact

SoniX.Pro is original work under the [MIT licence](LICENSE). It contains no FxSound code, presets or assets.

### Brand

<img src="docs/images/logo-sheet.svg" alt="SoniX.Pro brand sheet: graphite tile with the ice-blue resonance mark, wordmark and colours" width="720">

| Asset | Use |
|---|---|
| [logo-mark.svg](docs/images/logo-mark.svg) | App icon and avatar; the same file ships as [desktop/tech.ttox.SoniXPro.svg](desktop/tech.ttox.SoniXPro.svg) |
| [logo-lockup-dark.svg](docs/images/logo-lockup-dark.svg) · [logo-lockup-light.svg](docs/images/logo-lockup-light.svg) | Mark with wordmark, for dark and light backgrounds |
| [logo-sheet.svg](docs/images/logo-sheet.svg) | Brand sheet with the colours |

Colours are Graphite `#101214` and Ice blue `#62D6EE`. The mark is exactly symmetric on both axes: one half is drawn and the rest is mirrored. The wordmark is outlined from Plus Jakarta Sans ExtraBold (SIL Open Font Licence 1.1), so no font is needed to display it.

<div align="center">

**[TTox.Tech](https://www.ttox.tech)** · contact@ttox.tech

</div>
