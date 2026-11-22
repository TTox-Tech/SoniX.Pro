# SoniX.Pro | Project state

**Updated** 2026-11-21T20:40Z · **main at** `44ab495` · **Maintainer** TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This file is the single source of truth for *where the work stands*. Any person or coding agent, using any tool, should read it before starting and update it in the same PR as their change. The [development plan](DEVELOPMENT-PLAN.md) says *what* to build and in what order. The [PRD](PRD.md) is the product contract. This file says *what is done, what is verified, where, and what is waiting*. When this file and the plan disagree about status, this file wins. When they disagree about scope, the plan wins.

## Now

- **Current sprint:** S06 (Phase B · CachyOS alpha). Rows S06.01–S06.09 are merged. **S06.10 is waiting on the owner's CachyOS qualification run.**
- **Next sprint:** S07 starts after the S06 gate passes. The build order is bottom to top, and each gate must pass before the next sprint starts.
- **Build order (approved 2026-11-21):** S06.10 → S07 → S14 → S17 → S18 → S13 → S16 → S08 → S09 → S10 (Linux v1) → S11 → S12 → S15 → S19 → S20 → S21 → S22 → S23 → S24. The reasons for each position are in the plan's [approved build order](DEVELOPMENT-PLAN.md#approved-build-order).
- **Blocked on a human:** see *Pending human checks*.
- **Open PRs:** see *Branches and PRs*.

## Sprint status

Status values: `done` (merged and its gate evidence recorded), `merged` (code on main, gate evidence still missing), `open` (PR not merged), `planned`, `proposed` (needs owner approval), `blocked`.

| Sprint | Status | Evidence | Still open |
|---|---|---|---|
| S01 · Reference and backend | merged | PR #5: S01.01 fixtures, S01.03 `sonix probe`, S01.07 legacy mode retired | S01.02, S01.04 (wired latency baseline) need the CachyOS rig. S01.05 needs a Qubes AppVM. S01.06 architecture decision waits on those results. |
| S02 · Routing | done | PR #8. Cloud: `tests/routing-session.sh` with the builtin copy filter. Hardware: owner's CachyOS `make check` passed on main (PipeWire 1.6.11, WirePlumber 0.5). | — |
| S03 · Recovery | merged | PR #9, PR #15 (volume-switch settle fix). Cloud routing session passes. Owner's CachyOS `make check` passed. | Physical rows not yet evidenced on a rig: S03.02/S03.03 (real USB unplug and replug), S03.04 (monitor sleep/wake), S03.06 (service restart mid-stream on hardware), S03.08 (ten real suspend/resume cycles). |
| S04 · DSP | done | PR #10, PR #12 (look-ahead limiter: 1.5 ms, 20 ms hold, 90 ms release, 71 frames at 48 kHz). Owner's CachyOS `make check` passed, including S04.08 live vs offline. | Gate items: added wired latency vs the S01.04 baseline (baseline not measured yet); xrun count during a live EQ sweep. |
| S05 · Desktop console | merged | PR #11 (58 console checks on broadway, cloud). Owner's CachyOS `make check` passed all rows. | Gate: listener journey on a real desktop while video plays, and the first-time-listener icon test. |
| S06 · Presets and alpha package | merged | PR #14: preset format 2, atomic saves, export/import, per-output bindings, v1 upgrade with backup, launcher, `make uninstall`, `tests/install-check.sh`, `packaging/arch/PKGBUILD`, `make arch`. | **S06.10**: owner's CachyOS run on main: `make check`, `make arch`, `pacman -U`, menu launch, wired/USB/Bluetooth playback, upgrade, uninstall. |
| S07–S12 | planned | — | Interleaved with S13–S24 in the approved build order. |
| S13–S16 (Phase F) | planned | R15–R24 approved 2026-11-21, in PRD v1.1 | Built at their steps in the build order. |
| S17–S24 (Phase G) | planned | R25–R44 approved 2026-11-21, in PRD v1.1; [feature research](research/FEATURE-RESEARCH.md) | Built at their steps. R37 and R39 are investigations until S21.05 and the S24 spike record a decision. |

