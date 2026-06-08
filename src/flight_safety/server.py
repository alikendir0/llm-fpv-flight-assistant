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
        try:
            while True:
                msg = await socket.receive_json()
                kind = msg.get("type")
                if kind == "command":
                    result = await dispatcher.handle(msg.get("command", {}))
                    await socket.send_json(result)
                elif kind == "abort":
                    await dispatcher.abort()
                    await socket.send_json({"status": "aborted"})
                else:
                    await socket.send_json({"status": "error", "reason": "unknown type"})
        except WebSocketDisconnect:
            return

    return app
