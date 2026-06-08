import pytest
from flight_safety.config import Limits
from flight_safety.models import Telemetry
from flight_safety.dispatcher import Dispatcher

GEOFENCE = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]
LIMITS = Limits()


class FakeBridge:
    def __init__(self):
        self.calls = []
        self._tlm = Telemetry(lat=0.0, lon=0.0, alt_m=10.0, speed_ms=0.0,
                              battery_pct=0.9, flight_mode="HOLD", armed=True,
                              gps_ok=True, ekf_ok=True)

    async def read_telemetry(self): return self._tlm
    async def goto(self, lat, lon, alt): self.calls.append(("goto", lat, lon, alt))
    async def orbit(self, r, a, c): self.calls.append(("orbit", r, a, c))
    async def arm_takeoff(self, alt): self.calls.append(("arm_takeoff", alt))
    async def loiter(self): self.calls.append(("loiter",))
    async def return_to_launch(self): self.calls.append(("rtl",))
    async def land(self): self.calls.append(("land",))
    async def takeover(self): self.calls.append(("takeover",))
    async def handback(self): self.calls.append(("handback",))


@pytest.mark.asyncio
async def test_valid_command_is_executed():
    bridge = FakeBridge()
    d = Dispatcher(bridge, LIMITS, GEOFENCE)
    res = await d.handle({"verb": "goto", "lat": 0.5, "lon": 0.5, "alt": 30})
    assert res["status"] == "executed"
    assert ("goto", 0.5, 0.5, 30) in bridge.calls


@pytest.mark.asyncio
async def test_unsafe_command_is_rejected_and_not_executed():
    bridge = FakeBridge()
    d = Dispatcher(bridge, LIMITS, GEOFENCE)
    res = await d.handle({"verb": "goto", "lat": 9.0, "lon": 0.0, "alt": 30})
    assert res["status"] == "rejected"
    assert "geofence" in res["reason"].lower()
    assert bridge.calls == []  # never executed


@pytest.mark.asyncio
async def test_malformed_command_is_rejected():
    bridge = FakeBridge()
    d = Dispatcher(bridge, LIMITS, GEOFENCE)
    res = await d.handle({"verb": "nonsense"})
    assert res["status"] == "rejected"
    assert bridge.calls == []
