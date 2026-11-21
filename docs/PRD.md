# SoniX.Pro | Product requirements

**Planning draft v1.1 · 21 November 2026** · v1.1 adds the approved requirements R15–R44
**Product owner** — TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

## Product decision

SoniX.Pro is an open-source **Linux desktop playback enhancer**. A listener should be able to open it while music is already playing, hear a change as they adjust a control, compare it at a similar loudness, and quit with ordinary playback restored. Its strongest promise is that the listener controls **where the sound goes, how loud it is, and which settings survive the next update**.

CachyOS is the first hardware target. Ubuntu, Kali, Parrot OS and a multimedia AppVM on Qubes OS each have their own qualification gate. The existing Python/FFmpeg CLI is an engineering prototype for file rendering and manually routed playback. The GUI, automatic routing, performance thresholds and distribution coverage below are planned work. Owner review precedes implementation.

## People and primary journeys

| Listener | What they do | Observable success |
|---|---|---|
| Laptop user with speakers and headphones | Start a video, open the desktop app, choose headphones, enable enhancement | The playing video follows the route once. Connecting a monitor leaves the headphones selected. |
| Gamer or caller | Pin a USB headset, change an EQ band during playback, join a call | Playback remains continuous. The microphone path stays under the calling app’s control. Later, the call can bypass enhancement while the game uses a preset. |
| Listener who relies on keyboard or screen reader | Choose output, adjust a band by 1 dB, save a preset and bypass | Orca announces each control, unit, value and state. Every step is reachable from the keyboard. |
| User of several Linux installations | Export a preset, import it on a second distro and choose a local device | Both installations produce the same EQ response. Each keeps its own device identities and volume settings. |
| Qubes OS user | Play media and run the enhancer inside the same multimedia AppVM | Only that qube’s playback enters the graph. Its profile persists across restart and the app requires ordinary user privileges. |

## What the issue research changes

