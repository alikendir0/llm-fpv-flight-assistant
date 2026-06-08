import asyncio
import json
import pytest
import websockets

pytestmark = pytest.mark.integration  # requires SITL + flight-safety + dashboard running


@pytest.mark.asyncio
async def test_dashboard_chat_to_execute():
    """With SITL, flight-safety (:8765) and dashboard (:8080) up: chat -> proposal -> confirm.

    Run beforehand (separate terminals):
      python -m flight_safety
      python -m dashboard
    """
    async with websockets.connect("ws://127.0.0.1:8080/ws") as ws:
        saw_telemetry = False
        await ws.send(json.dumps({"type": "chat", "text": "loiter"}))
        proposal = None
        for _ in range(50):
            frame = json.loads(await asyncio.wait_for(ws.recv(), timeout=5))
            if frame.get("type") == "telemetry":
                saw_telemetry = True
            if frame.get("type") == "proposal":
                proposal = frame
                break
        assert proposal is not None and proposal["command"]["verb"] == "loiter"
        assert saw_telemetry, "expected live telemetry push frames"
        await ws.send(json.dumps({"type": "confirm"}))
        result = None
        for _ in range(50):
            frame = json.loads(await asyncio.wait_for(ws.recv(), timeout=10))
            if frame.get("type") == "result":
                result = frame
                break
        assert result is not None and result["status"] in ("executed", "rejected")
