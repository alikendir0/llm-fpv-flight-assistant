import asyncio, json, pytest, websockets
from assistant.safety_client import SafetyClient


async def _fake_server(websocket):
    async for raw in websocket:
        msg = json.loads(raw)
        if msg["type"] == "get_telemetry":
            await websocket.send(json.dumps({"type": "telemetry", "data": {"battery_pct": 0.8}}))
        elif msg["type"] == "command":
            await websocket.send(json.dumps({"status": "executed", "verb": msg["command"]["verb"]}))
        elif msg["type"] == "abort":
            await websocket.send(json.dumps({"status": "aborted"}))


@pytest.mark.asyncio
async def test_client_roundtrips():
    async with websockets.serve(_fake_server, "127.0.0.1", 0) as server:
        port = server.sockets[0].getsockname()[1]
        client = SafetyClient(f"ws://127.0.0.1:{port}")
        await client.connect()
        tlm = await client.get_telemetry()
        assert tlm["battery_pct"] == 0.8
        res = await client.send_command({"verb": "loiter"})
        assert res["status"] == "executed" and res["verb"] == "loiter"
        ab = await client.abort()
        assert ab["status"] == "aborted"
        await client.close()
