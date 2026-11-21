# SoniX.Pro | Architecture and implementation guide

**v1.0 · 21 November 2026** · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This is the engineering reference. It says how SoniX.Pro is built today, which rules the code follows, and exactly how each approved requirement (R15–R44) plugs into it. The [PRD](PRD.md) says *what* each feature must do. The [plan](DEVELOPMENT-PLAN.md) says *when* and in which commit. The [research](research/FEATURE-RESEARCH.md) says *why this method* and lists the sources. [STATE.md](STATE.md) says *where we are*.

## 1. System at a glance

```mermaid
flowchart LR
    subgraph Apps["Playing apps"]
        B[Browser]:::app
        P[Player]:::app
        G[Game]:::app
    end
    subgraph Proc["SoniX.Pro process (one user process, no root)"]
        UI["GTK 4 console<br/>sonix/studio.py · widgets.py · theme.py"]
        S["Route owner<br/>sonix/session.py"]
        PR["Presets and bindings<br/>sonix/profiles.py"]
        M["Meters<br/>sonix/meter.py"]
        C["session.so (C)<br/>pw_context + filter-chain"]
        L["stereo.so LV2 (C++)<br/>native/processor.cpp"]
    end
    subgraph PW["PipeWire session"]
        SINK["SoniX.Pro sink<br/>(session default)"]
        OUT["Processed output<br/>node.autoconnect=false"]
        DEV["Chosen device<br/>speakers · USB · BT · HDMI"]
        WP[WirePlumber]
    end
    B & P & G --> SINK --> L --> OUT -->|"FL→FL, FR→FR links"| DEV
    UI --> S --> C --> L
    UI --> PR
    L -. "atomics: peaks, reduction" .-> M --> UI
    S -->|"pw-dump · pw-link · pactl"| PW
    classDef app fill:#1b2228,stroke:#62D6EE,color:#e6edf3
```

**The key idea.** SoniX.Pro does not install a system plugin or change PipeWire's configuration. The app itself loads PipeWire's `filter-chain` module **inside its own process** (`native/session.c`). That module hosts the SoniX.Pro LV2 processor. The sink exists only while the app runs, so a crash or a kill removes it, and `recover()` cleans up any stale default on the next launch. The route therefore stays owned and recoverable (R04).

## 2. Components

| Layer | File | Language | Responsibility | Real-time? |
|---|---|---|---|---|
| DSP engine | `native/processor.cpp` | C++17 | Ten peaking EQ bands plus bass and clarity tone filters, width, ambience, drive, master, look-ahead limiter, dry bypass crossfade, peak and reduction telemetry | **Yes**, audio thread |
| LV2 metadata | `native/metadata.py` | Python | Generates `manifest.ttl` and `stereo.ttl` port declarations from `profiles.LIMITS` | Build time |
| Session host | `native/session.c` | C | `pw_thread_loop` + `pw_context`, loads `libpipewire-module-filter-chain` with the graph JSON | Owns the PipeWire loop |
| Route owner | `sonix/session.py` | Python | Builds the graph, links FL/FR to the chosen device, takes and restores the default sink, follow/pin, reconcile, recover | No |
| Console | `sonix/studio.py`, `widgets.py`, `theme.py` | Python + GTK 4 | Sound and Routing scenes, faders, knobs, curve, meters, dialogs, shortcuts, theming | No (main loop) |
| Presets | `sonix/profiles.py` | Python | Schema (format 2), validation, atomic writes, import/export, per-output bindings, v1 upgrade | No |
| Curve maths | `sonix/response.py` | Python | Same RBJ peaking formula as the engine, so the drawn curve is the applied curve | No |
| Meters | `sonix/meter.py` | Python | Reads engine atomics through ctypes; meter ballistics (1.5 s hold, 20 dB/s release) | No |
| Probe | `sonix/probe.py` | Python | Detects PipeWire, PulseAudio or nothing; checks LV2 filter support | No |
| CLI | `sonix/__main__.py`, `sonix/audio.py` | Python + FFmpeg | `render`, `live`, `probe`, `studio` | No |
| Offline renderer | `tests/render.cpp` | C++ | Runs `processor.cpp` block by block on WAV files, so live and offline output can be compared | Test |

## 3. Runtime behaviour

