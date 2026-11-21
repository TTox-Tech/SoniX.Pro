# Contributing to SoniX.Pro

Thank you for helping. TTox.Tech maintains SoniX.Pro · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

## Start here

1. Read [docs/STATE.md](docs/STATE.md) to see the current sprint and what is waiting.
2. Find the row you want to work on in the [plan](docs/DEVELOPMENT-PLAN.md). Its requirement is in the [PRD](docs/PRD.md), and the [architecture guide](docs/ARCHITECTURE.md) says which files it touches.
3. Coding agents and automation follow [AGENTS.md](AGENTS.md).

## Report a problem

Search the [issues](https://github.com/TTox-Tech/SoniX.Pro/issues) first. Include the SoniX.Pro commit, distro and version, PipeWire and WirePlumber versions (`python3 -m sonix probe --json`), the device and connection, what you expected, what happened, and the shortest steps that show it. For a wrong-output report, say which device actually played. Share synthetic signals (`make fixtures`), never personal recordings.

## Propose a change

Name the listener's task, the requirement or sprint row it serves, and one observable acceptance check. Upstream FxSound issue numbers refer to [their tracker](https://github.com/fxsound2/fxsound-app/issues); the [issue inventory](docs/audit/FXSOUND-ISSUES.md) maps them to SoniX.Pro tests.

## Send a pull request

1. Branch from current `main` with a topic name. Make one reversible change per commit and keep its test in the same commit.
2. Run `make check`. If a test cannot run on your machine, say which one and why.
3. In the PR, describe what the listener will observe, link the row, and give the setup and result. For sound changes, attach the fixture and settings needed to reproduce the comparison.
4. Use your own public Git identity. Maintainer commits use the TTox.Tech identity and trailers described in the [plan](docs/DEVELOPMENT-PLAN.md#commit-attribution-and-integration-policy).

## Licensing

Original code is [MIT](LICENSE). For third-party code, presets, data, fonts or images, give the source and licence in the PR. GPL and AGPL code (for example EasyEffects, LSP, Calf and FxSound) may be read as a behaviour reference only, never copied or linked. The [research licensing table](docs/research/FEATURE-RESEARCH.md#licensing-summary) lists what is allowed.

**TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