## Verification: cloud versus hardware

The cloud container is Ubuntu 24.04 with PipeWire 1.0.5 (no filter-chain LV2) and WirePlumber 0.4. `tests/studio-session.sh` cannot pass there. Use `/usr/bin/python3.12` for GTK. The owner's reference rig is CachyOS with PipeWire 1.6.11 and WirePlumber 0.5. From 2026-11-21 the listening and measurement rig is **Audio-Technica ATH-M50x** headphones on a **Behringer U-PHORIA UMC22** interface. The owner approves objective gates with this rig. The UMC22's maker specifies 16-bit/48 kHz, which `pw-dump` on the rig must confirm. Its output-to-input loopback serves latency, response and THD measurements.

| Check | Cloud | Owner's CachyOS rig |
|---|---|---|
| Unit tests (`tests/test_*.py`, `processor-test`) | pass | pass |
| `tests/console-session.sh` (58 checks) | pass | pass |
| `tests/install-check.sh` | pass | pass |
| `tests/routing-session.sh` | pass | pass |
| `tests/studio-session.sh` (live vs offline) | cannot run | pass |
| Physical unplug, suspend/resume, Bluetooth | cannot run | not yet recorded |
| Wired latency baseline (S01.04) | cannot run | not yet recorded |
| Arch package install (S06.10) | cannot run | pending |
| Qubes AppVM (S01.05, S10) | cannot run | no image yet |

## Branches and PRs

| PR | Branch | Status | Purpose |
|---|---|---|---|
| — | `fix/route-rebuild-recovery` | local | Restore owned defaults after failed rebuilds and Follow transitions; keep retry available. Physical output tests remain pending. |

Merged: PRs #1–#22 (#22 the lean-code review; #21 the studio design v3.1; #20 the DAW vision research; #19 the new logo; #16 added the research, plan v2.3 and this file; #17 recorded the approvals and build order; #18 made the docs lean and rewrote the README). `main` is the only long-lived branch.

## Pending human checks

| Since | Who | Check | Unblocks |
|---|---|---|---|
| 2026-11-21 | Owner | CachyOS S06.10 run on main: `make check`, `make arch`, `pacman -U`, menu launch, wired/USB/BT playback, upgrade, uninstall | S06 gate, then S07 |
| 2026-11-21 | Owner | S05 gate: listener journey on a real desktop, first-time icon test | S05 → done |
| 2026-11-20 | Owner | S01.02, S01.04 on the CachyOS rig; S01.05 on a Qubes AppVM | S01.06 decision |
| 2026-11-21 | Owner | Physical S03 rows (USB unplug, monitor sleep, suspend/resume) | S03 → done |
| 2026-11-21 | Owner | Read the DAW vision research and decide the eight questions in its §8 (approve as a post-v1 proposal or not) | Phase H proposal |
| 2026-11-21 | Owner | Check the redrawn logo against the concept (`docs/images/logo-sheet.svg`) and approve or list changes | Brand PR |
| 2026-11-21 | Owner | `CONTRIBUTING.md` was rewritten in PR #18; merge any local edits on top of it | Docs refresh |
| 2026-11-21 | Owner | Decide the lean-review findings in CODEBASE-AUDIT.md §9: one CLI sound engine or two, a CI workflow, the stale branch and the screenshot metadata | Lean review |

## Decisions

