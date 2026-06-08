from fastapi import FastAPI, WebSocket, WebSocketDisconnect


def build_app(dispatcher) -> FastAPI:
    """Build the websocket API around a dispatcher (injected for testability)."""
    app = FastAPI(title="flight-safety")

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
