# SoniX.Pro | Phase and sprint delivery plan

**Planning draft v1.0 · 20 November 2026**

**Delivery owner** — TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

The plan delivers a native Linux playback enhancer, beginning with a CachyOS hardware alpha. Each row in the sprint register represents **one proposed atomic Git commit** and includes the observation that makes it reviewable. All implementation rows are planned. The product contract and quality budgets are in the [PRD](PRD.md).

## Schedule and dependencies

Planning assumption: one primary engineer with access to an audio test rig and scheduled distro/hardware QA. Use two-week sprints. Week numbers start at implementation kickoff. The 24-week sequence is a scope estimate. Hardware availability and Qubes backend feasibility determine actual release dates.

| Phase | Sprints | Weeks | Depends on | Exit decision |
|---|---|---|---|---|
| A · Feasibility and routing | S01–S03 | 1–6 | Reference devices, agreed fixtures | Demonstrate an independent stereo route, ownership cleanup and pin/follow recovery. |
| B · CachyOS alpha | S04–S06 | 7–12 | Working routing path | An installed graphical alpha changes live sound, saves a preset and returns control on Quit. |
| C · Daily-use features | S07–S08 | 13–16 | Reproducible DSP and GUI | Original effects, level-matched audition, Orca workflow and diagnostics meet their gates. |
| D · Linux v1 qualification | S09–S10 | 17–20 | Alpha and daily-use gates | Publish a tested support matrix for CachyOS, Ubuntu, Kali, Parrot OS and Qubes AppVM. Each entry needs its own result. |
| E · Advanced preview | S11–S12 | 21–24 | Qualified core release | Per-app profiles and headphone correction pass isolation and response tests. |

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

**Sprint review.** Demo the user journey, attach test results and record unresolved blockers against their requirement. Routing changes require both a success path and a recovery path. Gate decisions are pass, hold, or limited preview with the affected environment listed. A failed core safety or routing gate holds release.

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
| S05.05 | `feat(gui): edit equalizer bands during playback` | Change a band from the keyboard and verify its measured effect. |
| S05.06 | `feat(gui): expose digital preamp gain` | Change preamp and verify system volume remains constant. |
| S05.07 | `feat(gui): display calibrated level meters` | Compare meter values with the deterministic fixture. |
| S05.08 | `feat(gui): audition dry bypass` | A/B toggle preserves route and clearly identifies dry playback. |
| S05.09 | `feat(gui): release the session on explicit quit` | Player continues after the app quits with or without a tray. |
| S05.10 | `feat(gui): retry a failed audio connection` | Recover an interrupted backend from the window without restarting the player. |

**Gate** — A listener completes launch→select→enable→EQ→bypass→quit on a real desktop while a video plays.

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
| S07.05 | `feat(gui): indicate limiter gain reduction` | Deliberately limited tone shows the same reduction as engine telemetry. |
| S07.06 | `feat(presets): ship original listening presets` | Factory IDs stay stable. User adjustments save as user-owned data. |

**Gate** — Compare speech, music and game excerpts at matched levels. Record the fixture, measured response and listening observations for each control.

### S08 · Accessibility, local support and endurance

**Depends on** S05–S07. **Requirements** — R03, R06, R09, R10.

| ID | One commit | Verification |
|---|---|---|
| S08.01 | `fix(a11y): expose names units and state to Orca` | Screen reader announces output, gain, frequency and bypass state. |
| S08.02 | `fix(a11y): complete the keyboard-only workflow` | Save, restore and bypass without a pointing device or focus trap. |
| S08.03 | `fix(gui): retain all controls at high display scaling` | At 200% on the target small screen every action remains reachable. |
| S08.04 | `perf(gui): suspend unnecessary meter animation` | Hidden window or reduced-motion preference stops redraw work. |
| S08.05 | `feat(diagnostics): export a local audio state report` | Inspect exported build, format, backend and timing fields. Assert excluded fields stay absent. |
| S08.06 | `test(perf): measure idle and repeated reconnect cost` | Ten-minute idle average and 100 reconnect samples meet agreed budgets. |
| S08.07 | `test(audio): record the continuity stress run` | Thirty-minute run, 100 adjustments and ten unrelated hotplugs meet PRD thresholds. Load and save a large supported preset during playback. Record callback duration, graph deadlines and xruns against the direct baseline. |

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

## Delivery evidence

For each hardware run, record revision, package checksum, exact image/session, audio server and manager versions, device/connection, graph rate/quantum, actions, expected/observed outcome, and raw measurement location. Use synthetic or redistributable fixtures for publishable evidence. Keep personal audio and local machine identifiers out of release attachments.

For each failed gate, record the requirement, minimal reproduction, affected configuration and corrective commit. Re-run the case on the original configuration, then the adjacent route or format most likely to regress. Release notes should distinguish implemented behaviour, hardware-verified support and outstanding qualifications.

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
