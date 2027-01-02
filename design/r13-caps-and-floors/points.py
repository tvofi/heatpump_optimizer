"""The last review's three points on the real coordinator: each line is ok or FAIL, null controls included.

Run: PYTHONPATH=tests/hastub python3 points.py REPO blocked|often|text   (often: a pump and a source after it run that pair alone)
blocked: a limit of 0 kW over a house whose pump's mode makes no hot water, or no heat, with the blocked side cold.
often: a limit's source that writes every 5 s for two hours, a solve taking 60 s, a plan due every 30 minutes: solves asked and
    minutes drawn over the limit as it stood. Rules: change (every change asks), bare (asks where the step in force breaks the new limit
    or a binding one is raised, plans hold the momentary limit), this (the prototype).
text: the temperature factor's help text, its figures against the floor's own function.
"""
import json, re, sys
from dataclasses import replace
from datetime import timedelta
REPO, ARM = sys.argv[1:3]
ONLY = sys.argv[3:5]
sys.argv = [sys.argv[0].replace("points.py", "night.py"), REPO]
src = open(sys.argv[0].replace("night.py", "arms.py")).read().split('if ARM == "relief":')[0]
point, sys.argv = ARM, ["x", REPO, "limits"]
exec(src)
failed = 0


def check(name, ok, detail=""):
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}", flush=True)


def limit(coord, kw):
    coord.hass.states.set("input_number.limit", FakeState("unavailable" if kw is None else str(kw), attributes={"unit_of_measurement": "kW"}))


def solved(coord, now, **blocked):
    rec = coord._solve_record(cm.plan_step_start(now), coord._forecast_arrays(now))
    inputs = replace(rec.inputs, limits=replace(rec.inputs.limits, **blocked)) if blocked else rec.inputs
    return cm.HeatPumpOptimizer(cm.ThermalModel(rec.params), rec.config).optimize(inputs=inputs), inputs.limits


HOT = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_windows": "06:00-09:00,17:00-22:00"}
if point == "blocked":
    for hour, room, tank, off, want in (
        (17, 21.0, 30.0, {"dhw_blocked": True}, 0.0), (17, 21.0, 30.0, {}, 3.0),
        (23, 21.0, 50.0, {}, 0.0), (23, 21.0, 30.0, {"dhw_blocked": True}, 0.0),
        (12, 15.0, 50.0, {"space_blocked": True}, 0.0), (12, 15.0, 50.0, {}, 3.0),
        (17, 15.0, 30.0, {"dhw_blocked": True, "space_blocked": True}, 0.0),
        (17, 15.0, 50.0, {"dhw_blocked": True}, 3.0), (17, 21.0, 30.0, {"space_blocked": True}, 3.0)):
        for two in ("off", "on"):
            at = NOW.replace(hour=hour, minute=0); dt_util.freeze(at)
            coord = make(f"b{hour}{room}{tank}{sorted(off)}{two}", {**ONOFF, **HOT, **LIM, "two_zone_mode": two})[2]
            limit(coord, 0)
            s = coord._ctx._current_state
            coord._ctx = replace(coord._ctx, _current_state=replace(
                s, dhw_temperature=tank, room_temperature=room, upper_floor_temperature=room, lower_floor_temperature=room))
            plan, lim = solved(coord, at, **off)
            span = lim.power_caps_extra <= 0
            got = float(np.asarray(plan.ceilings_kw)[:4].max())
            check(f"{hour}:00, floors {'two' if two == 'on' else 'one'}, rooms {room}, tank {tank}, {' '.join(off) or 'nothing blocked'}", got == want,
                  f"ceiling in the first hour {got}, want {want}; limit {int(span.sum()) * 15} min")
