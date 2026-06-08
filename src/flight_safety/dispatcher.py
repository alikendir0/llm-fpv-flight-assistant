from pydantic import ValidationError
from flight_safety.config import Limits
from flight_safety.models import (
    parse_command, GotoCommand, OrbitCommand, ArmTakeoffCommand,
)
from flight_safety.validation import validate_command


class Dispatcher:
    """Validate then execute commands against a bridge. Pure glue, no transport."""

    def __init__(self, bridge, limits: Limits, geofence: list[tuple[float, float]]):
        self._bridge = bridge
        self._limits = limits
        self._geofence = geofence

    async def handle(self, raw: dict) -> dict:
        try:
            cmd = parse_command(raw)
        except ValidationError as e:
            return {"status": "rejected", "reason": f"Malformed command: {e.errors()[0]['msg']}"}
        try:
            tlm = await self._bridge.read_telemetry()
        except Exception as e:  # telemetry unavailable -> fail safe, do not actuate
            return {"status": "error", "reason": f"Telemetry read failed: {e}"}
        result = validate_command(cmd, tlm, self._limits, self._geofence)
        if not result.ok:
            return {"status": "rejected", "reason": result.reason}
        try:
            await self._execute(cmd)
        except Exception as e:
            # Actuation failed mid-command: attempt to fail safe (hand back to human / hold).
            try:
                await self._bridge.handback()
            except Exception:
                pass
            return {"status": "error", "verb": cmd.verb, "reason": f"Execution failed: {e}"}
        return {"status": "executed", "verb": cmd.verb}

    async def _execute(self, cmd) -> None:
        if isinstance(cmd, GotoCommand):
            await self._bridge.goto(cmd.lat, cmd.lon, cmd.alt)
        elif isinstance(cmd, OrbitCommand):
            await self._bridge.orbit(cmd.radius, cmd.alt, cmd.center)
        elif isinstance(cmd, ArmTakeoffCommand):
            await self._bridge.arm_takeoff(cmd.alt)
        elif cmd.verb == "loiter":
            await self._bridge.loiter()
        elif cmd.verb == "return_to_launch":
            await self._bridge.return_to_launch()
        elif cmd.verb == "land":
            await self._bridge.land()
        elif cmd.verb == "takeover":
            await self._bridge.takeover()
        elif cmd.verb == "handback":
            await self._bridge.handback()

    async def abort(self) -> None:
        """Immediate safe state: hand control back to the human / hold."""
        await self._bridge.handback()

    async def telemetry(self) -> dict:
        """Return a current telemetry snapshot as a plain dict (for the assistant)."""
        return (await self._bridge.read_telemetry()).model_dump()
