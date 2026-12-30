"""probes4.py [tables]: run with cwd = the tree. Which levels a combi store's probes give a solve (table 1), which
temperature the duty switch judges a hot-water charge by (table 2), and the first plan after a restart (table 3).
The real coordinator is driven over tests/hastub."""
import asyncio, copy, dataclasses, os, sys, traceback
from datetime import datetime, timedelta
from types import SimpleNamespace
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
sys.path.append(HERE)  # houses.py, settings.py
import logging
logging.disable(logging.CRITICAL)
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt
from homeassistant.helpers import storage
from heatpump_optimizer import coordinator as CO, duty_switch as DS, pump_arbiter as PA, boost, inputs as IN, thermal_model as TM

TOP, LOW = "sensor.top", "sensor.lower"
KINDS = ("layered", "unasked", "uniform", "tank_in_tank", "separate")
PROBES = ("dhw only", "buffer only", "both")
T0 = datetime(2026, 1, 15, 12, 0)
def aware(t):
    dt.freeze(t); n = dt.now(); return n

def config(kind, probes):
    c = {"dhw_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "dhw_tank_volume": 200.0,
         "combi_store": kind, "dhw_setpoint": 50.0, "dhw_min_temperature": 40.0}
    if kind == "uniform": c["combi_charge_below"] = 0.7
    return with_probes(c, probes)

def with_probes(c, probes):
    c = dict(c)
    if probes in ("dhw only", "both"): c["dhw_temp_entity"] = TOP
    if probes in ("buffer only", "both"): c["buffer_tank_temp_entity"] = LOW
    return c

def set_probes(hass, probes, top, low):
    """None: unavailable. With one probe on the buffer role, it reads ``top``."""
    s = lambda v: FakeState("unavailable") if v is None else FakeState(str(float(v)), unit="°C")
    hass.states.set(TOP, s(top)); hass.states.set(LOW, s(top if probes == "buffer only" else low))

CAUGHT = []  # what the coordinator's update hands TankMemory.adopt: its tank_levels call with the async_fallback fallback
from heatpump_optimizer import tank_memory as MEM
_real_adopt = MEM.TankMemory.adopt
def _spy_adopt(self, state, levels):
    CAUGHT.append(levels); return _real_adopt(self, state, levels)
MEM.TankMemory.adopt = _spy_adopt

def make(cfg):
    return CO.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=dict(cfg)))

async def cycle(coord):
    CAUGHT.clear()
    await coord._ctx.tanks.async_restore() if not getattr(coord, "_p4_restored", False) else None
    coord._p4_restored = True
    await coord._update_current_state()
    assert len(CAUGHT) == 1, len(CAUGHT)
    return CAUGHT[0]

def plan(start, dhw=48.0, buf=38.0, power=None):
    n = 96; z = [0.0] * n
    return SimpleNamespace(timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], dhw_temp_trajectory=[dhw] * n,
                           buffer_temp_trajectory=[buf] * n, power_schedule=list(z), dhw_power_schedule=(power or []) + z[len(power or []):],
                           room_temperature_trajectory=[21.0] * n, optimal_setpoints=[21.0] * n, status="optimal")

async def situation(kind, probes, sit, cfg=None, top=50.0, low=40.0):
    storage._DISK.clear()
    cfg = cfg or config(kind, probes)
    now = aware(T0)
    coord = make(cfg)
    if sit in "AD":
        set_probes(coord.hass, probes, top, low)
        if sit == "D": coord._pipeline.hub.result = plan(now)
        return await cycle(coord), coord
    set_probes(coord.hass, probes, top, low)
    await cycle(coord)
    later = aware(T0 + timedelta(hours=2))
    if sit == "B":
        coord = make(cfg)
    else:
        coord._pipeline.hub.result = plan(now)
    set_probes(coord.hass, probes, None, None)
    return await cycle(coord), coord

def fmt(v, s):
    return "%s/%s" % ("None" if v is None else "%.2f" % v, s)

def tail(n=4):
    return " | ".join(traceback.format_exc().strip().splitlines()[-n:])

async def table1():
    print("TABLE 1: level(degC)/source for hot water and buffer, as coordinator._update_current_state gets them from tank_levels with the async_fallback fallback (captured at TankMemory.adopt)")
    print("%-13s %-11s %-3s %-18s %-18s %-22s %s" % ("kind", "probes", "sit", "hot water", "buffer", "state dhw/buffer", "params one_store,read_lower"))
    for kind in KINDS:
        for probes in PROBES:
            for sit in "ABCD":
                try:
                    lv, c = await situation(kind, probes, sit)
                    p, st = c._ctx._thermal_params, c._ctx._current_state
                    print("%-13s %-11s %-3s %-18s %-18s %-22s %s,%s" % (kind, probes, sit, fmt(lv.dhw, lv.dhw_source), fmt(lv.buffer, lv.buffer_source),
                          "%.2f/%.2f" % (st.dhw_temperature, st.buffer_tank_temperature), p.one_store, p.combi_read_lower_probe))
                except Exception:
                    print("%-13s %-11s %-3s RAISED %s" % (kind, probes, sit, tail()))

