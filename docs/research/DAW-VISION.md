# SoniX.Pro | DAW vision research

**v0.1 · 21 November 2026 · PROPOSAL, not approved** · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This note answers one question from the owner: *can SoniX.Pro grow into a free, open-source DAW that runs in the browser and matches or beats Ableton Live, Bitwig Studio, FL Studio, Cubase and Mixcraft?* It is research and a proposal only. It changes nothing in the approved build order (S06.10 → S07 → … → S10 Linux v1 → S11 → … → S24). Nothing here is built until the owner approves it **after Linux v1 ships**.

Source marks: **[F]** = fetched and read on 21 Nov 2026 (licence files, READMEs, browser-compatibility data). **[R]** = recalled from background knowledge, not re-checked today; treat numbers marked [R] as approximate and re-verify before any decision depends on them.

---

## 0. Verdict in one page

| Question | Honest answer |
|---|---|
| Can a browser DAW be good enough to make commercial music? | **Yes for composing, beat-making, editing and mixing in the box. No for low-latency tracking with pro interfaces.** Browsers have no ASIO/Core Audio/JACK device control, no buffer-size choice, no multichannel interface I/O on most setups, and the audio thread can be starved by the tab. Mixing and producing with samples and synths works; recording a drummer through an 8-input interface at 3 ms does not. |
| Can a small team match Ableton/Bitwig/FL feature-for-feature? | **No, not in any planning horizon.** Those products have 20+ years and teams of 50–200+ engineers and sound designers. Feature parity is the wrong goal. |
| Is there already an open-source browser DAW? | **Yes: openDAW** (André Michelle) is AGPL-3.0, dual-licensed commercially, has ~35 stock devices and already hosts **WebCLAP** plugins [F, ref 1]. Audiotool, BandLab and Soundtrap are free/freemium browser DAWs (closed) [R]. Being "the free browser DAW" is not unique any more. |
| So what can SoniX.Pro be *best* at? | **Measured sound quality and a learnable workflow.** SoniX already has a tested, MIT-licensed C++ DSP engine with null tests, live-vs-offline parity and a latency ledger. No browser DAW publishes objective quality gates. "The DAW whose every stock effect is measured, documented and bit-identical offline and online, and that teaches you while you work" is a position nobody holds. |
| Browser-only or native? | **Hybrid.** One C++ engine, two hosts: a native Linux/desktop app (low latency, real interfaces, LV2/CLAP) and the same engine compiled to WebAssembly for the browser (zero install, sharing, learning, collaboration). Browser-only throws away the thing pros need most (latency, I/O, plugins). |
| What is a realistic first DAW release? | A focused **"produce and finish a track"** MVP: arrange + MIDI piano roll + drum sampler + one synth + audio tracks with warping + the SoniX mixer/master chain + stem/LUFS export. Roughly **2 engineers × 18–24 months after Linux v1** for something people would actually use. See §7. |
| What must not happen? | The DAW must not start before Linux v1 (S10) passes, must not copy AGPL code (FxSound, openDAW, Matchering) into the MIT engine, and must not promise to open .als/.flp/.cpr project files. |

**Recommendation:** approve a *research track*, not a product. After Linux v1, run three short spikes (WASM engine in AudioWorklet, WebCLAP hosting, timeline prototype). If they pass the gates in §7.4, start the MVP. If not, keep SoniX.Pro as the best Linux audio studio and offer the engine as an MIT WebCLAP/WAM effect pack that other DAWs (including openDAW) can host. That fallback still delivers "free studio-grade tools for producers".

---

## 1. The DAW landscape

### 1.1 Who is strongest where

Prices are list prices for the top edition, USD, approximate [R, refs 20–24]. "Love" and "hate" summarise long-running user consensus in forums and reviews [R].

