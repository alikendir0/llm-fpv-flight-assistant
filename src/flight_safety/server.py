import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect


def build_app(dispatcher, on_startup=None) -> FastAPI:
    """Build the websocket API around a dispatcher (injected for testability).

    on_startup: optional zero-arg coroutine function awaited once when the
    server's event loop starts — used to connect the MAVSDK bridge inside the
    serving loop (MAVSDK gRPC objects bind to the loop that creates them).
    """
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if on_startup is not None:
            await on_startup()
        yield

    app = FastAPI(title="flight-safety", lifespan=lifespan)

    @app.websocket("/ws")
    async def ws(socket: WebSocket) -> None:
        await socket.accept()
        send_lock = asyncio.Lock()
        current: asyncio.Task | None = None

        async def send(payload: dict) -> None:
            # Serialize all sends; the command task and the read loop both send.
            async with send_lock:
                await socket.send_json(payload)

        async def run_command(command: dict) -> None:
            try:
                result = await dispatcher.handle(command)
            except asyncio.CancelledError:
                return  # preempted by abort -> do not send a stale result
            await send(result)

        try:
            while True:
                msg = await socket.receive_json()
                kind = msg.get("type")
                if kind == "command":
                    if current is not None and not current.done():
                        await send({"status": "rejected",
                                    "reason": "busy: a command is already executing"})
                    else:
                        current = asyncio.create_task(run_command(msg.get("command", {})))
                elif kind == "abort":
                    if current is not None and not current.done():
                        current.cancel()
                    await dispatcher.abort()
                    await send({"status": "aborted"})
                elif kind == "get_telemetry":
                    try:
                        data = await dispatcher.telemetry()
                        await send({"type": "telemetry", "data": data})
                    except Exception as e:
                        await send({"type": "telemetry", "error": str(e)})
                else:
                    await send({"status": "error", "reason": "unknown type"})
        except WebSocketDisconnect:
            if current is not None and not current.done():
                current.cancel()
            return

    return app
