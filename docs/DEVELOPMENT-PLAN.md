# SoniX.Pro | Phase and sprint delivery plan

**Planning draft v2.4 · 21 November 2026** · supersedes v2.3 of the same date

**Delivery owner** — TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

The plan delivers a native Linux playback enhancer, beginning with a CachyOS hardware alpha. Each row in the sprint register represents **one proposed atomic Git commit** and includes the observation that makes it reviewable. All implementation rows are planned. The product contract and quality budgets are in the [PRD](PRD.md).

## What v2.0 changes

v2.0 keeps the v1.0 sprint register (S01–S12) and its requirement mapping unchanged. It adds three things:

1. **Implementation status.** The `feature/linux-studio` branch delivered an early desktop studio ahead of the planned order. The status table below records which rows that work touches. A row stays open until its own verification evidence is attached.
2. **A capability audit against FxSound and EasyEffects.** The audit asks which everyday conveniences listeners expect from a playback enhancer and which of them the v1.0 plan leaves out.
3. **Proposed requirements R15–R24 and a proposed Phase F (S13–S16).** These are **proposals only**. They are not part of the [PRD](PRD.md) contract, carry no release commitment and need owner approval before any row is scheduled. Approving one means first adding it to the PRD with its acceptance case, then moving its sprint rows into an existing or new phase.

## What v2.4 changes

On 21 November 2026 the owner **approved R15–R44** and asked that every approved feature be built bottom to top, at the layer it depends on, rather than all at the end. v2.4 records that decision.

