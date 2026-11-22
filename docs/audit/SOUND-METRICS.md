# SoniX.Pro | Sound metrics audit and plan holes

**21 November 2026** · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

The owner liked the sound on the reference rig (ATH-M50x, Behringer UMC22, CachyOS) and asked for a check that the ears are not being fooled. This note measures the engine on `main` (`44ab495`) with fixed synthetic signals, then lists holes in the plan. Nothing here changes behaviour. The proposals at the end need the owner's approval before they enter the plan.

**How to reproduce.** `make build/sonix-render && python3 tests/metrics.py` prints every number below in about 3 s (needs NumPy). The processor code under test is the same `native/processor.cpp` the LV2 bundle is built from. `bash tests/rig-check.sh PRESET.json` repeats the report on the rig and also proves that the live PipeWire route plays exactly what the offline renderer computes.

## 1. What the measurements show

| Check | Result | Verdict |
|---|---|---|
| Neutral chain against input, aligned | bit exact (residual −600 dBFS), latency 71 frames = 1.48 ms at 48 kHz | ✅ |
| Bypass after an engaged, limiting chain | bit exact 20 ms after the switch | ✅ |
| Single EQ band +3 dB at its centre | +3.00 dB (spec ±0.25) | ✅ |
| Limiter sample peak | never above 0.98 (−0.18 dBFS) | ✅ |
| Limiter distortion while limiting 12 dB, 25 Hz to 1 kHz | THD under −95 dB | ✅ |
| Digital silence in, all boosts on | silence out, no denormal cost | ✅ |
| Limiter at **20 Hz** | THD **1 %** (−40 dB) | ⚠️ the 20 ms hold is shorter than a 20 Hz half-cycle (25 ms), so gain ripples inside each cycle |
| **True peak** after the limiter | **+1.07 dBTP** on a hot pink master with +6 dB; **+2.83 dBTP** worst case (fs/4 sine at 45°) | ❌ sample-peak limiter only; DACs and Bluetooth decoders see overs. R17 (S14) is necessary, not optional |
| Flat on a master peaking at −0.1 dBFS | limiter takes 0.08 dB | ⚠️ "Flat" is not bit-transparent for modern loud masters |
| **Graphic EQ: all ten bands +6 dB** | **+9.0 dB** in the middle, max error **3.1 dB** | ❌ adjacent Q 1.35 bands add up; the drawn curve is honest, the sliders are not |
| Graphic EQ: all bands +12 dB | **+18.9 dB**, max error 6.9 dB | ❌ |
| Graphic EQ: alternate +6/−6 | centres reach only ±4 dB | ❌ |
| Ambience 10 on centred (mono) content | comb ripple **−2.6 to +3.1 dB**, teeth every 24 Hz (41 ms cross-delay, feedback 0.24) | ⚠️ colours vocals; it is a slap echo, not a room |
| Dynamics 10 | +8.3 dB drive into the limiter; crest factor 13.8 → 10.9 dB | ⚠️ it reduces dynamics; the name says the opposite |

### Loudness: the main reason ears can be fooled

Integrated loudness (ITU-R BS.1770, gated) against bypass, on the same pink noise:

| Setting | Change |
|---|---|
| Flat / Warm / Cinema | 0.0 / −1.5 / −1.0 LU |
| Speech | **+3.1 LU** |
| Dynamics 10 alone | **+8.0 LU** |
| Width 10 alone | **+3.3 LU** |
| Clarity 10 alone | +2.1 LU |
| Bass 10 alone | +1.0 LU |

**The owner's listening preset (rig run, 23 November):** **+9.23 LU** louder than bypass on pink noise; on a hot master the limiter takes **13.9 dB** of gain reduction and the true peak is +1.09 dBTP; the tone boost peaks at **+18.5 dB** where the highest EQ slider says +8 dB (Bass/Clarity plus band overlap).

A level difference of 0.5 to 1 dB is enough for most listeners to prefer the louder side, even when nothing else changed. Level-matched A/B (S07.04) is not built yet, so every listening verdict so far, including today's, compares a louder path against a quieter one. The verdict is not wrong, but it is not proof yet.

## 2. Holes in the plan and the ambition

1. **No blind, level-matched comparison protocol.** S07.04 allows 1 LU between A and B. That is still enough to bias preference. Match within 0.2 LU for audition, and add a hidden ABX mode (randomised, the listener does not know which side is which, 10+ trials, score shown at the end). Without it, "beats FxSound" cannot be shown.
2. **"Beat FxSound on output quality" has no definition.** FxSound mostly sells loudness and excitement. Define the win as: at matched loudness, listeners prefer SoniX.Pro in blind trials, and SoniX.Pro measures cleaner (true peak, THD, null at neutral). Record both on a measurement card (R24).
3. **The graphic EQ does not do what the sliders say.** Fix with an interaction-compensated graphic EQ: solve the ten band gains so the response at each centre equals its slider (known method: Välimäki and Liski, "Accurate cascade graphic equalizer", IEEE SPL 2017), within ±0.5 dB. S14.01's "combined boost cap" must use the real response, not the slider sum, or it will be off by 3 to 7 dB.
4. **True-peak overs are real today.** Until S14 lands, keep presets below the ceiling. When R17 lands, default to −1 dBTP for Bluetooth and other lossy outputs (EBU R128 practice).
5. **Limiter hold.** Raise the hold from 20 ms to at least 30 ms, or make it follow the lowest frequency present, so 20 Hz bass is clean. The 20 ms value was approved in PR #12, so this needs the owner's decision.
6. **Flat must be bit exact.** Make the neutral gate "nulls at −∞ on any legal input", for example by engaging the limiter only when the total boost is above 0 dB.
7. **Ambience and Dynamics are misnamed or under-designed.** Ambience is one 41 ms cross-channel echo that combs centred sound. Dynamics is a drive into the limiter. No plan row redesigns either. Either rename them honestly ("Echo", "Loudness") or replace them (decorrelated early reflections; a real compressor) with null, comb-ripple and crest-factor gates.
8. **Width widens the bass and adds +3.3 LU.** R32 fixes the bass, but only at S21. Until then, cap Width in factory presets.
9. **Scope against one engineer.** The 24-week estimate covers S01 to S12 only. R15 to R44 add twelve more sprints, S13 to S24 (about 24 weeks more at the same pace), plus the separate DAW. EasyEffects already ships most Phase G stages (multiband, convolver, crossfeed, de-esser, bass enhancer, loudness) on PipeWire. Competing on stage count is a losing race. The real edge is honesty and safety: matched blind A/B, true-peak-safe output, measurement cards, routing that never leaks, presets that survive. Suggest a v1 freeze at S07, S14, S18 and device classes (below), and pull S19 to S23 only when users ask.
10. **The rig cannot prove the low-noise gates.** The UMC22 is 16-bit (about −90 dB analog floor). Gates of −90, −100 and −120 dB (S17, S20, S23) must stay digital tests; analog loopback can only check response and latency. One headphone (M50x) also cannot tune presets for everyone, which is what the device layer is for.
11. **Only 44.1 and 48 kHz are tested.** USB DACs often run at 96 or 192 kHz. Add 96 kHz to the fixtures, and test a graph rate change while playing.

