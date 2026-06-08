import json
import websockets


class SafetyClient:
    """Websocket client to the flight-safety service."""

    def __init__(self, url: str) -> None:
        self._url = url
        self._ws = None

    async def connect(self) -> None:
        self._ws = await websockets.connect(self._url)

    async def _send_recv(self, payload: dict) -> dict:
        await self._ws.send(json.dumps(payload))
        return json.loads(await self._ws.recv())

    async def get_telemetry(self) -> dict:
        reply = await self._send_recv({"type": "get_telemetry"})
        if reply.get("error"):
            raise RuntimeError(f"telemetry unavailable: {reply['error']}")
        return reply["data"]

    async def send_command(self, command: dict) -> dict:
        return await self._send_recv({"type": "command", "command": command})

    async def abort(self) -> dict:
        return await self._send_recv({"type": "abort"})

    async def close(self) -> None:
        if self._ws is not None:
            await self._ws.close()
            self._ws = None
