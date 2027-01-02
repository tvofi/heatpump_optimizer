"""Reviewer's probe, no solve: the job of a what-if against the plan's own. argv: repo.
restate: the card restates one configured figure; moved: every reading changes after the plan, then a background ask for nothing."""
import asyncio, contextlib, dataclasses, logging, os, sys
from datetime import timedelta
from unittest import mock
repo = sys.argv[1]
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
import numpy as np
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, manual_plan
from heatpump_optimizer.away import AwayState
C = cm.HeatPumpOptimizerCoordinator
W = {"dhw_enabled": True, "dhw_tank_volume": 200.0}
GROUPS = [{"group_id": f"g{z}", "label": f"L{z}", "rooms": [f"climate.r{z}"], "thermal_mass_kwh_per_k": 2.0,
           **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 2.0, "slab_transfer_kw_per_k": 0.5} if z % 2 else {})} for z in range(4)]
HOUSES = {
    "four zone groups, room lift": {"zone_groups": GROUPS, "room_temperature_entities": [f"climate.r{z}" for z in range(4)], "room_lift_enabled": True, **W},
    "no hot water, slab": {"dhw_enabled": False, "slab_thermal_mass": 12.0, "upper_floor_emitter": "floor"},
    "two zones, shunt": {"two_zone_mode": "on", "mixing_valve_mode": "smart_read", **W},
    "combi store, two tanks": {"buffer_tank_volume": 500.0, "combi_store": True, "dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", **W},
    "mold guard, capacity, fuse": {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh", "capacity_curve_enabled": True,
                                   "fuse_guard_enabled": True, "main_fuse_amperes": 16, "main_fuse_phases": 3, **W},
    "on/off pump, quiet windows": {"compressor_modulation": "on_off", "quiet_silent_windows": "22:00-06:00", "quiet_off_windows": "12:00-13:00",
                                   "silent_mode_power_fraction": 0.5, **W},
    "stored figures: weekend, holiday": {"comfort_temp_day_weekend": 22.0, "comfort_temp_night_weekend": 20.0, "holiday_comfort_day": 18.0, **W},
}


def pins(c):
    s = {"start": (NOW + timedelta(hours=2)).isoformat(), "end": (NOW + timedelta(hours=5)).isoformat()}
    c._manual_override = manual_plan.build_override(dhw_slots=None, space_slots=[s], expires_at=NOW + timedelta(hours=12), now=NOW)


def economy(c):
    c._mode = cm.MODE_ECONOMY


def window(c):
    economy(c)
    c._learned.vent_cusum.tripped = True


def cooling(c):
    c._pump_signals = dataclasses.replace(c._pump_signals, mode=dataclasses.replace(c._pump_signals.mode, cooling=True, space_blocked=True) if hasattr(c._pump_signals.mode, "space_blocked") else dataclasses.replace(c._pump_signals.mode, cooling=True))


def away6(c):
    c._away_state = AwayState(active=True, setback_temperature=16.0, target_temperature=16.0, hours_until_return=6.0, return_time=NOW + timedelta(hours=6))


STATES = {"home": None, "economy": economy, "economy+window": window, "pins": pins, "cooling": cooling, "away 6 h": away6}


def diff(a, b, path=""):
    if dataclasses.is_dataclass(a) and dataclasses.is_dataclass(b):
        return [x for f in dataclasses.fields(a) if not f.name.endswith(("_cache", "_memo"))
                for x in diff(getattr(a, f.name), getattr(b, f.name), f"{path}.{f.name}")]
    a, b = (v.tolist() if isinstance(v, np.ndarray) else getattr(v, "__dict__", v) for v in (a, b))
    return [] if repr(a) == repr(b) else [path[1:]]