| DAW | Top edition, price | Strongest at | Users love | Users hate |
|---|---|---|---|---|
| **Ableton Live 12 Suite** | ~$749 | Session view clip launching, warping, live performance, Max for Live | Speed from idea to loop; warp; stock devices are musical; Push integration | Arrangement editing and comping lag rivals; no PDC-aware routing tricks; price of Suite; Windows-only GUI scaling issues historically |
| **Bitwig Studio** | ~$399 (+ upgrade plan) | Modulation everywhere, The Grid modular, hybrid tracks, Linux native, CLAP first | Modulators on any parameter; sandboxed plugins; Linux support | Smaller user base and tutorials; upgrade-plan model; heavy CPU on Grid patches |
| **FL Studio Producer/All Plugins** | ~$499 (All Plugins) | Pattern + playlist workflow, best-in-class piano roll, step sequencer, beat-making | Lifetime free updates; piano roll; fast for hip-hop/EDM beats | Mixer routing confuses beginners; audio recording/comping weaker; cluttered windows |
| **Cubase Pro** | ~$579 | MIDI editing depth, scoring, comping, VariAudio pitch editing, mixing console | Rock-solid MIDI and audio editing; expression maps; mature mixing | Steep learning curve; dongle/licence history; dense UI |
| **Logic Pro** | $199 (macOS only) | Value, huge content library, Drummer, Flex Time/Pitch | Price-to-content ratio; stock plugins; Apple Silicon performance | macOS only; Apple controls the roadmap |
| **Mixcraft Pro Studio** | ~$149 (Windows) | Approachability, loop library, video | Easy for beginners; cheap | Dated UI; weaker pro features; Windows only |
| **Reaper** | $60 / $225 | Customisation, routing, efficiency, scripting | Tiny, fast, any routing; fair licence | Bare defaults; needs setup to be pleasant; few stock instruments |
| **Ardour** | Free (GPL-2.0, paid binaries) [F ref 11] | Linux-native recording/mixing, JACK/PipeWire | Real open source; tape-style tracking | MIDI and beat-making behind; UX dense |
| **LMMS** | Free (GPL-2.0) [F ref 12] | Free beat-making | Free, FL-like | No audio recording maturity; dated |
| **openDAW** | Free (AGPL-3.0 + commercial) [F ref 1] | Browser, education, privacy, WebCLAP hosting | No sign-up/tracking; stock devices; runs anywhere | Young; browser latency limits; AGPL limits embedding |
| **BandLab / Soundtrap / Audiotool** | Free / freemium | Browser collaboration and social sharing | Zero install; collaborate; mobile | Account required; limited depth; closed source; vendor lock-in [R] |

### 1.2 Feature matrix (what "production grade" means)

✓ strong · ◐ present but limited · ✗ absent. [R] unless noted.

| Area | Live | Bitwig | FL | Cubase | Logic | Reaper | openDAW | Minimum for SoniX DAW MVP |
|---|---|---|---|---|---|---|---|---|
| Linear arrangement | ✓ | ✓ | ✓ (playlist) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Clip launching / scenes | ✓ | ✓ | ◐ (performance mode) | ◐ | ✓ (Live Loops) | ✗ | ◐ | later (v2) |
| Piano roll, MIDI tools (scale, chord, strum, quantise, humanise) | ✓ | ✓ | ✓✓ | ✓✓ | ✓ | ✓ | ◐ | ✓ |
| MPE / note expressions | ✓ | ✓✓ | ◐ | ✓ | ✓ | ✓ | ◐ | later |
| Audio warping / time-stretch | ✓✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ | ✓ (one good algorithm) |
| Comping and take lanes | ✓ | ✓ | ◐ | ✓✓ | ✓✓ | ✓ | ✗ | later |
| Pitch editing (VariAudio/Melodyne-like) | ✗ | ✗ | ✓ (Newtone) | ✓ | ✓ | ✗ | ◐ (Autotune device) | later |
| Mixer, sends, buses, sidechain, PDC | ✓ | ✓ | ✓ | ✓✓ | ✓ | ✓✓ | ✓ | ✓ (PDC mandatory) |
| Automation + modulation | ✓ | ✓✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ automation, ◐ modulators |
| Stock synths | ✓ | ✓ | ✓✓ | ✓ | ✓✓ | ◐ | ✓ | 1 subtractive/wavetable |
| Sampler / drum rack | ✓ | ✓ | ✓ | ✓ | ✓ | ◐ | ✓ | ✓ |
| Stock effects (EQ, comp, reverb, delay, sat, limiter) | ✓ | ✓ | ✓ | ✓ | ✓✓ | ✓ | ✓ | ✓ (from the SoniX engine) |
| Plugin formats | VST2/3, AU | VST2/3, CLAP | VST2/3, AU, CLAP | VST3 | AU | VST2/3, AU, CLAP, LV2 | WebCLAP [F] | native: CLAP, LV2; web: WebCLAP, WAM |
| Stem separation | ✓ (Live 12.x) | ✗ | ✓ | ✓ | ✓ | ◐ | ✗ | later (on-device ML) |
| Stems / loudness export | ✓ | ✓ | ✓ | ✓ | ✓ | ✓✓ | ◐ | ✓ with LUFS/true-peak report |
| Collaboration | ◐ (Note/cloud) | ✗ | ◐ | ◐ | ✗ | ✗ | ✓ (Live Rooms) [F] | later (WebRTC) |
| Learnability | ◐ | ◐ | ◐ | ✗ | ✓ | ✗ | ✓ | ✓✓ (this is the differentiator) |

