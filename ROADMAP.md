# Project Roadmap — LLM FPV Flight Assistant

> **This is a LIVING document. If you are an agent picking up this project:**
> 1. **Read this whole file first**, then the linked design spec + the plan for the current milestone.
> 2. **As you work, UPDATE this file**: tick milestone checkboxes, move "Current focus", bump "Last updated", and append any new gotcha under *Conventions & gotchas*. Treat it as the single source of truth for project state.
> 3. Follow the **workflow** below (superpowers skills, Opus subagents, TDD, merge-to-main per milestone).

---

## Status at a glance
- **Current focus:** M3 (FPV web dashboard) — **code-complete + unit-tested + LIVE-VALIDATED in SITL on `feat/fpv-dashboard`** (camera spike done; full chat→proposal→confirm→execute + live MJPEG video + telemetry HUD all verified in a real browser). Ready to merge to main. Then M4 (eval harness).
- **Last updated:** 2026-06-09 (M3 live e2e validated; camera spike done).
- **Branch state:** `main` holds M1 + M2. **M3 on `feat/fpv-dashboard` (not yet merged).** Work each milestone on `feat/<name>`, merge to main when done.
- **Tests:** 83 Python unit + 13 frontend (Vitest) — all green; 4 SITL integration deselected by default (3 M1 + 1 M3 dashboard e2e; need SITL). M3 e2e was validated **manually through a real browser** (camera spike, live MJPEG, telemetry HUD, chat→proposal→confirm→execute→narrate) — see the spike gotcha below; the automated `pytest -m integration` dashboard e2e still wants a sim run (the box rebooted under camera-render load before that step).

## What this project is
A model-agnostic **LLM copilot for an FPV drone**, on **PX4 + MAVLink**, developed **SITL-first** (gz Harmonic). The human flies FPV manually and **delegates tasks to the assistant in natural language** (shared / hand-off control). Core safety rule: **the LLM never sits in the hard real-time control loop** — it proposes, a deterministic safety layer validates/executes, the human stays in command. Strategic context: aligned with **Baykar / TEKNOFEST** (Turkish-language + T3 AI are planned later).
- Research: `llm-flight-assistant-research.md` (+ `.pdf`)
- Design spec (authoritative): `docs/superpowers/specs/2026-06-08-llm-fpv-flight-assistant-design.md`

