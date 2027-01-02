"""Second reader: the peak guard after a clock set back, a second override with the same end, the hot-water window without hot water."""
import os, sys, traceback
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
root = sys.argv[1]
for p in ("tests", "tests/hastub", "custom_components"): sys.path.insert(0, f"{root}/{p}")
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, notifier
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
T0 = datetime(2026, 1, 15, 14, 0, tzinfo=timezone.utc)
DATA = {"tibber_token": "x", "weather_entity": "weather.home"}

def part(run):
    try: run()
    except Exception: print(run.__name__, "ERROR", " | ".join(traceback.format_exc().splitlines()[-4:]))

@part
def guard():
    for back in (0, 1, 3):
        dt_util.freeze(T0)
        coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={**DATA, const.CONF_HOUSE_POWER_ENTITY: "sensor.house"}))
        g, cold = coord._peak_guard, [False]
        g.lever = True
        coord._fuse_kw, coord._guard_floor_hold = (lambda: 5.0), (lambda: cold[0])
        coord._async_peak_guard_transition = lambda: None
        coord.tasks = NS(spawn=lambda *a, **k: None)
        def event(kw):
            state = FakeState(str(kw)); state.attributes = {"unit_of_measurement": "kW", "device_class": "power"}
            state.entity_id = "sensor.house"
            state.last_updated = state.last_changed = state.last_reported = dt_util.utcnow()
            coord._on_power_event(NS(data={"new_state": state}))
        for m in range(0, 41): dt_util.freeze(T0 + timedelta(minutes=m)); event(12.0)
        engaged, t1, cold[0], released = g.suppressing, T0 + timedelta(minutes=40), True, None
        for m in range(1, 360):
            dt_util.freeze(t1 - timedelta(hours=back) + timedelta(minutes=m)); event(1.0)
            if not g.suppressing: released = m; break
        print(f"guard: engaged {engaged}; tank under its floor, clock set back {back} h: released after {released} real minutes")

@part
def override():
    first = "2026-01-15T22:00:00+00:00"
    def load(end, rel): return {"manual_plan": {"expires_at": end, "released_space": [{"step": 3, "reason": "floor"}] if rel else [], "released_dhw": []}}
    for label, second in (("the same end", first), ("another end (null control)", "2026-01-15T23:00:00+00:00")):
        fired = []
        n = notifier.Notifier(FakeHass({}), "e", lambda c: c.close())
        n._hass = NS(bus=NS(async_fire=lambda ev, d: fired.append(ev)))
        for p in (load(first, False), load(first, True), load(first, True), {}, {}, load(second, True)): n.handle(p)
        print(f"override: a second one with {label}: {len(fired)} of 2 releases announced")

@part
def window():
    for on in (True, False):
        dt_util.freeze(T0)
        coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={**DATA, const.CONF_DHW_ENABLED: on}))
        hours = []
        for h in range(24):
            dt_util.freeze(T0.replace(hour=h)); view = coord._dhw_view()
            if view["dhw_in_demand_window"]: hours.append(h)
        print(f"window: hot water {on}: needed now in hours {hours}; windows {view['dhw_windows']!r} next {view['dhw_next_window_in_hours']} hold {view['dhw_hold_hours']}")
