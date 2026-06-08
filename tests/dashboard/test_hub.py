import pytest
from assistant.agent import Agent
from dashboard.hub import DashboardHub


class FakeClient:
    def __init__(self): self.sent = []; self.aborted = False
    async def get_telemetry(self): return {"battery_pct": 0.9, "gps_ok": True}
    async def send_command(self, cmd): self.sent.append(cmd); return {"status": "executed", "verb": cmd["verb"]}
    async def abort(self): self.aborted = True; return {"status": "aborted"}


class FakeProvider:
    def __init__(self, reply): self._reply = reply
    async def complete(self, system, user): return self._reply


def _hub(reply, client=None):
    client = client or FakeClient()
    return DashboardHub(Agent(FakeProvider(reply), client)), client


@pytest.mark.asyncio
async def test_chat_command_produces_proposal_then_confirm_executes():
    hub, client = _hub('{"action":"command","command":{"verb":"loiter"}}')
    out = await hub.handle_chat("hold position")
    assert any(m["type"] == "proposal" and m["command"]["verb"] == "loiter" for m in out)
    out2 = await hub.handle_confirm()
    assert any(m["type"] == "result" and m["status"] == "executed" for m in out2)
    assert client.sent == [{"verb": "loiter"}]


@pytest.mark.asyncio
async def test_chat_question_produces_narration():
    hub, _ = _hub('{"action":"ask","question":"How high?"}')
    out = await hub.handle_chat("go up")
    assert any(m["type"] == "narration" and "How high?" in m["text"] for m in out)


@pytest.mark.asyncio
async def test_confirm_without_pending_is_noop_narration():
    hub, client = _hub("{}")
    out = await hub.handle_confirm()
    assert out and out[0]["type"] == "narration"
    assert client.sent == []


@pytest.mark.asyncio
async def test_cancel_clears_pending():
    hub, client = _hub('{"action":"command","command":{"verb":"loiter"}}')
    await hub.handle_chat("hold")
    await hub.handle_cancel()
    await hub.handle_confirm()
    assert client.sent == []  # nothing executed after cancel


@pytest.mark.asyncio
async def test_abort_returns_result_and_control_state():
    hub, client = _hub("{}")
    out = await hub.handle_abort()
    assert client.aborted is True
    assert any(m["type"] == "control_state" and m["who"] == "manual" for m in out)


@pytest.mark.asyncio
async def test_confirm_rejected_narrates_reason():
    class RejectingClient(FakeClient):
        async def send_command(self, cmd):
            self.sent.append(cmd)
            return {"status": "rejected", "reason": "geofence"}
    client = RejectingClient()
    hub = DashboardHub(Agent(FakeProvider('{"action":"command","command":{"verb":"loiter"}}'), client))
    await hub.handle_chat("hold")
    out = await hub.handle_confirm()
    assert any(m["type"] == "result" and m["status"] == "rejected" for m in out)
    assert any(m["type"] == "narration" and "geofence" in m["text"] for m in out)


@pytest.mark.asyncio
async def test_chat_error_proposal_narrates():
    # An LLM reply that never yields a valid command/question -> ErrorProposal after retries
    hub, _ = _hub("not json at all")
    out = await hub.handle_chat("do something impossible")
    assert out and out[0]["type"] == "narration"
    assert "Could not act" in out[0]["text"]


@pytest.mark.asyncio
async def test_confirm_takeover_flips_control_to_assistant():
    hub, _ = _hub('{"action":"command","command":{"verb":"takeover"}}')
    await hub.handle_chat("take over")
    out = await hub.handle_confirm()
    assert any(m["type"] == "control_state" and m["who"] == "assistant" for m in out)


@pytest.mark.asyncio
async def test_confirm_handback_flips_control_to_manual():
    hub, _ = _hub('{"action":"command","command":{"verb":"handback"}}')
    await hub.handle_chat("give it back")
    out = await hub.handle_confirm()
    assert any(m["type"] == "control_state" and m["who"] == "manual" for m in out)


@pytest.mark.asyncio
async def test_confirm_non_handoff_command_emits_no_control_state():
    hub, _ = _hub('{"action":"command","command":{"verb":"loiter"}}')
    await hub.handle_chat("hold")
    out = await hub.handle_confirm()
    assert not any(m["type"] == "control_state" for m in out)