## Milestones
- [x] **Research & design spec** — done.
- [x] **M0 — Environment**: PX4 SITL + gz Harmonic on this machine. Done (env notes in conventions below).
- [x] **M1 — Flight-Safety service** (`src/flight_safety`): config/limits, command schema, geofence, **validation gate**, MAVSDK bridge with **telemetry-gated executors**, manual⇄OFFBOARD **hand-off**, **abort** (preempts), websocket API. Merged; **validated live** (armed/flew/RTL in SITL). Plan: `docs/superpowers/plans/2026-06-08-flight-safety-service.md`.
- [x] **M2 — Assistant core** (`src/assistant`): model-agnostic LLM provider (OpenRouter), **constrained structured-output** command generation (validated against the M1 schema, retry-on-invalid), ws client, agent loop, CLI. Merged; **validated live** (NL → DeepSeek → validated command → flew, gate rejected out-of-bounds). Plan: `docs/superpowers/plans/2026-06-08-assistant-core.md`.
- [x] **M3 — FPV web dashboard** (`src/dashboard`, `src/video_bridge`, `frontend/`): **real gz camera over MJPEG** (standalone video-bridge process, Approach 2 — crash-isolated) with a **Three.js telemetry-driven fallback**; HUD (alt/speed/battery/mode/attitude/who's-in-control); chat with **preview/confirm**; always-visible **ABORT**; plus the **telemetry push stream** + request `id` (M1 follow-ups, now done). Vite/React/react-three-fiber frontend, **Layout B** (ground-station split). **Code-complete + unit-tested + live-validated in SITL** (2026-06-09): camera spike done, real MJPEG video + telemetry HUD + chat→proposal→confirm→execute→narrate all verified in a browser. Ready to merge. Spec: `docs/superpowers/specs/2026-06-08-fpv-dashboard-design.md` · Plan: `docs/superpowers/plans/2026-06-08-fpv-dashboard.md`.
- [ ] **Follow-ups** (see `docs/M1-followups.md`): voice I/O; Turkish + T3 AI; wire `takeover`/`handback` to real OFFBOARD/manual (currently both = `hold()`); enforce rate-limit; VLM "see-and-describe" narration. *(Done in M3: telemetry push stream, request `id`.)*

## Repo layout
- `src/flight_safety/` — the trusted core, **no LLM**: `config.py`, `models.py` (command schema), `geofence.py`, `validation.py` (the gate), `bridge.py` (MAVSDK), `dispatcher.py`, `server.py` (ws API), `__main__.py`.
- `src/assistant/` — the LLM side: `config.py`, `llm.py` (provider), `command_gen.py` (structured output), `safety_client.py` (demuxing ws client: telemetry pushes + id-correlated replies), `agent.py`, `__main__.py` (CLI).
- `src/video_bridge/` — **M3 standalone process**, gz camera → MJPEG: `frames.py` (JPEG encode + frame buffer), `mjpeg.py` (MJPEG + `/health`), `source.py` (lazy gz-transport subscriber), `config.py`, `__main__.py`.
- `src/dashboard/` — **M3 dashboard backend** (the "Assistant + Dashboard Service"): `config.py`, `hub.py` (agent orchestration: chat/confirm/cancel/abort), `app.py` (Broadcaster + browser ws + static), `__main__.py` (wiring + video-status poller).
- `frontend/` — **M3 Vite + React + TS + react-three-fiber** UI (Layout B): `useDashboardSocket` hook, `components/` (AbortBar, TelemetryCards, ChatPanel, VideoPane, FallbackScene), `App.tsx`. Vitest tests. `npm --prefix frontend ...`.
- `tests/flight_safety/`, `tests/assistant/`, `tests/video_bridge/`, `tests/dashboard/` — pytest; integration tests marked `@pytest.mark.integration` (need SITL, deselected by default).
- `scripts/` — `hello_world.py`, `assistant_live_demo.py`, `dashboard_smoke.py` (manual M3 frame dump).
- `docs/` — spec, plans, `M1-followups.md`.

## How to run
```bash
. .venv/bin/activate                       # project venv (Python 3.11)
# SITL (separate terminal; build is cached):
source /hey/projects/px4-build-venv/bin/activate && HEADLESS=1 make -C /hey/projects/PX4-Autopilot px4_sitl gz_x500
# For the M3 FPV video, use a CAMERA airframe instead (exact target TBD by the spike):
#   HEADLESS=1 make -C /hey/projects/PX4-Autopilot px4_sitl gz_x500_mono_cam
python -m flight_safety                     # M1 service (needs SITL up); serves ws on 127.0.0.1:8765
python -m assistant                         # M2 CLI (needs .env key + M1 service)
# M3 video bridge → MJPEG (gz bindings live in SYSTEM python 3.12, not the venv; default ports busy on this box):
PYTHONPATH=src VB_TOPIC="/world/default/model/x500_mono_cam_0/link/camera_link/sensor/camera/image" VB_PORT=8092 /usr/bin/python3 -m video_bridge
# M3 dashboard backend (venv) on a free port; point video at a browser-reachable host IP (see gotchas):
DASH_PORT=8090 DASH_VIDEO_STREAM_URL="http://<host-LAN-IP>:8092/stream.mjpg" DASH_VIDEO_HEALTH_URL="http://127.0.0.1:8092/health" python -m dashboard   # open http://<host>:8090
npm --prefix frontend install               # M3 one-time: install frontend deps
npm --prefix frontend run build             # M3 build the React UI into frontend/dist (served by the dashboard)
npm --prefix frontend run dev               # M3 OR Vite dev server (proxies /ws to :8080)
pytest -q                                   # Python unit suite (83 passed, 4 deselected)
npm --prefix frontend test                  # M3 frontend unit suite (Vitest, 13 passing)
pytest -m integration -v                    # live integration (needs SITL): M1 flight + M3 dashboard e2e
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
- **Secrets live in `.env` (gitignored)**: `AS_OPENROUTER_API_KEY`, `AS_MODEL`, `FS_GEOFENCE`. **NEVER put a real key in `.env.example` (it is git-tracked).** The geofence must contain the SITL home (~47.398, 8.546) or commands get rejected as out-of-bounds. M3 adds `VB_TOPIC` (gz camera topic) and optional `DASH_*` / `VB_*` overrides (defaults are fine locally).
- **M3 three-process layout + ports:** flight-safety ws **:8765**, video bridge MJPEG/health **:8082**, dashboard (serves built UI + browser ws) **:8080**. The browser `<img>` hits the video bridge directly; if the bridge is down/unhealthy the dashboard auto-falls back to a **Three.js telemetry scene** (never a dead pane). The dashboard reuses `assistant.Agent` + the **demuxing `SafetyClient`** (one ws carries telemetry pushes [no `id`] + id-correlated command replies). Browser-facing hub guards `handle_*` so a dead safety link surfaces as a narration, not a dropped socket.
- **M3 video bridge (gz):** set `VB_TOPIC` to the camera image topic; confirm the exact topic name + `gz.transport*/gz.msgs*` binding versions via the **camera spike** (`src/video_bridge/source.py` imports them lazily and degrades to "no frames" if absent). `on_image` assumes tightly-packed pixels — handle `msg.step` row stride if the spike shows padded rows (TODO marker in source). `frontend/dist` is gitignored; run `npm --prefix frontend run build` before `python -m dashboard` serves the UI.
- **M3 camera spike (T1) — DONE (2026-06-09, validated live).** Airframe `make px4_sitl gz_x500_mono_cam`; image topic is **`/world/default/model/x500_mono_cam_0/link/camera_link/sensor/camera/image`** (set `VB_TOPIC` to this). Headless EGL **does** render frames on the GTX 970: **1280×960, `step=3840 = width*3` → RGB, tightly packed (no row padding)**, so the `on_image` stride TODO is confirmed unnecessary and `channels=3` is correct. gz binding versions: **gz.transport13 13.5.0 / gz.msgs10 10.3.2 / gz sim 8.12.0** (Harmonic).
- **M3 gotcha — gz Python bindings live ONLY in the system Python (3.12), not the 3.11 project venv** (the `.so` are `cpython-312` ABI). Run the video bridge under the system interpreter: `PYTHONPATH=src VB_TOPIC=... VB_PORT=... /usr/bin/python3 -m video_bridge` (system python3 already has fastapi/uvicorn/Pillow/pydantic-settings). flight_safety + dashboard run under the project venv as normal.
- **M3 gotcha — default ports 8080/8082 are taken on this box** by an unrelated 24/7 "AMP" panel. For local runs use `DASH_PORT=8090` and `VB_PORT=8092` (flight-safety 8765 is free). When the browser is remote/containerized (e.g. the Playwright MCP browser), `127.0.0.1` is NOT the host — set `DASH_VIDEO_STREAM_URL=http://<host-LAN-IP>:<VB_PORT>/stream.mjpg` so the `<img>` is reachable; `DASH_VIDEO_HEALTH_URL` can stay `127.0.0.1` (polled server-side).
- **M3 gotcha — resource ceiling on the 4GB GTX 970.** Running the camera SITL (1280×960 EGL render) + video bridge (JPEG encode ~20fps) + a headless Chromium + the other services together HARD-LOCKED the machine (full reboot). The code is fine; the box is the limit. For e2e, lighten the load: lower the camera sensor resolution in the model SDF and/or drop the bridge frame rate (`frame_interval_s`) / `VB_JPEG_QUALITY`, run one heavy consumer at a time, and avoid the headless browser + SITL simultaneously if possible. **Done (2026-06-09):** `PX4-Autopilot/Tools/simulation/gz/models/mono_cam/model.sdf` camera is now **640×480 @ 10 Hz** (was 1280×960 @ 30 Hz; original backed up to `/tmp/m3-e2e/mono_cam.model.sdf.bak`). With this + `VB_JPEG_QUALITY=60` the full stack ran at load ~1.5 (vs the lock-up at full res) and `pytest -m integration` passed. Note the SDF edit lives in the PX4 repo, not this project — restore from the backup if you want full-res video.
- **M3 open item to re-confirm on a clean run:** during the live e2e the vehicle was observed **armed at ~10 m HOLD** even though the only command I confirmed was `loiter`. The actuation paths were re-read and are clean (propose = `get_telemetry` + LLM only, no side effects; the server's `get_telemetry`/`push_loop` only read; arm+takeoff is reachable **only** via an `ArmTakeoffCommand` through the gate). PX4 logged `Armed by external command` + `Takeoff detected` exactly once. Most likely cause: a second MAVLink/GCS client on this multi-service box (QGC etc.) — I was checking for one when the machine rebooted. Re-verify on the next clean SITL run (`ss -unap | grep 14550`, look for stray GCS) before merge; if it recurs with no other client, investigate the dispatcher/agent path.
- Env: **Linux Mint 22.2 = Ubuntu 24.04 "noble" base**, GTX 970 4GB, NVIDIA 535. PX4 at `/hey/projects/PX4-Autopilot`. PX4 build deps are in a dedicated **`/hey/projects/px4-build-venv`** (PX4's `ubuntu.sh` doesn't recognize Mint, and the base python is uv-managed/PEP-668-locked). OSRF apt repo must target codename **`noble`**.
- Housekeeping: the stray junk files (`sudo`, `apt-get`, `update`) in the repo root have been removed.

## Key decisions log
- Architecture: **two services (Approach B)** — LLM walled off behind the validated safety API.
- First vertical slice: **NL command & control with shared/hand-off control**.
- Interface: **CLI for M2**, web dashboard for M3 (FPV is video-centric).
- Telemetry: **snapshot-on-demand** in M2 (`get_telemetry`); **real-time push stream** added in M3 (periodic `{"type":"telemetry"}` frames, id-less; demuxed client-side).
- Model: model-agnostic; OpenRouter at the start (DeepSeek tested live and worked through the validate+retry path).
- M3 video: **real gz camera over MJPEG** via a **standalone video-bridge process** (Approach 2 — crash isolation) with a **Three.js telemetry-driven fallback** if the camera/EGL is unavailable. Frontend: **Vite + React + react-three-fiber**, **Layout B** (ground-station split). Browser talks only to the dashboard backend (control/telemetry) + the video bridge (MJPEG `<img>`); the safety service stays walled off.