**Gap nobody fills well:** a DAW that (a) is free and open, (b) proves its stock-plugin quality with published measurements, and (c) teaches mixing and arrangement inside the app with real explanations, runs the same project natively on Linux and in a browser. That is where SoniX.Pro can be first.

---

## 2. Browser feasibility

### 2.1 The platform pieces

| Need | Web API | Chrome/Edge | Firefox | Safari | Notes |
|---|---|---|---|---|---|
| Custom DSP on the audio thread | **AudioWorklet** | 66+ | 76+ | 14.1+ | [F ref 30] Standard everywhere. Runs in a real-time-priority thread on most platforms, but it is still a JS/WASM thread inside the browser's audio process. |
| Near-native DSP speed | **WebAssembly + SIMD (128-bit)** | ✓ | ✓ | ✓ | [R] Expect ~60–90 % of native scalar speed; no AVX. |
| Multi-core rendering | **WASM threads + SharedArrayBuffer** | ✓ | ✓ | ✓ | [R] Requires **cross-origin isolation** (COOP/COEP headers), which also blocks un-isolated third-party embeds. The AudioWorklet itself is one thread; extra cores must be fed through lock-free ring buffers from worker threads. |
| Choose output device | `AudioContext.setSinkId` | 110+ | ✗ | ✗ | [F ref 31] Firefox and Safari cannot pick an output inside Web Audio. |
| MIDI controllers | **Web MIDI** | 43+ | 108+ | **✗** | [F ref 32] Safari (macOS and iOS) has no Web MIDI at all. |
| Open a project folder on disk | File System Access `showDirectoryPicker` | 86+ | ✗ | ✗ | [F ref 33] Firefox and Safari must use OPFS (private, origin-scoped storage) plus import/export. |
| Large private storage | **OPFS** | ✓ | ✓ | ✓ | [R] Quota is a share of free disk; browsers may evict unless `navigator.storage.persist()` is granted. |
| Encode MP3/AAC/Opus exports | **WebCodecs AudioEncoder** | 94+ | 130+ | 26+ | [F ref 34] WAV/FLAC can be written in WASM anyway. |
| GPU for spectrograms, waveforms, ML | **WebGPU** | 113+ (Linux only Intel Gen12+ since 144) | partial: Windows/Apple silicon, **no Linux** | 26+ | [F ref 35] Not reliable on Linux browsers yet. UI must work on WebGL2/Canvas. |
| Real-time collaboration | **WebRTC** data channels | ✓ | ✓ | ✓ | [R] Fine for edit operations and preview audio, not for sample-accurate remote jamming. |

### 2.2 Latency and glitches, honestly

| Item | Native (PipeWire/JACK/ASIO/Core Audio) | Browser |
|---|---|---|
| Buffer size chosen by the app | yes, 32–256 frames | **no.** Web Audio renders 128-frame quanta, but the OS output buffer is chosen by the browser [R] |
| Typical round-trip (input → output) | 3–10 ms on a decent interface | **~20–60 ms+** depending on OS and browser; Linux/PulseAudio-compat and Bluetooth worse; measured differences between Chrome and Firefox of tens of ms have been reported [R refs 36, 37] |
| Multichannel interface I/O | full | usually stereo out; multichannel in/out is inconsistent across browsers [R] |
| Exclusive / low-latency driver (ASIO, WASAPI exclusive) | yes | **no** |
| Glitch risk | xruns when overloaded | xruns **plus** GC pauses on the main thread starving MIDI scheduling, tab throttling in background, other tabs, and power-saving modes [R] |
| Offline render (bounce) speed | as fast as CPU allows, multi-core | `OfflineAudioContext` or a custom WASM render loop in workers; faster than real time, multi-core only with SharedArrayBuffer [R] |

**Consequence:** a browser DAW is a **composition, editing and mixing** tool. Recording vocals or guitar works with latency compensation (the DAW shifts the recorded take by the measured round-trip), but live monitoring through effects will feel late. This is acceptable for most bedroom producers and unacceptable for tracking engineers.

### 2.3 Memory ceilings