The 20 November 2026 snapshot contained 433 issues, including 167 open and 266 closed. Each issue received one primary topic. Output routing and recovery accounted for 78, sleep/login/remote sessions for 24, volume/fidelity/delay for 37 and EQ/effects/preset data for 39. These counts describe reports. Several reports can describe the same problem. Upstream status and release notes provide evidence for test design, not measured defect rates for SoniX.Pro. [Issue tracker](https://github.com/fxsound2/fxsound-app/issues)

| Evidence | Product decision | Requirement |
|---|---|---|
| Idle device changes and unrelated HDMI events can disturb playback. Some wake fixes appear in a beta. [#104](https://github.com/fxsound2/fxsound-app/issues/104) · [#645](https://github.com/fxsound2/fxsound-app/issues/645) · [Beta notes](https://github.com/fxsound2/fxsound-app/releases/tag/beta) | Expose follow and pin policies. Touch only routes owned by the active session. | R02–R04 |
| A device switch could mute playback or produce a volume jump. Upstream recorded fixes in 1.2.15. [#606](https://github.com/fxsound2/fxsound-app/issues/606) · [#607](https://github.com/fxsound2/fxsound-app/issues/607) · [Release notes](https://github.com/fxsound2/fxsound-app/releases/tag/v1.2.15.0) | Store enhancement gain independently of endpoint volume. Add a switch test with deliberately different device levels. | R05 |
| Silence can persist until restart. A disconnected endpoint can keep a processing loop busy. [#640](https://github.com/fxsound2/fxsound-app/issues/640) · [#580](https://github.com/fxsound2/fxsound-app/issues/580) | Distinguish an active path from a requested one. Provide reconnect and a low-cost waiting state. | R03, R10 |
| Delay, crackle and clipping have different failure modes. [#221](https://github.com/fxsound2/fxsound-app/issues/221) · [#29](https://github.com/fxsound2/fxsound-app/issues/29) · [#112](https://github.com/fxsound2/fxsound-app/issues/112) | Measure added latency, discontinuities and output peaks independently. | R06, R07 |
| A preset can look right while sounding wrong after an update or band remap. [#472](https://github.com/fxsound2/fxsound-app/issues/472) · [#601](https://github.com/fxsound2/fxsound-app/issues/601) | Version the preset and test the rendered response after round trips and migrations. | R08 |
| Screen-reader barriers, fixed-size controls and app-specific routing affect everyday use. [#17](https://github.com/fxsound2/fxsound-app/issues/17) · [#514](https://github.com/fxsound2/fxsound-app/issues/514) · [#530](https://github.com/fxsound2/fxsound-app/issues/530) | Make the core flow accessible in the first GUI. Evaluate app rules after route recovery passes. | R09, R13 |
| The Arch/CachyOS request led to an unofficial Qt/PipeWire implementation. Its author reported testing on one Arch setup. [#639 discussion](https://github.com/fxsound2/fxsound-app/issues/639#issuecomment-6618268889) | Use the port as a listening and routing reference. SoniX.Pro ships original implementation and assets with its own qualification results. | R01, R11 |

## What the source audit adds

The prototype left a virtual sink registered after forced termination. The reference DSP retained master gain with effects powered off and EQ enabled. Both observations affect what a listener can expect from **Off**, **Bypass** and **Quit**. R04 needs a server inventory before and after process death. R06 needs a sample comparison with deliberately non-neutral gain. A traced preset-save failure path also adds a recovery requirement to R08. A failed write must leave the edit recoverable, show the failure and allow retry. The audit links each case to its source, measurement or acceptance test. [Codebase audit and measurements](CODEBASE-AUDIT.md)

## Delivery boundary

| Gate | Included |
|---|---|
| CachyOS alpha | A normal desktop launcher, realtime stereo playback on PipeWire, one-click activation, follow/pin, bypass, basic EQ, preamp, limiter, meters, saved presets and recovery. |
| Linux v1 | Qualified Debian-family builds and Qubes AppVM scope, per-device presets, accessible UI, local diagnostics, level-matched audition, original bass/clarity/dynamics controls, upgrade and uninstall evidence. Publish support by tested configuration. v1.1 adds R15–R18, R21–R24 (cards), R28, R43 and R44. |
| Advanced preview | Per-app bypass/presets followed by opt-in left/right EQ and headphone correction import. Ship each feature when its own tests pass. v1.1 adds the requirements marked Advanced under Approved additions. |
| Later investigation | Standalone PulseAudio and ALSA-only backends, physical surround (IR convolution is now R34), synchronised multi-output, mic processing and multi-qube AudioVM routing each require separate feasibility work. Other operating systems fall outside the product scope. |

The first backend targets a PipeWire session, with WirePlumber as the initial session manager. Pulse-compatible clients using PipeWire-Pulse belong in its test matrix. A standalone PulseAudio server is a separate backend target. The baseline is x86-64 desktop stereo at 44.1 and 48 kHz. A GUI opened on an unsupported session must describe the detected backend and leave playback working. [PipeWire filter-chain documentation](https://docs.pipewire.org/page_module_filter_chain.html)

## Functional requirements and acceptance

| ID | User-visible contract | Acceptance case |
|---|---|---|
| R01 | On first launch the enhancer is off. Show the current output and backend. Enable routes eligible existing and newly opened default-following playback streams to one processing path. | Start a browser before Enable and a player afterward. Both reach the chosen output once. Explicitly pinned third-party streams retain their destinations. |
| R02 | **Follow system** follows the listener’s explicit physical-output selection. **Pin device** remembers a stable endpoint identity. Distinguish devices with identical display names. | Plug HDMI in while USB is pinned. USB keeps playing. In Follow mode, select speakers in OS settings and observe exactly one transition. |
| R03 | A missing pinned device enters **Waiting for device**. Resume on its return. For an unrelated hotplug, preserve the running graph. Reconnect retries a failed owned graph. | Disconnect the last endpoint, reconnect it, restart the audio service and perform a suspend/resume cycle. Reopening the media app is unnecessary. |
| R04 | Bypass passes dry audio through the existing route. Disable and Quit release the route. Restore only defaults/links still owned by SoniX.Pro. Recover stale ownership after abnormal exit. | Test GUI quit, engine kill, GUI kill and a second launch. Preserve a user-made route change. No orphan virtual default, duplicate stream or feedback path remains. |
| R05 | Endpoint volume/mute belongs to the OS. Preamp and audition compensation belong to the DSP. | Switch 20 times between endpoints set to 70% and 10%, including a muted destination. Gains and mute state match OS values every time. |
| R06 | Provide ten stereo EQ bands, preamp, output peak limiter and input/output meters. Show frequency in Hz, gain in dB and meter peaks in dBFS. Smooth live changes. | A +3 dB peaking band yields +3 dB ±0.25 dB at its centre on a low-level tone. Bypass reproduces the dry fixture after alignment. Metering distinguishes silence, signal and overload. |
| R07 | Provide optional level-matched A/B for audition and independent bass, clarity and dynamics controls with a neutral position. | On fixed speech/music excerpts, match integrated loudness within 1 LU before comparing. Confirm neutral controls match the reference path. Expose insufficient headroom and keep the configured limiter ceiling. |
| R08 | Name, save, load, import, export and bind a preset to a device. Give factory presets stable IDs and user presets their own IDs. Migrate settings atomically. | Negative-gain EQ, Q and frequency survive export/import and upgrade. A malformed or future-version file produces a useful message and preserves the active preset. Separate local device bindings from portable data. |
| R09 | A single resizable desktop window exposes on/off, actual output, preset, bypass, EQ, meters and status. Tray actions are optional conveniences. | A keyboard-only user completes the main journey. Orca reads control names/values. At 200% scaling or without a tray, every essential action remains reachable. |
| R10 | Show backend, negotiated format, target, signal/idle state and route failures. Offer explicit local diagnostics export. | Stop the backend while audio plays. The status changes and offers a recovery action. Export contains version, graph state and timing counters. Audio samples, private paths and other app titles are excluded. |
| R11 | Install through distro-appropriate packaging, start as a normal user and support clean upgrade/removal. | Each advertised configuration has a recorded clean install, GUI launch, playback, upgrade preserving a custom preset, and uninstall restoring ordinary playback. |
| R12 | Qubes edition scope is playback inside one AppVM. Install dependencies in its template when applicable and store user state persistently in the AppVM. | Reboot the AppVM, reload its preset, and exercise a second qube playing unrelated audio. No microphone attachment, dom0 installation or cross-qube stream capture is needed. |
| R13 | Advanced per-app policy lets a selected app bypass effects or choose a preset. Distinct simultaneous presets require independent processing paths. | Play a browser and a player together with distinct test tones. Only the intended stream changes. A call keeps its original capture source. Restart apps in reversed order and verify identity. |
| R14 | Advanced independent L/R EQ and headphone correction import show the affected channel, format and required headroom before application. | Use different left/right tones and a known profile fixture. Response changes only on the intended channel. Preview, cancel and restore the prior profile. |

## Approved additions R15–R44

The owner approved these on 21 November 2026 (R37 and R39 as investigations). They are built bottom to top in the plan's [approved build order](DEVELOPMENT-PLAN.md#approved-build-order). How each one is implemented is in the [architecture guide](ARCHITECTURE.md#7-implementation-guide-for-each-approved-requirement), and the method and sources are in the [feature research](research/FEATURE-RESEARCH.md).

| Release | Requirements |
|---|---|
| Linux v1 | R15, R16, R17, R18, R21, R22, R23, R24 (cards), R28, R43, R44 |
| Advanced | R19, R20, R24 (sweeps), R25, R26, R27, R29–R36, R38, R40, R41, R42 |
| Investigation | R37, R39 |

### R15–R24 · Everyday convenience

**Status: approved 21 November 2026.** Each row keeps v1.0 safety rules: the route stays owned and recoverable (R04), OS volume stays with the OS (R05), and every essential action stays reachable without a tray (R09).

| ID | User-visible contract | Acceptance case | Interacts with |
|---|---|---|---|
| R15 · Background mode | An opt-in setting keeps the engine active when the window closes. A visible indicator and an explicit Quit remain available. Default stays “closing the window quits”. | With the option on, close the window during playback: audio stays enhanced and a status surface shows Active. Quit from that surface releases the route as R04 requires. With the option off, closing behaves as Quit. | R04, R09, R22 |
| R16 · State restore on launch | After the first run, an opt-in setting restores enabled state, output policy and active preset on launch, including login autostart. A pinned device that is absent enters Waiting rather than falling back. | Enable, choose a preset, log out and back in: the same route and response return without user action. Remove the pinned device first: launch enters Waiting and plays nothing on another endpoint. | R01, R02, R03, R08 |
| R17 · Gain limits and true-peak limiter | Cap the combined preamp, EQ and effect boost at a configured maximum and show remaining headroom. Offer an oversampled true-peak ceiling in dBTP alongside the sample-peak limiter. | Stack maximum boosts: the cap holds and the UI reports it. Intersample-peak fixtures stay under the dBTP ceiling measured with ≥4× oversampling. Added latency is recorded separately from S01.04. | R06, S04.05, S07.05 |
| R18 · Loudness metering | Show momentary, short-term and integrated loudness in LUFS following ITU-R BS.1770, with reset. | Calibrated EBU R128 test signals read within ±0.1 LU. Metering runs outside the audio callback and stays within the S08.06 idle budget when hidden. | R06, R07, S08.04 |
| R19 · Layered presets | A preset can stack a device layer (correction), a listening layer (taste) and live tweaks. The UI shows each layer and the resolved result. Portable export carries listening layers only. | Switch devices: the device layer changes and the listening layer stays. Export/import on a second install reproduces the listening response. A layer edit changes only that layer. | R08, R14 |
| R20 · AutoEQ import | Import a user-supplied AutoEQ parametric profile, preview the curve and required preamp, then apply it as a device layer. A model list comes from OPRA (CC BY-SA 4.0, attributed); AutoEq results are not bundled until their licence covers the measurements. | Import a known profile and compare rendered response per channel at 44.1/48 kHz. Unsupported filter lines are reported with their line numbers. Cancel restores the previous layer. | R14, R19, S12.02 |
| R21 · Bluetooth codec display | For a Bluetooth output, show the active profile and codec read from PipeWire device properties. Warn when the output drops to a headset (call) profile. Display only; no codec switching. | Connect an A2DP headset: codec and profile match `pw-dump`. Start a call that switches to a headset profile: the warning appears and clears afterward. | R10 |
| R22 · Tray | An optional StatusNotifierItem offers enable/disable, bypass, preset choice, open window and Quit. Its absence hides no function. | On a desktop with a tray host, every tray action matches the window action and engine state. On one without a host, the app starts normally and logs nothing alarming. | R09, R15, S05.09 |
| R23 · Hotkeys | Opt-in global shortcuts for enable, bypass and next preset through the desktop GlobalShortcuts portal. No input monitoring outside the portal. | Bind each action on a Wayland session with portal support and verify the engine state change. Without portal support the setting explains why it is unavailable. | R09 |
| R24 · Measurement cards | Export a card (image plus machine-readable data) for a preset and output: rendered frequency response, added latency, peak and loudness readings, build revision and test date. Exclude device serials, paths and app titles. | Generate a card from the deterministic fixture: values match the qualification run. Inspect the data file: excluded fields are absent. | R10, S08.05 |

### R25–R44 · Sound quality expansion

**Status: approved 21 November 2026**, with R37 and R39 approved as investigations. Each keeps the v1.0 safety rules (R04, R05, R09). Each new processing stage also follows three engine rules: it is neutral (null-testable) at its off position, it reports its added latency to the latency ledger (S17.03), and it runs before the final limiter, which always has the last word. Method, cost and licensing for each row are in the [research note](research/FEATURE-RESEARCH.md); the number in brackets is the idea number there.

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

**Decisions recorded 21 November 2026.** All of R15–R44 are approved and placed by the plan's [build order](DEVELOPMENT-PLAN.md#approved-build-order). R20 uses the user's file plus the OPRA list, and AutoEq results are not bundled. Still open, to be settled in the named sprint: whether R15/R16 change the R01 first-launch rule or only later launches (S13); whether R17’s true-peak limiter replaces or follows the sample-peak limiter (S14); and whether R23 targets only portal-capable sessions (S16).

## Interaction and failure behaviour

**Off → Starting → Active.** Starting checks backend capabilities, prepares the processing path and verifies a valid destination before rerouting playback. Active means the graph is connected. A separate signal meter shows whether an app is currently producing sound. A second launch should focus the existing window.

**Active ↔ Bypassed.** Toggling bypass keeps the route and device state intact. Ordinary bypass is dry unity gain. Level-matched audition is explicitly enabled and labelled because it applies temporary compensation.

**Active → Waiting / Error → Active or Off.** Missing pinned headphones produce a waiting state and silence on that route. Backend failure releases owned routes where possible, identifies the failed step and offers retry. An effective **Off** action is available in every state. An OS override during cleanup wins over a stale saved route.

**First view.** Show output selection and enhancement control at the top, followed by preset and EQ. Put meter scales beside their values. Provide explicit Quit. Explain unsupported device formats in place. Meter animation can pause when hidden or when the user requests reduced motion.

## Local data and implementation direction

- Separate desktop controls, route ownership and a block-based DSP engine. Qt 6 and native PipeWire are proposed starting choices. The first technical review must demonstrate live parameter updates, stream recovery and measurable latency before adopting an integration approach.
- Keep preset data portable. Persist schema version, ID, name, filter type/frequency/gain/Q, processing order, preamp, limiter and effect settings. Keep device identities, routing mode and last window state local. Validate numeric ranges, reject non-finite values and write by atomic replacement.
- Store configuration, presets and transient session information under the relevant XDG locations. The app must function offline. Public builds carry the TTox.Tech identity. Local diagnostic export requires an explicit user action. [XDG Base Directory Specification](https://specifications.freedesktop.org/basedir/latest/)
- Give the audio callback bounded work. Move disk access, device enumeration and GUI redraw outside it. Apply parameter changes at block boundaries with smoothing. Version changes that alter the sound of previously saved presets.

## Proposed quality gates

These are design targets pending the first hardware baseline. Record the CPU model, kernel, distro release, desktop, PipeWire graph rate/quantum, session manager, output, test fixture and build revision with each result.

| Gate | Method and target |
|---|---|
| Wired latency | Compare enhanced and direct impulse captures through the same wired route. Use 100 events at 48 kHz and report median/p95 added latency. Target p95 ≤20 ms. Report Bluetooth profile and its extra delay separately. **Exception:** opt-in modes that need more latency (R25 linear-phase music mode, long R34 impulse responses) are excluded from the default chain, show their latency, and are measured separately. |
| Continuity | Run 30 minutes of stereo 48 kHz playback, including 100 EQ adjustments and ten unrelated hotplugs. Target zero additional xruns over the direct baseline and zero unexpected route changes. |
| Recovery | Ten repeats each of Quit, forced exit, unplug/replug and suspend/resume. Target zero wrong-speaker leaks in pinned mode. Recover within 3 s of the target endpoint becoming available on the qualification rig. |
| Resource use | Measure ten minutes of silence with the window hidden. Proposed target ≤1% of one reference CPU core averaged over the interval. Track memory across 100 reconnects and investigate sustained growth. |
| DSP and presets | Compare dry/neutral fixtures, EQ frequency response, limiter ceiling and saved responses at 44.1/48 kHz. Report sample peaks against the configured ceiling in dBFS. True-peak limiting is R17: report true peaks in dBTP with at least 4× oversampling. |
| Desktop usability | Complete launch→select→enable→change EQ→save→bypass→quit using keyboard and Orca. Check a scaled small screen and absence of a tray. Record blockers by control. |
| Packaging | Qualify each distro independently. Block promotion for lost presets, wrong output, stuck silence after exit, uncontrolled volume change or required root privileges at runtime. |

## Qualification and release decision

| Target | Evidence needed for a support claim |
|---|---|
| CachyOS | Arch package recipe, exact rolling snapshot, normal desktop launcher, physical wired/USB tests, Bluetooth and monitor sleep/wake on a named setup. |
| Ubuntu | Select an LTS release at kickoff. Record exact image, backend and package dependencies. Qualify fresh installation, upgrade, user-session audio and removal. |
| Kali and Parrot OS | Record a separate image and result for each. Validate the default desktop session and active audio server. A passing Ubuntu build alone provides no runtime evidence on either system. |
| Qubes OS | Record Qubes version, template, AppVM configuration and reachable audio backend. Prove one-qube isolation and persistence. If the template exposes standalone PulseAudio only, track a backend feasibility decision and publish the limitation. [Qubes audio architecture](https://doc.qubes-os.org/en/latest/developer/system/audio.html) |

**Measures of success.** A first-time user can enable processing on a playing browser within one minute after install. The qualification suite produces repeatable routing and DSP results. A saved profile can move between two qualified Linux installations. Measure using opt-in sessions and local fixtures.

**Decisions at review.** Confirm the alpha reference hardware, the Ubuntu LTS and Qubes template, and whether standalone PulseAudio becomes a funded compatibility milestone if a required target needs it. Approve numerical budgets after baseline measurement. Listening similarity to FxSound is a comparison exercise. Imported FxSound factory presets and exact DSP equivalence would require a separate product decision.

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
