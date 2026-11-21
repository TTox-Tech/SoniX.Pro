# SoniX.Pro | Feature and algorithm research

**Research note v1.2 · 21 November 2026** · the owner approved R15–R44 on this date; see the plan's approved build order · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This note studies 32 candidate algorithms and features for SoniX.Pro. For each one it records what the feature is, how it is done well, its DSP and CPU cost, its risks, an objective test that can serve as a gate, the licensing of any data or code it would need, and where it fits in the [development plan](../DEVELOPMENT-PLAN.md). The plan turns the results into requirements R25–R44 and Phase G (S17–S24). The owner approved them on 21 November 2026, with R37 and R39 as investigations, and they are now in the [PRD](../PRD.md). The method notes below remain the reference for each row.

## How to read this note

**Baseline today.** The engine (`native/processor.cpp`) is an LV2 plugin hosted in a client-owned PipeWire filter. It runs ten RBJ peaking biquads (Q 1.35) plus two tone filters (95 Hz and 3.4 kHz). It has mid/side width, an ambience mix, a drive stage for Dynamics, master gain, and a sample-peak limiter with a 1.5 ms look-ahead (71 frames at 48 kHz), a 20 ms hold and a 90 ms release. Its ceiling is 0.98 (about −0.18 dBFS). It also has dry bypass and peak and reduction telemetry. The PRD wired-latency target is a p95 of 20 ms or less.

**Cost figures.** Costs are order-of-magnitude estimates in multiply-adds per stereo second at 48 kHz, written as M/s (millions per second). One modern x86-64 core sustains several thousand M/s of scalar double work, so 1 % of a core is roughly 20–50 M/s. Each estimate must be replaced by a measurement from the per-stage profiler proposed in S17.03 before its gate is approved.

