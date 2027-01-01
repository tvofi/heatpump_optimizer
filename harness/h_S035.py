"""A two-hour space boost that runs out: the cycle's own boost.apply expires it."""
import asyncio, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), "custom_components")]
from datetime import datetime, timedelta, timezone
from homeassistant.util import dt as dt_util
from harness import FakeEntry, FakeHass
from heatpump_optimizer import boost
class Coord:
    def __init__(self):
        self.hass, self.entry, self.action = FakeHass(), FakeEntry(), None
        self.tasks = type("T", (), {"spawn": lambda s, c: c.close()})()
        self._config = {}
        self.effective_config = {}
    def adopt_action(self, action): self.action = action
T0 = datetime(2026, 1, 15, 8, 0, tzinfo=timezone.utc)
clock = [T0]
dt_util.now = lambda *a: clock[0]
boost.has_hot_water = lambda coord: True
c = Coord()
boost.held_for(c).set(boost.CHANNEL_SPACE, True, T0)           # the switch's press
spec = boost.BoostOverlay(max_power=6.0, max_temp=23.0, ecl_max=10.0)
for minutes in (30, 121, 150, 600, 900):
    clock[0] = T0 + timedelta(minutes=minutes)
    boost.adopt_plan(c, {"power": 1.0, "setpoint": 21.0, "mode": "eco"})
    boost.apply(c, spec)
    h = boost.held_for(c)
    print(f"+{minutes} min: boosted {boost.CHANNEL_SPACE in h.until}, learning frozen {boost.space_learning_frozen(c)}, tail until {h.space_settle_until}")
