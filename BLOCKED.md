Question: the reported defect does not reproduce at origin/main 88f91c73b84722dd7296e08ee3b7695c35e15279 nor at tag v10.4.16. Which is wanted: (a) the owner's diagnostics bundle (or the indoor sensor's state object after a restart: state, last_updated, last_reported, attributes incl. "restored") so the real cause can be reproduced first; or (b) an owner/orchestrator ruling that a state first seen after this integration's setup is aged from the moment the reader first saw it (a first-seen floor on state_stamp in inputs.py), which changes the freshness rule (R10 N-staleness, #2234) and so is not a fix this seat may choose on an unreproduced hypothesis?

Seat: fixer-r11-hotfix-climate-restored-reading-1218. No code written, nothing pushed but this ref.

## What was measured (PYTHONPATH=tests/hastub, venv-ci python3)

1. End to end, real setup path (harness.ha_setup_entry, real coordinator, real HeatPumpOptimizerClimate built on it), indoor entity absent at setup, then present with a constant value and NO state-change event delivered, then one coordinator refresh (async_refresh, what the scheduled timer calls):

       present_at_start False first ('missing_entity', False) after refresh (None, True, True, True)
       present_at_start True  first (None, True)              after refresh (None, True, True, True)

   Tuple = (indoor reading problem, climate.available, payload reading_ok.upper_floor_temperature, last_update_success). Identical output at main and at v10.4.16. The climate becomes available at the next update; the null control (present from the start) reads the same. So the brief's mechanism ("nothing re-evaluates it until a state-change event arrives") does not hold: _update_current_state builds a fresh InputReader every cycle (coordinator.py _update_current_state, inputs.py InputReader._begin), and InputReturnWatch additionally requests a re-read on the return event.

2. Inputs layer alone (coordinator._update_current_state twice, 15 min apart):

       missing->restored, fresh stamp     : ('missing_entity', None,    14.9 min, reading_ok True)
       present from start                 : (None,             None,    15.0 min, True)
       missing->restored, stamp 8 h old   : ('missing_entity', 'stale', 495 min,  False)
       present from start, stamp 8 h old  : ('stale',          'stale', 495 min,  False)

   The only reproduced way to stay unavailable until the value changes: the state that appears carries a last_reported/last_updated older than the indoor limit (INPUT_MAX_AGE_MINUTES = INPUT_ON_CHANGE_MAX_AGE_MINUTES = 360 min for indoor_temp_entity, 180 for outdoor). An on-change source whose value is stable (duplicate payloads dropped, last_reported never moves) then reads stale until its next change. That is the existing staleness rule doing what it states; it also fires with the entity present from the start (row 4), so it is not a missing-at-boot defect, and the brief says the staleness rule must still be enforced.

## Why stop rather than fix
- fixer.md step 2 needs a failing test of the defect; the brief's own test (missing at first read, then present, constant, no event) passes at main. A test that fails at main exists only for the old-stamp case, whose "fix" loosens a freshness guard (fixer.md step 3: a guard change is measured at both ends; CLAUDE.md: a rule change is the owner's).
- Whether real HA hands this integration a pre-restart stamp for the restored sensor is not observable from the stub (tests/hastub carries no restored-state emulation; grep 'restored' in tests/hastub: no match). The owner's bundle answers it.

## Reproduction (both scripts, run from the repo root with PYTHONPATH=tests/hastub)

### e2e.py
```python
import sys, asyncio
from datetime import timedelta
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry
import heatpump_optimizer as integration
from heatpump_optimizer import climate as cl
from homeassistant.util import dt as dt_util

class H(FakeHass):
    def __init__(s): super().__init__(); s.running=[]
    def async_create_task(s, coro, name=None, eager_start=True): coro.close()
    def async_create_background_task(s, coro, name, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); s.running.append(t); return t

def seed(hass):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]},
        last_updated=dt_util.utcnow()))

async def main(present_at_start):
    hass = H(); seed(hass)
    hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C", last_updated=dt_util.utcnow()))
    if present_at_start:
        hass.states.set("sensor.indoor", FakeState("21.3", unit="°C", last_updated=dt_util.utcnow()))
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
        "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor"})
    await ha_setup_entry(integration, hass, entry)
    async def settle():
        while any(not t.done() for t in hass.running):
            await asyncio.gather(*hass.running, return_exceptions=True)
    await settle()
    coord = entry.runtime_data
    clim = cl.HeatPumpOptimizerClimate(coord, entry)
    first = (coord._input_health.readings["indoor_temp_entity"].problem, clim.available)
    # restored: present, constant, no state-change event delivered
    hass.states.set("sensor.indoor", FakeState("21.3", unit="°C", last_updated=dt_util.utcnow()))
    await coord.async_refresh(); await settle()
    second = (coord._input_health.readings["indoor_temp_entity"].problem, clim.available,
              (coord.data or {}).get("reading_ok", {}).get("upper_floor_temperature"), coord.last_update_success)
    print("present_at_start", present_at_start, "first", first, "after refresh", second)

asyncio.run(main(False)); asyncio.run(main(True))
```
### repro.py
```python
import sys, asyncio
from datetime import datetime, timedelta
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from harness import FakeEntry, FakeHass, FakeState, UTC
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
import homeassistant.util.dt as dt
T0 = datetime(2025, 1, 10, 0, 0, tzinfo=UTC)

def rig(indoor_first, later, now2):
    states = {"sensor.outdoor": FakeState("-8.0", unit="°C", last_updated=T0)}
    if indoor_first is not None:
        states["sensor.indoor"] = indoor_first
    hass = FakeHass(states)
    c = Coord(hass, FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "optimization_interval": 15}))
    c._current_weather = lambda: (0.0, 0.0)
    hass.async_create_task = lambda coro, *a, **k: coro.close()
    def run(at):
        dt.now = dt.utcnow = lambda: at
        asyncio.run(c._update_current_state())
    run(T0)
    first = c._input_health.readings["indoor_temp_entity"].problem
    if later is not None:
        hass.states.set("sensor.indoor", later)
    run(now2)
    r = c._input_health.readings["indoor_temp_entity"]
    return first, r.problem, r.age_minutes, c._reading_ok("indoor_temp_entity")

later = T0 + timedelta(minutes=15)
print("missing->restored fresh:", rig(None, FakeState("21.3", unit="°C", last_updated=T0 + timedelta(seconds=5)), later))
print("present from start:", rig(FakeState("21.3", unit="°C", last_updated=T0), None, later))
print("missing->restored w/ old stamp (8h):", rig(None, FakeState("21.3", unit="°C", last_updated=T0 - timedelta(hours=8)), later))
print("present old stamp (8h):", rig(FakeState("21.3", unit="°C", last_updated=T0 - timedelta(hours=8)), None, later))
```
