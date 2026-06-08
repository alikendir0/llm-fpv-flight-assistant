import asyncio
from mavsdk import System
from flight_safety.models import Telemetry


class FlightBridge:
    """Owns the single MAVSDK connection and exposes telemetry + executors."""

    def __init__(self, address: str) -> None:
        self._address = address
        self._drone = System()
        self._connected = False

    async def connect(self, timeout_s: float = 30.0) -> None:
        await self._drone.connect(system_address=self._address)
        async def _wait():
            async for state in self._drone.core.connection_state():
                if state.is_connected:
                    return
        await asyncio.wait_for(_wait(), timeout=timeout_s)
        self._connected = True

    async def read_telemetry(self) -> Telemetry:
        """Read one consistent telemetry snapshot."""
        pos = await self._drone.telemetry.position().__anext__()
        bat = await self._drone.telemetry.battery().__anext__()
        mode = await self._drone.telemetry.flight_mode().__anext__()
        armed = await self._drone.telemetry.armed().__anext__()
        health = await self._drone.telemetry.health().__anext__()
        vel = await self._drone.telemetry.velocity_ned().__anext__()
        speed = (vel.north_m_s ** 2 + vel.east_m_s ** 2 + vel.down_m_s ** 2) ** 0.5
        return Telemetry(
            lat=pos.latitude_deg,
            lon=pos.longitude_deg,
            alt_m=pos.relative_altitude_m,
            speed_ms=speed,
            battery_pct=bat.remaining_percent,
            flight_mode=str(mode),
            armed=armed,
            gps_ok=health.is_global_position_ok,
            ekf_ok=health.is_local_position_ok,
        )

    @property
    def drone(self) -> System:
        return self._drone

    async def close(self) -> None:
        self._connected = False  # MAVSDK has no explicit disconnect; drop the ref.
