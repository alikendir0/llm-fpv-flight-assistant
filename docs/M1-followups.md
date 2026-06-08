# M1 Flight-Safety Service — tracked follow-ups

M1 is complete and validated (39 unit tests + 3 live SITL integration tests; end-to-end
websocket→gate→bridge→PX4 verified). The final holistic review's Critical/Important items
(C1 abort preemption, C2 fail-safe error handling, I3 test isolation, I4 dispatcher tests)
are **fixed**. The items below are deliberately deferred — none block M1, but the M2 (LLM
assistant) and M3 (dashboard) authors should know about them.

## Behavioral stubs (document so M2 isn't surprised)
- **`takeover()` is a stub** — it currently calls `action.hold()`, identical to `handback()`. Per spec §5 it should enter **OFFBOARD** so the assistant actually drives. Wire the MAVSDK `offboard` plugin when M2 needs real assistant control.
- **`handback()` returns to HOLD, not manual/RC** — a safe autonomous state, but not "the human is flying again." Wire a real manual/position-mode (or RC) switch when manual control is integrated. Note `abort` delegates to `handback`, so abort also lands in HOLD today.

## Deferred enforcement (spec §4.1 items not yet wired)
- **Rate limit** (`Settings.command_min_interval_s`) is defined but **not enforced**. Add a timestamp gate in the dispatcher when the assistant can fire commands back-to-back (M2).
- **Speed cap** (`Limits.max_speed_ms`) is defined but unused — latent until a verb carries a speed/velocity parameter.

## API contract gaps for M2/M3
- **No request/response correlation id.** The websocket envelope is `{"type":"command","command":{...}}` → reply `{"status":...}`. Now that command handling is concurrent (C1 fix) and at-most-one-in-flight (extra commands get `{"status":"rejected","reason":"busy..."}`), add an echoed `id` field so the assistant can match replies to requests.
- **No telemetry/event push stream.** Spec §4.1 says the service should publish a telemetry+events stream over the websocket; today it is request/reply only. **M2 narration ("orbit established, battery 78%") depends on this** — add a server→client push channel (e.g. a `{"type":"telemetry",...}` periodic frame) before/with M2.

## Minor / cosmetic
- `ekf_ok` is mapped from `is_local_position_ok` (a proxy, not a dedicated EKF-health flag); fine for SITL, revisit for GPS-denied.
- `goto()` reads position a second time for the AMSL conversion; `do_orbit` ground speed is hardcoded to 3.0 m/s (unrelated to `max_speed_ms`).

## Housekeeping
- Three root-owned junk files (`sudo`, `apt-get`, `update`) sit untracked in the repo root (from an early shell paste mishap). Remove with `sudo rm -f sudo apt-get update` from the project root.
