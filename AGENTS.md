# Working on SoniX.Pro

This guide is for every contributor and coding agent, whatever tool you use. TTox.Tech maintains the project · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

## Read first, in this order

1. [docs/STATE.md](docs/STATE.md) — where the work stands now: the current sprint, row status, cloud versus hardware evidence, open PRs, pending human checks, decisions and the log.
2. [docs/DEVELOPMENT-PLAN.md](docs/DEVELOPMENT-PLAN.md) — what to build, one row per commit, in sprint order.
3. [docs/PRD.md](docs/PRD.md) — the product contract (R01–R44) and quality gates.
4. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — how the code is built, the real-time rules, and which files each requirement touches.
5. [docs/design/STUDIO-CONSOLE.md](docs/design/STUDIO-CONSOLE.md) — the window design, for any GUI work.

## Rules

- Build bottom to top in the approved build order recorded in STATE.md. Do not start a sprint until the previous one passes its gate there. Do not build any requirement still marked *proposed*, or the build rows of an investigation (R37, R39), until the owner approves it.
- Branch from current `main` with a neutral topic name, open a **draft PR**, and never push to `main`.
- Commit as `TTox.Tech <contact@ttox.tech>`, with the message format and trailers in STATE.md *Conventions*. Use one plan row per commit.
- Never name an AI tool, assistant or vendor in commits, PRs, branch names, files or code. Add no co-author lines, session links or generated-by footers.
- Run `make check`. If a test cannot run in your environment (for example `tests/studio-session.sh` without filter-chain LV2), say so in the PR and leave the row's hardware check pending.
- **Update docs/STATE.md in the same PR.** Change the `Updated` timestamp, fix the tables, and append one log line per event in the documented format. Never rewrite old log lines.

**TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