### Route lifecycle

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Starting: Power (Ctrl+E)
    Starting --> Active: filter up, FL/FR linked, default taken
    Starting --> Off: any step fails → rollback
    Active --> Bypassed: B
    Bypassed --> Active: B
    Active --> Waiting: pinned device gone
    Waiting --> Active: same device ID returns
    Active --> Offline: audio server lost
    Offline --> Active: Retry / server returns
    Active --> Off: Power or Quit → restore previous default
    Waiting --> Off
    Offline --> Off
```

### Threads and the real-time rules

| Thread | Runs | May | Must never |
|---|---|---|---|
| PipeWire data thread | `Processor::run()` | Read control ports, process the block, write atomics | Allocate, lock, log, touch files, call Python |
| PipeWire loop thread (`session.c`) | Graph and node events | Create and destroy the filter | Block on the UI |
| GTK main thread | UI, timers, dialogs | Read atomics, set controls through the graph | Do slow I/O (it uses `Studio.job()` workers) |
| Worker threads (`Studio.job`) | `pw-dump`, `pactl`, preset I/O, device discovery | Block for up to the 4 s command timeout | Touch widgets directly |

Rules every new stage follows:
1. **Bounded work per sample.** No allocation or locks in `run()`. Buffers are sized in the constructor for the worst case.
2. **Smoothed parameters.** Every control glides with the 10 ms one-pole (`Glide`). Filters retune every `Retune` samples, so a fader sweep never steps (S04.04).
3. **Neutral at off.** At its off position a stage is bit-exact or nulls below −90 dB against the chain without it.
4. **Report latency.** A stage that delays the signal adds its frames to the latency ledger (S17.03), and bypass stays time-aligned.
5. **The limiter is last.** Nothing is placed after the final limiter except the dry crossfade.
6. **Flush denormals.** Use the `flush()` helper on feedback paths (it is already used in the ambience delay).

### Telemetry

The plugin runs in the app's own process, so it shares memory with Python. The engine publishes values into `std::atomic<float>` and exports `extern "C"` readers (`sonix_read_peak`, `sonix_read_input_peak`, `sonix_read_reduction_db`, `sonix_latency_frames`). `meter.py` calls them through ctypes. Each read resets the value, so the meters show the peak since the last read. New telemetry (LUFS, correlation, per-stage time, latency) uses the same pattern, gathered into one snapshot struct so a single call reads them all (S17.03).

## 4. Data

| Data | Where | Format | Portable? |
|---|---|---|---|
| User presets | `$XDG_CONFIG_HOME/sonix-pro/presets/NAME.json` | `sonix-pro-preset` v2: `master_db`, `effects{}`, `bands[{frequency_hz, gain_db, q}]` | Yes (export strips local data) |
| Output bindings | `$XDG_CONFIG_HOME/sonix-pro/outputs.json` | Device name → preset | No (local) |
| Route record | `$XDG_STATE_HOME/sonix-pro/route.json` (`session.state_file()`) | Owned sink and previous default, for crash recovery | No |
| Factory presets | `profiles.FACTORY` | In code: Flat, Warm, Speech, Cinema | Yes |
| Test fixtures | `build/fixtures/*.wav` from `tests/fixtures.py` | 32-bit float stereo at 44.1 and 48 kHz, checked by `tests/fixtures.sha256` | Generated |

**Writes are atomic.** `write_atomically()` writes a temporary file, syncs it and renames it over the old one. A failed save leaves the old file and the user's edits in place (R08).

## 5. Verification architecture

```mermaid
flowchart TB
    subgraph Cloud["Cloud and CI (Ubuntu 24.04, PipeWire 1.0.5)"]
        U["Unit tests<br/>tests/test_*.py"]
        PT["processor-test<br/>tests/processor_test.cpp"]
        CS["console-session.sh<br/>58 checks, scripted backend, Broadway"]
        RS["routing-session.sh<br/>private PipeWire, builtin copy filter"]
        IC[install-check.sh]
    end
    subgraph Rig["Reference rig (CachyOS, PipeWire 1.6.x)"]
        SS["studio-session.sh<br/>live vs offline, real LV2"]
        HW["Physical rows<br/>unplug, suspend, BT"]
        LB["Loopback measurements<br/>UMC22 out → in"]
        LS["Listening<br/>ATH-M50x, level-matched"]
    end
    F["Fixtures<br/>make fixtures"] --> U & PT & SS
    R["sonix-render<br/>offline reference"] --> SS
```

`make check` runs everything that can run on the machine. The cloud image cannot load LV2 into filter-chain, so `studio-session.sh` and every physical row run on the reference rig. STATE.md records which environment proved each row.

**Reference rig (from 21 November 2026).** CachyOS, Audio-Technica ATH-M50x headphones and a Behringer U-PHORIA UMC22 interface. The UMC22 is specified by its maker as a 16-bit, 48 kHz device. That is unverified here, and `pw-dump` on the rig must confirm the format. A 16-bit sink makes the R35 dither study meaningful on this rig. A cable from the UMC22 output to its input gives an electrical loopback for latency (S01.04), response and THD tests. The M50x is the listening reference and a correction target for S15 (AutoEQ and OPRA).

## 6. How the engine grows (Phase G foundations)

Today, adding a control means editing three hand-kept lists: `profiles.LIMITS` (Python), the port `enum` in `processor.cpp`, and the `controls` list in `tests/render.cpp`. R25–R44 add about 80 parameters, so these lists must become one.

### 6.1 One parameter registry (first commit of S17)

```text
native/params.json            ← single source of truth: key, stage, min, max, default, unit, smoothing
  ├─ native/metadata.py       → build/lv2/sonix.lv2/stereo.ttl   (LV2 ports, as today)
  ├─ native/gen_params.py     → build/params.h                   (C++ enum + limits table)
  └─ sonix/params.py          → LIMITS, FLAT, EFFECTS            (Python, replaces the literals in profiles.py)
```

`tests/render.cpp` and `processor.cpp` include `build/params.h`. A test checks that the three outputs agree. The preset schema stays keyed by name, so adding a parameter never shifts another one's meaning (codebase audit finding A5).

### 6.2 Stage model

```cpp
// native/dsp/stage.hpp — every processing stage implements this.
struct Stage {
    virtual ~Stage() = default;
    virtual void prepare(double rate, unsigned max_block) = 0;  // allocate here, never in process()
    virtual void set(const Params &p) = 0;                       // read smoothed targets for this block
    virtual void process(double *l, double *r, unsigned n) = 0;  // in place, bounded time
    virtual unsigned latency() const { return 0; }              // frames, for the latency ledger
    virtual bool neutral() const = 0;                            // true when off: the chain may skip it
};
```

`Processor` keeps a fixed array of stages, built in `create()` in the canonical order below, and skips a stage while `neutral()` is true. It moves from per-sample `float` ports to per-block `double` buffers. The existing EQ, width, ambience, drive and limiter become the first stages, with identical output: the gate is a bit-exact or −120 dB null against the current `processor.cpp` on every fixture.

**Canonical chain order (target).**

```mermaid
flowchart TB
    subgraph A["Tone and dynamics"]
        direction LR
        IN([in]) --> PRE[Preamp] --> COR["Correction layer<br/>AutoEQ · parametric · IR<br/>R20 R41 R34"] --> EQ["Graphic EQ<br/>biquad or linear-phase<br/>R06 R25"] --> DEQ["Dynamic EQ<br/>R26"] --> MB["Multiband + de-esser<br/>R27 R31"] --> TONE["Bass · clarity harmonics<br/>R29 R30"]
    end
    subgraph B["Image, level and output"]
        direction LR
        IMG["Width + centred bass<br/>crossfeed · virtual speakers<br/>R32 R33 R37"] --> AMB[Ambience] --> SAT["Soft clip<br/>R36"] --> LOUD["Loudness target<br/>+ level guard<br/>R28 R43"] --> MASTER[Master] --> LIM["True-peak limiter<br/>R17"] --> MIX{"Dry/wet<br/>bypass"} --> OUT([out])
    end
    A --> B
```

### 6.3 Shared building blocks (`native/dsp/`)

| File | Contents | Used by | Sprint |
|---|---|---|---|
| `biquad.hpp` | RBJ peak, shelves, pass filters and notch; TDF-II; per-channel state | EQ, R26, R29–R33, R41 | S17 (move existing `Peak`) |
| `oversampler.hpp` | Polyphase half-band 2×/4×/8× up and down, with a fixed reported latency | R17, R29, R30, R36 | S14.02 (detector), S17.01 |
| `fft.hpp` | Wrapper over the chosen permissive FFT (KissFFT, BSD-3, or PFFFT after its licence is confirmed) | R25, R34, R37, R42 | S17.02 |
| `convolver.hpp` | Uniformly partitioned overlap-save, with a non-uniform tail later; crossfaded swaps | R25, R34, R37 | S17.02 |
| `detector.hpp` | Peak, RMS and K-weighted envelopes with attack and release in ms | R18, R26, R27, R28, R31, R43 | S19.01 (K-weighting in S14.03) |
| `crossover.hpp` | Linkwitz-Riley 4th order with all-pass alignment | R27, R32 | S19.02 |
| `loudness.hpp` | BS.1770 momentary (400 ms), short-term (3 s) and integrated measurement with gating | R18, R28, R43, S07.04 | S14.03 |
| `smoother.hpp` | The 10 ms one-pole glide and the retune cadence (today inline) | All | S17 |

### 6.4 Variable-size data off the audio thread

Some features need data that cannot travel through float control ports: AutoEQ filter lists, linear-phase FIR kernels, impulse responses and HRIRs. The plugin shares the process with Python, so SoniX.Pro uses the same in-process C API pattern as the telemetry:

```c
// exported by stereo.so, called from Python through ctypes (never from the audio thread)
int sonix_load_kernel(unsigned slot, const float *left, const float *right, unsigned frames, double rate);
int sonix_load_filters(unsigned slot, const struct sonix_filter *filters, unsigned count);
```

The engine keeps three buffers per slot. The loader builds into a free buffer on the calling (worker) thread, then publishes it with an atomic index swap. The audio thread picks up the new buffer at the next block and crossfades over 20 ms. It never waits and never frees memory; the loader reclaims old buffers. FIR design for R25 and resampling of impulse responses run in the same worker, in C++, through `sonix_design_fir()`.

*Alternative considered.* PipeWire's filter-chain has builtin `convolver`, `sofa` and `ebur128` nodes ([docs](https://docs.pipewire.org/page_module_filter_chain.html)). Using them would save code, but `sonix-render` could no longer reproduce the live chain offline, and the S04.08 live-versus-offline gate would weaken. Keep them as a fallback for the R37 spike only.

### 6.5 Preset format 3 (S17.04)

```json
{
  "format": "sonix-pro-preset", "version": 3, "name": "Late film",
  "master_db": -2.0,
  "layers": { "device": "hd600-opra", "listening": "user" },
  "stages": [
    { "type": "eq.graphic", "bands": [{ "frequency_hz": 31, "gain_db": 2.0, "q": 1.35 }] },
    { "type": "dynamics.multiband", "bands": 4, "crossovers_hz": [120, 1000, 6000], "...": "..." },
    { "type": "loudness.target", "lufs": -18, "max_boost_db": 6 }
  ]
}
```

Format 2 files upgrade on load to the same rendered response (S06.07 rule), and the original is kept as `NAME.json.v2`. Unknown stage types are rejected with a message, and the active preset is preserved.

## 7. Implementation guide for each approved requirement

Each row names the files to touch, the engine change, the UI module (placed per the [studio design](design/STUDIO-CONSOLE.md)) and the test that proves it. "Engine" files are under `native/dsp/` unless a path is given. Gates and commit subjects are in the plan. The method detail is in the research note, under the idea number in brackets.

| Req | Sprint | Engine (C++) | Python and UI | Proof (tests) |
|---|---|---|---|---|
| R15 Background mode | S13.01 | None | `studio.py` close handler keeps the window object, hides it and keeps `Session` alive; Preferences toggle | `console_flow.py`: close with the option on keeps the route; off behaves as Quit |
| R16 Restore on launch | S13.02–03 | None | `profiles.py` session file (enabled, policy, target, preset); XDG autostart `.desktop` | Routing session: relaunch restores the route; a missing pinned device enters Waiting |
| R17 True-peak limiter | S14.01–02 | `oversampler.hpp` 4× detector feeding the existing `Limiter`; dBTP ceiling parameter; boost cap sums preamp, EQ and effect gain | Output module: ceiling and headroom readout | `processor_test.cpp`: Tech 3341 true-peak signals and inter-sample fixtures at or below ceiling +0.1 dB with 8× verification |
| R18 LUFS meter | S14.03–04 | `loudness.hpp`; atomics for M, S and I | Output module: LUFS readout and reset | Tech 3341 signals within ±0.1 LU (offline cross-check with libebur128, MIT) |
| R19 Layered presets | S15.01–02 | None (layers resolve to one parameter set) | `profiles.py` format 3 `layers`; preset chip in the header | Device switch changes only the device layer; export strips it |
| R20 AutoEQ + OPRA | S15.03–05 | `sonix_load_filters()` into the correction stage | Parser for `ParametricEQ.txt`; OPRA data as a separate CC BY-SA file in `data/opra/`; picker with attribution | Known profile within ±0.25 dB per channel; bad lines reported with line numbers |
| R21 BT codec | S16.01 | None | `session.py` reads `api.bluez5.codec` and the profile from `pw-dump`; status line | Fixture `pw-dump` JSON for A2DP and HSP/HFP; warning raised and cleared |
| R22 Tray | S13.04 | None | StatusNotifierItem over D-Bus (Gio); mirrors window actions | With and without a tray host (console session) |
| R23 Hotkeys | S16.02 | None | `org.freedesktop.portal.GlobalShortcuts` through Gio D-Bus | Portal mock in tests; explains when unavailable |
| R24 Measurement cards | S16.03, S23.04 | Telemetry snapshot | Card export (PNG + JSON) with privacy exclusions | Card values match the fixture run; excluded fields absent |
| R25 Linear-phase music mode | S22.05 | FIR design in a worker plus `convolver.hpp`; latency reported | EQ module mode switch with a latency label | ±0.1 dB versus biquads; constant group delay; click-free switch |
| R26 Dynamic EQ | S19.04 | `detector.hpp` per band; gain modulation of biquads every 16–32 samples | Per-band "dynamic" toggle in the parametric view | Static curve within ±0.5 dB; null when below threshold |
| R27 Multiband | S19.02 | `crossover.hpp` + `detector.hpp` gain computer (soft knee) | Character module "Advanced" disclosure | Null below threshold within −80 dB; static curves within ±0.5 dB |
| R28 Loudness target | S18.01–02 | `loudness.hpp` short-term → slow gain with silence gate; frozen during A/B | Output module toggle and correction readout | Fixture playlist within ±1 LU of target; A/B still matched |
| R29 Harmonic bass | S20.01 | Band-pass → oversampled shaper → band-pass mix | Bass knob mode | Harmonics within ±1 dB; null at zero |
| R30 Harmonic clarity | S20.02 | High-pass → oversampled shaper → high-pass mix | Clarity knob mode | THD+N ceiling; aliasing below −90 dBFS |
| R31 De-esser | S19.03 | Split-band gain from a relative sibilance detector | Advanced disclosure | Sibilant drop ±1 dB; other segments < 0.5 dB |
| R32 Width + centred bass | S21.01–02 | LR4 at 120 Hz; side scaling above it; correlation atomic | Width knob; correlation meter | Null at width 1; side ≤ −60 dB below the crossover |
| R33 Crossfeed | S21.03–04 | bs2b-style filters and delay | Routing scene: headphones tag per output | Delay, corner and level from a left-only impulse |
| R34 Convolution | S23.01–02 | `sonix_load_kernel()` + `convolver.hpp` | Correction module: load WAV, preview gain and preamp | Unit IR null; reference IR within −100 dB; 30-minute run |
| R35 Dither report | S24.01 | Optional TPDF/shaped stage, only if needed | Status shows sink format and `dither.method` | Per-distro record; 16-bit tone test if added |
| R36 Soft clip | S20.03 | Oversampled tanh or cubic with mix | Advanced disclosure | Null at drive 0; aliasing test |
| R37 Virtual speakers (investigation) | S21.05 | HRIR convolution (four short FIRs) | Hidden until a build decision | ILD/ITD check; listening panel |
| R38 Speech and Night | S19.05 | None (presets over R27, R28, R30, R31) | Factory presets with stable IDs | STOI and LRA gates |
| R39 Balance assist (investigation) | S24 | Long-term spectrum from the analyser | Suggestion banner, never applied automatically | Deterministic suggestion; no network |
| R40 Library, first run, AUR | S24.02–06 | None | Fuzzed validator, opt-in index, first-run sheet, AUR package | 10,000-file fuzz; network-namespace test |
| R41 Parametric editor | S22.01–02 | `biquad.hpp` all types; up to 16 bands through `sonix_load_filters()` | Curve gains draggable nodes and Q handles | Per-type response within ±0.25 dB; keyboard-only flow |
| R42 Analyser + scope | S22.03–04 | Lock-free ring buffer copy | FFT and drawing on the UI thread, off when hidden | Tone and pink-noise accuracy; zero cost when hidden |
| R43 Level guard | S18.03 | Surge detector + loudness ceiling before the limiter | Routing scene: per-output ceiling | Surge held within 50 ms; endpoint volume unchanged |
| R44 Latency and load | S17.03, S17.05 | Per-stage timing and latency ledger; node latency property | Status line and detail panel | Loopback within 1 frame; `pw-top` within ±10 % |

## 8. Security and privacy model

SoniX.Pro is a desktop app with no network service, no root helper and no system-wide install requirement. Its attack surface is small and mostly about **files a user imports** and **the audio graph it touches**.

| Surface | Threat | Control today | Control planned |
|---|---|---|---|
| Preset import (`profiles.import_preset`) | Malformed or hostile JSON: huge numbers, NaN, deep nesting, unknown versions | Strict schema, finite-range checks, rejects future versions, atomic write | S24.02 fuzz corpus (10,000 files) |
| AutoEQ text, WAV impulse responses, OPRA data | Parser bugs, oversized files, sample-rate tricks | Not yet implemented | Size and length caps, line-numbered rejects, parsing in Python before handing data to C++ |
| Audio graph | Feedback loops, capturing other apps, wrong-speaker leaks | Owns only its own nodes; links checked FL→FL and FR→FR; never links capture | Unchanged; R13 per-app paths keep capture untouched |
| Processes | Privilege escalation | Runs as the user; installs to `~/.local` by default | Flatpak spike (S24.05) for sandboxing |
| Local data | Leaking device names, paths or app titles | Export strips local data; diagnostics exclude private fields (S08.05) | Measurement cards and library uploads use the same exclusion test |
| Network | Supply chain, tracking | No network calls at all | Library is opt-in; network-namespace test proves no calls before opt-in |
| Microphone | Unwanted capture | Never opened | Measurement mode (S23.03) opens it only on an explicit action and releases it on close |
| Build | Dependency tampering | System packages only; `git archive` source tarball | Pinned checksums in the PKGBUILD for release tarballs |

**Red-team checklist.** Fuzz every importer. Kill the process at each `checkpoint()` step and verify the route returns. Try to make SoniX.Pro link to a capture node. Feed 0 Hz, Nyquist, ±inf and NaN into every control through `sonix-render`. Verify that no exported file holds `$HOME`, host or device serial strings.

**Blue-team signals.** The status line and diagnostics export carry the route state, backend, format, latency and xrun counts. A route left behind after a crash is detected and cleaned by `recover()` on the next launch.

## 9. Build, packaging and release

| Target | Command | Output |
|---|---|---|
| Build | `make` | `build/session.so`, `build/lv2/sonix.lv2/{stereo.so,*.ttl}` |
| Run | `make run` | Studio from the tree |
| Test | `make check` | Unit, processor, console, install, routing and studio sessions |
| Fixtures | `make fixtures` | `build/fixtures/*.wav`, checked against `tests/fixtures.sha256` |
| Install | `make install` / `make uninstall` | `~/.local` launcher, icon and app files |
| Arch package | `make arch` | `packaging/arch/sonix-pro-*.pkg.tar.zst` |
| Source tarball | `make dist` | `build/sonix-pro-VERSION.tar.gz` from `git archive` |
| Debian package | S09.01 | Planned |
| Flatpak | S24.05 | Spike |

**CI gap.** The repository has no hosted CI yet. A workflow that runs the cloud-capable part of `make check` (unit, processor, console, install and routing) on every PR would stop regressions before review. Proposed as a small process change; it is not yet in the plan.

**TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