| Item | Limit | Impact |
|---|---|---|
| WASM 32-bit linear memory | 4 GiB max per module, often less in practice on 32-bit-limited devices | One engine instance can hold ~3 GiB of decoded audio at best [R] |
| WASM Memory64 | shipped in Chrome and Firefox; Safari status unclear [R] | Lifts the 4 GiB cap later; slower pointer ops |
| Tab memory | browser kills tabs under memory pressure; mobile is much stricter | Must stream samples from OPFS/disk instead of loading whole libraries |
| Practical project size | ~40–80 stereo tracks at 48 kHz with streaming; sample libraries must be streamed and cached | A 50 GB orchestral library is not realistic in a browser |

### 2.4 Hybrid versus browser-only

```mermaid
flowchart TB
    subgraph Core["One engine, MIT, C++17 (grows from native/processor.cpp)"]
        G["Audio graph + PDC + automation"]
        D["DSP library: EQ, dynamics, reverb, stretch, synths, sampler"]
        P["Project model (DAWproject-compatible)"]
    end
    subgraph Native["Native host (Linux first)"]
        NA["PipeWire / JACK I/O, any buffer size"]
        NP["CLAP + LV2 plugins"]
        NU["GTK 4 console / later a GPU UI"]
    end
    subgraph Web["Browser host"]
        WA["AudioWorklet + WASM SIMD"]
        WP["WebCLAP + WAM 2.0 plugins"]
        WU["Web UI, OPFS storage, WebRTC sharing"]
    end
    Core --> Native
    Core -->|emscripten| Web
```

| | Browser-only | **Hybrid (recommended)** | Native-only |
|---|---|---|---|
| Install friction | none | none for web, package for pros | package |
| Latency / interfaces | weak | strong on native | strong |
| Plugins | WebCLAP/WAM only | CLAP/LV2 native, WebCLAP/WAM web | CLAP/LV2/VST3 |
| Reuses SoniX work | partly (DSP only) | **fully** (engine, tests, PipeWire know-how) | fully |
| Cost | medium | highest (two hosts) | lowest |
| Differentiation vs openDAW | low | **high** | medium (vs Ardour/Bitwig) |

The extra cost of hybrid is real, but SoniX already has the hard half (C++ real-time engine with tests on Linux). The engine code is plain C++17 with no allocation in `run()`, which compiles to WASM with minimal change.

---

## 3. Plugins in a browser

| Standard | What it is | Licence | Status | Use |
|---|---|---|---|---|
| **WebCLAP (WCLAP)** | CLAP plugins compiled to WASM + WASI, with a bridge for native hosts | CLAP is MIT [F ref 3, 4] | Spec/repo active; **openDAW already hosts WebCLAP**, and Surge's OB-Xf, Odin2, Six Sines and Signalsmith Basics are available as WebCLAP builds there [F ref 1] | **Primary format.** Same plugin source builds native CLAP and WebCLAP. |
| **Web Audio Modules 2.0 (WAM)** | JS/WASM plugin API on top of Web Audio, with GUI and parameter model | MIT [F ref 5] | Academic + community standard (AES 2022 paper) [R ref 6]; community collection of WAMs on npm | Secondary: host WAMs for breadth. |
| VST3 / AU / LV2 binaries | native code | various | **impossible in a browser** (no native code) | Native host only. |
| Faust | DSP language compiling to C++, WASM, WAM, CLAP | compiler GPL; **generated code can be any licence** (GRAME licence exception) [R ref 17] | mature | Fast way to prototype effects for both hosts. |

**Sample libraries and content.** Ship only content we own or that is CC0/CC BY with attribution. Do not bundle sample packs scraped from other DAWs. Freesound content must be filtered by licence per file [R]. SoundFont (SF2) players are fine; the format is open.

---

## 4. Licensing and legal

### 4.1 Engine and app licence

| Option | Lets others… | Lets us use GPL libs (Surge, Vital, Rubber Band, Matchering)? | Risk |
|---|---|---|---|
| **MIT (current SoniX licence)** [F LICENSE] | fork into closed products | **no**, not inside the same binary, unless the binary becomes GPL | a company can wrap the engine and sell it closed |
| GPL-3.0 | fork only as GPL | yes | some companies avoid GPL code; app stores (iOS) are hostile to GPL |
| AGPL-3.0 | as GPL, plus network/SaaS use must publish source | yes | strongest protection; hardest for adoption; **openDAW chose AGPL + paid commercial licence** [F ref 1] |
| MIT core + GPL app | engine reusable by anyone; the DAW app stays open | the *app* can include GPL modules | two licences to explain; contributors need a CLA or DCO for clarity |

