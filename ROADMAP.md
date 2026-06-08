# Project Roadmap — LLM FPV Flight Assistant

> **This is a LIVING document. If you are an agent picking up this project:**
> 1. **Read this whole file first**, then the linked design spec + the plan for the current milestone.
> 2. **As you work, UPDATE this file**: tick milestone checkboxes, move "Current focus", bump "Last updated", and append any new gotcha under *Conventions & gotchas*. Treat it as the single source of truth for project state.
> 3. Follow the **workflow** below (superpowers skills, Opus subagents, TDD, merge-to-main per milestone).

---

## Status at a glance
- **Current focus:** M3 (FPV web dashboard) — *not started*.
- **Last updated:** 2026-06-08 (end of M2).
- **Branch state:** `main` holds M1 + M2. Work each milestone on `feat/<name>`, merge to main when done.
- **Tests:** 52 unit + 3 live SITL integration — all green on `main`.

## What this project is
A model-agnostic **LLM copilot for an FPV drone**, on **PX4 + MAVLink**, developed **SITL-first** (gz Harmonic). The human flies FPV manually and **delegates tasks to the assistant in natural language** (shared / hand-off control). Core safety rule: **the LLM never sits in the hard real-time control loop** — it proposes, a deterministic safety layer validates/executes, the human stays in command. Strategic context: aligned with **Baykar / TEKNOFEST** (Turkish-language + T3 AI are planned later).
- Research: `llm-flight-assistant-research.md` (+ `.pdf`)
- Design spec (authoritative): `docs/superpowers/specs/2026-06-08-llm-fpv-flight-assistant-design.md`

## Milestones
- [x] **Research & design spec** — done.
- [x] **M0 — Environment**: PX4 SITL + gz Harmonic on this machine. Done (env notes in conventions below).
- [x] **M1 — Flight-Safety service** (`src/flight_safety`): config/limits, command schema, geofence, **validation gate**, MAVSDK bridge with **telemetry-gated executors**, manual⇄OFFBOARD **hand-off**, **abort** (preempts), websocket API. Merged; **validated live** (armed/flew/RTL in SITL). Plan: `docs/superpowers/plans/2026-06-08-flight-safety-service.md`.
- [x] **M2 — Assistant core** (`src/assistant`): model-agnostic LLM provider (OpenRouter), **constrained structured-output** command generation (validated against the M1 schema, retry-on-invalid), ws client, agent loop, CLI. Merged; **validated live** (NL → DeepSeek → validated command → flew, gate rejected out-of-bounds). Plan: `docs/superpowers/plans/2026-06-08-assistant-core.md`.
- [ ] **M3 — FPV web dashboard**: simulated camera feed + HUD overlay (alt/speed/battery/mode/who's-in-control) + chat box + always-visible **ABORT**, plus the **real-time telemetry push stream** over the websocket (the M1 follow-up narration needs). Brainstorm-light → spec/plan → build. Suggested branch: `feat/fpv-dashboard`.
- [ ] **Follow-ups** (see `docs/M1-followups.md`): voice I/O; Turkish + T3 AI; wire `takeover`/`handback` to real OFFBOARD/manual (currently both = `hold()`); enforce rate-limit; add request `id` to the ws envelope; VLM "see-and-describe" narration.

## Repo layout
- `src/flight_safety/` — the trusted core, **no LLM**: `config.py`, `models.py` (command schema), `geofence.py`, `validation.py` (the gate), `bridge.py` (MAVSDK), `dispatcher.py`, `server.py` (ws API), `__main__.py`.
- `src/assistant/` — the LLM side: `config.py`, `llm.py` (provider), `command_gen.py` (structured output), `safety_client.py`, `agent.py`, `__main__.py` (CLI).
- `tests/flight_safety/`, `tests/assistant/` — pytest; integration tests marked `@pytest.mark.integration` (need SITL, deselected by default).
- `scripts/` — `hello_world.py`, `assistant_live_demo.py`.
- `docs/` — spec, plans, `M1-followups.md`.

## How to run
```bash
. .venv/bin/activate                       # project venv (Python 3.11)
# SITL (separate terminal; build is cached):
source /hey/projects/px4-build-venv/bin/activate && HEADLESS=1 make -C /hey/projects/PX4-Autopilot px4_sitl gz_x500
python -m flight_safety                     # M1 service (needs SITL up); serves ws on 127.0.0.1:8765
python -m assistant                         # M2 CLI (needs .env key + M1 service)
pytest -q                                   # unit suite (52 passed, 3 deselected)
pytest -m integration -v                    # live integration (needs SITL)
python scripts/assistant_live_demo.py       # non-interactive NL->fly demo (needs key + service)
```

## Conventions & gotchas — KEEP THIS UPDATED
**Workflow:** superpowers `brainstorming` → `writing-plans` → `subagent-driven-development`. Dispatch implementer/review subagents on **Opus** (`model: opus`) — the user explicitly wants Opus, no cheaper models. Strict **TDD** (test fails first), one commit per task, then `finishing-a-development-branch` → merge to `main`. One feature branch per milestone.

**Design invariants:** LLM never in the real-time loop; the **validation gate is authoritative**; **abort preempts** any in-flight command; model-agnostic via OpenRouter (OpenAI-compatible) with **constrained JSON output, not tool-calling**, validated by `flight_safety.models.parse_command` (single schema source of truth), retry once on invalid.

**Operational gotchas (learned the hard way):**
- **`pkill -x mavsdk_server`** — use exact-name match. **Never `pkill -f mavsdk_server`**: `-f` matches your own shell's command line (it contains the string) and kills your shell (exit 144, no output).
- MAVSDK here reports `battery.remaining_percent` on a **0–100** scale → normalized to 0–1 in `bridge.read_telemetry`.
- MAVSDK connect string: **`udpin://0.0.0.0:14540`** (PX4 SITL offboard port).
- Each `FlightBridge` spawns its own `mavsdk_server` on 14540 → two can't run at once. Integration tests use a **shared module-scoped fixture**; `bridge.close()` stops the server.
- **Secrets live in `.env` (gitignored)**: `AS_OPENROUTER_API_KEY`, `AS_MODEL`, `FS_GEOFENCE`. **NEVER put a real key in `.env.example` (it is git-tracked).** The geofence must contain the SITL home (~47.398, 8.546) or commands get rejected as out-of-bounds.
- Env: **Linux Mint 22.2 = Ubuntu 24.04 "noble" base**, GTX 970 4GB, NVIDIA 535. PX4 at `/hey/projects/PX4-Autopilot`. PX4 build deps are in a dedicated **`/hey/projects/px4-build-venv`** (PX4's `ubuntu.sh` doesn't recognize Mint, and the base python is uv-managed/PEP-668-locked). OSRF apt repo must target codename **`noble`**.
- Housekeeping: root-owned junk files `sudo`/`apt-get`/`update` sit untracked in repo root (early paste mishap) — `sudo rm -f` them.

## Key decisions log
- Architecture: **two services (Approach B)** — LLM walled off behind the validated safety API.
- First vertical slice: **NL command & control with shared/hand-off control**.
- Interface: **CLI for M2**, web dashboard for M3 (FPV is video-centric).
- Telemetry: **snapshot-on-demand** in M2 (`get_telemetry`); **real-time push stream** deferred to M3.
- Model: model-agnostic; OpenRouter at the start (DeepSeek tested live and worked through the validate+retry path).
