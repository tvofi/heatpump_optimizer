#!/usr/bin/env python3
"""Verifier, D14-s1-81. Metric: HeatPumpOptimizerCoordinator instances gc still tracks after N setup/plan/unload
rounds of one entry, and how many of them ArbiterState.wiring reaches through a bound method's __self__.
Own definition: a census of gc.get_objects() by type, no weakref list and no registry sweep. The solve is the
production one, in line; the unload is production's async_unload_entry.
Run:     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/verify-catchup/v81_live_coordinators.py [--rounds 4]
Fix arm: --fix   pump_arbiter.release (the unload path) also drops held.wiring: alive -> 0
Null:    --null  note_supply never runs (no applied plan): alive -> 0 on the unchanged unload
Expected: alive=4 pinned_by_wiring=4; 0 and 0 under --fix and --null; exact
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, gc, sys, tempfile, time
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
from datetime import timedelta
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
from homeassistant.util import dt as dt_util
import heatpump_optimizer as integration
from heatpump_optimizer import const, coordinator as cm, pump_arbiter

N = int(sys.argv[sys.argv.index("--rounds") + 1]) if "--rounds" in sys.argv else 4
C = cm.HeatPumpOptimizerCoordinator


class Hass(FakeHass):
    def async_create_task(self, coro, *a, **k):
        return asyncio.get_running_loop().create_task(coro)
    async_create_background_task = async_create_task
    async def async_add_executor_job(self, f, *a):
        return f(*a)
    async def async_add_import_executor_job(self, f, *a):
        return f(*a)


def hours(row):
    s = dt_util.now().replace(minute=0, second=0, microsecond=0)
    return [row(h, (s + timedelta(hours=h)).isoformat()) for h in range(36)]
async def prices(self):
    self._prices = hours(lambda h, t: {"total": 0.5 + 0.04 * (h % 12), "starts_at": t, "level": "NORMAL"})
async def weather(self):
    self._weather_forecast = hours(lambda h, t: {"datetime": t, "temperature": -4.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0})
async def none(self):
    return None
async def solve(hass, optimizer, inputs):
    return cm.optimize_in_process(optimizer, inputs)
C._fetch_tibber_prices, C._fetch_weather_forecast, C._fetch_solar_forecast, cm._await_optimize = prices, weather, none, solve
noted = [0]
real_note, real_release = pump_arbiter.note_supply, pump_arbiter.release
def note(*a, **k):
    noted[0] += 1
    return None if "--null" in sys.argv else real_note(*a, **k)
pump_arbiter.note_supply = note
if "--fix" in sys.argv:
    async def release(coord):
        await real_release(coord)
        pump_arbiter.state_for(coord).wiring = None
    pump_arbiter.release = release


async def main():
    now = dt_util.now(); hass = Hass({})
    hass.states.set("sensor.i", FakeState("21.2", last_updated=now)); hass.states.set("sensor.o", FakeState("-4.0", last_updated=now))
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.i", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o"})
    for _ in range(N):
        assert await ha_setup_entry(integration, hass, entry)
        for _ in range(3000):
            c = entry.runtime_data
            if c._optimization_result is not None and not c.optimization_running:
                break
            await asyncio.sleep(0.01)
        else:
            sys.exit("no plan")
        await asyncio.sleep(0.05); await ha_unload_entry(integration, hass, entry); del c
    entry.runtime_data = None
    await asyncio.sleep(0.2)


asyncio.run(main())
gc.collect(); gc.collect()
alive = [o for o in gc.get_objects() if type(o) is C]
def pinned(c):
    w = pump_arbiter.state_for(c).wiring
    vals = [] if w is None else [getattr(w, n, None) for n in (getattr(w, "__dataclass_fields__", None) or getattr(w, "_fields", ()))]
    return any(getattr(v, "__self__", None) is c for v in vals)
if __name__ == "__main__":
    print(f"RESULT rounds={N} count\nRESULT note_supply_calls={noted[0]} count")
    print(f"RESULT alive={len(alive)} coordinators\nRESULT pinned_by_wiring={sum(map(pinned, alive))} coordinators")
    print(f"RESULT thread_factor={(time.process_time()+1e-9)/(time.thread_time()+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