**Recommendation:** keep the **engine MIT** (it is already MIT and reuse grows the ecosystem). Decide the DAW *app* licence at the start of the DAW phase. GPL-3.0 for the app is the pragmatic choice if we want Surge/Vital-class instruments inside it. GPL plugins can also stay **separate WebCLAP/CLAP modules** that the MIT host loads at run time, which keeps the host MIT.

### 4.2 Code we must not copy

| Project | Licence | Rule |
|---|---|---|
| FxSound | AGPL-3.0 | reference only (existing decision) |
| openDAW | AGPL-3.0 / commercial [F ref 1] | reference only; collaborate through open standards (WebCLAP, DAWproject), not by copying code |
| Matchering (mastering) | GPL-3.0 [F ref 16] | reference only for the MIT engine |
| Rubber Band | GPL-2.0 or commercial [F ref 9] | do not link into the MIT engine; use Signalsmith Stretch (MIT) [F ref 8] |
| Surge XT, Vital | GPL-3.0 [F refs 13, 14] | host as separate plugins; do not merge into the MIT engine |
| JUCE, Tracktion Engine | AGPL/commercial (JUCE), GPL-3/commercial (Tracktion) [F refs 18, 19] | avoid as a base for an MIT engine |

### 4.3 Files, patents, trademarks

- **Project-file compatibility.** Do **not** promise to open Ableton (.als), FL (.flp), Cubase (.cpr) or Logic projects. Reading undocumented formats for interoperability is often lawful (for example the EU Software Directive allows decompilation for interoperability under conditions), but EULAs, partial fidelity and maintenance cost make it a bad promise [R, needs legal review]. **Support DAWproject** instead: an open exchange format by Bitwig, MIT-licensed, already exported by Bitwig Studio and Studio One [F ref 2]. Also standard MIDI, WAV/FLAC stems, and AAF later.
- **Patents.** Audio codecs: MP3 patents have expired; AAC encoding should go through the browser's WebCodecs or the OS, not a bundled encoder [R]. Time-stretch, pitch correction and stem-separation methods may be patented in places; prefer published, permissively licensed implementations and keep a record of sources.
- **Trademarks.** Never use other DAW names in UI, marketing taglines or presets ("Ableton-style" is risky). Comparisons in docs are fine when factual.
- **ML models.** Demucs and Open-Unmix code are MIT [F refs 15a, 15b], but **check the training-data licence of each weight file** before shipping weights.

---

## 5. Algorithm inventory

"Have" = in the SoniX engine or approved plan today. Testing methods are objective and automatable, in the same style as the existing null tests.

