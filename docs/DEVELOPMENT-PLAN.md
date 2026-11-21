# SoniX.Pro | Phase and sprint delivery plan

**Plan v3.0 · 21 November 2026** · lean edition: requirements moved to the PRD, status to STATE.md, competitor audit to the research note

**Delivery owner** — TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

The plan delivers a native Linux playback enhancer, beginning with a CachyOS hardware alpha. The product contract and quality budgets are in the [PRD](PRD.md).

## How to use this plan

Each sprint row is **one atomic Git commit** with the observation that makes it reviewable. Sprints run in the [approved build order](#approved-build-order), and each gate must pass before the next sprint starts. Live status is in [STATE.md](STATE.md), the engineering design in [ARCHITECTURE.md](ARCHITECTURE.md), and the window design in [STUDIO-CONSOLE.md](design/STUDIO-CONSOLE.md). Earlier plan versions (v1.0–v2.4) are in Git history, and the decisions they recorded are in the STATE.md log.

## Requirements

All requirements live in the [PRD](PRD.md): R01–R14 are the core contract and R15–R44 are the approved additions, each with its acceptance case. This plan only schedules them.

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

## Phase H · Open-source DAW *(PROPOSAL, not approved)*

> **PROPOSAL.** Nothing in this section is approved or scheduled. It does not change the approved build order. It may only start after S10 (Linux v1) passes its gate and the owner approves it. Research, options and sources: [DAW vision research](research/DAW-VISION.md).

**Idea.** Grow the MIT C++ engine into a free, open-source DAW with two hosts that share one engine and one project file: the native Linux app (low latency, real interfaces, CLAP/LV2) and a browser build (engine compiled to WebAssembly in an AudioWorklet, WebCLAP and WAM plugins). Position: measured stock-device quality and a learnable workflow, not feature parity with commercial DAWs.

| Phase | Scope | Exit gate |
|---|---|---|
| D0 · Spikes | `processor.cpp` in WASM SIMD inside an AudioWorklet; host one WebCLAP plugin natively and in the browser; 32-track timeline and piano-roll prototype | WASM ≤ 2× native CPU; 10 min with zero xruns on Chrome and Firefox (Linux, Windows) at 48 kHz; native vs WASM null ≤ −120 dB; UI at 60 fps |
| D1 · Engine core | Graph with delay compensation, transport, tempo map, automation, MIDI, sample streaming, DAWproject read/write, offline bounce | PDC null test; 64 tracks at 128 frames on the reference rig; DAWproject round-trip with a Bitwig export |
| D2 · Producer MVP | Arrange and Mix scenes, piano roll, drum sampler, one synth, warped audio tracks, sends/buses/sidechain, SoniX devices, stem and LUFS export, learn mode, guided templates | 10 outside producers finish a track; ≥ 99 % crash-free sessions; export loudness within ±0.1 LU of the meter |
| D3 · Public beta | Sharing over WebRTC, WAM hosting, clip launcher, comping, pitch correction, on-device stem separation | Targets in the research note §7.5 |

**Kill rule.** If DAW work delays Linux v1, the DAW pauses. If D0 fails its gate, the fallback is an MIT effects pack (CLAP, LV2, WebCLAP) that other hosts can load.

## Delivery evidence

For each hardware run, record revision, package checksum, exact image/session, audio server and manager versions, device/connection, graph rate/quantum, actions, expected/observed outcome, and raw measurement location. Use synthetic or redistributable fixtures for publishable evidence. Keep personal audio and local machine identifiers out of release attachments.

For each failed gate, record the requirement, minimal reproduction, affected configuration and corrective commit. Re-run the case on the original configuration, then the adjacent route or format most likely to regress. Release notes should distinguish implemented behaviour, hardware-verified support and outstanding qualifications.

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