1. **Approved.** R15–R44 are now approved requirements and are listed in the [PRD](PRD.md#approved-additions-r15r44). R37 (virtual speakers) and R39 (spectral-balance assist) are approved as **investigations**: their spike rows run, and their build rows wait for a recorded build decision. Phases F and G stay as sprint groupings, but they are no longer unscheduled.
2. **One build order.** The [approved build order](#approved-build-order) below interleaves S13–S24 with S07–S12 by dependency. For example, true-peak limiting and loudness metering (S14) are built right after the effects sprint (S07), because they protect every later stage. S01–S12 keep their rows and gates, and only the position of the new sprints is decided here.
3. **Linear-phase EQ (R25)** is an opt-in "music mode". It has a recorded exception to the 20 ms wired-latency target, and the default chain stays low-latency.
4. **Headphone correction covers the widest set of models.** The user-file import (R20) plus a separately shipped OPRA model list (S15.05, CC BY-SA 4.0 with attribution). AutoEq results are still not bundled until their licence is confirmed.

## What v2.3 changes

v2.3 adds two things and leaves the committed sprint register (S01–S12) and its order unchanged.

1. **Proposed requirements R25–R44 and a proposed Phase G (S17–S24).** They come from the [feature and algorithm research](research/FEATURE-RESEARCH.md), which studies 32 ideas for method, CPU cost, risks, measurable gates, licensing and competitor presence. Eleven of the ideas were already covered by R07–R13, R17, R20 and R22–R24, so they are merged into those rows rather than added again. Like R15–R24, every new requirement is a **proposal only**. Phase G starts after Phase E and needs the owner's approval of each requirement and its PRD entry.
2. **A shared project state file.** [STATE.md](STATE.md) records the current sprint and row status, what has been verified on hardware versus in the cloud only, open PRs and branches, pending human checks, decisions and conventions. [AGENTS.md](../AGENTS.md) at the repository root points any contributor or coding agent to it. Updating it is now part of every sprint review and gate (see *Sprint review* below).

## What v2.2 changes

v2.2 adopts the final [studio design](design/STUDIO-CONSOLE.md). The window has two scenes. **Sound** holds the EQ, character knobs and output meters. **Routing** holds outputs, per-app rules, headphone correction and app behaviour. Actions use a minimal line-icon set with beginner tooltips, and text stays only where it is needed. S05.11 and S05.14 are restated, and S05.15–S05.16 are added. Controls for proposed requirements R15–R24 stay hidden until each requirement is approved. The engine contract is unchanged.

## What v2.1 changes

v2.1 replaces the tabbed Effects/Equalizer window with a single studio console, specified in [Studio console design](design/STUDIO-CONSOLE.md). EQ bands become vertical faders under a live response curve, the character effects become rotary knobs, and the output meters move beside the master fader. The S05 rows are restated for the console and S05.11–S05.14 are added. S07.05 and S08 gain console-specific checks, and S08.08 is added for contrast and colour independence. The engine contract, requirement IDs and sprint order are unchanged.

## Implementation status at v2.0

The studio work replaces the CLI-only prototype with a GTK 4 window and an original C++ processor running inside a client-owned PipeWire filter. The PRD proposed Qt 6 as a starting choice. GTK 4 is the implemented choice and should be confirmed at the S01.06 architecture decision. Evidence comes from the commits on `feature/linux-studio` and `make check`. Hardware evidence is still outstanding.

| Area | Delivered on the studio branch | Rows touched | Still open before the row can close |
|---|---|---|---|
| Routing | Session-owned stereo sink, default switch after both channels link, moving default-following players, restoring the previous default on Disable/Quit, cleanup after an engine kill | S02.02, S02.04, S02.05, S02.07, S03.05 | Pin/follow policies, waiting state, server restart, suspend/resume, physical-rig runs (S03) |
| DSP | Ten-band EQ, presence/ambience/width/dynamic boost/bass effects, master gain, 0.98 sample-peak ceiling, dry bypass, output peak meters | S04.01–S04.06, S04.07 (output only), S07.01–S07.03 (partial) | Tolerance fixtures at 44.1/48 kHz, smoothing measurement, latency vs baseline, level-matched audition |
| Desktop | GTK 4 window with live controls, enable/bypass/disable/quit | S05.01, S05.03, S05.05–S05.09 | Single-instance focus, follow/pin UI, retry flow, Orca and keyboard audit (S08). v2.1: the tabbed sliders and strip meters are superseded by the studio console, so S05.05–S05.07 reopen against S05.11–S05.14 |
| Presets | Named user presets under XDG config, failed-save and retried-write tests | S06.01–S06.03 | Versioned schema, import/export, device binding, migration |
| Packaging | Desktop launcher installed by `make install` | S06.08 | Arch package recipe and CachyOS qualification run (S06.09–S06.10) |
| Verification | Private PipeWire/WirePlumber/Broadway session test driving the GUI and measuring the monitor | Supports S02, S04, S05 | Physical hardware, Bluetooth, suspend/resume, other distros |

## Capability audit against FxSound and EasyEffects

The comparison uses each project’s public documentation, release notes and issue tracker as of 20 November 2026. It is a feature-presence survey, not a listening or quality comparison. Re-check each cell against a pinned release before citing it outside this plan. FxSound targets Windows; EasyEffects is the most widely used PipeWire effects host on Linux. [FxSound](https://github.com/fxsound2/fxsound-app) · [EasyEffects](https://github.com/wwmm/easyeffects)

| Capability | FxSound | EasyEffects | SoniX.Pro v1.0 plan | v2.0 proposal |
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

## Approved requirements R15–R24

**Status: approved 21 November 2026** (v2.4). They were proposed in v2.0 and are now in the [PRD](PRD.md#approved-additions-r15r44). Each row keeps v1.0 safety rules: the route stays owned and recoverable (R04), OS volume stays with the OS (R05), and every essential action stays reachable without a tray (R09).

| ID | User-visible contract | Acceptance case | Interacts with |
|---|---|---|---|
| R15 · Background mode | An opt-in setting keeps the engine active when the window closes. A visible indicator and an explicit Quit remain available. Default stays “closing the window quits”. | With the option on, close the window during playback: audio stays enhanced and a status surface shows Active. Quit from that surface releases the route as R04 requires. With the option off, closing behaves as Quit. | R04, R09, R22 |
| R16 · State restore on launch | After the first run, an opt-in setting restores enabled state, output policy and active preset on launch, including login autostart. A pinned device that is absent enters Waiting rather than falling back. | Enable, choose a preset, log out and back in: the same route and response return without user action. Remove the pinned device first: launch enters Waiting and plays nothing on another endpoint. | R01, R02, R03, R08 |
| R17 · Gain limits and true-peak limiter | Cap the combined preamp, EQ and effect boost at a configured maximum and show remaining headroom. Offer an oversampled true-peak ceiling in dBTP alongside the sample-peak limiter. | Stack maximum boosts: the cap holds and the UI reports it. Intersample-peak fixtures stay under the dBTP ceiling measured with ≥4× oversampling. Added latency is recorded separately from S01.04. | R06, S04.05, S07.05 |
| R18 · Loudness metering | Show momentary, short-term and integrated loudness in LUFS following ITU-R BS.1770, with reset. | Calibrated EBU R128 test signals read within ±0.1 LU. Metering runs outside the audio callback and stays within the S08.06 idle budget when hidden. | R06, R07, S08.04 |
| R19 · Layered presets | A preset can stack a device layer (correction), a listening layer (taste) and live tweaks. The UI shows each layer and the resolved result. Portable export carries listening layers only. | Switch devices: the device layer changes and the listening layer stays. Export/import on a second install reproduces the listening response. A layer edit changes only that layer. | R08, R14 |
| R20 · AutoEQ import | Import a user-supplied AutoEQ parametric profile, preview the curve and required preamp, then apply it as a device layer. Bundling AutoEQ data waits for a licence review. | Import a known profile and compare rendered response per channel at 44.1/48 kHz. Unsupported filter lines are reported with their line numbers. Cancel restores the previous layer. | R14, R19, S12.02 |
| R21 · Bluetooth codec display | For a Bluetooth output, show the active profile and codec read from PipeWire device properties. Warn when the output drops to a headset (call) profile. Display only; no codec switching. | Connect an A2DP headset: codec and profile match `pw-dump`. Start a call that switches to a headset profile: the warning appears and clears afterward. | R10 |
| R22 · Tray | An optional StatusNotifierItem offers enable/disable, bypass, preset choice, open window and Quit. Its absence hides no function. | On a desktop with a tray host, every tray action matches the window action and engine state. On one without a host, the app starts normally and logs nothing alarming. | R09, R15, S05.09 |
| R23 · Hotkeys | Opt-in global shortcuts for enable, bypass and next preset through the desktop GlobalShortcuts portal. No input monitoring outside the portal. | Bind each action on a Wayland session with portal support and verify the engine state change. Without portal support the setting explains why it is unavailable. | R09 |
| R24 · Measurement cards | Export a card (image plus machine-readable data) for a preset and output: rendered frequency response, added latency, peak and loudness readings, build revision and test date. Exclude device serials, paths and app titles. | Generate a card from the deterministic fixture: values match the qualification run. Inspect the data file: excluded fields are absent. | R10, S08.05 |

## Approved requirements R25–R44

**Status: approved 21 November 2026** (v2.4), with R37 and R39 approved as investigations. They are in the [PRD](PRD.md#approved-additions-r15r44). Each keeps the v1.0 safety rules (R04, R05, R09). Each new processing stage also follows three engine rules: it is neutral (null-testable) at its off position, it reports its added latency to the latency ledger (S17.03), and it runs before the final limiter, which always has the last word. Method, cost and licensing for each row are in the [research note](research/FEATURE-RESEARCH.md); the number in brackets is the idea number there.

| ID | User-visible contract | Acceptance case | Interacts with |
|---|---|---|---|
| R25 · Linear-phase EQ mode [2] | An opt-in "music" mode applies the same EQ curve without phase shift. The UI shows its added latency. The default stays the low-latency biquad mode. | Magnitude matches the biquad curve within ±0.1 dB from 40 Hz to 18 kHz, group delay is constant within ±1 sample, and switching modes is click-free. Has an approved exception to the 20 ms latency target (v2.4); the default chain keeps the target. | R06, S04.04, R44 |
| R26 · Dynamic EQ [3] | Up to four EQ bands can cut or boost only when their band level crosses a threshold. | Stepped tones follow the static curve within ±0.5 dB; attack and release reach 63 % within ±10 %; below threshold the band nulls against a static band. | R06, R27 |
| R27 · Multiband dynamics [4] | A 3- to 5-band compressor with Linkwitz-Riley crossovers, linked or independent stereo detection and capped make-up gain. | Below threshold the output nulls within −80 dB; each band's static curve matches within ±0.5 dB. | R07, R17 |
| R28 · Loudness normalization [5] | An opt-in slow loudness target (for example −16 LUFS) keeps songs and apps at a steady level, with a silence gate and a bounded correction range. Level-matched A/B freezes it while comparing. | On a fixture playlist mastered at −8, −14 and −23 LUFS, short-term output loudness is within ±1 LU of the target after 10 s. A classical excerpt moves less than 1 dB in any 2 s window. | R07, R18, R17 |
| R29 · Psychoacoustic bass [6] | A bass mode adds controlled harmonics so small speakers sound fuller without extra low-frequency excursion. | A 50 Hz tone yields 2f–4f harmonics within ±1 dB of the design and THD above 5f below −40 dB. Zero setting nulls. Patent check recorded before release. | S07.01 |
| R30 · Harmonic clarity [7] | A clarity mode adds upper harmonics with a measured THD ceiling. It shares the existing Clarity knob. | At maximum, THD+N on a 5 kHz tone at −12 dBFS stays at or below the ceiling; aliasing below 1 kHz stays under −90 dBFS. | S07.02 |
| R31 · De-esser [8] | Reduces sibilance in a split band only when it exceeds the broadband level. | On a speech fixture, sibilant segments drop by the set amount ±1 dB and other segments change by less than 0.5 dB. | R27 |
| R32 · Width with centred bass [9] | Width applies only above about 120 Hz, a correlation meter shows mono safety, and width is clamped when mono collapse is severe. | At width 1 the output nulls; side energy below the crossover is −60 dB or less; the correlation meter reads +1, 0 and −1 within ±0.02 on reference noise. | Width control |
| R33 · Headphone crossfeed [10] | Opt-in crossfeed with three strengths, enabled per output tagged as headphones. | A left-only impulse shows the specified delay (±1 sample), corner (±10 %) and level (±0.5 dB); a centred mono signal changes by less than 0.5 dB. | R19 |
| R34 · Convolution [12] | Load a user impulse response (room or speaker correction, or reverb) with its peak gain and preamp shown. | A unit impulse nulls better than −120 dB; a reference IR matches offline convolution within −100 dB; the S08.07 continuity run passes with a 2 s IR. | R17, R44 |
| R35 · Output format and dither [13] | Show the sink format and the dither method in effect. Add SoniX.Pro dither only where PipeWire provides none for a supported target. | The investigation records sink format and dither per qualified distro. If added: −90 dBFS tone at 16-bit shows no distortion products above the noise floor. | R10 |
| R36 · Soft-clip saturation [14] | An oversampled soft-clip stage with drive and mix, off by default, ahead of the limiter. | Drive 0 nulls; harmonics follow the shaper within ±1 dB; aliasing under 500 Hz below −90 dBFS on a 15 kHz tone. | R17 |
| R37 · Headphone virtual speakers [15] | Binaural virtual speakers at ±30° from a selectable HRTF set. Investigation first. | Interaural level and time match the chosen HRIR within ±0.5 dB and ±1 sample; a matched-loudness listening panel compares it against crossfeed and bypass. | R33, R07 |
| R38 · Speech and Night presets [16, 17] | Factory presets built from R27, R28, R30 and R31, which can be bound per app through R13. | Speech: speech-band ratio improves by the documented amount and STOI does not fall. Night: loudness range (EBU Tech 3342) falls by the documented amount and the loudest momentary loudness drops by 6 LU or more. | R13, S07.06 |
| R39 · Spectral-balance assist [18] | Held. If pursued: a local-only suggestion of a gentle tilt correction, never applied automatically. Genre classification is not planned. | No network calls (S08.05 privacy test); the same fixture always produces the same suggestion. | R10 |
| R40 · Curated preset library [22, 32] | An opt-in, validated index of community presets with author, licence and rendered response, plus an AUR release and a first-run guide. | A fuzzed corpus of 10,000 malformed files never crashes the app or changes the active preset; no network call happens until the library is enabled. | R08, S06.05 |
| R41 · Parametric EQ editor [23] | A second view of the EQ with up to 16 draggable bands (peak, shelves, passes, notch) and Q handles. The graphic view stays the default. | Each filter type's drawn curve matches the measured response within ±0.25 dB; every node is keyboard- and Orca-operable; a graphic preset opens with an identical response. | R06, R20, R09 |
| R42 · Spectrum and phase scope [24] | An optional analyser behind the EQ curve and a goniometer with the R32 correlation meter, both off by default. | A 1 kHz tone at −20 dBFS reads at 1 kHz ±1 bin and −20 dB ±0.5 dB; pink noise reads flat within ±1 dB; hidden-window cost is zero. | S08.04 |
| R43 · Listening-level guard [27] | A per-output loudness ceiling and surge guard, applied in DSP without touching OS volume. The UI says that it is relative unless calibrated. | A −30 LUFS to 0 dBFS step is held to the ceiling within 50 ms ±10 ms; switching outputs applies the right ceiling and leaves endpoint volume unchanged. | R05, R17, R28 |
| R44 · Latency and CPU readout [28] | Status shows total added latency and callback load; a detail panel lists each stage. | Latency matches an impulse loopback within 1 frame; callback time matches `pw-top` within ±10 %; the S08.06 idle budget holds. | R10, S08.06 |

**Merged ideas.** True-peak limiting (idea 1) stays R17. AutoEQ (11) stays R20, with an optional OPRA model list added as S15.05. Per-app presets (19) stay R13. Device auto-switch (20) is delivered by S06.06. Level-matched A/B (21) stays R07. Hotkeys (25) stay R23, the tray (26) stays R22, measurement sweeps (29) extend R24, diagnostics (30) stay R10 and accessibility (31) stays R09.

**Decisions recorded in v2.4.** All of R15–R44 are approved and placed by the build order below. R20 uses the user's file plus the OPRA list, and AutoEq results are not bundled. Still open, to be settled in the named sprint: whether R15/R16 change the R01 first-launch rule or only later launches (S13); whether R17’s true-peak limiter replaces or follows the sample-peak limiter (S14); and whether R23 targets only portal-capable sessions (S16).

## Schedule and dependencies

Planning assumption: one primary engineer with access to an audio test rig and scheduled distro/hardware QA. Use two-week sprints. Week numbers start at implementation kickoff. The 24-week sequence is a scope estimate. Hardware availability and Qubes backend feasibility determine actual release dates.

| Phase | Sprints | Weeks | Depends on | Exit decision |
|---|---|---|---|---|
| A · Feasibility and routing | S01–S03 | 1–6 | Reference devices, agreed fixtures | Demonstrate an independent stereo route, ownership cleanup and pin/follow recovery. |
| B · CachyOS alpha | S04–S06 | 7–12 | Working routing path | An installed graphical alpha changes live sound, saves a preset and returns control on Quit. |
| C · Daily-use features | S07–S08 | 13–16 | Reproducible DSP and GUI | Original effects, level-matched audition, Orca workflow and diagnostics meet their gates. |
| D · Linux v1 qualification | S09–S10 | 17–20 | Alpha and daily-use gates | Publish a tested support matrix for CachyOS, Ubuntu, Kali, Parrot OS and Qubes AppVM. Each entry needs its own result. |
| E · Advanced preview | S11–S12 | 21–24 | Qualified core release | Per-app profiles and headphone correction pass isolation and response tests. |
| F · Everyday convenience *(approved)* | S13–S16 | Interleaved, see below | The layer each sprint names | Each sprint passes its own gate at its place in the build order. |
| G · Sound quality expansion *(approved)* | S17–S24 | Interleaved, see below | The layer each sprint names | Each sprint passes its own gate at its place in the build order. R37 and R39 need a recorded build decision. |


### Approved build order

The owner approved R15–R44 on 21 November 2026 and asked for bottom-to-top delivery. Each sprint below starts only after the one before it passes its gate. A new sprint sits directly above the lowest layer it depends on, so no feature is left waiting at the top of the stack once its foundation exists. The 24-week estimate above covers S01–S12 only, so re-estimate after S06.10.

| Step | Sprint | Why it sits here |
|---|---|---|
| 1 | S06.10 | Finishes the CachyOS alpha (Phase B gate). |
| 2 | S07 · Effects and level-matched A/B | Committed Phase C. |
| 3 | S14 · True-peak limiter and LUFS meter (R17, R18) | Needs S04 and S07. It protects every later stage and provides the meter that S18 needs. |
| 4 | S17 · Shared DSP foundations and latency/CPU readout (R44) | Needs S04 and S14. The oversampler, FFT and latency ledger come before any stage that uses them. |
| 5 | S18 · Loudness normalization and level guard (R28, R43) | Needs S14 and S17. |
| 6 | S13 · Background, restore and tray (R15, R16, R22) | Needs S03, S05 and S06. Placed here so that S08's accessibility and endurance runs cover it. |
| 7 | S16 · Bluetooth codec, hotkeys and measurement cards (R21, R23, R24) | Needs S05. Placed before S08 for the same reason. |
| 8 | S08 · Accessibility, diagnostics and endurance | Committed Phase C. It now audits every control added in steps 2–7. |
| 9 | S09 · Debian-family qualification | Committed Phase D. |
| 10 | S10 · Qubes and the v1 decision | Committed Phase D. Linux v1 includes steps 2–8. |
| 11 | S11 · Per-app routing and presets (R13) | Committed Phase E. |
| 12 | S12 · Independent channels and headphone import (R14) | Committed Phase E. |
| 13 | S15 · Layered presets, AutoEQ and the OPRA model list (R19, R20) | Needs S06 and S12. |
| 14 | S19 · Dynamics, de-esser, dynamic EQ, Speech and Night (R26, R27, R31, R38) | Needs S17, S18 and S11 (per-app binding of the presets). |
| 15 | S20 · Harmonic bass, clarity and soft-clip (R29, R30, R36) | Needs S07 and S17.01. |
| 16 | S21 · Centred-bass width, crossfeed and the virtual-speaker spike (R32, R33, R37) | Needs S15 (device layer) and S17. |
| 17 | S22 · Parametric editor, analyser, phase scope and linear-phase music mode (R25, R41, R42) | Needs S05.12 and S17.02. |
| 18 | S23 · Convolution and measurement sweeps (R34, R24 extended) | Needs S17.02 and S22. |
| 19 | S24 · Dither study, preset library, first-run guide, Flatpak spike and AUR (R35, R39, R40, R11) | Needs S06.10 and S09. S24.06 (AUR) may run earlier as a release task, without code changes, once S06.10 passes. |

## Commit, attribution and integration policy

- A commit changes one independently reviewable behaviour, test fixture, packaging rule or document. Include the regression test that proves that behaviour in the same commit. If a row reveals two independently reversible behaviours, split it into suffixed IDs before implementation, e.g. S03.04a and S03.04b. Record the acceptance check for each.
- Use the exact subject proposed below or an equally specific imperative subject. Add the sprint ID, requirement ID and verification result to the message body. Stage only the relevant hunks. Every commit must build and pass the applicable tests on its own parent. An unavailable physical test is recorded as pending and blocks the relevant release claim.
- Preserve individual commits on the integration branch. Use fast-forward or a merge that retains them. Apply a focused correction or revert for a regression. Keep generated evidence with its tested revision and exact environment.
- Author and committer for TTox.Tech-maintained changes use the public project identity below. Set the identity in this repository’s local Git config. Use a textual sign-off and the website trailer on every project-owner commit. Cryptographic signing, if adopted later, requires a separately configured owner key.

```text
Author: TTox.Tech <contact@ttox.tech>
Committer: TTox.Tech <contact@ttox.tech>

feat(routing): pause a pinned route when its output disappears

Sprint: S03.02
Requirement: R03
Verification: Pinned USB unplug test passed on the reference rig.

Signed-off-by: TTox.Tech <contact@ttox.tech>
Project-Website: https://www.ttox.tech
```

**Sprint review.** Demo the user journey, attach test results and record unresolved blockers against their requirement. Before a gate decision is recorded, update [STATE.md](STATE.md) in the same PR: row statuses, the cloud-versus-hardware evidence table, open PRs and branches, pending human checks and any decision made. A gate is not passed until STATE.md says so. Routing changes require both a success path and a recovery path. Gate decisions are pass, hold, or limited preview with the affected environment listed. A failed core safety or routing gate holds release.

## Phase A · Feasibility and routing

### S01 · Establish the reference and choose the backend

**Inputs** — Current CLI prototype, CachyOS reference session, wired output and one removable device. **Requirements** — R01, R06, R10–R12.

| ID | One commit | Verification |
|---|---|---|
| S01.01 | `test(audio): add deterministic stereo reference fixtures` | Recreate impulses, silence, stepped tones and channel IDs with stable checksums. |
| S01.02 | `build(core): add the native Linux build target` | Clean clone builds an executable on the reference image. |
| S01.03 | `feat(probe): report audio session capabilities` | Identify PipeWire, standalone PulseAudio and unavailable sessions from fixtures. |
| S01.04 | `test(latency): measure direct wired playback delay` | Store 100 baseline impulses, rig details and median/p95. |
| S01.05 | `docs(qubes): record template audio capabilities` | Inspect the chosen multimedia AppVM as a normal user. Record actual backend and persistence path. |
| S01.06 | `docs(architecture): select the Linux playback integration` | Record graph approach, required runtime APIs, ownership model and hardware constraints. |
| S01.07 | `refactor(cli): retire the legacy non-Linux playback mode` | Verify Linux render/live commands still pass their smoke tests and runtime help describes the supported target. |

**Gate** — TTox.Tech can reproduce the baseline. A dated decision identifies the initial backend and any target needing a compatibility investigation.

### S02 · Route existing and new audio

**Depends on** S01. **Requirements** — R01, R02, R04.

| ID | One commit | Verification |
|---|---|---|
| S02.01 | `feat(routing): enumerate eligible playback endpoints` | Two same-name devices keep distinct IDs. Virtual self-output is excluded. |
| S02.02 | `feat(routing): expose a session-owned stereo sink` | Observe one registered sink. Compare server inventories after normal exit, SIGTERM and SIGKILL, both during activation and after confirmed audio flow. The owned sink disappears in each case. |
| S02.03 | `feat(routing): link processed output to the selected endpoint` | Stereo channel-ID fixture reaches the intended endpoint once. |
| S02.04 | `feat(routing): route new default-following streams on enable` | Player started after activation uses the graph. |
| S02.05 | `feat(routing): move eligible active streams on enable` | Already-playing browser follows the graph. Explicitly pinned streams keep their targets. |
| S02.06 | `fix(routing): roll back a partially activated graph` | Inject failure after each setup step. Original default and links survive. |
| S02.07 | `feat(routing): restore owned routes on disable` | Disable twice. Preserve later user changes and release owned resources. |

**Gate** — Two concurrent players route correctly through a disposable test sink and on the physical wired output. Capture and playback never link back into the virtual input.

### S03 · Survive device and session changes

**Depends on** S02. **Requirements** — R02–R05, R10.

| ID | One commit | Verification |
|---|---|---|
| S03.01 | `feat(routing): follow an explicit system output change` | OS output change while active produces a single route transition. |
| S03.02 | `feat(routing): pause a pinned route when its output disappears` | Unplug USB headphones. No samples reach speakers. |
| S03.03 | `feat(routing): resume a returning pinned endpoint` | Reconnect the same ID. A same-name neighbour stays unselected. |
| S03.04 | `fix(routing): ignore unrelated endpoint events` | Monitor sleep/wake leaves USB playback continuous. |
| S03.05 | `fix(routing): recover ownership after abnormal termination` | Kill engine and controller separately. Preserve ordinary playback and allow clean relaunch. |
| S03.06 | `fix(routing): rebuild the session after server restart` | Restart the audio service mid-stream. Reacquire the intended target when it returns. |
| S03.07 | `test(volume): guard per-endpoint mute and volume` | Twenty 70%↔10% device switches preserve system settings. |
| S03.08 | `test(routing): exercise suspend and resume recovery` | Ten real suspend/resume cycles record recovery time against R03. |

**Gate** — Shut down, unplug, crash and resume without wrong-speaker output, a stale default or a busy retry loop. Hold GUI activation until the engine route passes.

## Phase B · CachyOS alpha

### S04 · Build measurable stereo DSP

**Depends on** S02 and S01 fixtures. **Requirements** — R04–R07.

| ID | One commit | Verification |
|---|---|---|
| S04.01 | `feat(dsp): add the stereo processing block interface` | Neutral impulse and channel identity pass at 44.1/48 kHz. |
| S04.02 | `feat(dsp): apply independent digital preamp gain` | Known tone changes by the requested dB while OS volume stays fixed. |
| S04.03 | `feat(dsp): implement the ten-band equalizer` | Each centre-frequency gain meets the PRD tolerance with other bands neutral. |
| S04.04 | `feat(dsp): smooth live parameter transitions` | Slider sweeps avoid step discontinuities and leave the stream running. |
| S04.05 | `feat(dsp): limit output sample peaks` | Full-scale fixture stays under the configured ceiling. Record gain reduction. |
| S04.06 | `feat(dsp): implement dry unity bypass` | Time-aligned bypass output matches the input with EQ enabled, master at −6 dB and limiter engaged before bypass. Repeated toggles keep the route intact. |
| S04.07 | `feat(dsp): expose input and output peak readings` | Calibrated silence and tone fixtures produce expected readings in dBFS. |
| S04.08 | `feat(engine): process the live route through the DSP chain` | Record live output and compare with the same offline fixture chain. |

**Gate** — DSP fixtures pass, added wired latency meets the PRD target, and a live EQ sweep creates no additional xrun over the baseline.

### S05 · Deliver the first native desktop flow

**Depends on** S03 and S04. **Requirements** — R01–R06, R09, R10.

| ID | One commit | Verification |
|---|---|---|
| S05.01 | `feat(gui): open a single-instance resizable desktop window` | Second launch focuses the existing window. Small-screen layout remains navigable. |
| S05.02 | `feat(gui): show backend readiness and recovery state` | Simulate absent server, waiting and active-with-silence. Text matches engine state. |
| S05.03 | `feat(gui): switch enhancement on and off` | Click Enable with browser audio playing. Click Disable and verify direct playback. |
| S05.04 | `feat(gui): expose follow and pin output policies` | Select between identically named outputs and observe actual routed endpoint. |
| S05.05 | `feat(gui): edit equalizer bands on vertical faders` | Ten faders, 31 Hz–16 kHz left to right, ±12 dB. Change a band by drag, scroll, typed value and keyboard (0.5/0.1/3 dB steps, Home resets), and verify its measured effect. |
| S05.06 | `feat(gui): expose master gain on the output fader` | Master fader −20 to +12 dB beside the meters. Change it and verify system volume remains constant. |
| S05.07 | `feat(gui): display calibrated output meters` | Full-height L/R meter, −60 to 0 dBFS, 1.5 s peak hold, 20 dB/s release, clip latch labelled CLIP. Readouts match the deterministic fixture within 0.1 dB. |
| S05.08 | `feat(gui): audition dry bypass` | Processed/Dry switch in the transport bar preserves the route and clearly identifies dry playback in the status line. |
| S05.09 | `feat(gui): release the session on explicit quit` | Player continues after the app quits with or without a tray. |
| S05.10 | `feat(gui): retry a failed audio connection` | Recover an interrupted backend from the window without restarting the player. |
| S05.11 | `feat(gui): build the Sound scene without tabs` | Equalizer, Character and Output modules are visible together at 1280 × 760. Faders sit under their curve nodes. Below 1100 px the Output module moves under Character and nothing is clipped. |
| S05.12 | `feat(gui): draw the live equalizer response curve` | Curve uses the engine's peaking formula and Q. It matches the S04 fixture response at 44.1 and 48 kHz within ±0.25 dB and redraws during a fader drag. |
| S05.13 | `feat(gui): set character amounts with rotary knobs` | Clarity, Ambience, Width, Dynamics and Bass as 0–10 knobs with vertical drag, fine Shift drag, scroll, typed value and double-click reset. Values round-trip through a saved preset. |
| S05.14 | `style(gui): apply the studio theme` | One window-scoped CSS provider with dark, light and high-contrast blocks. Ice accent only for live state, amber for caution, red for clip. Renders the same under Breeze and Adwaita. |
| S05.15 | `feat(gui): add the Routing scene and scene switch` | Ctrl+1/Ctrl+2 and the segmented switch move between Sound and Routing without changing engine state. Routing shows the controls of delivered rows only (S05.04, S05.10). Later rows add their modules (S11, S12, approved R15–R24). |
| S05.16 | `feat(gui): add the icon set and tooltips` | Symbolic SVG icons recolour with the theme. Every icon button has a tooltip and an accessible name equal to the tooltip title. **?** opens the shortcut sheet. |

**Gate** — A listener completes launch→select→enable→EQ→bypass→quit on a real desktop while a video plays, using only the Sound scene, with no tabs. A first-time listener finds Bypass, Fair compare and the output device from icons and tooltips alone. The design review compares the build against the [studio design](design/STUDIO-CONSOLE.md).

### S06 · Preserve presets and package the alpha

**Depends on** S05. **Requirements** — R08, R09, R11.

| ID | One commit | Verification |
|---|---|---|
| S06.01 | `feat(presets): define the portable versioned schema` | Validate positive/negative gains, Q and frequency. Reject NaN, invalid ranges and unknown future versions. |
| S06.02 | `feat(presets): save named user presets atomically` | Inject open, write, close and replace failures. Preserve the previous preset and unsaved edits, show the failure, then retry, restart and verify the rendered response. |
| S06.03 | `feat(presets): load a preset into the live engine` | GUI values and measured DSP response match the stored preset. |
| S06.04 | `feat(presets): export portable preset files` | Export excludes local endpoints and hardware identifiers. |
| S06.05 | `feat(presets): import validated preset files` | Round-trip preserves response. Invalid input preserves current state. |
| S06.06 | `feat(presets): bind presets to stable local device IDs` | Each output recalls its preset after restart and reordering. |
| S06.07 | `feat(presets): preserve edits across schema migration` | Upgrade an older fixture and retain its frequency response and user edits. |
| S06.08 | `build(desktop): install a Linux application launcher` | Launch from the menu with standard user privileges. |
| S06.09 | `build(cachyos): add an Arch package recipe` | Build in a clean environment and install the package on CachyOS. |
| S06.10 | `test(cachyos): record the alpha qualification run` | Attach clean install, wired/USB/BT, upgrade, uninstall and normal playback results. |

**Gate** — CachyOS alpha may ship after the PRD core audio gates pass. Manual routing in an external mixer is a failed first-use test.

## Phase C · Daily-use features

### S07 · Make sound changes audible and comparable

**Depends on** S04 and S06. **Requirements** — R06–R08.

| ID | One commit | Verification |
|---|---|---|
| S07.01 | `feat(effects): add a bass control with neutral default` | Measured low-frequency response follows the control. Neutral matches bypassed effect. |
| S07.02 | `feat(effects): add an adjustable clarity control` | Speech fixture shows the documented response without exceeding the limiter ceiling. |
| S07.03 | `feat(effects): add a dynamics control` | Stepped-amplitude fixture demonstrates the intended gain envelope. |
| S07.04 | `feat(audition): add level-matched comparison` | Integrated loudness difference ≤1 LU on reference excerpts with adequate headroom. |
| S07.05 | `feat(gui): indicate limiter gain reduction` | GR meter beside the output meters grows downward from 0 dB on the same scale. A deliberately limited tone shows the same reduction as engine telemetry within 0.1 dB. |
| S07.06 | `feat(presets): ship original listening presets` | Factory IDs stay stable. User adjustments save as user-owned data. |

**Gate** — Compare speech, music and game excerpts at matched levels. Record the fixture, measured response and listening observations for each control.

### S08 · Accessibility, local support and endurance

**Depends on** S05–S07. **Requirements** — R03, R06, R09, R10.

| ID | One commit | Verification |
|---|---|---|
| S08.01 | `fix(a11y): expose names units and state to Orca` | Faders and knobs are accessible ranges. Orca announces "Equalizer 31 hertz, plus 4.0 decibels", "Clarity, 6.5 of 10", the output, and the Processed/Dry state. Ctrl+L speaks the meter readings and clip is announced once. |
| S08.02 | `fix(a11y): complete the keyboard-only workflow` | Tab order follows the console left to right. Adjust a band, a knob and Master, then save, restore and toggle Processed/Dry without a pointing device or focus trap. A focus ring is visible on every control. |
| S08.03 | `fix(gui): retain all controls at high display scaling` | At 200% on a 1366 × 768 screen the console reflows and scrolls as a whole. Every fader, knob and menu action remains reachable. |
| S08.04 | `perf(gui): suspend unnecessary meter animation` | Hidden or minimised window stops meter and curve redraws. The reduced-motion preference switches meters to 4 Hz numeric updates. |
| S08.05 | `feat(diagnostics): export a local audio state report` | Inspect exported build, format, backend and timing fields. Assert excluded fields stay absent. |
| S08.06 | `test(perf): measure idle and repeated reconnect cost` | Ten-minute idle average and 100 reconnect samples meet agreed budgets. |
| S08.07 | `test(audio): record the continuity stress run` | Thirty-minute run, 100 adjustments and ten unrelated hotplugs meet PRD thresholds. Load and save a large supported preset during playback. Record callback duration, graph deadlines and xruns against the direct baseline. |
| S08.08 | `fix(a11y): keep console state readable without colour` | Under the high-contrast preference, text and the accent meet 4.5:1. Clip, power, modified and bypass states each carry a word or shape as well as colour. |

**Gate** — Orca, keyboard, scaling, privacy and hardware performance reports link to the same release candidate revision or a documented equivalent build.

## Phase D · Linux v1 qualification

### S09 · Package and qualify Debian-family desktops

**Depends on** S06–S08. **Requirements** — R08, R10, R11.

| ID | One commit | Verification |
|---|---|---|
| S09.01 | `build(deb): package the desktop application` | Rebuild from a clean checkout and install declared runtime dependencies. |
| S09.02 | `test(ubuntu): qualify the selected LTS image` | Record exact image, backend, desktop, playback, upgrade and removal. |
| S09.03 | `test(kali): qualify the selected desktop image` | Repeat the full lifecycle and verify existing/new stream routing. |
| S09.04 | `test(parrot): qualify the selected desktop image` | Repeat the full lifecycle and verify device reconnect and preset recall. |
| S09.05 | `test(presets): verify cross-distro profile portability` | Import one exported profile on a second qualified distro and compare its rendered response. |

**Gate** — Record pass, failure or backend limitation per distro. Log a distinct fix commit and rerun the affected acceptance case for each reproducible failure.

### S10 · Qualify Qubes and decide v1 release scope

**Depends on** S01.05, S08 and S09. **Requirements** — R01–R12.

| ID | One commit | Verification |
|---|---|---|
| S10.01 | `docs(qubes): document the supported AppVM installation path` | Reproduce dependency installation and normal-user launch on the named template. |
| S10.02 | `test(qubes): verify AppVM settings persistence` | Restart AppVM and load the previously saved profile. |
| S10.03 | `test(qubes): verify per-qube playback isolation` | Enable effects in one qube while another plays a distinct tone. Compare both outputs. |
| S10.04 | `test(release): exercise removal during active playback` | Verify exit/cleanup and ordinary output for each supported package family. |
| S10.05 | `docs(release): publish the Linux qualification matrix` | List exact builds, dates, machines, backend and evidence for every support claim. |
| S10.06 | `docs(release): record the v1 promotion decision` | Owner reviews blockers, latency distributions, accessible flow and known limitations. |

**Conditional branch** — If S01.05 exposes only standalone PulseAudio, decide whether to fund a fallback before promising AppVM playback. A fallback gets separate commits for capability negotiation, virtual-output creation, stream migration, route restoration and its acceptance fixture. Re-estimate S10 after that decision. A blocked configuration stays explicitly pending.

## Phase E · Advanced preview

### S11 · Route and shape audio per application

**Depends on** v1 routing and qualification. **Requirements** — R13 with R04/R05 regression coverage.

| ID | One commit | Verification |
|---|---|---|
| S11.01 | `feat(mixer): identify eligible application playback streams` | Distinguish two apps and multiple streams from the same app. |
| S11.02 | `feat(mixer): bypass enhancement for one application` | One of two simultaneous test tones follows a dry path. |
| S11.03 | `feat(mixer): isolate processing by application preset` | Two active apps with different presets produce their independent expected responses. |
| S11.04 | `feat(mixer): persist application matching rules` | Restart apps in reverse order. Rules follow stable identities. |
| S11.05 | `feat(gui): edit application audio rules` | Apply or clear a rule while playing. An affected call retains its capture source. |

**Gate** — Demonstrate browser music, a media player and a call together. Verify no duplicate audio, unexpected capture changes or stale rules after Quit.

### S12 · Headphone correction and independent channels

**Depends on** S06, S07 and qualified preview baseline. **Requirements** — R14.

| ID | One commit | Verification |
|---|---|---|
| S12.01 | `feat(eq): support independent left and right curves` | Separate tones prove an edit on one channel leaves the other unchanged. |
| S12.02 | `feat(profiles): parse a documented headphone EQ format` | Validate supported parametric filter types and reject unsupported entries with their line numbers. |
| S12.03 | `feat(profiles): preview correction and headroom` | Preview shows curve and estimated preamp compensation. Cancel retains existing response. |
| S12.04 | `feat(gui): apply a reviewed headphone profile` | Apply explicitly to one device and restore the previous preset. |
| S12.05 | `test(profiles): qualify headphone correction response` | Compare against a known profile at both supported rates and record channel-specific error. |

**Gate** — Ship only documented import formats with passing fixtures. Evaluate IR convolution, mic effects and physical multichannel as separate product proposals after this review.

## Phase F · Everyday convenience (approved)

**Status: approved 21 November 2026.** Each sprint runs at its step in the [approved build order](#approved-build-order).

### S13 · Stay running and come back the same way *(approved)*

**Depends on** S03, S05, S06. **Requirements** — R15, R16, R22.

| ID | One commit | Verification |
|---|---|---|
| S13.01 | `feat(gui): keep the engine active after closing the window` | Opt-in close keeps enhanced playback. Default close still releases the route. |
| S13.02 | `feat(session): restore the last route and preset on launch` | Logout/login restores state. An absent pinned device enters Waiting. |
| S13.03 | `feat(desktop): start the studio with the user session` | Autostart entry launches as a normal user and honours the restore setting. |
| S13.04 | `feat(tray): mirror essential actions in a status notifier` | Each tray action matches window state. No tray host leaves the app fully usable. |

**Gate** — Ten logout/login and close/reopen cycles produce no orphan route, duplicate engine or wrong-speaker output.

### S14 · Protect headroom and show loudness *(approved)*

**Depends on** S04, S07. **Requirements** — R17, R18.

| ID | One commit | Verification |
|---|---|---|
| S14.01 | `feat(dsp): cap combined boost at a configured maximum` | Stacked maximum boosts stay at the cap. UI reports remaining headroom. |
| S14.02 | `feat(dsp): add an oversampled true-peak limiter` | Builds the 4× polyphase detector that S17.01 later generalises. Intersample-peak fixtures stay under the dBTP ceiling. Added latency recorded. |
| S14.03 | `feat(meters): measure loudness in LUFS` | EBU R128 conformance signals read within ±0.1 LU. |
| S14.04 | `feat(gui): display loudness and limiter headroom` | Meter values match engine telemetry. Hidden window stops redraw work. |

**Gate** — Continuity stress run (S08.07) repeats with the true-peak limiter on and meets the same thresholds.

### S15 · Layered presets and AutoEQ *(approved)*

**Depends on** S06, S12. **Requirements** — R19, R20.

| ID | One commit | Verification |
|---|---|---|
| S15.01 | `feat(presets): store device and listening layers separately` | Device switch changes only the device layer. Schema migration preserves v1 presets. |
| S15.02 | `feat(presets): export listening layers without device data` | Exported file contains no device identity. Round trip reproduces response. |
| S15.03 | `feat(profiles): import AutoEQ parametric profiles` | Known profile renders within tolerance per channel. Bad lines are reported. |
| S15.04 | `feat(gui): preview and apply a correction layer` | Preview shows curve and preamp. Cancel restores the previous layer. |
| S15.05 | `feat(profiles): pick a correction by headphone model` *(approved v2.4)* | Model list comes from a separately shipped OPRA data file (CC BY-SA 4.0). The picker shows OPRA's required attribution. No AutoEq results are bundled until their licence is confirmed. |

**Gate** — Cross-distro portability test (S09.05) passes with a layered preset.

### S16 · Status, shortcuts and evidence *(approved)*

**Depends on** S05, S08. **Requirements** — R21, R23, R24.

| ID | One commit | Verification |
|---|---|---|
| S16.01 | `feat(status): show the Bluetooth profile and codec` | Displayed values match `pw-dump`. Headset-profile fallback raises and clears a warning. |
| S16.02 | `feat(shortcuts): bind global actions through the desktop portal` | Each bound action changes engine state on a portal-capable session. |
| S16.03 | `feat(diagnostics): export a measurement card` | Card values match the fixture run. Excluded fields are absent. |

**Gate** — Orca and keyboard audit (S08.01–S08.02) repeats over every new control.

## Phase G · Sound quality expansion (approved)

**Status: approved 21 November 2026.** Each sprint runs at its step in the [approved build order](#approved-build-order). R37 and R39 are investigations: S21.05 and the S24 spike decide whether their build rows are added. Every sprint gate also repeats the Orca and keyboard audit (S08.01–S08.02) over its new controls, and records each new stage's CPU and latency in the S17.03 ledger. Method and references for each row are in the [research note](research/FEATURE-RESEARCH.md).

### S17 · Lay the shared DSP foundations *(approved)*

**Depends on** S04, S14. **Requirements** — R44, and the foundations for R25–R43. S08.06 later re-measures the idle budget with these stages present.

| ID | One commit | Verification |
|---|---|---|
| S17.01 | `feat(dsp): generalise the polyphase oversampler` | 2×, 4× and 8× up/down round trip on the S01 fixtures: passband ripple ≤0.05 dB to 20 kHz, stopband ≤−100 dB, latency equals the reported frames. |
| S17.02 | `feat(dsp): add a permissive FFT and partitioned convolver` | Record the library choice (PFFFT or KissFFT) and its licence. A unit impulse nulls below −120 dB; a 1 s reference IR matches direct convolution within −100 dB. |
| S17.03 | `feat(engine): report per-stage latency and callback time` | Each stage publishes latency frames and callback time through atomics. The total matches an impulse loopback within 1 frame and is published on the node's latency property. |
| S17.04 | `feat(presets): store an ordered stage list in format 3` | Format 2 presets upgrade with an identical rendered response (S06.07 rule). Unknown stages are rejected with a message and preserve the active preset. |
| S17.05 | `feat(gui): show latency and engine load` | Status line shows total latency and load; the detail panel lists each stage. Values match `pw-top` within ±10 %. Hidden window does no redraw work. |

**Gate** — With every new stage at its off position, the full chain nulls against the S04 chain and the S08.06 idle budget holds.

### S18 · Steady loudness and safe levels *(approved)*

**Depends on** S14 (R17, R18), S17. **Requirements** — R28, R43.

| ID | One commit | Verification |
|---|---|---|
| S18.01 | `feat(dsp): steer playback towards a loudness target` | Fixture playlist at −8, −14 and −23 LUFS lands within ±1 LU of target after 10 s. Silence below −50 LUFS never raises gain. |
| S18.02 | `fix(audition): freeze loudness normalization during A/B` | S07.04 match stays within 1 LU with normalization on. |
| S18.03 | `feat(dsp): guard each output's listening level` | Surge fixture is held to the ceiling within 50 ms ±10 ms. Endpoint volume is unchanged (R05 switch test). |
| S18.04 | `feat(gui): show loudness correction and the level guard` | Readouts match telemetry. The guard explains that it is relative unless calibrated. |

**Gate** — A one-hour mixed playlist with adverts and quiet tracks has no gain jump above 3 dB in any 1 s window and no surge above the ceiling, and the S08.07 continuity thresholds hold.

### S19 · Dynamics, de-essing and smart presets *(approved)*

**Depends on** S11, S17, S18. **Requirements** — R26, R27, R31, R38.

| ID | One commit | Verification |
|---|---|---|
| S19.01 | `feat(dsp): add shared envelope detectors` | Peak, RMS and K-weighted detectors reach 63 % within ±10 % of their attack and release settings on stepped fixtures. |
| S19.02 | `feat(dsp): add a multiband compressor` | Below threshold the output nulls within −80 dB. Each band's static curve matches within ±0.5 dB. |
| S19.03 | `feat(dsp): add a split-band de-esser` | Speech fixture: sibilant segments drop by the set amount ±1 dB, others change by less than 0.5 dB. |
| S19.04 | `feat(dsp): make selected EQ bands dynamic` | Stepped tones follow the static curve within ±0.5 dB. Below threshold the band nulls against a static band. |
| S19.05 | `feat(presets): ship Speech and Night factory presets` | Stable factory IDs (S07.06). Speech: band ratio and STOI meet their documented values. Night: LRA and loudest momentary loudness drop by their documented amounts. |

**Gate** — Matched-loudness listening notes on speech, film and music excerpts for each new stage, plus a CPU and latency record from S17.03.

### S20 · Tone and harmonics *(approved)*

**Depends on** S07, S17.01. **Requirements** — R29, R30, R36.

| ID | One commit | Verification |
|---|---|---|
| S20.01 | `feat(dsp): add a harmonic bass mode` | 50 Hz tone: 2f–4f within ±1 dB of design, THD above 5f below −40 dB. Zero nulls. Patent search recorded in the PR. |
| S20.02 | `feat(dsp): add a harmonic clarity mode` | Maximum setting keeps THD+N at or below the ceiling; aliasing below 1 kHz under −90 dBFS. |
| S20.03 | `feat(dsp): add an oversampled soft-clip stage` | Drive 0 nulls; harmonic series within ±1 dB; aliasing under 500 Hz below −90 dBFS on a 15 kHz tone. |
| S20.04 | `feat(gui): choose a mode for the Bass and Clarity knobs` | Each mode round-trips through a preset. Orca announces the mode. |

**Gate** — Every new mode passes its null, THD and aliasing fixtures at 44.1 and 48 kHz.

### S21 · Headphones and stereo image *(approved)*

**Depends on** S15 (device layer), S17. **Requirements** — R32, R33, R37.

| ID | One commit | Verification |
|---|---|---|
| S21.01 | `feat(dsp): keep bass centred under the width control` | Width 1 nulls; side energy below 120 Hz is −60 dB or less at any width. |
| S21.02 | `feat(meters): measure stereo correlation` | Reads +1, 0 and −1 within ±0.02 on reference noise. |
| S21.03 | `feat(dsp): add headphone crossfeed` | Delay ±1 sample, corner ±10 %, level ±0.5 dB on a left-only impulse. Centre mono changes by less than 0.5 dB. |
| S21.04 | `feat(presets): enable crossfeed on outputs tagged as headphones` | Switching between tagged and untagged outputs changes only the device layer. |
| S21.05 | `docs(research): evaluate virtual speakers for headphones` | Spike: HRTF licence review, an ILD/ITD fixture and a matched-loudness panel against crossfeed. Records a build or drop decision for R37. |

**Gate** — Headphone listening panel at matched loudness records preference for crossfeed against bypass on hard-panned and centred excerpts.

### S22 · Precision EQ and analysis *(approved)*

**Depends on** S05.12, S17.02. **Requirements** — R25, R41, R42.

| ID | One commit | Verification |
|---|---|---|
| S22.01 | `feat(eq): add the parametric filter set` | Peak, shelves, passes and notch each match the RBJ response within ±0.25 dB at 44.1 and 48 kHz. |
| S22.02 | `feat(gui): edit parametric bands on the curve` | Add, move, retune and remove a node by pointer and by keyboard only. A graphic preset opens with an identical response. |
| S22.03 | `feat(gui): draw an optional live spectrum` | 1 kHz tone reads within ±1 bin and ±0.5 dB; pink noise is flat within ±1 dB; zero cost when hidden. |
| S22.04 | `feat(gui): add a stereo phase scope` | Goniometer shapes match mono, wide and inverted fixtures. Off by default. |
| S22.05 | `feat(dsp): add an opt-in linear-phase music mode` | Off by default. Magnitude within ±0.1 dB of the biquad curve; constant group delay; click-free switching; the added latency is shown beside the switch and the mode is labelled for music, not video or calls. |

**Gate** — The design review compares the editor and analyser against the [studio design](design/STUDIO-CONSOLE.md) principles, and the Orca and keyboard audit passes on every node.

### S23 · Convolution and measurement *(approved)*

**Depends on** S17.02, S22. **Requirements** — R34, R24 (extended).

| ID | One commit | Verification |
|---|---|---|
| S23.01 | `feat(dsp): load a user impulse response` | Unit IR nulls below −120 dB; reference IR within −100 dB of offline convolution; rate mismatch resampled on import. |
| S23.02 | `feat(gui): preview impulse response gain and preamp` | Preview shows peak gain and required preamp. Cancel restores the previous chain. |
| S23.03 | `feat(measure): capture a sweep through a chosen input` | Electrical loopback response of a known preset within ±0.5 dB from 30 Hz to 18 kHz. Microphone released when the panel closes (server inventory). |
| S23.04 | `feat(measure): export the measured response to a card` | Card values match the loopback run; excluded fields are absent (R24). |

**Gate** — The S08.07 continuity run passes with a 2 s IR, and measurement never starts capture without an explicit user action.

### S24 · Reach, library and investigations *(approved)*

**Depends on** S06.10, S09. **Requirements** — R35, R39, R40, R11.

| ID | One commit | Verification |
|---|---|---|
| S24.01 | `docs(research): record sink formats and dither per distro` | For each qualified distro: sink format and audioconvert dither method. Records whether R35 needs SoniX.Pro dither. |
| S24.02 | `test(presets): fuzz the preset validator` | 10,000 malformed files never crash the app or change the active preset. |
| S24.03 | `feat(presets): browse an opt-in curated library` | No network call before opt-in (network-namespace test). Each entry shows author, licence and response. |
| S24.04 | `feat(gui): guide the first launch` | Three skippable steps, keyboard and Orca reachable; R01 holds (off until enabled). |
| S24.05 | `docs(research): test PipeWire routing inside a Flatpak sandbox` | Spike: routing session logic runs inside the sandbox on CachyOS and Ubuntu, or records the blocking permission. |
| S24.06 | `build(aur): publish the Arch package recipe` | AUR package installs on a clean CachyOS image and passes the S06.10 checklist. |

**Gate** — Each investigation row records a dated build, hold or drop decision in STATE.md.

## Delivery evidence

For each hardware run, record revision, package checksum, exact image/session, audio server and manager versions, device/connection, graph rate/quantum, actions, expected/observed outcome, and raw measurement location. Use synthetic or redistributable fixtures for publishable evidence. Keep personal audio and local machine identifiers out of release attachments.

For each failed gate, record the requirement, minimal reproduction, affected configuration and corrective commit. Re-run the case on the original configuration, then the adjacent route or format most likely to regress. Release notes should distinguish implemented behaviour, hardware-verified support and outstanding qualifications.

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
