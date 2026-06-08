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


@pytest.mark.asyncio
async def test_arm_takeoff_then_goto_is_telemetry_gated():
    bridge = FlightBridge("udpin://0.0.0.0:14540")
    await bridge.connect(timeout_s=30)
    # Wait until position is healthy.
    for _ in range(30):
        t = await bridge.read_telemetry()
        if t.gps_ok:
            break
        await asyncio.sleep(1)
    await bridge.arm_takeoff(alt=5.0)
    t = await bridge.read_telemetry()
    assert t.alt_m >= 3.0, "takeoff did not gate until altitude reached"
    home = (t.lat, t.lon)
    await bridge.goto(home[0] + 0.0003, home[1], 5.0)  # ~30 m north
    t2 = await bridge.read_telemetry()
    assert abs(t2.lat - home[0]) > 0.0001
    await bridge.return_to_launch()
    await bridge.close()


@pytest.mark.asyncio
async def test_handback_switches_to_manual():
    bridge = FlightBridge("udpin://0.0.0.0:14540")
    await bridge.connect(timeout_s=30)
    await bridge.handback()
    t = await bridge.read_telemetry()
    assert "POSCTL" in t.flight_mode.upper() or "MANUAL" in t.flight_mode.upper() \
        or "HOLD" in t.flight_mode.upper()
    await bridge.close()