| Family | Algorithms needed | Source plan | Have? | Objective test |
|---|---|---|---|---|
| **EQ** | RBJ biquads, linear-phase FIR, dynamic EQ, match EQ | own (already in engine), R25 linear-phase | yes / planned | magnitude/phase vs analytic within 0.05 dB; null at 0 dB |
| **Dynamics** | compressor (feed-forward, RMS/peak, sidechain), gate, expander, transient shaper, multiband, look-ahead limiter, true-peak limiter | own; limiter done (PR #12) | partly | static curve vs spec; attack/release timing ±5 %; ITU-R BS.1770 true-peak ≤ ceiling |
| **Reverb** | Dattorro/FDN algorithmic, partitioned convolution | own; convolution planned S23 | planned | RT60 vs target; IR null vs offline convolution (−100 dB) |
| **Delay / modulation** | tempo-synced delay, chorus, flanger, phaser, tremolo, auto-pan | own | ambience only | sample-exact delay time; LFO rate accuracy |
| **Saturation** | waveshapers with oversampling, tape, tube models | own; R-series harmonics planned | planned | aliasing below −90 dBFS with 4× OS on a 10 kHz sine |
| **Time-stretch / pitch** | phase-vocoder with transient handling | **Signalsmith Stretch (MIT)** [F ref 8]; Rubber Band only if app becomes GPL | no | ODG/PEAQ-style listening + spectral-flux transient preservation score; round-trip 2× stretch error |
| **Sampler** | multi-sample zones, round robin, ADSR, filters, streaming from disk/OPFS, SF2/SFZ loading | own | no | sample-accurate start; no clicks at loop points (zero-crossing check) |
| **Synths** | subtractive (PolyBLEP oscillators), wavetable, FM, drum synths | own, or host Surge/Vital/Odin2 as WebCLAP | no | alias level, tuning accuracy (±0.1 cent), CPU per voice |
| **Spectral** | STFT analyser, spectrogram, spectral repair/denoise | own + WebGPU when available | analyser planned (S22) | known-tone detection; denoise SNR gain on fixtures |
| **Mastering** | LUFS/true-peak meter, multiband dynamics, stereo width, reference matching | own; R-series loudness planned (S14, S18) | partly | EBU Tech 3341/3342 compliance test vectors |
| **Stem separation** | Demucs / Open-Unmix class models on-device (WASM/WebGPU/ONNX) | MIT code [F], weights need licence check | no | SDR on MUSDB18 test set (research licence only for testing) |
| **MIDI tools** | quantise (strength/swing), humanise, scale lock, chord/arp generators, groove extraction | own | no | deterministic output on fixture MIDI |
| **Auto-mix assist** | gain staging, masking detection, loudness targets | own, rule-based first; ML later | no | before/after LUFS and spectral-overlap metric; never applied without user action |
| **Pitch correction** | YIN/pYIN detection + PSOLA or vocoder correction | own | no | detection error on synthetic glides; formant preservation |

"Hundreds of algorithms" is achievable over years because many are **variants of ~25 core blocks** (filters, envelopes, oscillators, FFT, delay lines, convolution, detectors). Building those blocks once, with tests, is the real work.

---

## 6. UX strategy: beginners and pros in one app

| Principle | How | Learned from |
|---|---|---|
| **Progressive disclosure** | Every device has a simple face (3–4 macro knobs) and an expert face. Same signal path. | Bitwig/Live device racks, Logic's "Show more" |
| **Learn mode** | Hover any control → plain-language explanation + "what this does to your sound" with an A/B audio example. Toggle off for pros. | Live's Info View, but deeper |
| **Guided templates** | "Make a lo-fi beat", "Record a vocal", "Master a track". Each opens a real project with steps pinned in a side panel, not a separate toy mode. | Soundtrap/BandLab onboarding |
| **Measured honesty** | Meters show LUFS, true peak, correlation, and the latency ledger; presets show what they change. | SoniX R-series telemetry |
| **Fast core loops** | Piano roll on par with FL (ghost notes, scale lock, chord stamps, strum); one-key record; loop selection; undo everything. | FL Studio piano roll |
| **One window, two scenes** | Keep the SoniX console grammar: an *Arrange* scene and a *Mix* scene, devices in a bottom strip, no floating-window clutter. | Live, Bitwig |
| **Keyboard first, accessible** | Every action reachable by keyboard and screen reader (Orca), as SoniX already requires. | Reaper actions list |

**Avoid:** FL's floating-window chaos, Cubase's menu depth for basic tasks, subscription or account walls, AI that "makes the song for you" (it removes learning and invites licensing trouble), and toy modes that do not grow into the full app.

---

## 7. Architecture and phased roadmap

### 7.1 How today's SoniX connects

| Today (Linux v1 plan) | Becomes in the DAW |
|---|---|
| `native/processor.cpp` stereo chain with smoothing, latency ledger, denormal flush | the first set of **devices** in the engine's DSP library |
| Live vs offline parity test (`tests/render.cpp`) | the **bounce = playback** guarantee for every device |
| PipeWire session host (`native/session.c`) | the native host's I/O backend |
| Presets format 2 with atomic writes | device presets; project files add the timeline |
| GTK console design system | the visual language for the native DAW UI; the web UI reuses tokens |
| R-series telemetry (LUFS, true peak) | master-bus metering and export reports |

Nothing in S07–S24 needs to change. Two **cheap hygiene rules** would help later and could be adopted now without new rows: keep new DSP stages free of PipeWire/LV2 types inside `run()`, and keep each stage's state in a plain struct. Both already match ARCHITECTURE.md §3.

### 7.2 Phases (all after Linux v1)

```mermaid
gantt
    dateFormat  YYYY-MM
    axisFormat  %Y-%m
    section Linux studio (approved)
    S07-S10 Linux v1         :a1, 2026-12, 6M
    S11-S24 (approved order) :a2, after a1, 9M
    section DAW (PROPOSAL)
    D0 Spikes (3)            :d0, after a1, 2M
    D1 Engine core + WASM    :d1, after d0, 6M
    D2 Producer MVP          :d2, after d1, 9M
    D3 Public beta           :d3, after d2, 6M
```

Dates are illustrative; real start depends on when S10 passes. D0 may run alongside S11+ only if the owner staffs it separately.

| Phase | Scope | Exit gate |
|---|---|---|
| **D0 · Spikes** (≈2 months, 1 engineer) | (1) compile `processor.cpp` to WASM SIMD in an AudioWorklet; (2) host one WebCLAP plugin (e.g. Signalsmith Basics) natively and in the browser; (3) timeline + piano-roll UI prototype with 32 tracks | WASM chain within 2× native CPU; zero xruns for 10 min on Chrome/Firefox Linux+Windows at 48 kHz; same output bit-exact or ≤ −120 dB null vs native; UI 60 fps with 32 tracks |
| **D1 · Engine core** (≈6 months, 2 engineers) | audio graph with PDC, transport, tempo map, automation, MIDI, sample streaming, DAWproject read/write, offline bounce | graph PDC test (null of a delayed vs undelayed parallel path); 64 tracks at 128-frame native buffer on reference rig; DAWproject round-trip with Bitwig export |
| **D2 · Producer MVP** (≈9 months, 2–3 engineers + 1 designer part-time) | arrange scene, piano roll, drum sampler, one synth, audio tracks with Signalsmith warping, mixer with sends/buses/sidechain, SoniX device set, stem + LUFS export, learn mode, 5 guided templates, native Linux + web | 10 external producers each finish a track end-to-end; crash-free sessions ≥ 99 %; export loudness within ±0.1 LU of the meter |
| **D3 · Public beta** | WebRTC sharing, WAM hosting, clip launcher, comping, pitch correction, stem separation | metrics in §7.5 |

### 7.3 Staffing and cost reality

| Team | What is realistic in 2 years after Linux v1 |
|---|---|
| 1 part-time owner + coding agents | D0 spikes and an engine-plus-effects library (WebCLAP pack). A full DAW is **not** realistic. |
| 2 full-time engineers | D0 + D1 + a narrow D2 (no comping, no clip launcher). |
| 4–5 (2 DSP/engine, 1–2 UI, 1 design/QA) | D2 in full and a usable public beta. |
| Parity with Live/Bitwig | needs 20–50 people over many years; not a goal. |

Running costs for a web build are small if storage stays local (OPFS) and there is no account system: static hosting plus a CDN. Collaboration and cloud backup add real server and moderation cost; keep them optional and late.

### 7.4 Kill and pivot criteria

| Signal | Decision |
|---|---|
| D0: WASM chain > 3× native CPU or audible glitches on Chrome Linux at default settings | Drop browser playback for heavy projects; keep web as editor/preview, native as the engine. |
| D0: WebCLAP hosting not stable in two browsers | Use WAM 2.0 for web plugins; keep CLAP native. |
| D1 runs > 50 % over time | Cut scope to an **effects-and-mastering suite** (WebCLAP/CLAP/LV2 pack) that runs inside other DAWs, including openDAW. |
| After D2: fewer than 10 producers finish a track | Stop feature work; fix the core loop or stop. |
| Linux v1 slips because of DAW work | Pause the DAW immediately. Linux v1 has priority. |

### 7.5 Success metrics

| Metric | Target at D3 |
|---|---|
| Time for a first-time user to make an 8-bar loop | under 10 minutes with a template |
| Tracks finished and exported by beta users | ≥ 100 in the first 3 months |
| Crash-free sessions | ≥ 99.5 % |
| Stock-device measurement page | 100 % of devices have a published test report |
| Native round-trip latency on reference rig | ≤ 10 ms at 128 frames |
| Browser playback xruns | 0 in a 30-minute 32-track session on Chrome and Firefox |

---

## 8. Decisions the owner needs to make

| # | Decision | Recommended |
|---|---|---|
| 1 | Approve the DAW as a **research proposal after Linux v1**, with D0 spikes first? | Yes |
| 2 | Hybrid (native + browser, one engine) or browser-only? | Hybrid |
| 3 | Engine licence stays MIT? App licence decided at D1 (GPL-3.0 likely)? | Yes, decide app licence at D1 |
| 4 | Plugin standards: WebCLAP primary, WAM 2.0 secondary, CLAP/LV2 native? | Yes |
| 5 | Project format: DAWproject + MIDI + stems; no promise to open .als/.flp/.cpr? | Yes |
| 6 | Positioning: "measured quality + learnable", not "Ableton clone"? | Yes |
| 7 | Staffing: who builds it (owner + agents vs hiring 2 engineers)? | Decide before D1 |
| 8 | Relationship with openDAW: compete, or contribute devices via WebCLAP? | Ship SoniX devices as WebCLAP so they also run in openDAW; keep our host separate |

---

## References

| # | Source | Mark |
|---|---|---|
| 1 | openDAW README (licence, devices, WebCLAP hosting, dual licence) — https://github.com/andremichelle/openDAW | F |
| 2 | DAWproject open exchange format, MIT — https://github.com/bitwig/dawproject | F |
| 3 | WebCLAP goals and bridge — https://github.com/free-audio/web-clap | F |
| 4 | CLAP licence (MIT) — https://github.com/free-audio/clap | F |
| 5 | Web Audio Modules API licence (MIT) — https://github.com/webaudiomodules/api | F |
| 6 | Buffa et al., "Web Audio Modules 2.0: An Open Web Audio Plugin Standard", WWW '22 / HAL — https://hal.science/hal-03951799 | R |
| 7 | WAM examples monorepo — https://github.com/webaudiomodules/wam-examples | R |
| 8 | Signalsmith Stretch licence (MIT) — https://github.com/Signalsmith-Audio/signalsmith-stretch | F |
| 9 | Rubber Band Library (GPL-2.0 or commercial) — https://github.com/breakfastquay/rubberband | F |
| 10 | Rubber Band licensing page — https://breakfastquay.com/rubberband/license.html | R |
| 11 | Ardour licence (GPL-2.0) — https://github.com/Ardour/ardour | F |
| 12 | LMMS licence (GPL-2.0) — https://github.com/LMMS/lmms | F |
| 13 | Surge XT licence (GPL-3.0) — https://github.com/surge-synthesizer/surge | F |
| 14 | Vital licence (GPL-3.0) — https://github.com/mtytel/vital | F |
| 15a | Demucs (MIT) — https://github.com/facebookresearch/demucs | F |
| 15b | Open-Unmix (MIT) — https://github.com/sigsep/open-unmix-pytorch | F |
| 16 | Matchering (GPL-3.0) — https://github.com/sergree/matchering | F |
| 17 | Faust compiler and licence exception — https://github.com/grame-cncm/faust | F (copyright header), R (exception wording) |
| 18 | JUCE licence — https://github.com/juce-framework/JUCE/blob/master/LICENSE.md | F |
| 19 | Tracktion Engine licence (GPL-3/commercial) — https://github.com/Tracktion/tracktion_engine | F |
| 20 | Ableton Live editions and prices — https://www.ableton.com/en/shop/live/ | R |
| 21 | Bitwig Studio prices — https://www.bitwig.com/buy/ | R |
| 22 | FL Studio editions — https://www.image-line.com/fl-studio/compare-editions | R |
| 23 | Cubase editions — https://www.steinberg.net/cubase/ | R |
| 24 | DAW price guide 2026 — https://dj.studio/blog/daw-price-guide-subscriptions-student-deals | R (search result) |
| 25 | Airwindows (MIT), plugin source for reference DSP — https://github.com/airwindows/airwindows | F |
| 26 | Audiotool comparisons with BandLab and Soundtrap — https://www.audiotool.com/compare | R (search result) |
| 27 | MusicRadar, openDAW launch coverage — https://www.musicradar.com/music-tech/theres-a-new-free-daw-in-town-opendaw-promises-to-open-the-door-to-music-production-for-beginners-students-and-budget-beatmakers | R (search result) |
| 28 | Bedroom Producers Blog, openDAW review (Aug 2026) — https://bedroomproducersblog.com/2026/08/22/opendaw-review/ | R (search result) |
| 29 | Web Audio API specification — https://webaudio.github.io/web-audio-api/ | R |
| 30 | MDN browser-compat data: AudioWorklet — https://developer.mozilla.org/en-US/docs/Web/API/AudioWorklet | F |
| 31 | MDN BCD: AudioContext.setSinkId — https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/setSinkId | F |
| 32 | MDN BCD: Web MIDI (MIDIAccess) — https://developer.mozilla.org/en-US/docs/Web/API/MIDIAccess | F |
| 33 | MDN BCD: showDirectoryPicker — https://developer.mozilla.org/en-US/docs/Web/API/Window/showDirectoryPicker | F |
| 34 | MDN BCD: AudioEncoder (WebCodecs) — https://developer.mozilla.org/en-US/docs/Web/API/AudioEncoder | F |
| 35 | MDN BCD: WebGPU (GPU) — https://developer.mozilla.org/en-US/docs/Web/API/GPU | F |
| 36 | J. Kaufman, "AudioWorklet Latency: Firefox vs Chrome" — https://www.jefftk.com/p/audioworklet-latency-firefox-vs-chrome | R (fetch blocked) |
| 37 | web.dev, "Synchronize audio and video playback on the web" (outputLatency) — https://web.dev/articles/audio-output-latency | R |
| 38 | web.dev, "Profiling Web Audio apps in Chrome" — https://web.dev/articles/profiling-web-audio-apps-in-chrome | R |

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
