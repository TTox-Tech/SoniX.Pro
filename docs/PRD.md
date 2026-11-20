# SoniX.Pro | Product requirements

**Planning draft v1.0 · 20 November 2026**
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
| Linux v1 | Qualified Debian-family builds and Qubes AppVM scope, per-device presets, accessible UI, local diagnostics, level-matched audition, original bass/clarity/dynamics controls, upgrade and uninstall evidence. Publish support by tested configuration. |
| Advanced preview | Per-app bypass/presets followed by opt-in left/right EQ and headphone correction import. Ship each feature when its own tests pass. |
| Later investigation | Standalone PulseAudio and ALSA-only backends, physical surround, IR convolution, synchronised multi-output, mic processing and multi-qube AudioVM routing each require separate feasibility work. Other operating systems fall outside the product scope. |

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
| Wired latency | Compare enhanced and direct impulse captures through the same wired route. Use 100 events at 48 kHz and report median/p95 added latency. Target p95 ≤20 ms. Report Bluetooth profile and its extra delay separately. |
| Continuity | Run 30 minutes of stereo 48 kHz playback, including 100 EQ adjustments and ten unrelated hotplugs. Target zero additional xruns over the direct baseline and zero unexpected route changes. |
| Recovery | Ten repeats each of Quit, forced exit, unplug/replug and suspend/resume. Target zero wrong-speaker leaks in pinned mode. Recover within 3 s of the target endpoint becoming available on the qualification rig. |
| Resource use | Measure ten minutes of silence with the window hidden. Proposed target ≤1% of one reference CPU core averaged over the interval. Track memory across 100 reconnects and investigate sustained growth. |
| DSP and presets | Compare dry/neutral fixtures, EQ frequency response, limiter ceiling and saved responses at 44.1/48 kHz. Report sample peaks against the configured ceiling in dBFS. Treat true-peak limiting as a separate future capability. |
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
