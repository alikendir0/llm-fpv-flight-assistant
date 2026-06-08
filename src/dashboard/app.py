import asyncio
import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles


class Broadcaster:
    """Fan-out of server->browser frames to every connected socket sender."""

    def __init__(self) -> None:
        self._senders: list = []

    def register(self, send) -> None:
        self._senders.append(send)

    def unregister(self, send) -> None:
        if send in self._senders:
            self._senders.remove(send)

    async def broadcast(self, message: dict) -> None:
        for send in list(self._senders):
            try:
                await send(message)
            except Exception:
                self.unregister(send)


def attach_telemetry(safety_client, broadcaster: Broadcaster) -> None:
    """Forward safety telemetry pushes to all browsers (scheduled on the loop)."""
    tasks: set[asyncio.Task] = set()

    def on_telemetry(data: dict) -> None:
        task = asyncio.create_task(broadcaster.broadcast({"type": "telemetry", "data": data}))
        tasks.add(task)
        task.add_done_callback(tasks.discard)

    safety_client.subscribe_telemetry(on_telemetry)


def build_app(hub, video_stream_url: str, broadcaster: Broadcaster | None = None,
              static_dir: str | None = None) -> FastAPI:
    app = FastAPI(title="dashboard")
    bc = broadcaster or Broadcaster()

    @app.websocket("/ws")
    async def ws(socket: WebSocket) -> None:
        await socket.accept()
        lock = asyncio.Lock()

        async def send(msg: dict) -> None:
            async with lock:
                await socket.send_json(msg)

        bc.register(send)
        await send({"type": "video_status", "url": video_stream_url, "ok": True})
        try:
            while True:
                msg = await socket.receive_json()
                kind = msg.get("type")
                try:
                    if kind == "chat":
                        out = await hub.handle_chat(msg.get("text", ""))
                    elif kind == "confirm":
                        out = await hub.handle_confirm()
                    elif kind == "cancel":
                        out = await hub.handle_cancel()
                    elif kind == "abort":
                        out = await hub.handle_abort()
                    else:
                        out = [{"type": "narration", "text": "Unknown message."}]
                except Exception as e:
                    # A hub/agent/safety failure must surface as feedback, not drop the socket.
                    out = [{"type": "narration", "text": f"Error handling request: {e}"}]
                for frame in out:
                    await send(frame)
        except WebSocketDisconnect:
            return
        finally:
            bc.unregister(send)

    if static_dir and os.path.isdir(static_dir):
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

    return app
