"""The quick solve per kind of house: quick.py <tree> <out folder> <house> [ask,ask] [variant,variant]

For a house: today's plan (a whole solve), then each ask solved whole, as the what-if does today, and quick,
from today's plan. One JSON line per solve. Pi seconds = process CPU / reference_solve's * 0.115 s.
PRE = python expression run on the optimizer module before (``om``)."""
import contextlib
import copy
import io
import json
import os
import sys
import time

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
tree, out, house = sys.argv[1:4]
os.chdir(tree)
sys.path[:0] = [tree + "/tests/hastub", tree + "/custom_components", tree + "/tests"]
from dataclasses import replace

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import golden
    from profiles import solve_inputs
    from stress import reference_solve
    from heatpump_optimizer import cop_law, optimizer as om, thermal_model as tm, zone_physics as zp
    from heatpump_optimizer import emitters as em
    from heatpump_optimizer.valve_store import SecondSource
    from heatpump_optimizer.zone_groups import legacy_zone_groups

V = {"mixing_valve_mode": "manual", "buffer_max_temperature": 70.0}
SW = {**V, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}
W = {"wood_tank_top_entity": "sensor.wood_top", "wood_tank_volume": 500.0}
COLD, WOODS = {"buffer_tank_temperature": 32.0}, {"buffer_tank_temperature": 32.0, "wood_tank_temperature": 55.0}
MAP = cop_law.CopMap((-15.0, -5.0, 2.0, 7.0, 15.0), (30.0, 40.0, 50.0, 60.0), ((2.9, 3.4, 3.9, 4.6, 5.4), (2.3, 2.8, 3.2, 3.8, 4.4), (1.8, 2.2, 2.6, 3.0, 3.5), (1.4, 1.7, 2.0, 2.4, 2.8)), False)


def valve(litres, two=True, dhw=False, cfg=V, wood=False, **more):
    return dict(two_zone=two, dhw=dhw, config_overrides={**cfg, **(W if wood else {}), "buffer_tank_volume": float(litres), **more.pop("cfg2", {})},
                state_overrides=dict(WOODS if wood else COLD), **more)


HOUSES = {
    # no tank behind a valve
    "1z": dict(dhw=False), "1z_dhw": dict(), "2z": dict(two_zone=True, dhw=False), "2z_dhw": dict(two_zone=True),
    "1z_dhw_summer": dict(price_profile="summer_typical", weather_profile="summer_warm"),
    "2z_dhw_shoulder": dict(two_zone=True, price_profile="shoulder", weather_profile="shoulder"),
    "1z_dhw_48h": dict(hours=48), "2z_dhw_48h": dict(two_zone=True, hours=48), "1z_dhw_flat": dict(price_profile="flat"),
    "1z_dhw_negative": dict(price_profile="summer_negative", weather_profile="summer_warm"),
    "2z_dhw_tariff": dict(two_zone=True, opt_overrides=dict(peak_price_per_kw=25.0, peak_threshold_kw=7.0, baseline_load_kw=2.0)),
    "1z_dhw_eur": dict(_eur=True), "2z_dhw_eur": dict(two_zone=True, _eur=True), "3z_dhw": dict(two_zone=True, _groups=3),
    # a start has a price, a stop is learned, a pump that cannot cycle
    "2z_dhw_start": dict(two_zone=True, opt_overrides=dict(cycling_cost=0.5)),
    "1z_dhw_clamp": dict(opt_overrides=dict(clamp_planned_levels=True)),
    "2z_dhw_stops": dict(two_zone=True, opt_overrides=dict(cycling_cost=0.5, duty_switch_stop_probability=(0.4, 0.4), duty_switch_off_seconds=(600.0, 600.0))),
    "1z_dhw_stops": dict(opt_overrides=dict(cycling_cost=0.5, duty_switch_stop_probability=(0.4, 0.4), duty_switch_off_seconds=(600.0, 600.0))),
    "v50_hot": dict(two_zone=False, dhw=True, config_overrides={**SW, "buffer_tank_volume": 50.0, "buffer_max_temperature": 45.0}, state_overrides={"buffer_tank_temperature": 44.5}),
    "v35_hot": dict(two_zone=False, dhw=True, config_overrides={**SW, "buffer_tank_volume": 35.0, "buffer_max_temperature": 45.0}, state_overrides={"buffer_tank_temperature": 44.5}),
    "wood coil 750 l": valve(750, wood=True, dhw=True, cfg2={"dhw_wood_coil_enabled": True}),
    "wood coil, stops 750 l": valve(750, wood=True, dhw=True, cfg2={"dhw_wood_coil_enabled": True}, opt_overrides=dict(cycling_cost=0.5, duty_switch_stop_probability=(0.4, 0.4), duty_switch_off_seconds=(600.0, 600.0))),
    "wood coil, stops 100 l": valve(100, wood=True, dhw=True, cfg2={"dhw_wood_coil_enabled": True}, opt_overrides=dict(cycling_cost=0.5, duty_switch_stop_probability=(0.4, 0.4), duty_switch_off_seconds=(600.0, 600.0))),
    "valve set by the plan 750 l": valve(750, cfg=SW), "valve set by the plan, hot water 200 l": valve(200, cfg=SW, dhw=True),
    "valve set by the plan, two tanks 200 l": valve(200, cfg=SW, wood=True),
}
RAD = dict(param_overrides=dict(slab_thermal_mass=0.5))
HOUSES.update({
    "one zone, floor": dict(), "one zone, radiators": dict(**RAD), "one zone, radiators, no hot water": dict(dhw=False, **RAD), "two zones": dict(two_zone=True),
    "one zone, radiators, tank 200 l": valve(200, two=False, dhw=True, **RAD), "one zone, floor, tank 300 l": valve(300, two=False, dhw=True),
    "two zones, tank 200 l": valve(200, dhw=True), "two zones, tank 300 l, wood tank": valve(300, dhw=True, wood=True)})