async def table2():
    print("\nTABLE 2: pump_arbiter._effective on a plan asking hot water 2 kW in steps 1-2, pass at step 1 + 1 min; all configured probes read the same value; dhw_start_hysteresis_k=5 set on state")
    print("%-13s %-11s %-5s %-24s %-7s %-7s %-6s %-9s %-9s %s" % ("kind", "probes", "tank", "reader keys read", "tank=", "below_c", "top_c", "charge", "run_open", "served dhw kW step1"))
    real_upd, real_read, real_note = DS._update_run_open, IN.InputReader.read, DS.note_charge
    for kind in KINDS:
        for probes in PROBES:
            for temp in (50.0, 30.0):
                try:
                    _lv, coord = await situation(kind, probes, "A", top=temp, low=temp)
                    now = aware(T0)
                    coord._pipeline.hub.result = plan(now, power=[0.0, 2.0, 2.0])
                    coord._ctx._current_state.dhw_start_hysteresis_k = 5.0
                    seen, keys, args = [], [], []
                    def upd(rec, tank, below, *a): seen.append(tank); return real_upd(rec, tank, below, *a)
                    def read(self, key, *a, **k):
                        r = real_read(self, key, *a, **k)
                        if key in ("dhw_temp_entity", "buffer_tank_temp_entity"): keys.append(key.replace("_temp_entity", "") + ("" if r.ok else "(!ok)"))
                        return r
                    def note(*a, **k): args.append(a); return real_note(*a, **k)
                    DS._update_run_open, IN.InputReader.read, DS.note_charge = upd, read, note
                    try:
                        inp = coord.arbiter_inputs()
                        rec = DS.record_for(coord)
                        out = PA._effective(rec, boost.held_for(coord), inp, now + timedelta(minutes=16))
                    finally:
                        DS._update_run_open, IN.InputReader.read, DS.note_charge = real_upd, real_read, real_note
                    print("%-13s %-11s %-5.0f %-24s %-7s %-7s %-6s %-9s %-9s %s" % (kind, probes, temp, ",".join(keys), seen[-1] if seen else "-",
                          args[-1][5], args[-1][6], rec.charge, rec.run_open, out.plan.dhw_power_schedule[1]))
                except Exception:
                    print("%-13s %-11s %-5.0f RAISED %s" % (kind, probes, temp, tail()))

async def table3():
    import houses, settings, shapes
    from profiles import solve_inputs
    from heatpump_optimizer import optimizer as O
    day0 = datetime(2026, 1, 15)
    print("\nTABLE 3: first 24 h plan after restart; field house; real store top 50 / lower 48; outdoor 2 C; winter_typical; kWh = (space + dhw power)*0.25")
    print("%-13s %-9s %-24s %-7s %-7s %-7s %-8s %-9s %-9s %s" % ("kind", "probes", "seed dhw / buffer", "kWh3h", "kWh6h", "kWh24h", "pred.cost", "sum p*kWh", "dhwkWh24", "status"))
    for kind, house in (("uniform", "field-uniform"), ("tank_in_tank", "field-tank"), ("layered", "field")):
        for probes in ("both", "dhw only"):
            try:
                C = TM.store_as_two_tanks(houses.HOUSES[house][0])
                C = {**C, **houses.ANSWER.get(house, {})}
                if kind == "layered": C["combi_store"] = "layered"
                if C.get("combi_store") != kind: raise RuntimeError("house gives combi_store=%r" % C.get("combi_store"))
                dt.freeze(day0)
                given, params = settings.received(C, day0)
                cfg = dataclasses.replace(given, horizon_hours=24, time_step_minutes=15)
                lv, coord = await situation(kind, probes, "A", cfg=with_probes(C, probes), top=50.0, low=48.0)
                st = coord._ctx._current_state
                price = np.asarray(shapes.prices("winter_typical", day0), float)[:96]; zero = np.zeros(96)
                print("#  %s %s: tank_levels dhw %s, buffer %s; one_store=%s read_lower=%s charge_below=%s dhw_l=%s buffer_l=%s" % (kind, probes,
                      fmt(lv.dhw, lv.dhw_source), fmt(lv.buffer, lv.buffer_source), params.one_store, params.combi_read_lower_probe,
                      params.dhw_charge_below, params.dhw_tank_volume, params.buffer_tank_volume))
                for label, buf in (("A-levels", st.buffer_tank_temperature), ("buffer=48", 48.0)):
                    state = TM.ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=2.0, dhw_temperature=st.dhw_temperature,
                                            buffer_tank_temperature=buf, upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_hours_since_legionella=20.0)
                    dt.freeze(day0)
                    pl = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg).optimize(inputs=solve_inputs(initial_state=state, prices=price,
                        outdoor_temps=np.full(96, 2.0), wind_speeds=zero, precipitation=zero, solar_radiation=zero, start_time=day0))
                    sp = np.asarray(pl.power_schedule, float); w = np.asarray(pl.dhw_power_schedule, float) if len(pl.dhw_power_schedule or ()) else zero
                    e = (sp + w) * 0.25
                    print("%-13s %-9s %-24s %-7.3f %-7.3f %-7.3f %-9.3f %-9.3f %-9.3f %s" % (kind, probes, "%s %.2f / %.2f" % (label[:9], st.dhw_temperature, buf),
                          e[:12].sum(), e[:24].sum(), e.sum(), pl.predicted_cost, float((e * price[:len(e)]).sum()), float(w.sum() * 0.25), str(pl.status)[:40]))
            except BaseException:
                print("%-13s %-9s RAISED %s" % (kind, probes, tail(8)))

async def main():
    if not hasattr(TM.ThermalParameters(), "one_store"):
        print("ThermalParameters has no one_store: this tree has no two-tank combi store model; not run."); return
    for part in (table1, table2, table3):
        try: await part()
        except BaseException: print("RAISED %s: %s" % (part.__name__, tail(10)))
        sys.stdout.flush()
asyncio.run(main())