**Competitor claims.** FxSound and EasyEffects cells were checked against public pages on 21 November 2026. The EasyEffects effect list comes from its README ([wwmm/easyeffects](https://github.com/wwmm/easyeffects), GPL-3.0-or-later). The FxSound website names only "an equalizer, effects, and presets" and does not list its effects ([fxsound.com](https://www.fxsound.com/guide)). Its open-source app ([fxsound2/fxsound-app](https://github.com/fxsound2/fxsound-app), AGPL-3.0) does not list effects by name in its README either. The effect names used here (Fidelity, Ambience, Surround, Dynamic Boost, Bass) come from the v2.0 audit and are marked *(audit)*. A claim marked **unverified** has not been checked against a pinned release and must not be quoted outside this repository.

**Licensing rule.** SoniX.Pro code is MIT. Prefer original implementations from published papers and standards. A library may be linked only if its licence is MIT, BSD, zlib, ISC or similarly permissive. GPL code (for example zita-convolver, Calf, LSP and EasyEffects) can be read as a reference for behaviour, but none of it may be copied or linked into the engine. Data sets carry their own licences, and those are listed per item.

**Verdict key.** *Build* means a strong fit with a clear test. *Build later* means a good fit that depends on other rows. *Merge* means the plan already covers it, and this note adds detail. *Investigate* means the value or feasibility is unclear and it needs a spike first. *Not planned* means the cost or risk outweighs the value for now.

## Summary

| # | Idea | Verdict | Plan home | Proposed sprint |
|---|---|---|---|---|
| 1 | Oversampled true-peak limiter | Merge | R17 (exists) | S14.02 + S17.01 |
| 2 | Linear-phase EQ mode | Build later | R25 | S22 |
| 3 | Dynamic EQ | Build later | R26 | S19 |
| 4 | Multiband compressor | Build | R27 | S19 |
| 5 | Loudness normalization (LUFS) | Build | R28 (uses R18) | S18 |
| 6 | Adaptive psychoacoustic bass | Build | R29 | S20 |
| 7 | Clarity exciter with a THD ceiling | Build | R30 | S20 |
| 8 | De-esser | Build | R31 | S19 |
| 9 | Stereo width with a mono check and centred bass | Build | R32 | S21 |
| 10 | Headphone crossfeed | Build | R33 | S21 |
| 11 | AutoEQ headphone correction | Merge | R20 (exists) | S15 |
| 12 | Convolution engine | Build later | R34 | S23 |
| 13 | Dither and noise shaping | Investigate | R35 | S24 |
| 14 | Soft-clip saturation | Build | R36 | S20 |
| 15 | Virtual surround for headphones | Investigate | R37 | S21 |
| 16 | Speech clarity mode | Build | R38 (a preset of R27, R31, R30) | S19 |
| 17 | Night mode | Build | R38 (a preset of R27, R28) | S19 |
| 18 | Automatic genre EQ | Not planned (investigate later) | R39 | S24 spike |
| 19 | Per-app presets | Merge | R13 (in PRD) | S11 |
| 20 | Auto-switch preset per device | Merge (delivered) | R08 | S06.06 done |
| 21 | Level-matched A/B | Merge | R07 (in PRD) | S07.04 |
| 22 | Preset library with community import | Build later | R40 | S24 |
| 23 | Parametric EQ editor | Build | R41 | S22 |
| 24 | Spectrum analyser and phase scope | Build | R42 | S22 |
| 25 | Global hotkeys | Merge | R23 (exists) | S16.02 |
| 26 | Tray widget | Merge | R22 (exists) | S13.04 |
| 27 | Per-output listening-level guard | Build | R43 | S18 |
| 28 | Latency and CPU readout | Build | R44 | S17 |
| 29 | Measurement mode with sweeps | Build later | R24 (exists) extended | S23 |
| 30 | One-click diagnostics | Merge | R10 (in PRD) | S08.05 |
| 31 | Screen reader and keyboard support | Merge | R09 (in PRD) | S08.01–S08.03 |
| 32 | Flatpak, AUR and first-run guide | Build later | R11 (in PRD) | S24 |

Twenty-one ideas become twenty new proposed requirements, R25–R44 (ideas 16 and 17 share R38, because both are factory presets rather than new engines). The other eleven already exist in the plan, and this note adds detail to them. Ideas 13 and 15 need a spike before anyone commits to them, and idea 18 is not planned.

## Shared foundations

Several ideas share infrastructure. Building it once, in S17, keeps each later row small and testable.

| Foundation | Needed by | What it is | Licence route |
|---|---|---|---|
| Polyphase oversampler (2×, 4×, 8×) | 1, 6, 7, 14 | Half-band FIR cascades up and down around non-linear stages. Linear-phase gives a fixed, reportable latency. A minimum-phase option has lower latency but some phase shift. | Original code. The filter design is published (Kaiser-window half-band). |
| FFT and partitioned convolution | 2, 12, 15, 24, 29 | A real FFT plus uniformly or non-uniformly partitioned overlap-save convolution. | PFFFT (BSD-like), KissFFT (BSD-3) or original. FFTW is GPL and is **excluded** from the engine. |
| Ballistics and envelope detectors | 3, 4, 8, 17, 27 | Peak, RMS and K-weighted detectors with attack and release in ms. They share one tested implementation. | Original code. |
| Per-stage profiler and latency ledger | All | Each stage reports its added latency in frames and its callback time. The engine sums latency and reports it to PipeWire, so A/V sync holds. | Original code. |
| Processing-order field in the preset schema | All new stages | Preset format 3 adds an ordered stage list with per-stage parameters. A format 2 preset upgrades to the current fixed order and keeps its rendered response (S06.07 rule). | Original code. |

**Latency discipline.** Every stage that adds latency must report it. The engine must publish the total through the node's latency property so PipeWire can compensate for players that honour it. A mode that breaks the 20 ms PRD target (linear-phase EQ, long convolution) must be opt-in, labelled with its latency in the UI, and excluded from the default chain.

## Processing algorithms

### 1 · Oversampled true-peak limiter — *Merge into R17*

**What.** A limiter that measures the reconstructed analogue waveform, not just the samples. Inter-sample peaks can exceed 0 dBFS by up to about 3 dB on hot masters, and they then clip in the DAC's reconstruction filter.

**Done well.** Detect peaks with the ITU-R BS.1770 Annex 2 method (current edition BS.1770-5, 11/2023): 4× oversampling at 48 kHz (2× is enough at 96 kHz and above) through a 48-tap polyphase FIR. Keep the present look-ahead, hold and release envelope, and drive it from the oversampled peak. Apply gain at the base rate, so the audio itself is not resampled. Report the ceiling in dBTP, with a default of −1.0 dBTP. Offer a "safe" mode that also oversamples the gain stage, for extreme material.

**Cost.** Detection only is about 4 phases × 12 taps × 2 ch × 48 k ≈ 5 M/s, which is well under 1 % of a core. Added latency is the FIR group delay, about 24 taps at 4×, or 6 base frames, plus the present 71-frame look-ahead.

**Risks.** A short FIR under-reads peaks. BS.1770 allows an error of about 0.5 dB, so the gate must use a margin. Users may expect "louder". The cap belongs to R17's headroom display.

**Gate.** On the EBU Tech 3341 true-peak test signals and the S01 fixtures with inter-sample overs, the output's true peak, measured independently with 8× oversampling, stays at or below the ceiling plus 0.1 dB. The added latency matches the ledger to within 1 frame.

**Licensing.** Original code. BS.1770 and EBU Tech 3341 are free public standards.

**Compare.** FxSound: no true-peak limiter is stated on its site. EasyEffects: offers Limiter and Maximizer stages (from the LSP plugins, per its README). Whether those default to true-peak is **unverified**.

**Plan.** This is already R17 and S14.02. S14.02 builds the 4× detector, and S17.01 generalises it for the non-linear stages.

### 2 · Linear-phase EQ mode — *Build later, R25*

**What.** An EQ that changes magnitude without phase shift, so transients keep their shape. The present biquads are minimum-phase. Their phase shift is small at Q 1.35 and ±12 dB, but it is not zero.

**Done well.** Design one FIR from the target magnitude curve: frequency sampling with a window, at 8192–16384 taps for 48 kHz to resolve 31 Hz. Run it by partitioned convolution (the S17 foundation). Recompute the FIR off the audio thread when a fader moves, then crossfade old and new filters over about 20 ms. Keep the biquads as the default "low latency" mode.

**Cost.** Convolution with 16 k taps through a 512-sample uniform partition is about 2 × (FFT of 1024 + 32 complex multiply-accumulate rounds) per block. That is roughly 30–60 M/s for stereo, or 1–3 % of a core. Added latency is half the FIR length: 8192 taps gives about 85 ms, and 16384 taps gives about 170 ms. That breaks the 20 ms target, so lip sync drifts for video unless the player compensates.

**Risks.** Pre-ringing: steep boosts ring *before* transients, and that can be audible. The latency is unsuitable for video, games and calls. Recomputing the FIR is a CPU spike off the audio thread, and it must not block it.

**Gate.** The magnitude response matches the biquad curve within ±0.1 dB from 40 Hz to 18 kHz. Group delay is constant within ±1 sample across that band. The UI shows the added latency, and it matches the ledger. Toggling the mode during playback is click-free (the S04.04 discontinuity test).

**Licensing.** Original code. FFT from PFFFT or KissFFT (permissive).

**Compare.** EasyEffects: its Equalizer stage is the LSP equalizer, whose upstream offers FIR and FFT modes. Whether EasyEffects exposes them is **unverified**. FxSound: not stated.

**Plan.** R25, S22. It depends on the S17 FFT. Mark it as a "music-only, high-latency" mode with an explicit PRD latency exception.

### 3 · Dynamic EQ — *Build later, R26*

**What.** An EQ band whose gain depends on the signal level in that band. For example, cut 3 kHz by up to 4 dB only when it gets harsh, or lift bass only at low listening levels.

**Done well.** Each dynamic band has a side-chain band-pass detector (RMS, 5–50 ms attack, 50–500 ms release), a threshold, a ratio and a range, which together set the band's gain in dB. Smooth the gain with the S04.04 glide, so retuning the biquad never steps. Limit it to 2–4 dynamic bands, which can be any of the ten.

**Cost.** One extra biquad for the detector and an envelope per band: about 2 M/s per band. Recomputing coefficients when the gain moves dominates, so update them every 16–32 samples, not every sample. The total is under 1 % of a core. No latency.

**Risks.** Pumping or audible movement if the time constants are too short. It is easy to over-engineer the UI.

**Gate.** With a stepped-amplitude tone at the band centre, gain reduction follows the static curve within ±0.5 dB after settling. Attack and release times hit 63 % within ±10 % of their setting. Below the threshold the band is identical to a static band (null test better than −90 dB).

**Licensing.** Original code.

**Compare.** EasyEffects: not listed as a separate effect in its README; its multiband compressor can approximate it. FxSound: not stated.

**Plan.** R26, S19. It shares detectors with 4 and 8.

### 4 · Multiband compressor — *Build, R27*

**What.** Splits audio into 3–5 bands, compresses each separately and sums them back. It evens out tonal balance and density.

**Done well.** Use Linkwitz-Riley 4th-order (24 dB/oct) crossovers, which sum flat in magnitude, and an all-pass compensation network so the summed phase is consistent. Use a soft-knee feed-forward compressor per band with an RMS or peak detector. Offer linked and independent stereo detection. Add auto make-up gain capped by R17's headroom. Ship good defaults and hide the depth behind an "Advanced" disclosure in the console.

**Cost.** 4 bands need 3 crossovers × 2 LR4 sections × 2 biquads, plus all-pass alignment and 4 detectors. That is about 15–25 M/s, under 1 % of a core. No latency (IIR).

**Risks.** Over-compression makes everything sound loud and flat, which is the opposite of "elite". Unity-gain behaviour when idle is essential.

**Gate.** With every band below threshold, the output nulls against the input within −80 dB (LR4 plus all-pass sums flat). Each band's static curve matches its threshold and ratio within ±0.5 dB on stepped tones. CPU stays within the per-stage budget from S17.03.

**Licensing.** Original code. Linkwitz-Riley and compressor gain computers are textbook designs (Giannoulis, Massberg and Reiss, *JAES* 2012).

**Compare.** EasyEffects: offers a Multiband compressor (README). FxSound: "Dynamic Boost" *(audit)*; whether it is multiband is **unverified**.

**Plan.** R27, S19. The S07.03 Dynamics control can later map to a single-knob macro over this stage, but S07.03 stays as planned.

### 5 · Loudness normalization to LUFS — *Build, R28*

**What.** Keeps perceived loudness steady across songs, videos and apps, so the listener stops riding the volume.

**Done well.** For a live stream there is no "whole track" to analyse, so this is a slow loudness-targeting AGC, not file-level ReplayGain. Measure short-term loudness (3 s, K-weighted, BS.1770) and steer gain towards a target (for example −16 LUFS) with a slow time constant: about 5–10 s rising and 1–3 s falling. Gate silence below about −50 LUFS, so gain never climbs during quiet passages. Limit the correction to a range, for example −12 to +6 dB, and always feed R17's limiter. Show the live correction on the console.

**Cost.** K-weighting is 2 biquads per channel, plus a 100 ms block power sum. That is about 1 M/s. No latency.

**Risks.** "Breathing" on dynamic music, such as classical, if the time constants are fast. A conflict with level-matched A/B (R07): A/B must freeze normalization while comparing. Boost can raise noise in quiet content, which the silence gate handles.

**Gate.** On a playlist fixture of tracks mastered at −8, −14 and −23 LUFS, the short-term loudness of the output after 10 s of each track is within ±1 LU of the target. On EBU Tech 3341 signals the meter reads within ±0.1 LU (shared with R18). On a classical excerpt the gain moves less than 1 dB within any 2 s window.

**Licensing.** Original code (BS.1770 is public). libebur128 (MIT) is an option for offline test measurement only.

**Compare.** EasyEffects: offers Autogain and Loudness stages (README). FxSound: not stated on its site.

**Plan.** R28, S18. It depends on R18's meter (S14.03). Recommended as the first new requirement, because it is the most audible everyday win.

### 6 · Adaptive psychoacoustic bass — *Build, R29*

**What.** Small speakers cannot reproduce 40–80 Hz. The "missing fundamental" effect lets the ear infer a fundamental from its harmonics, so generating the 2nd to 4th harmonics of the bass makes it *sound* present without sending energy the driver cannot reproduce.

**Done well.** Band-pass the low band (about 40–120 Hz, set from the device's roll-off), generate harmonics with a controlled non-linearity (for example a rectifier plus polynomial) at 4× oversampling, band-pass the harmonics to 2–4× the band, and mix them in with a level-dependent amount. Optionally high-pass the original sub-bass that the driver cannot play, to free headroom. "Adaptive" means the harmonic amount follows the bass envelope, so quiet bass is lifted and loud bass is not distorted further.

**Cost.** About 4 filters plus an oversampled non-linearity: roughly 10–20 M/s, under 1 % of a core. Latency is the oversampler's (a few frames).

**Risks.** Harsh or "farty" bass from poor harmonic weighting. Patent history: US 5,930,373 (Waves, "Method and system for enhancing quality of sound signal", the residue-pitch bass method) was filed on 4 April 1997 and is listed by Google Patents as "Expired - Lifetime" since 4 April 2017 [R15]. Later patents in the same family still need a search before release. The existing S07.01 Bass control is a shelf, and this would be an alternative mode, not a replacement.

**Gate.** On a 50 Hz tone, the output's harmonic spectrum (2f, 3f, 4f) matches the design weights within ±1 dB, and THD above 5f stays below −40 dB. A swept-bass fixture played through a speaker simulation high-pass at 100 Hz shows perceived-bass energy (2f to 4f) rising by the set amount. With the control at zero, the stage nulls (S07.01 neutral rule).

**Licensing.** Original code. Patent search recorded in the S20 notes.

**Compare.** EasyEffects: offers Bass enhancer and Bass loudness (README). FxSound: offers "Bass" *(audit)*; whether it is harmonic or a shelf is **unverified**.

**Plan.** R29, S20.

### 7 · Clarity exciter with a measured THD ceiling — *Build, R30*

**What.** Adds controlled upper harmonics to the 3–10 kHz range, to restore "air" and presence on dull recordings.

**Done well.** High-pass the signal (for example above 3 kHz), apply a gentle asymmetric or symmetric waveshaper at 4× oversampling, then high-pass again to remove the low products, and mix in a small amount. Cap the added harmonic level with a measured THD ceiling (for example −30 dB THD+N on a 5 kHz tone at full setting), so "clarity" never becomes grit.

**Cost.** About 10 M/s with oversampling. A few frames of latency.

**Risks.** Fatigue and harshness at high settings. It overlaps with the S07.02 clarity shelf: the two should be one knob with a tested blend, not two controls.

**Gate.** At the maximum setting, THD+N on a 5 kHz tone at −12 dBFS stays at or below the ceiling. Aliased products below 1 kHz stay under −90 dBFS (proves oversampling). With the control at zero the output nulls.

**Licensing.** Original code.

**Compare.** EasyEffects: offers Exciter and Crystalizer (README). FxSound: "Fidelity" *(audit)*; its algorithm is **unverified**.

**Plan.** R30, S20, as a mode under the existing Clarity knob.

### 8 · De-esser — *Build, R31*

**What.** Reduces sharp "s" and "t" sounds (sibilance, roughly 5–9 kHz) on bright vocals and podcasts.

**Done well.** Use a band-pass side-chain detector at about 5–9 kHz, compared with a broadband reference so that only *relative* excess triggers it. Apply a split-band gain reduction (reduce only the high band, not the whole signal). Use fast attack (about 1 ms) and short release (about 50 ms), with a small look-ahead shared with the limiter.

**Cost.** Two or three filters plus an envelope: about 3 M/s. Latency can reuse the limiter look-ahead.

**Risks.** A lisp effect when over-applied. Cymbals can falsely trigger it on music, so the music default should be gentle.

**Gate.** On a speech fixture with marked sibilant segments, sibilant-band energy falls by the set amount ±1 dB, while non-sibilant segments change by less than 0.5 dB. With the stage off, the output nulls.

**Licensing.** Original code.

**Compare.** EasyEffects: offers a De-esser (README). FxSound: not stated.

**Plan.** R31, S19.

### 9 · Stereo width with a mono check and centred bass — *Build, R32*

**What.** The present Width control scales the side signal. Done well, a width control also keeps bass in the centre (mono below about 120 Hz, for power and vinyl-style stability) and warns when the result collapses badly in mono.

**Done well.** Apply mid/side width above a crossover (LR4 at about 120 Hz), with mono below it. Show a live correlation meter (−1 to +1) and a mono-fold check that compares the mono sum's level with the stereo level. Clamp width when correlation drops below a threshold, so phone and Bluetooth-speaker mono stays intact.

**Cost.** One crossover plus correlation: about 3 M/s. No latency.

**Risks.** Overly wide settings can cause phasey artefacts. The added crossover must not colour the sound at width = 1.

**Gate.** At width = 1, the output nulls against the input (LR4 plus all-pass sums flat). Below the crossover, the side energy is −60 dB or less at any width. The correlation meter reads +1, 0 and −1 on identical, uncorrelated and inverted noise fixtures within ±0.02.

**Licensing.** Original code.

**Compare.** EasyEffects: offers Stereo tools (README). FxSound: "Surround" *(audit)*; whether it centres bass is **unverified**.

**Plan.** R32, S21. This extends the existing Width knob.

### 10 · Headphone crossfeed — *Build, R33*

**What.** On speakers, each ear hears both speakers. On headphones, a hard-panned instrument reaches only one ear, which is unnatural and tiring. Crossfeed feeds a delayed, low-passed share of each channel to the other.

**Done well.** Use the Bauer stereophonic-to-binaural (bs2b) model: about 700 Hz low-pass on the crossfed path, about 0.3 ms delay, and 4.5–9.5 dB of feed. Compensate the direct path with a high-shelf so overall tone stays flat. Offer three presets (light, Bauer default, strong). Enable it automatically only on outputs the listener has tagged as headphones, through the device layer of R19.

**Cost.** Two biquads and a short delay per channel: about 1 M/s. No added latency on the direct path.

**Risks.** Some listeners dislike any crossfeed, so the default must stay off. The level matters, so expose dB rather than abstract numbers.

**Gate.** With a left-only impulse, the right output shows the specified delay (±1 sample), low-pass corner (±10 %) and level (±0.5 dB). A centre-panned mono signal changes level by less than 0.5 dB across 20 Hz–20 kHz.

**Licensing.** The bs2b algorithm is public. libbs2b is MIT, so linking or an original implementation are both permitted. An original implementation is preferred.

**Compare.** EasyEffects: offers Crossfeed (README), which upstream builds on bs2b. FxSound: not stated.

**Plan.** R33, S21.

### 11 · AutoEQ headphone correction by model name — *Merge into R20*

**What.** Corrects a headphone's measured frequency response towards a target (for example Harman over-ear), picked by model name.

**Done well.** Import AutoEQ parametric output ("ParametricEQ.txt": preamp plus peaking and shelf filters) as a per-device correction layer (R19). Apply it per channel, show the required preamp, and warn when the correction asks for more than about 6 dB of boost. A searchable list by model requires shipping or downloading a data set.

**Data and licence.** The AutoEq repository's LICENSE file is MIT, "Copyright (c) 2018-2022 Jaakko Pasanen" ([jaakkopasanen/AutoEq](https://github.com/jaakkopasanen/AutoEq), [R21]). Its README collects measurements from oratory1990, Crinacle, Innerfidelity, Rtings and others and ships pre-computed results, but it states **no licence or permitted-use terms for the measurement data or the results**. The OPRA project ([opra-project/OPRA](https://github.com/opra-project/OPRA)) is a community directory of headphone EQ curves, started by Roon Labs. Its code is MIT and its EQ data is **CC BY-SA 4.0**, which allows commercial use with attribution and share-alike of the data. OPRA says it ingested AutoEq data "as it is already released under a permissive license". That is OPRA's claim, not AutoEq's own statement.

**Recommendation.** Phase 1 (R20, already proposed): import a user-supplied file only, so nothing is redistributed. Phase 2: a searchable model list built from **OPRA**, with its required attribution (logo, description, link) shown in the picker and the data kept as a separate CC BY-SA file, not compiled into MIT code. Do not bundle raw AutoEq results until their licence status is confirmed in writing.

**Gate.** Unchanged from R20. A known profile renders per channel within ±0.25 dB of the file's specified response at 44.1 and 48 kHz. Malformed lines are reported with their line numbers.

**Compare.** EasyEffects: imports AutoEQ parametric files into its equalizer (v2.0 audit; **unverified** against a pinned release). FxSound: not stated.

**Plan.** This is already R20 and S15. Add S15.05 for the optional OPRA model list.

### 12 · Convolution engine for room correction and impulse responses — *Build later, R34*

**What.** Applies any measured impulse response (IR): a room-correction filter from REW, a speaker correction or a creative reverb. The PRD lists IR convolution under "later investigation".

**Done well.** Use non-uniform partitioned convolution: a small first partition (64–256) for low latency, with larger partitions for the tail. Load WAV IRs at the graph rate, and resample on import if the rate differs. Support mono and stereo IRs and true-stereo (4-channel) IRs. Normalise and show the IR's peak gain and required preamp. Load and swap IRs off the audio thread with a crossfade.

**Cost.** For a 1 s stereo IR at 48 kHz with 256-sample first partitions, about 40–100 M/s, or 2–5 % of a core. Latency equals the first partition (5.3 ms at 256), or zero with a direct-form head.

**Risks.** CPU on low-end machines. A badly made IR (such as a large low-frequency boost) can be loud, so preamp and the limiter must protect the listener. Room correction is only as good as the listener's measurement (see idea 29).

**Gate.** Convolving with a unit impulse IR nulls against the input (better than −120 dB). For a reference IR, the output matches an offline FFT convolution within −100 dB. Added latency matches the ledger. A 30-minute run with a 2 s IR meets the S08.07 continuity thresholds.

**Licensing.** Original code on top of PFFFT or KissFFT. zita-convolver (GPL-3) is excluded. FFTConvolver (MIT) may be reviewed as an option. Users supply IRs, and none are bundled except original ones.

**Compare.** EasyEffects: offers a Convolver (README). FxSound: not stated.

**Plan.** R34, S23.

### 13 · Dither and noise-shaped output — *Investigate, R35*

**What.** When the final output is reduced to 16-bit, rounding error becomes correlated distortion. TPDF dither turns it into benign noise, and noise shaping moves that noise to frequencies where the ear is less sensitive.

**Finding.** SoniX.Pro processes in float and hands float samples to PipeWire. Any conversion to the DAC's integer format happens later, inside PipeWire. The PipeWire 1.6.11 properties manual documents `dither.method` (none, rectangular, triangular, triangular-hf, wannamaker3, shaped5) and `dither.noise`. The default is `none`, and the manual says "Dithering is only useful for conversion to a format with less than 24 bits and will be disabled otherwise" [R17]. Whether PipeWire 1.0.5 (the cloud image) offers the same options is **unverified**. Dithering inside SoniX.Pro would either be redundant or dither twice.

**Proposal.** First investigate: read the negotiated sink format and audioconvert's dither setting, and report them in the status line and the diagnostics export (R10). Only if PipeWire offers no dither for a supported target should SoniX.Pro add its own TPDF plus a shaped filter, and only for that case.

**Gate.** The investigation records, per qualified distro, the sink sample format and the dither method in effect. If dither is added: on a −90 dBFS 1 kHz tone at 16-bit, harmonic distortion products fall below the noise floor, and the noise spectrum matches the shaping filter within ±2 dB.

**Licensing.** Original code. The noise-shaping filters are published (for example Wannamaker's psychoacoustic coefficients).

**Plan.** R35, a spike in S24.

### 14 · Soft-clip saturation — *Build, R36*

**What.** A gentle saturation that rounds peaks instead of limiting them hard. Used lightly, it adds warmth and density.

**Done well.** Use a smooth waveshaper (tanh or a cubic soft-clip) at 4× oversampling with an anti-aliasing filter, input drive and output make-up, plus a "mix" control. Place it before the final true-peak limiter, which always has the last word.

**Cost.** About 8–12 M/s with oversampling. A few frames of latency.

**Risks.** Aliasing without oversampling. A "warm" stage contradicts the clean, transparent identity unless the default is off.

**Gate.** At drive 0 the stage nulls. At full drive on a 1 kHz tone, harmonics follow the shaper's predicted series within ±1 dB, and alias products under 500 Hz stay below −90 dBFS on a 15 kHz tone.

**Licensing.** Original code.

**Compare.** EasyEffects: offers Crusher and an LSP-based Maximizer (README), but no soft-clipper is listed by name. FxSound: not stated.

**Plan.** R36, S20.

### 15 · Virtual surround for headphones — *Investigate, R37*

**What.** Places stereo in front of the listener on headphones, as if from speakers, by using head-related transfer functions (HRTFs). This is binaural virtualisation of a stereo speaker pair.

**Done well.** Convolve each channel with left-ear and right-ear HRIRs for ±30° speakers (4 short convolutions), and optionally add a small room for externalisation. Offer a choice of HRTF sets, since one head never fits everyone. Use short FIRs (256–512 taps), so cost and latency stay low.

**Cost.** 4 × 512-tap convolutions by FFT: about 10–20 M/s. One partition of latency (about 5 ms) or zero with direct-form.

**Risks.** It is highly individual: front-back confusion and colouration are common. It overlaps with crossfeed (10), which is cheaper and less polarising. "Surround" from stereo is easy to make sound worse.

**Data and licence.** The MIT KEMAR measurements (Gardner and Martin, 1994) are "provided free with no restrictions on use, provided the authors are cited" [R12]. The SADIE II database (University of York) is under the Apache License 2.0, and it asks users to cite its paper [R13]. Both are usable with attribution. HRTFs in SOFA format are a natural import route.

**Gate.** With the stage off, the output nulls. With it on, the interaural level and time differences for a ±30° source match the chosen HRIR within ±0.5 dB and ±1 sample. A listening panel records preference against crossfeed and bypass at matched loudness (R07).

**Plan.** R37, a spike in S21. Ship crossfeed first.

### 16 · Speech clarity mode — *Build as a preset, R38*

**What.** One switch that makes calls, podcasts and lectures more intelligible.

**Done well.** This does not need a new engine. It is a factory preset over existing and proposed stages: a high-pass at about 80 Hz, a presence lift at 2–4 kHz, gentle compression with R27, the de-esser (R31) and loudness normalization (R28) at a speech target. It can be auto-selected per app through R13 (for example for a call app).

**Cost.** The cost of its stages.

**Risks.** It changes music badly, so it should be bound per app or per output, not global by default.

**Gate.** On a speech fixture with background music, the speech-band (300 Hz–4 kHz) to out-of-band energy ratio improves by the documented amount. The STOI intelligibility index (Taal et al., 2011) on a noisy speech fixture does not fall, and the gate value is set after the baseline measurement.

**Licensing.** Original presets. STOI is used offline in tests only, with a permissively licensed implementation such as pystoi (MIT).

**Compare.** EasyEffects: offers a Speech processor (README), which is aimed at microphone input. FxSound: not stated.

**Plan.** R38, factory preset rows in S19. It relies on S07.06's stable factory IDs.

### 17 · Night mode — *Build as a preset, R38*

**What.** Keeps quiet dialogue audible and loud explosions tame, so late-night listening is comfortable.

**Done well.** Downward compression with a low threshold and moderate ratio over the broadband or the R27 multiband. Add gentle upward compression of quiet passages, a lower R28 loudness target and a lower R17 ceiling. One toggle, with a visible gain-reduction meter.

**Cost.** The cost of its stages.

**Risks.** Pumping on music. It is best bound to video players through R13.

**Gate.** On a film-style fixture with −30 dB dialogue and 0 dBFS effects, the output's loudness range (EBU Tech 3342 LRA) falls by at least the documented amount, and the loudest 400 ms momentary loudness drops by at least 6 LU against bypass.

**Licensing.** Original presets.

**Compare.** Neither EasyEffects nor FxSound lists a night mode by name (README and website respectively).

**Plan.** R38, factory preset rows in S19.

### 18 · Automatic EQ per genre — *Not planned; investigate later, R39*

**What.** Pick an EQ curve automatically from what is playing.

**Finding.** Genre classification needs a trained model, and that brings a model-licence question, a CPU cost and a privacy question (analysing what the user listens to, which must stay local). Genre also predicts the "right" EQ poorly. A per-app rule (R13) or a per-output curve (R08) captures most of the value deterministically. A cheaper, honest alternative is *spectral-balance assist*: compare the long-term spectrum with a reference tilt and suggest a gentle correction, which the listener accepts or declines.

**Gate (if pursued).** Fully local, with no network calls, which the S08.05 privacy test checks. Any suggestion is shown, never auto-applied. A reproducible fixture produces the same suggestion.

**Plan.** R39, held. A spike in S24 only if the owner asks for it.

## Daily-use features

### 19 · Per-app presets — *Merge into R13*

This is already in the PRD as R13 and in S11 (Advanced preview). Done well, each app with a distinct preset needs an independent processing path, which S11.03 already requires. Cost scales with the number of active paths, so the S17 profiler should budget it. Additional row: show a per-app path count and CPU in the R44 readout. **Compare:** EasyEffects' README does not state per-app presets. FxSound's site does not state them.

### 20 · Auto-switch preset when a device connects — *Merge (delivered)*

S06.06 already binds presets to stable local device IDs (`sonix-pro/outputs.json`), and each output recalls its preset after a restart. What remains is hardware evidence on the CachyOS rig (USB and Bluetooth connect and disconnect), which belongs to S06.10. No new requirement.

### 21 · Level-matched A/B — *Merge into R07*

This is already R07 and S07.04 (integrated loudness difference ≤1 LU). Done well, it matches by short-term loudness over the comparison window rather than peak, freezes R28 normalization while comparing, and labels the compensation. Additional row: once R28 lands, add a regression that A/B with normalization on still matches within 1 LU.

### 22 · Preset library with community import — *Build later, R40*

**Done well.** Use a curated, versioned index of community presets. Every file passes the S06.05 validator (range checks, no NaN, known schema) before it appears. Each entry carries an author, a licence (recommended CC0 or CC BY 4.0) and a rendered response image. Fetching is opt-in, a user can always import a file manually offline, and the PRD offline rule holds.

**Risks.** Moderation, malicious files (mitigated by the strict validator: presets are data, never code), and the licences of contributed presets.

**Gate.** A fuzzed corpus of 10,000 malformed preset files never crashes the app or changes the active preset. The index fetch is off by default and makes no network calls until it is enabled, checked with a network-namespace test.

**Plan.** R40, S24.

### 23 · Parametric EQ with draggable points and Q handles — *Build, R41*

**Done well.** The present console has ten fixed-frequency faders under a live curve (S05.11–S05.12). A parametric mode lets the user add up to 16 bands with type (peak, low and high shelf, low and high pass, notch), frequency, gain and Q. Drag a node for frequency and gain, use the scroll wheel or a handle for Q, and use numeric entry for exact values. The graphic mode stays the default, and the parametric mode is a second view of the same engine stage. The AutoEQ import (R20) needs exactly this filter set.

**Cost.** Up to 16 biquads per channel: about 3 M/s. No latency.

**Risks.** Keeping the UI elite rather than cluttered (see the studio design principles). Accessibility: every node must be reachable by keyboard and Orca (R09, S08).

**Gate.** For each filter type, the drawn curve matches the measured response within ±0.25 dB (the S05.12 rule extended). Every node can be added, moved, retuned and removed by keyboard only. A graphic-mode preset opens in parametric mode with an identical response.

**Licensing.** Original code. Filter formulas from the RBJ Audio EQ Cookbook (public).

**Compare.** EasyEffects: its Equalizer offers parametric bands (v2.0 audit, **unverified** against a pinned release). FxSound: 10-band graphic *(audit)*.

**Plan.** R41, S22.

### 24 · Spectrum analyser and stereo phase scope — *Build, R42*

**Done well.** Draw a 1/6-octave smoothed FFT spectrum (4096-point, Hann window, 50 % overlap) with peak hold, as a faint layer behind the EQ curve. The studio design already reserves an "off by default" live-spectrum option. Add a goniometer (mid/side Lissajous) plus the R32 correlation meter. Analysis runs off the audio thread on a lock-free copy of the samples, and stops when the window is hidden (S08.04).

**Cost.** Audio thread: a ring-buffer copy only. UI thread: one 4096-point FFT per 20 ms ≈ 2 M/s plus drawing.

**Risks.** Redraw cost and battery use, mitigated by the S08.04 pacing rules. Visual noise in an "elite" UI, which argues for keeping it off by default.

**Gate.** A 1 kHz tone at −20 dBFS shows its peak at 1 kHz ± 1 bin and at −20 dB ± 0.5 dB. Pink noise reads flat within ±1 dB with 1/6-octave smoothing. With the window hidden, the analyser's CPU use is zero (S08.04).

**Licensing.** Original code, with the FFT from the S17 foundation.

**Compare.** EasyEffects: offers a spectrum and a Level meter (README lists Level meter). FxSound: shows a visualiser *(audit)*.

**Plan.** R42, S22.

### 25 · Global hotkeys — *Merge into R23*

Already R23 and S16.02 through the XDG GlobalShortcuts portal. This note adds nothing new except to reuse the console's in-window shortcuts (B for bypass, M for fair compare) as the default global bindings, so the two sets stay consistent.

### 26 · Tray or panel widget — *Merge into R22*

Already R22 and S13.04 (StatusNotifierItem). Additional row: an output picker in the tray menu, which mirrors S05.04's follow and pin policy rather than adding a new path.

### 27 · Per-output listening-level guard — *Build, R43*

**What.** Protects ears from sudden loud sources, such as an advert at full scale on headphones.

**Done well.** R05 keeps the OS volume with the OS, so this guard must not touch the endpoint volume. Instead it is a DSP-side ceiling per output: a maximum short-term loudness (for example −14 LUFS on headphones) enforced by the R28 detector and the R17 limiter, plus a fast "surge" detector that catches a jump of more than 12 LU within 200 ms and ramps down within 50 ms. A per-output setting is stored in the device layer. An optional weekly listening-dose readout follows WHO/ITU-T H.870 "safe listening" guidance, and is local only.

**Cost.** Reuses existing detectors: under 1 M/s.

**Risks.** Without calibration, digital level does not equal sound pressure in dB SPL, so the guard is relative unless the user calibrates. The UI must say so plainly.

**Gate.** A surge fixture (−30 LUFS to 0 dBFS step) is reduced to the per-output ceiling within 50 ms ± 10 ms. With the guard off, the output nulls. Switching outputs applies that output's ceiling, and endpoint volume is unchanged (the R05 test).

**Licensing.** Original code. ITU-T H.870 is a public recommendation.

**Compare.** Neither EasyEffects' README nor FxSound's site states a per-output ear-safety guard.

**Plan.** R43, S18.

### 28 · Latency and CPU readout — *Build, R44*

**Done well.** The S17 per-stage profiler feeds a readout in the status line and a detail panel: total added latency (ms and frames), per-stage latency, callback time (mean and p99, as a share of the quantum) and xrun count since start. All of it is measured off the audio thread from atomics, with the same pattern as the existing peak telemetry.

**Gate.** The reported latency matches an impulse loopback measurement within 1 frame. The reported callback time matches `pw-top` busy figures within ±10 %. Hidden-window CPU stays within the S08.06 budget.

**Plan.** R44, S17. It is the foundation that every later cost claim is measured with.

### 29 · Measurement mode with test sweeps — *Build later, extends R24*

**Done well.** Play an exponential sine sweep (Farina method) through the chosen output, record it through a user-selected microphone, and deconvolve to get the impulse and frequency response. Average several sweeps, and offer an optional calibration file for the microphone. Results feed R24's measurement cards and can become an R34 correction IR. Without a microphone, an electrical loopback (output to line in) still verifies SoniX.Pro's own processing.

**Risks.** It needs microphone access. That conflicts with the Qubes scope (R12: no microphone attachment), so it must be opt-in, never on by default and clearly scoped. Room measurements need care, so the UI must teach a basic procedure.

**Gate.** In electrical loopback the measured response of a known EQ preset matches its rendered response within ±0.5 dB from 30 Hz to 18 kHz. The measured latency matches the R44 readout within 1 ms. Capture stops and releases the microphone when the panel closes, checked with a server inventory.

**Licensing.** Original code. The Farina sweep is a published method.

**Compare.** Neither EasyEffects' README nor FxSound's site states a measurement mode. REW is the common external tool.

**Plan.** R24 extended, S23.

## Trust and polish

### 30 · One-click diagnostics report — *Merge into R10*

Already S08.05 (exported build, format, backend and timing fields, with excluded fields asserted absent). This note adds: include the R44 latency and CPU ledger and the R35 sink format and dither state, with the same exclusion test.

### 31 · Screen reader and full keyboard support — *Merge into R09*

Already S08.01–S08.03 and S08.08. Every new control in Phase G must repeat the Orca and keyboard audit. Each Phase G sprint gate below includes that step.

### 32 · Flatpak and AUR packaging, plus a first-run guided setup — *Build later*

**AUR.** `packaging/arch/PKGBUILD` already exists (S06.09). Publishing it to the AUR needs an AUR account and a `-git` or release package. This is a release task for after S06.10 passes.

**Debian.** Already S09.01.

**Flatpak — feasibility spike.** SoniX.Pro is a PipeWire client that loads an LV2 bundle into its own filter. In a Flatpak sandbox it needs access to the PipeWire socket (`--filesystem=xdg-run/pipewire-0`) and the ability to create and link nodes. Creating and linking may be restricted by PipeWire's access control for sandboxed clients. That is **unverified** and must be tested before committing to Flatpak. The gate: the routing session test (`tests/routing-session.sh` logic) passes from inside the sandbox on CachyOS and Ubuntu.

**First-run guide.** Three steps on first launch only: choose the output and headphones-or-speakers (which sets crossfeed and the guard defaults), play something and press Power, then try Fair compare. It is skippable, keyboard and Orca reachable, and it respects R01 (off until the user enables it).

**Plan.** S24 rows: AUR publication, a Flatpak spike, and the first-run guide.

## Licensing summary

| Component | Licence | Use |
|---|---|---|
| ITU-R BS.1770, EBU R128 and Tech 3341/3342 | Free public standards | Loudness, true-peak and LRA definitions and test signals |
| RBJ Audio EQ Cookbook | Public | Biquad formulas (already used) |
| PFFFT / KissFFT | BSD-like / BSD-3 | FFT for convolution and analysis (choose one in S17.02) |
| FFTConvolver | MIT | Optional reference for partitioned convolution |
| libbs2b | MIT | Crossfeed reference; original implementation preferred |
| libebur128 | MIT | Offline test measurement only |
| pystoi | MIT | Offline speech-intelligibility test only |
| AutoEq code | MIT | Format reference |
| AutoEq repository | LICENSE file is MIT ("Copyright (c) 2018-2022 Jaakko Pasanen") | The repository licence is MIT, but whether it covers the third-party measurements is not stated. Do not bundle results until confirmed |
| OPRA EQ data | CC BY-SA 4.0 | Optional model list with attribution, shipped as a separate data file |
| MIT KEMAR HRTF | Free with no restrictions, authors must be cited | Usable for R37 with citation |
| SADIE II HRTF | Apache 2.0, cite the paper | Usable for R37 with citation |
| FxSound app | AGPL-3.0 | Behaviour reference only; never copied or linked |
| FFTW, zita-convolver, LSP, Calf, EasyEffects | GPL / LGPL | Behaviour reference only; never copied or linked |

## Recommended order

The owner approved an interleaved, bottom-to-top order on 21 November 2026. It is kept in one place, the plan's [approved build order](../DEVELOPMENT-PLAN.md#approved-build-order), so this note does not repeat it. In short, the order is S06.10, then S07, then S14 (true-peak and LUFS), then S17 (foundations), then S18 (loudness and level guard), before the committed S08 audit and v1 qualification.

## Competitor capability audit (from plan v2.0)

The comparison uses each project’s public documentation, release notes and issue tracker as of 20 November 2026. It is a feature-presence survey, not a listening or quality comparison. Re-check each cell against a pinned release before citing it outside this plan. FxSound targets Windows; EasyEffects is the most widely used PipeWire effects host on Linux. [FxSound](https://github.com/fxsound2/fxsound-app) · [EasyEffects](https://github.com/wwmm/easyeffects)

| Capability | FxSound | EasyEffects | SoniX.Pro v1.0 plan | Now covered by |
|---|---|---|---|---|
| Keep processing with the window closed | Runs from the tray in the background | Can run as a background service | Quit releases the route; no close-to-background mode | R15 |
| Restore the previous session at launch | Restores last state and can start with the OS | Restores last state; can start with the session | R01 starts disabled on first launch; later launches unspecified | R16 |
| Bound total boost; true-peak ceiling | Single output gain; no stated true-peak limit | Limiter/maximizer plugins configurable by the user | Sample-peak limiter; true-peak deferred in PRD gates | R17 |
| Loudness metering (LUFS) | Not offered | Level meter with loudness readouts | Peak meters in dBFS; LU only inside audition (R07) | R18 |
| Layered presets (device + content) | One active preset; per-device recall | Per-device preset autoload | One preset bound per device (R08) | R19 |
| Headphone correction from AutoEQ | Not offered | Imports parametric EQ files, used with AutoEQ output | R14 advanced import of “a documented format” | R20 |
| Bluetooth codec and profile display | Not offered | Not offered in the main UI | Status shows backend and format only (R10) | R21 |
| System tray | Primary control surface | Relies on background mode and desktop integration | Tray optional; S05.09 checks Quit without a tray | R22 |
| Global hotkeys | Configurable shortcuts for on/off and presets | Not a core feature | Not planned | R23 |
| Shareable measurement evidence | Not offered | Not offered | Evidence stays in qualification records | R24 |

## References

Each entry gives what it was used for and whether it was **read in this research** (fetched on 21 November 2026 and checked against the claim) or **cited from background knowledge** (a well-known source whose page could not be checked here). Papers in the second group should be read in full before their numbers become gates.

### Read in this research

| # | Source | Link | Used for | Check |
|---|---|---|---|---|
| R1 | ITU-R BS.1770, *Algorithms to measure audio programme loudness and true-peak audio level* (BS.1770-5, 11/2023) | https://www.itu.int/rec/R-REC-BS.1770 | Ideas 1, 5, 27: K-weighting, LUFS, true-peak | Page title and edition confirmed |
| R2 | EBU R 128, *Loudness normalisation and permitted maximum level of audio signals* (v5.0, 11/2023) | https://tech.ebu.ch/publications/r128 | Ideas 5, 17: loudness targets | Title confirmed |
| R3 | EBU Tech 3341, *"EBU Mode" metering to supplement EBU R 128* | https://tech.ebu.ch/publications/tech3341 | Ideas 1, 5: meter conformance signals (±0.1 LU gate) | Title confirmed |
| R4 | EBU Tech 3342, *Loudness range* (v4, 11/2023) | https://tech.ebu.ch/publications/tech3342 | Idea 17: LRA gate for night mode | Title confirmed |
| R5 | R. Bristow-Johnson, *Audio EQ Cookbook* (W3C Note, 8 June 2021) | https://www.w3.org/TR/audio-eq-cookbook/ | Ideas 2, 23: biquad formulas (already used by the engine) | Confirmed |
| R6 | B. Mikhaylov, *Bauer stereophonic-to-binaural DSP* (bs2b) | https://bs2b.sourceforge.net/ | Idea 10: crossfeed model | Confirmed |
| R7 | KissFFT | https://github.com/mborgerding/kissfft | S17.02 FFT option | Revised BSD licence confirmed |
| R8 | PFFFT | https://bitbucket.org/jpommier/pffft | S17.02 FFT option | **Page not readable** (script-only page); licence still to confirm in S17.02 |
| R9 | FFTConvolver | https://github.com/HiFi-LoFi/FFTConvolver | Idea 12: partitioned convolution reference | MIT licence confirmed |
| R10 | libebur128 | https://github.com/jiixyj/libebur128 | Offline loudness test measurement | MIT licence confirmed |
| R11 | pystoi | https://github.com/mpariente/pystoi | Idea 16: STOI in offline tests | MIT licence confirmed |
| R12 | W. Gardner and K. Martin, *HRTF Measurements of a KEMAR Dummy-Head Microphone* (MIT Media Lab, 1994) | https://sound.media.mit.edu/resources/KEMAR.html | Idea 15: HRTF data and its terms | Terms of use confirmed |
| R13 | SADIE II database (University of York) | https://www.york.ac.uk/sadie-project/database.html | Idea 15: HRTF data and its licence | Apache 2.0 confirmed |
| R14 | ITU-T H.870, *Guidelines for safe listening devices/systems* (03/2022) | https://www.itu.int/rec/T-REC-H.870 | Idea 27: listening-dose guidance | Title and edition confirmed |
| R15 | US 5,930,373, *Method and system for enhancing quality of sound signal* (Shashoua and Glotter, Waves) | https://patents.google.com/patent/US5930373A | Idea 6: harmonic bass patent status | Filed 1997-04-04; listed as expired 2017-04-04 |
| R16 | PipeWire filter-chain module | https://docs.pipewire.org/page_module_filter_chain.html | Engine host; builtin, LV2, SOFA and ebur128 nodes | Confirmed (1.6.11 docs) |
| R17 | PipeWire properties manual (`pipewire-props(7)`) | https://docs.pipewire.org/page_man_pipewire-props_7.html | Idea 13: `dither.method` and `dither.noise` | Options and default confirmed (1.6.11 docs) |
| R18 | Audio Engineering Society e-library entry 10211 (exponential swept-sine measurement) | https://www.aes.org/e-lib/browse.cfm?elib=10211 | Idea 29: sweep measurement | The abstract matches the swept-sine method; title and authors were not shown |
| R19 | WHO, *Global standard for safe listening venues and events* (2022) | https://www.who.int/publications/i/item/9789240043114 | Idea 27: background only (it is about venues, not devices) | Title confirmed |
| R20 | EasyEffects | https://github.com/wwmm/easyeffects | Competitor effect list; GPL-3.0-or-later | README read |
| R21 | AutoEq | https://github.com/jaakkopasanen/AutoEq · [LICENSE](https://github.com/jaakkopasanen/AutoEq/blob/master/LICENSE) | Idea 11: format, sources, licence | README and MIT LICENSE read |
| R22 | OPRA | https://github.com/opra-project/OPRA | Idea 11: model list, CC BY-SA 4.0 data | README read |
| R23 | FxSound website and app | https://www.fxsound.com/guide · https://github.com/fxsound2/fxsound-app | Competitor claims; AGPL-3.0 | Website and README read |

### Cited from background knowledge (not re-read here)

| # | Source | Link | Used for | Status |
|---|---|---|---|---|
| B1 | A. Farina, "Simultaneous measurement of impulse response and distortion with a swept-sine technique", AES 108th Convention, 2000 | https://www.aes.org/e-lib/browse.cfm?elib=10211 (R18) | Idea 29 | Abstract matches; full paper not read |
| B2 | D. Giannoulis, M. Massberg, J. D. Reiss, "Digital Dynamic Range Compressor Design — A Tutorial and Analysis", *JAES* 60(6), 2012 | https://doi.org/10.17743/jaes.2012.0001 | Ideas 3, 4, 8: compressor gain computer and ballistics | **DOI did not resolve here**; check before relying on it |
| B3 | C. H. Taal, R. C. Hendriks, R. Heusdens, J. Jensen, "An Algorithm for Intelligibility Prediction of Time–Frequency Weighted Noisy Speech" (STOI), *IEEE TASLP*, 2011 | https://doi.org/10.1109/TASL.2011.2114881 | Idea 16 gate | DOI resolves to IEEE Xplore 5713237; the page content could not be read |
| B4 | S. H. Linkwitz, "Active Crossover Networks for Noncoincident Drivers", *JAES*, 1976 | Not checked | Ideas 4, 9: LR4 crossovers | Not checked |
| B5 | R. A. Wannamaker, "Psychoacoustically Optimal Noise Shaping", *JAES*, 1992 | Not checked | Idea 13 (PipeWire's `wannamaker3` mode is named after it) | Not checked |
| B6 | E. Larsen and R. M. Aarts, *Audio Bandwidth Extension* (Wiley, 2004) | Not checked | Idea 6: missing-fundamental bass | Not checked |
| B7 | W. G. Gardner, "Efficient Convolution without Input-Output Delay", *JAES*, 1995 | Not checked | Idea 12: non-uniform partitioned convolution | Not checked |
| B8 | B. B. Bauer, "Stereophonic Earphones and Binaural Loudspeakers", *JAES*, 1961 | Not checked | Idea 10: crossfeed origin (implemented by R6) | Not checked |
| B9 | Kaiser-window half-band FIR design (standard DSP texts, for example Oppenheim and Schafer, *Discrete-Time Signal Processing*) | Not checked | S17.01 oversampler | Textbook method |

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