| Date | Decision | By |
|---|---|---|
| 2026-11-20 | Build bottom to top, S01 → S12; each gate passes before the next sprint. | Owner |
| 2026-11-20 | R15–R24 and Phase F are proposals until approved. | Owner |
| 2026-11-21 | GTK 4 is the implemented UI toolkit (PRD proposed Qt 6); confirm at S01.06. | Recorded |
| 2026-11-21 | Studio console design: no separate Effects/Equalizer tabs; vertical faders; Sound and Routing scenes. | Owner |
| 2026-11-21 | Look-ahead limiter approved and merged (PR #12). | Owner |
| 2026-11-21 | No commit, PR, branch, file or text may name an AI tool or vendor. No co-author or session-link trailers. | Owner |
| 2026-11-21 | R15–R44 approved. Each feature is built bottom to top at the layer it depends on (approved build order in plan v2.4). | Owner |
| 2026-11-21 | R25 linear-phase EQ is an opt-in music mode with a latency exception; the default chain keeps the 20 ms target. | Owner |
| 2026-11-21 | Headphone correction covers the widest set of models: user AutoEQ file import plus an OPRA model list (CC BY-SA 4.0, attributed). AutoEq results are not bundled. | Owner |
| 2026-11-21 | R37 virtual speakers and R39 spectral-balance assist are kept as investigations. | Owner |
| 2026-11-21 | Keep the current split: C++ real-time engine, Python GTK UI. No full C++ rewrite; build what is planned. | Owner |
| 2026-11-21 | Reference rig for gates: ATH-M50x + Behringer UMC22 on CachyOS. | Owner |
| 2026-11-21 | Lean docs: one home per topic (PRD = requirements, plan = schedule, ARCHITECTURE = how, STATE = status, research = why and sources). README is the product overview for every role. | Owner |
| 2026-11-21 | Logo: graphite tile #101214 with the ice-blue #62D6EE resonance mark, exactly symmetric; wordmark in Plus Jakarta Sans ExtraBold (OFL), outlined. Used for the app icon and README. | Owner |

## Conventions

- **Branch** from current `main`. Use neutral topic names such as `s07-effects` or `docs/<topic>`. Open a **draft PR**; never push to `main`.
- **Commit identity:** `TTox.Tech <contact@ttox.tech>` as author and committer. Set it in the repository's local Git config.
- **Commit message:** an imperative subject from the plan's row (for example `feat(effects): add a bass control with neutral default`). In the body, put `Sprint:`, `Requirement:` and `Verification:` lines, then the `Signed-off-by: TTox.Tech <contact@ttox.tech>` and `Project-Website: https://www.ttox.tech` trailers. Use one row per commit.
- **Checks:** run `make check` before pushing. In the cloud, run each test that can run there, and say which ones need the rig.
- **PR body:** what the listener observes, the sprint and row IDs, the test setup and result, and which hardware checks are still pending.
- **Website:** use https://www.ttox.tech wherever a project link is needed.

## How to update this file

1. Update it **in the same PR** as the change it describes. A row is not `done` until this file records its evidence.
2. Change the `Updated` timestamp (UTC, ISO 8601, minute precision) and `main at` hash in the header.
3. Edit the tables to the true state. Do not delete history; move finished items out of *Pending human checks* and record the outcome in the log.
4. **Append one line to the log for every event.** Never edit or remove an old line; correct it with a new line.
5. At every sprint review and gate decision, the reviewer confirms this file matches reality before recording pass, hold or limited preview.

## Log

Append only, oldest first. **One event per line**, in this exact format, so tools can grep and sort it:

`YYYY-MM-DDTHH:MMZ | <sprint or area> | <ref: PR #, row ID or commit> | <event> | <detail with results and environment> | <who>`

Events: `merged`, `opened`, `verified-cloud`, `verified-hw`, `failed`, `blocked`, `decision`, `proposed`, `approved`, `note`. Times are UTC. Entries before this file existed come from Git history and project notes, and their times are merge times.

```text
2026-11-20T22:58Z | S01-S12 | PR #1 | merged | feature/linux-studio studio prototype merged to main: GTK 4 window, C++ LV2 processor in a client-owned PipeWire filter | TTox.Tech
2026-11-20T23:38Z | plan | PRD + plan | decision | build bottom to top S01 to S12, each gate before the next; R15-R24 and Phase F proposals only (exact time not recorded; logged at PR #2 merge) | owner
2026-11-20T23:38Z | plan | PR #2 | merged | development plan v2.0: implementation status, FxSound/EasyEffects audit, proposed R15-R24 and Phase F | TTox.Tech
2026-11-21T00:09Z | design | PR #4 | merged | docs(design): studio console specified and GUI rows restated (plan v2.1) | TTox.Tech
2026-11-21T00:09Z | S01 | PR #5 | merged | S01.01 fixtures, S01.03 sonix probe, S01.07 legacy mode retired; S01.02/S01.04/S01.05 need rig or Qubes | TTox.Tech
2026-11-21T00:10Z | S01-S06 | PR #6 | merged | feature/linux-studio follow-up merged to main | TTox.Tech
2026-11-21T00:31Z | design | PR #7 | merged | docs(design): two-scene studio design with icons and tooltips adopted (plan v2.2) | TTox.Tech
2026-11-21T00:40Z | S02 | PR #8 | merged | routing: endpoints, owned sink, link, move streams, rollback, restore; tests/routing-session.sh runs in cloud with builtin copy filter | TTox.Tech
2026-11-21T00:40Z | S02 | PR #8 | verified-hw | owner CachyOS make check on main passed; PipeWire 1.6.11, WirePlumber 0.5 (exact time not recorded; logged at merge) | owner
2026-11-21T00:58Z | S03 | PR #9 | merged | recovery: Session.reconcile follow/pin, resume, rebuild; output linked manually (node.autoconnect=false) because WP 0.4 ignores node.dont-fallback | TTox.Tech
2026-11-21T01:27Z | S04 | PR #10 | merged | DSP: offline renderer build/sonix-render, tests/dsp.py, limiter reduction, input peaks, sonix/meter.py | TTox.Tech
2026-11-21T01:27Z | S04 | PR #10 | verified-hw | owner CachyOS make check on s04-dsp passed in full including S04.08 live vs offline (1 kHz EQ and full chain) (exact time not recorded) | owner
2026-11-21T08:39Z | S05 | PR #11 | merged | studio console: sonix/studio.py, widgets.py, theme.py, icons; 58 console checks on broadway in cloud | TTox.Tech
2026-11-21T08:39Z | S05 | PR #11 | verified-hw | owner CachyOS make check passed all rows (58 console, routing, live vs offline); portal FUSE cleanup fixed in tests/studio-session.sh (exact time not recorded) | owner
2026-11-21T08:40Z | S04 | PR #12 | merged | look-ahead limiter approved by owner: 1.5 ms look-ahead, 20 ms hold, 90 ms release, 71 frames latency at 48 kHz | TTox.Tech
2026-11-21T08:40Z | S04 | PR #12 | verified-hw | owner CachyOS make check on main passed in full (exact time not recorded) | owner
2026-11-21T11:03Z | CLI | PR #13 | merged | fix(cli): refuse an existing output file before starting FFmpeg | TTox.Tech
2026-11-21T11:16Z | S06 | PR #14 | merged | S06.01-S06.09: preset format 2, atomic saves, export/import, per-output bindings, v1 upgrade, launcher, uninstall, PKGBUILD | TTox.Tech
2026-11-21T11:16Z | S06 | S06.10 | blocked | waiting on owner CachyOS run: make check, make arch, pacman -U, menu launch, wired/USB/BT, upgrade, uninstall | owner
2026-11-21T11:28Z | S03 | PR #15 | merged | S03.07 volume check waits for a new output's levels to settle; failure seen on owner CachyOS with WP 0.5 | TTox.Tech
2026-11-21T12:05Z | plan | PR #16 | proposed | plan v2.3: research of 32 ideas, proposed R25-R44 and Phase G (S17-S24); none approved | TTox.Tech
2026-11-21T12:05Z | process | PR #16 | opened | docs/STATE.md and AGENTS.md added; updating STATE.md is now part of every sprint review and gate | TTox.Tech
2026-11-21T12:02Z | plan | R15-R44 | approved | owner approved all of R15-R44; build bottom to top with each feature at its own layer; R37 and R39 kept as investigations | owner
2026-11-21T12:02Z | plan | R25 | decision | linear-phase EQ is an opt-in music mode with a latency exception | owner
2026-11-21T12:02Z | plan | R20 S15.05 | decision | widest headphone coverage: user AutoEQ file plus OPRA list (CC BY-SA 4.0); AutoEq results not bundled | owner
2026-11-21T12:03Z | plan | PR #16 | merged | feature research, plan v2.3, STATE.md and AGENTS.md on main (48feb1c) | owner
2026-11-21T12:05Z | plan | PR #17 | opened | plan v2.4 and PRD v1.1 record the approvals; approved build order S06.10 S07 S14 S17 S18 S13 S16 S08 S09 S10 S11 S12 S15 S19-S24 | TTox.Tech
2026-11-21T12:36Z | architecture | none | decision | keep C++ engine plus Python GTK UI; no C++ rewrite; build what is planned | owner
2026-11-21T12:39Z | research | PR #17 | note | research note v1.2: references section with 23 sources read and checked, 9 cited from background; KEMAR, SADIE II, PipeWire dither and patent expiry now confirmed | TTox.Tech
2026-11-21T14:05Z | rig | none | decision | ATH-M50x + Behringer UMC22 on CachyOS is the reference rig for gate approval | owner
2026-11-21T14:12Z | plan | PR #17 | merged | plan v2.4, PRD v1.1, research v1.2 with references, approvals and build order on main (6559e42) | owner
2026-11-21T14:14Z | docs | PR #18 | opened | lean docs: ARCHITECTURE.md added with implementation guide for R15-R44; requirement tables moved to PRD; competitor audit moved to research; plan v3.0; README rewritten for every role with real console screenshots and GIF; CONTRIBUTING rewritten | TTox.Tech
2026-11-21T14:14Z | docs | PR #18 | merged | lean docs and role-based README on main (de64532) | owner
2026-11-21T14:25Z | brand | PR #19 | opened | logo redrawn from the owner's concept as exact symmetric vectors; app icon, lockups, brand sheet and README header updated | TTox.Tech
2026-11-21T14:28Z | brand | PR #19 | merged | new logo on main (426f386); recorded late | owner
2026-11-21T15:40Z | research | PR #20 | proposed | DAW vision research (docs/research/DAW-VISION.md) and Phase H PROPOSAL in the plan: hybrid native + browser DAW on the MIT engine, starts only after S10; not approved | TTox.Tech
2026-11-21T15:55Z | design | PR #21 | opened | studio design v3.0: every approved requirement placed on Sound and Routing, three disclosure tiers, Advanced rack, plan tags, states, keyboard map, a11y and tokens; design only | TTox.Tech
2026-11-21T16:05Z | research | PR #20 | merged | DAW vision research on main (f1a151e); Phase H stays a proposal | owner
2026-11-21T16:45Z | design | PR #21 | updated | studio design v3.1: owner asked what looked AI-ish; one faceplate, neutral chrome with one signal colour, machined knobs, LED meters, live analyser, drag-on-curve and band listen, patchbay routing; design only | TTox.Tech
2026-11-21T17:20Z | code | refactor/lean-audit | opened | lean-code review, no behaviour change: shared atomic write and preset path, snap and meter label helpers, dead code and unused styles removed, Readout rejects inf; cloud make check identical to main (49 unit, processor-test, 99 console/install/routing checks); studio-session needs the rig | TTox.Tech
2026-11-21T17:23Z | design | PR #21 | merged | studio design v3.1 on main (66f4fc1); GUI rows from S07 on follow it | owner
2026-11-21T18:52Z | S03 | fix/route-rebuild-recovery | note | CachyOS make check passed on the local change: unit and processor checks, 73 console checks, install checks, private PipeWire routing including failed rebuild and Follow retry, and studio live-vs-offline checks; physical unplug and Bluetooth checks remain pending | TTox.Tech
2026-11-21T20:40Z | audit | docs/sound-metrics-audit | opened | sound metrics audit (docs/audit/SOUND-METRICS.md, tests/metrics.py, tests/rig-check.sh): nulls bit exact, limiter sample-safe; true peak up to +2.83 dBTP, graphic EQ +3 to +7 dB over the sliders when bands overlap, 1 % THD at 20 Hz, settings up to +8 LU louder than bypass; proposals P1-P10 incl. R45 output classes, none approved | TTox.Tech
```

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