## 3. Device-aware behaviour (owner question, 21 November)

**What exists today.** `session.eligible` accepts any sink that has front-left and front-right. The filter is fixed stereo (FL, FR). `studio.kind` guesses an icon from the node name (Bluetooth or headset → headphones, HDMI/DisplayPort → monitor, else speaker). Presets can be bound per output (S06). The plan adds: Bluetooth codec display (R21), crossfeed on outputs the user tags as headphones (R33), a per-output level ceiling (R43), and headphone AutoEQ by model (R20).

**What PipeWire can and cannot tell us.** It reports `device.form-factor` (internal, speaker, headphone, headset, handsfree, hdmi, tv…), the bus (USB, Bluetooth, PCI), the active port (for example a laptop's Speaker vs Headphones jack), channel count and rate, and the Bluetooth profile and codec. It cannot see what is plugged into a USB interface or an AV receiver: the UMC22 output could be studio monitors or the M50x. So detection can only suggest. The listener confirms once per output ("What is connected here?") and SoniX.Pro remembers it.

| Device class | Missing today | What should change |
|---|---|---|
| 5.1 / 7.1 speakers, HDMI to an AVR | The stereo filter takes over a surround sink; films played into it are **downmixed to stereo** and centre, LFE and surrounds go silent | Never downmix silently. Short term: on a sink with more than two channels, warn and offer Bypass. Later: process FL/FR and pass the other channels untouched, then optional bass management (80 Hz LFE crossover). Bitstream passthrough (AC-3/DTS) must never be routed through the filter |
| Studio monitors and "reference" headphones | No reference mode | A Reference class: EQ only for room or speaker correction (R34, R20), character knobs locked at 0, Flat bit exact, limiter idle unless boosted |
| Laptop internal speakers | Bass boost drives small drivers into distortion | A low-frequency guard: high-pass near 120–150 Hz, cap low boost, prefer harmonic bass (R29) |
| Bluetooth A2DP | Lossy codec; overs clip after decode; 100–250 ms latency | −1 dBTP ceiling by default; show codec (R21); latency shown in R44 |
| Bluetooth headset (HFP) profile | Warning only | Bypass enhancement automatically while in the call profile, restore after |
| USB DAC / interface | 96–192 kHz untested; users may expect bit-perfect | Test high rates; state clearly that only Bypass is bit-perfect |
| Headphones (closed, open, IEM) | Crossfeed and AutoEQ come late (S15, S21) | Default crossfeed off; IEM class gets a lower level ceiling (R43), because IEMs are far more sensitive |
| Hearing safety | Ceiling is relative only | Keep R43, and add a per-class default ceiling |

**Where it fits.** Proposed new requirement **R45 · Output classes**: suggest a class from PipeWire properties, ask once, remember per output, and apply class defaults through the device layer. Suggested placement:

- **S07.07** (small, safety): warn and offer Bypass on sinks with more than two channels and on the HFP profile.
- **S16.04–S16.05**: classify each output and apply class defaults (ceiling, low-frequency guard, reference lock).
- **S21**: crossfeed and IEM defaults use the class.
- **S24 spike**: multichannel processing and bass management, with a build or drop decision.

## 4. Proposed plan changes (need approval)

| # | Change | Where |
|---|---|---|
| P1 | Audition match within 0.2 LU (not 1 LU) and a hidden ABX mode with a score | S07.04, new S07.08 |
| P2 | Interaction-compensated graphic EQ: each centre within ±0.5 dB of its slider | S07 or S14, before S14.01 |
| P3 | S14.01 boost cap measured on the real response | S14.01 |
| P4 | Limiter hold ≥30 ms; THD at 20 Hz under −80 dB while limiting | S14.02 |
| P5 | Neutral gate is bit exact on any legal input, including masters at 0 dBFS | S07 gate |
| P6 | Redesign or rename Ambience and Dynamics, with comb-ripple and crest-factor gates | S07.02–S07.03 |
| P7 | Default −1 dBTP on Bluetooth and lossy outputs | S14.02 |
| P8 | R45 output classes and multichannel safety | S07.07, S16, S21, S24 |
| P9 | 96 kHz fixtures and a live rate-change test | S08 |
| P10 | v1 scope freeze after S18 plus R45; re-estimate the calendar | Plan schedule |

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
