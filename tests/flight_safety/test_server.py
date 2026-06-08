from fastapi.testclient import TestClient
from flight_safety.server import build_app


class FakeDispatcher:
    def __init__(self): self.aborted = False
    async def handle(self, raw): return {"status": "executed", "verb": raw.get("verb")}
    async def abort(self): self.aborted = True


def test_command_endpoint_returns_status():
    disp = FakeDispatcher()
    app = build_app(disp)
    client = TestClient(app)
    with client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "command", "command": {"verb": "loiter"}})
        msg = ws.receive_json()
        assert msg["status"] == "executed"


def test_abort_endpoint_triggers_abort():
    disp = FakeDispatcher()
    app = build_app(disp)
    client = TestClient(app)
    with client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "abort"})
        msg = ws.receive_json()
        assert msg["status"] == "aborted"
    assert disp.aborted is True