ns = {}
exec(open("" + os.path.dirname(os.path.abspath(__file__)) + "/houses_speed.py").read(), ns)
OWN = {"map": "_map", "bend": "_bent", "groups": "_groups", "source": "_source"}
for k, (two, dhw, cfg, st, how) in ns["H"].items():
    HOUSES[k] = dict(two_zone=two, dhw=dhw, config_overrides=cfg, state_overrides=st, **{OWN[how]: 3 if how == "groups" else 1.2} if how else {})


def built(name):
    spec = copy.deepcopy(HOUSES[name])
    own = {k: spec.pop(k) for k in list(spec) if k.startswith("_")}
    b = golden.make(**spec)
    p = b["optimizer"].model.params
    if "_groups" in own:
        g = list(legacy_zone_groups(p))
        p.zone_groups = tuple(replace(g[j % len(g)], group_id=f"g{j}", adjacency=(), from_house=False) for j in range(own["_groups"]))
        b["optimizer"].model.params = replace(p)
        from heatpump_optimizer.zone_solver import ZoneComfort
        zs = tuple(ZoneComfort(x.group_id, min_c=20.0, day_c=21.0, night_c=20.5) for x in b["optimizer"].model.params.zone_groups)
        b["optimizer"] = om.HeatPumpOptimizer(b["optimizer"].model, replace(b["optimizer"].config, zones=zs))
    if "_bent" in own:
        b["optimizer"].model.params = replace(p, upper_floor_emitter="radiators", emitter_evidence=1.0, zone_emitters=(("upper", (em.Emitter("fan_convectors"), em.Emitter("radiators"))),))
    if "_map" in own:
        p.cop_map = MAP
    for k, v in own.get("_edit", {}).items():
        assert hasattr(p, k)
        setattr(p, k, v)
    if own.get("_eur"):
        b["prices"] = b["prices"] / 11.0
        b["optimizer"].config.comfort_weight /= 11.0
    extra = {}
    n = len(b["prices"])
    if "_source" in own:
        p.second_source = True
        extra = dict(second_source=SecondSource(capacity_kw=np.full(n, 3.0), hold_temp_c=None, design_spread_k=5.0), source_cost=np.full(n, own["_source"]))
    inp = solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
                       solar_radiation=b["solar"], start_time=golden.START, external_heat_kw=golden.external_heat_for(n) if name.startswith("wood") or "wood tank" in name else None, **extra)
    return b["optimizer"], inp


def moved(opt, d):
    for f in ("target_temp", "comfort_temp_day", "comfort_temp_night"):
        setattr(opt.config, f, getattr(opt.config, f) + d)
    opt.config.zones = tuple(replace(z, day_c=z.day_c + d, night_c=z.night_c + d) for z in opt.config.zones)


def ask(name, which):
    """The house under the ask: its optimizer and its inputs."""
    opt, inp = built(name)
    c, p, n = opt.config, opt.model.params, len(inp.forecast.prices)
    lim = {}
    if which == "warmer":
        moved(opt, 1.0)
    elif which == "cooler":
        moved(opt, -1.0)
    elif which == "much_cooler":
        moved(opt, -2.5)
        c.min_temp -= 1.0
    elif which == "wish":  # too cold: 1.5 K up for the next four hours, as a floor
        floor = np.full(n, c.min_temp)
        floor[:16] = 22.0
        lim = dict(min_temp_floors=floor)
    elif which == "save":
        c.comfort_weight *= 0.3
    elif which == "comfort":
        c.comfort_weight *= 3.0
    elif which == "ceiling":
        c.max_temp -= 1.0
        p.comfort_ceiling = c.max_temp
    elif which == "cap":
        lim = dict(power_caps_extra=np.full(n, 0.6 * p.max_electrical_power))
    elif which == "later":  # an hour on: the plan in hand is stale by four steps
        f = inp.forecast
        inp = replace(inp, start_time=inp.start_time + __import__("datetime").timedelta(hours=1), forecast=replace(f, **{
            k: np.roll(np.asarray(getattr(f, k)), -4) for k in ("prices", "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation")}))
    elif which == "hotwater":
        p.dhw_setpoint += 5.0
    else:
        assert which == "same", which
    return opt, replace(inp, limits=replace(inp.limits, **lim))


