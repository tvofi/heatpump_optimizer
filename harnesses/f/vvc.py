"""Away, no return: the hot-water plan has no window demand, the circulation pump still runs the home windows. exit 1 when so."""
import asyncio, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

async def run(state):
    c = house(state, {"dhw_temp_entity": "sensor.tank", "vvc_pump_entity": "switch.vvc", "dhw_windows": "06:00-08:30,12:00-14:00"}, out=0.0)
    c.hass.states.set("sensor.tank", FakeState("45")); c.hass.states.set("switch.vvc", FakeState("off"))
    rec, res = live(c)
    calls = []
    async def cmd(hass, entry, cfg, which, on, reason):
        calls.append((which, on, reason))
    with mock.patch.object(C.circulation, "command", cmd):
        await c._async_drive_pumps()
    print(f"away={state is not None}: solve's dhw windows={rec.params.dhw_windows} draws={rec.params.dhw_daily_consumption}; T0=12:00 VVC command={calls}")
    return state is not None and any(on for _, on, _ in calls)

CONTROL = sys.argv[1:] == ["control"]  # the ordinary input alone: exits 0
if CONTROL:
    sys.exit(int(asyncio.run(run(None))))
away = asyncio.run(run(AwayState(active=True, target_temperature=16.0, dhw_min_temperature=20.0)))
asyncio.run(run(None))
sys.exit(int(away))
