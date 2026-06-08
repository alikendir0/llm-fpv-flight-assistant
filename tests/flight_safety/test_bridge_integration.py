import asyncio
import pytest
from flight_safety.bridge import FlightBridge
from flight_safety.models import Telemetry

pytestmark = pytest.mark.integration  # requires running PX4 SITL


@pytest.mark.asyncio
async def test_bridge_connects_and_streams_telemetry():
    bridge = FlightBridge("udpin://0.0.0.0:14540")
    await bridge.connect(timeout_s=30)
    tlm = await asyncio.wait_for(bridge.read_telemetry(), timeout=10)
    assert isinstance(tlm, Telemetry)
    assert 0.0 <= tlm.battery_pct <= 1.0
    await bridge.close()