def change(c):
    """Everything a solve reads, moved after the plan."""
    pins(c)
    economy(c)
    c._measured_house_power = 9.0
    c._learned.capacity_envelope.update({b: [3.0, 500] for b in range(-6, 6)})
    c._learned.vent_cusum.tripped = True
    c._external_heat_forecast = lambda n: np.full(n, 1.5)
    c._prices = [{**p, "total": p["total"] * 3} for p in c._prices]
    c._weather_forecast = [{**w, "temperature": -15.0} for w in c._weather_forecast]
    c._current_state = dataclasses.replace(c._current_state, room_temperature=17.0)
    c._away_state = AwayState(active=True, setback_temperature=15.0, target_temperature=15.0, hours_until_return=None)
    for e, v in (("sensor.rh", "80"), ("sensor.indoor", "17.0"), ("sensor.outdoor", "-15")):
        c.hass.states.set(e, FakeState(v))
    dt_util.freeze(NOW + timedelta(minutes=31))


def built(c, asks, base_only=False, between=None):
    jobs = []

    async def keep(_h, o, i):
        jobs.append((o.config, o.model.params, i))
        raise RuntimeError("the job is the measurement")

    async def go():
        r = c._solve_record(cm.plan_step_start(NOW), c._forecast_arrays(NOW))
        plan = object()
        with mock.patch.object(cm, "_await_optimize", keep), mock.patch.object(C, "_optimization_result", property(lambda _c: plan)):
            if between is not None:
                between(c)
            for a in asks(r):
                if not base_only:
                    await c.async_simulate(a, limited=False)
                elif hasattr(c, "_simulate_against"):
                    await c._simulate_against(a, base=r)
                else:
                    await c.async_simulate(a, limited=False, base=r)
        return (r.config, r.params, r.inputs)
    live = asyncio.run(go())
    return [sorted({x for a, b in zip(live, j) for x in diff(a, b) if x != "forecast.fuel_sek_per_kwh"}) for j in jobs]


total = moved = failed = 0
for h, opts in HOUSES.items():
    for s, st in STATES.items():
        dt_util.freeze(NOW)
        c = make(f"j{h}{s}", {**opts, "open_window_relax_enabled": True})[2]
        c.hass.states.set("sensor.rh", FakeState("55"))
        c._measured_house_power = 2.0
        for z in range(4):
            c.hass.states.set(f"climate.r{z}", FakeState("heat", attributes={"current_temperature": 20.0 if z == 1 else 21.0, "temperature": 21.0}))
        if st:
            st(c)
        conf = c._ctx._opt_config
        figures = [k for k in ("min_temp", "max_temp", "comfort_weight", "target_temp", "comfort_temp_day", "comfort_temp_night") if getattr(conf, k) is not None]
        if s == "away 6 h":
            figures = ["max_temp", "min_temp"]
        asks = lambda r: [{}] + [{k: getattr(conf, k)} for k in figures] + [{"dhw_setpoint": r.params.dhw_setpoint}, {"power_cap_kw": r.params.max_electrical_power}]
        names = ["nothing", *figures, "dhw_setpoint", "cap at nameplate"]
        try:
            got = built(c, asks)
        except Exception as e:
            failed += 1
            print(f"FAIL {h} | {s}: {type(e).__name__} {e}"[:200]); continue
        bad = {n: g for n, g in zip(names, got) if [x for x in g if not (n == "cap at nameplate" and "power_caps" in x)]}
        total += len(got); moved += len(bad)
        assert len(got) == len(names), (len(got), len(names))
        if bad:
            print(f"{h} | {s}: {bad}"[:600])
print(f"RESULT restated asks={total} differing={moved} failed={failed}")
total = moved = 0
for h, opts in HOUSES.items():
    dt_util.freeze(NOW)
    c = make(f"m{h}", {**opts, "open_window_relax_enabled": True})[2]
    c.hass.states.set("sensor.rh", FakeState("55"))
    got = built(c, lambda r: [{"comfort_weight": r.config.comfort_weight}, {"max_temp": r.config.max_temp}], True, change)
    total += len(got); moved += sum(map(bool, got))
    if any(got):
        print(f"moved | {h}: {got}"[:500])
print(f"RESULT background asks after every reading moved={total} differing={moved}")