elif point == "often":
    import random
    from heatpump_optimizer import power_limit
    EVERY, SOLVE, INTERVAL, SPAN = 5, 60, 30 * 60, 2 * 3600
    def balancer(t, r): return round(r.uniform(1.5, 3.5), 2)
    def toggle(t, r): return 0 if t // EVERY % 2 else 5
    def helper(t, r): return 0 if 2000 <= t < 5000 else None
    def steady(t, r): return 2.0
    def drift(t, r): return round(3.5 - 2.0 * t / SPAN, 3)
    ON = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.0, "heat_pump_max_power": 3.0}
    MOD = {"compressor_modulation": "modulating", "heat_pump_min_power": 1.0, "heat_pump_max_power": 5.0}
    counts = {}
    for pump, extra in (("modulating", MOD), ("on/off", ON)):
        for source in (balancer, toggle, drift, helper, steady):
            if ONLY and ONLY != [pump, source.__name__]:
                continue
            for rule in ("change", "bare", "this"):
                dt_util.freeze(NOW)
                coord = make(f"o{pump}{source.__name__}{rule}", {**extra, **LIM, "optimization_interval": 30})[2]
                coord._ctx = replace(coord._ctx, _current_state=replace(coord._ctx._current_state, room_temperature=19.6))
                lo, top = coord._ctx._thermal_params.min_electrical_power, coord._ctx._thermal_params.max_electrical_power
                level = lambda v: top if v is None else 0.0 if v < lo - 1e-9 else min(v, top)
                mine = coord._ctx.power_limit
                last = [None]
                if rule != "this":
                    mine.held_kw = mine._now_kw
                    def asks(config, facts, _l=last, _r=rule, _lv=level, _m=mine):
                        now_kw = _m._now_kw(facts.reader, config); was, _l[0] = _l[0], now_kw
                        if _r == "change":
                            return now_kw != was
                        if facts.plan is None:
                            return False
                        under = facts.plan.outside_kw
                        drawn = power_limit._drawn_until_next(facts.plan, dt_util.now(), INTERVAL)
                        return (_lv(now_kw) < _lv(under) and drawn > _lv(now_kw) + 1e-9) or _lv(now_kw) > _lv(under)
                    mine.asks = asks
                hear = [cb for ids, cb in coord.hass.state_listeners if "input_number.limit" in ids]
                assert len(hear) == 1, hear
                asked = []
                def background(_h, job, name, _a=asked, **_k):
                    _a.append(name)
                    job.close()
                coord.entry.async_create_background_task = background
                r, n, over, ends, trailing, plan, job, reacted = random.Random(1), 0, 0.0, None, False, None, None, []
                for t in range(0, SPAN, EVERY):
                    now = NOW + timedelta(seconds=t); dt_util.freeze(now)
                    kw = source(t, r)
                    moved = t == 0 or kw != before
                    before = kw
                    limit(coord, kw); asked.clear()
                    if moved:
                        hear[0](None)
                    if ends is not None and t >= ends:  # the plan lands, and is judged by the limit as it stands
                        plan, ends = job, None
                        cm.solve_gate.gate_for(coord).solving = False
                        coord._optimization_result = plan
                        if coord._ctx.power_limit.landed(): trailing = True
                    if asked or t % INTERVAL == 0 or (trailing and ends is None):
                        if ends is not None: trailing = True
                        else:
                            n, trailing, ends = n + 1, False, t + SOLVE
                            reacted.append(t)
                            cm.solve_gate.gate_for(coord).solving = True
                            job = solved(coord, now)[0]
                    if plan is not None:
                        k = max(i for i, s in enumerate(plan.timestamps) if s <= now)
                        over += EVERY / 60 * (plan.power_schedule[k] > level(kw) + 0.01)
                counts[pump, source.__name__, rule] = n, over
                print(f"OFTEN {pump} {source.__name__} {rule}: {n} solves in 2 h (4 are due), {over:.0f} min over the limit as it stood; first at s {reacted[:8]}", flush=True)
    for (pump, source, rule), (n, over) in counts.items():
        if rule == "this":
            want = {"steady": (4, 4), "helper": (6, 6)}.get(source, (4, 24))
            check(f"{pump} {source}: {want[0]} to {want[1]} solves in four intervals", want[0] <= n <= want[1], str(n))
else:
    from heatpump_optimizer.thermal_model import mold_safe_room_floor, vapor_pressure
    for lang in ("strings", "translations/en"):
        text = json.dumps(json.load(open(f"{REPO}/custom_components/heatpump_optimizer/{lang}.json")), ensure_ascii=False)
        got = re.search(r"with (\d+)% humidity at (\d+) °C indoors and (-?\d+) °C outside, a factor of ([\d.]+) keeps the rooms above ([\d.]+) °C and ([\d.]+) above ([\d.]+) °C", text)
        check(f"{lang}: the help text gives the floor at two factors", got is not None, "" if got is None else got.group(0))
        if got:
            rh, room, out, f1, c1, f2, c2 = map(float, got.groups())
            own = [round(mold_safe_room_floor(vapor_pressure(room, rh), out, f), 1) for f in (f1, f2)]
            check(f"{lang}: its figures are the floor's own", own == [c1, c2], f"{own}")
raise SystemExit(bool(failed))
