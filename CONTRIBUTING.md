# Contributing to SoniX.Pro

SoniX.Pro is a Linux desktop audio enhancer at the prototype and design-review stage. You can run the Python CLI today. The native GUI and distro packages are planned. TTox.Tech maintains the project. [Product requirements](docs/PRD.md) · [Development plan](docs/DEVELOPMENT-PLAN.md)

## What we work on first

| Milestone | Work contributors can help with | Evidence for review |
|---|---|---|
| S01 · Establish the baseline | Generate deterministic stereo fixtures, measure a direct wired path on CachyOS and inspect the audio server exposed by a multimedia AppVM on Qubes OS. | Fixture checksum, exact software versions, measurement method and observed output. These results inform the choice of backend. |
| S02–S03 · Make routing reliable | Track ownership of the virtual output, pin headphones, handle unrelated device events, and recover after a crash or server restart. | The original route is restored, a pinned headset never leaks to speakers and the endpoint keeps the user’s volume. |
| S04–S06 · Deliver the CachyOS alpha | Implement stereo processing, dry bypass, native GUI controls, recoverable preset storage and an installable build. | A listener can enable a playing stream, hear a change, save a preset, bypass and quit. Attach the route and signal checks for the tested build. |
| S07–S10 · Qualify Linux v1 | Add the planned effects and accessibility flows. Exercise installation, upgrade and removal on Ubuntu, Kali and Parrot OS. Test qube isolation and persistence separately. | Each support claim names the distro image, backend and build that passed. |
| S11–S12 · Explore advanced features | Prototype per-app rules, independent channels and headphone correction after the core release gates pass. | Show isolation between apps or channels and a working return to the prior profile. |

The first project review covers the CachyOS reference rig, the Ubuntu LTS release, the Qubes template and the audio backend each exposes. Until those choices are recorded, findings from individual setups help with feasibility. [Qualification criteria](docs/PRD.md#qualification-and-release-decision)

## Report a problem or propose a change

Search the SoniX.Pro tracker for the symptom first. For routing or audio reports include the SoniX.Pro commit, distro and version, audio server and version, device type, expected result, observed result and the shortest sequence that shows the difference. For wrong-output reports, say which endpoint actually received audio. Use a synthetic signal when sharing a recording. [SoniX.Pro issues](https://github.com/TTox-Tech/SoniX.Pro/issues)

For a proposal, identify the listener’s task, the relevant requirement or sprint row and one observable acceptance check. Upstream issue numbers refer to FxSound. Cross-link the two trackers when a report led to a SoniX.Pro test. [Upstream issue inventory](docs/audit/FXSOUND-ISSUES.md) · [Codebase audit](docs/CODEBASE-AUDIT.md)

## Prepare a pull request

1. Start from the current `main` and use a topic branch. Pick one independently reversible change. Keep its regression test with the change. Separate unrelated behaviours into separate commits.
2. Run the check for the change. `python3 -m sonix --help` checks the CLI entry point. `python3 docs/audit/probe-prototype.py` measures offline output and virtual-sink cleanup on Linux with FFmpeg, PipeWire, PipeWire-Pulse and pactl installed. At the audited baseline, the lifecycle probe prints one surviving sink after SIGTERM or SIGKILL. It reports measurements, so compare its output with the expected result for your change.
3. In the PR, describe what the user will observe, link the issue or sprint ID, and give the test setup and result. List any hardware or distro checks still pending. For sound changes, attach the fixture and settings needed to reproduce the comparison.
4. Use your own public Git author identity for contributions. Review the name and email that will appear in Git history. TTox.Tech uses its project identity and the trailers documented in the development plan for maintainer-authored commits. Maintainers integrate reviewed changes with their individual commits intact. [Commit policy](docs/DEVELOPMENT-PLAN.md#commit-attribution-and-integration-policy)

The project’s original code is MIT-licensed. For proposed third-party code, presets, fonts or other assets, identify the source and license in the PR so maintainers can review what would be distributed. [Project license](LICENSE) · [Source provenance](docs/CODEBASE-AUDIT.md#source-provenance-for-a-fresh-build)

**TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
