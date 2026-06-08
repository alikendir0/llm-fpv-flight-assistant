import asyncio
import uvicorn
from flight_safety.config import Settings
from flight_safety.bridge import FlightBridge
from flight_safety.dispatcher import Dispatcher
from flight_safety.server import build_app


async def _make_app():
    settings = Settings()
    bridge = FlightBridge(settings.mavlink_address)
    await bridge.connect(timeout_s=30)
    return build_app(Dispatcher(bridge, settings.limits, settings.geofence))


def main() -> None:
    app = asyncio.run(_make_app())
    uvicorn.run(app, host="127.0.0.1", port=8765)


if __name__ == "__main__":
    main()