VARIANTS = {
    "cont+best": dict(cont=True, hold="plan", arms=1, seeds=-1),
    "one": dict(cont=False, hold="skip", arms=1, seeds=0), "cont": dict(cont=True, hold="skip", arms=1, seeds=0),
    "one+hold": dict(cont=False, hold="plan", arms=1, seeds=0), "cont+hold": dict(cont=True, hold="plan", arms=1, seeds=0),
    "one+1": dict(cont=False, hold="plan", arms=1, seeds=1), "one+2": dict(cont=False, hold="plan", arms=1, seeds=2), "one+all": dict(cont=False, hold="plan", arms=1, seeds=9),
    "cont+1": dict(cont=True, hold="plan", arms=1, seeds=1), "cont+2": dict(cont=True, hold="plan", arms=1, seeds=2),
}
WHOLE = {"repair0": dict(repair=0), "repair1": dict(repair=1), "repair2": dict(repair=2), "arms0": dict(arm_seed=0), "arms1": dict(arm_seed=1)}  # whole solves, the cap repair's starts
counts = {"grads": 0, "runs": 0, "sims": 0, "rows": 0}
fused, scoped, sim = om._fused_value_and_gradient, om._scoped_minimize, tm.ThermalModel.simulate_trajectory_batch


def h_fused(*a):
    fun = fused(*a)

    def one(x, *b):
        counts["grads"] += 1
        return fun(x, *b)
    return one


ENDS = []


def h_scoped(*a, **k):
    counts["runs"] += 1
    r = scoped(*a, **k)
    ENDS.append([round(float(r.fun), 3), round(float(np.sum(r.x)) * 0.25, 2)])
    return r


def h_sim(self, *a, **k):
    counts["sims"] += 1
    counts["rows"] += len(k["power_matrix"] if "power_matrix" in k else a[1])
    return sim(self, *a, **k)


om._fused_value_and_gradient, om._scoped_minimize, tm.ThermalModel.simulate_trajectory_batch = h_fused, h_scoped, h_sim
exec(os.environ.get("PRE", ""))
SINK = open(f"{out}/{house.replace(chr(32), chr(95))}.jsonl", "a")


def solve(label, which, opt, inp, knobs=None):
    for k in counts:
        counts[k] = 0
    if knobs is not None:
        om.KNOBS.update(knobs)
    ref = [reference_solve()[1] for _ in range(3)]
    ENDS.clear()
    t, w = time.process_time(), time.time()
    r = opt.optimize(inputs=inp)
    cpu, wall = time.process_time() - t, time.time() - w
    ref = float(np.median(ref + [reference_solve()[1] for _ in range(3)]))
    breach = r._ranked_dhw_breach_cost if getattr(r, "_ranked_dhw_breach_cost", None) is not None else r.dhw_breach_cost
    p = opt.model.params
    heated = [r.zone_temps.get(g.group_id) for g in p.zone_groups if g.emitter_share > 0.0]
    series = [s for s in (heated if heated else (r.upper_temp_trajectory, r.lower_temp_trajectory, r.room_temp_trajectory)) if s]
    row = dict(house=house, ask=which, how=label, pi=round(cpu * 1e3 / ref * 0.115, 2), cpu=round(cpu, 3), wall=round(wall, 3), ref=round(ref, 2), **counts,
               obj=float(r.objective_value) + float(breach), cost=float(r.predicted_cost), coldest=round(min(min(s) for s in series), 3), warmest=round(max(max(s) for s in series), 3),
               dhw_low=round(min(r.dhw_temp_trajectory), 2) if r.dhw_temp_trajectory else None, kwh=round(float(np.sum(r.power_schedule)) * 0.25, 3),
               saving=r.savings_percentage, starts=r.compressor_starts, held=bool(r.valve_target_schedule), units=float(r.work_spent or 0.0), settled=float(r.predicted_cost) + float(r.deferred_energy_cost), status=str(r.status)[:60], ends=list(ENDS))
    SINK.write(json.dumps(row) + "\n")
    SINK.flush()
    return r


reference_solve()
asks = (sys.argv[4] if len(sys.argv) > 4 else "warmer,cooler,much_cooler,wish,save,ceiling,cap,later").split(",")
variants = (sys.argv[5] if len(sys.argv) > 5 else "one+hold,cont+hold,one+1,one+2,cont+1").split(",")
today = solve("today", "same", *ask(house, "same"))
for which in asks:
    opt, inp = ask(house, which)
    if "nofull" not in variants:
        solve("whole", which, opt, inp)
    for v in variants:
        if v == "nofull":
            continue
        opt, inp = ask(house, which)
        if v in WHOLE:
            solve(v, which, opt, inp, WHOLE[v])
            continue
        plan = today
        if which == "later" and not os.environ.get("RAW"):  # cut at the ask's own step
            roll = lambda xs: [*xs[4:], *xs[:4]]
            plan = replace(today, power_schedule=roll(today.power_schedule), dhw_power_schedule=roll(today.dhw_power_schedule))
        solve(v, which, opt, replace(inp, from_plan=plan), VARIANTS[v])
