"""Model-run probes for claims.py: statements about what a house, a tank or a plan does, run on the thermal
model and the optimizer with the named quantity moved. Each returns (sentence holds, observed value).
Houses: tests/profiles.py through dev/audit/harnesses/r10_advisor_steady_seams.py. Spend is the plan's cost
with heat left in store at the end of the day bought back, the sum the integration itself compares."""
import sys
from dataclasses import replace
from functools import lru_cache
import numpy as np
sys.path.insert(0, "dev/audit/harnesses")


def _s():
    import r10_advisor_steady_seams as s
    return s


@lru_cache(None)
def _solve(two_zone, dhw, hour, params, config):
    s = _s()
    opt, p = s.build(two_zone=two_zone, dhw=dhw, **dict(config))
    for k, v in params: setattr(p, k, v)
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    from heatpump_optimizer.thermal_model import ThermalModel
    opt = HeatPumpOptimizer(ThermalModel(p), opt.config)
    return opt.optimize(inputs=replace(s.inputs(hour, s.start()), held_start=True))


def spend(two_zone=False, dhw=False, hour=9, params=(), **config):
    r = _solve(two_zone, dhw, hour, tuple(params), tuple(sorted(config.items())))
    return float(r.predicted_cost + r.deferred_energy_cost)


def _moved(name, values, rising, **kw):
    """Spend at several hours for two or more values of one setting; rising=False: a later value must cost less."""
    got = {v: [round(spend(hour=h, **({"params": ((name[2:], v),)} if name.startswith("p:") else {name: v}), **kw), 2) for h in (1, 9, 17)] for v in values}
    day = [float(np.mean(got[v])) for v in values]
    ok = all(b > a for a, b in zip(day, day[1:])) if rising else all(b < a for a, b in zip(day, day[1:]))
    return ok, f"spend a day at 01, 09, 17: {got}"


def wider_band(): return _moved("min_temp", (20.5, 19.0, 17.0), False, comfort_temp_night=21.0)
def night_lower():
    """The integration's own monthly figure for a cooler night, from 21 degC by 1 and 2 K, asked at three hours."""
    s, got = _s(), {}
    opt, p = s.build(comfort_temp_night=21.0)
    for v in (20.0, 19.0): got[v] = [s.figure(opt, p, {"comfort_temp_night": v}, s.inputs(h, s.start())) for h in (1, 9, 17)]
    return all(x < 0 for x in got[20.0]) and all(b < a for a, b in zip(got[20.0], got[19.0])), f"change a month for a night at 20 and 19 instead of 21: {got}"
def idle_lower():
    _, text = _moved("p:dhw_idle_min_temp", (45.0, 30.0, 20.0), False, dhw=True)
    day = {v: sum(spend(hour=h, dhw=True, params=(("dhw_idle_min_temp", v),)) for h in (1, 9, 17)) for v in (45.0, 30.0, 20.0)}
    return day[45.0] > day[30.0] >= day[20.0] - 1e-6, text
def _per_kwh(name, values, **kw):
    """Price paid per kWh bought, averaged over three instants."""
    out = {}
    for v in values:
        rs = [_solve(False, kw.get("dhw", False), h, ((name, v),), ()) for h in (1, 9, 17)]
        pw = [np.asarray(r.dhw_power_schedule if kw.get("dhw") else r.power_schedule) for r in rs]
        out[v] = round(float(sum(np.dot(p, r.prices) for p, r in zip(pw, rs)) / sum(p.sum() for p in pw)), 4)
    return out


def heavy_house():
    got = _per_kwh("room_thermal_mass", (3.0, 10.0, 25.0))
    v = list(got.values()); return v[0] > v[-1], f"price paid per kWh by indoor heat store, kWh/K: {got}"


def big_slab():
    got = _per_kwh("slab_thermal_mass", (0.5, 5.0, 12.0))
    v = list(got.values()); return v[0] > v[-1], f"price paid per kWh by slab heat store, kWh/K: {got}"


def big_tank():
    got = _per_kwh("dhw_tank_volume", (150.0, 300.0, 500.0), dhw=True)
    v = list(got.values()); return v[0] > v[-1], f"price paid per hot-water kWh by tank litres: {got}"


def tight_tank():
    got = _per_kwh("dhw_cooling_rate", (1.0, 0.3, 0.1), dhw=True)
    v = list(got.values()); return v[0] > v[-1], f"price paid per hot-water kWh by tank cooling, K/h: {got}"


def _coast(power, hours, two_zone=False, outdoor=0.0, solar=0.0, state=None, **params):
    s = _s(); _, p = s.build(two_zone=two_zone)
    for k, v in params.items(): setattr(p, k, v)
    from heatpump_optimizer.thermal_model import ThermalModel
    m, st, out = ThermalModel(p), state or s.start(), []
    for i in range(int(hours * 4)):
        st = m.simulate_step(st, power(i / 4) if callable(power) else power, outdoor, solar_radiation=solar); out.append(st)
    return out


def sun_over_max():
    t = [x.room_temperature for x in _coast(0.0, 10, outdoor=22.0, solar=700.0)]
    return max(t) > 23.0, f"heat pump off, 22 degC and 700 W/m2 outside, warmest acceptable 23.0: room reaches {max(t):.1f}"


def mass_slows():
    got = {c: round(21.0 - _coast(0.0, 12, room_thermal_mass=c)[-1].room_temperature, 2) for c in (4.0, 10.0, 25.0)}
    v = list(got.values()); return v[0] > v[1] > v[2], f"fall in 12 h with the pump off, by room heat store: {got} K"


def loss_law():
    got = {u: round(21.0 - _coast(0.0, 12, heat_loss_coefficient=u)[-1].room_temperature, 2) for u in (0.08, 0.15, 0.3)}
    s = _s(); _, p = s.build(); p.heat_loss_coefficient = 0.25
    from heatpump_optimizer.thermal_model import ThermalModel
    k = ThermalModel(p).effective_heat_loss_coefficient(0.25)
    v = list(got.values()); return v[0] < v[1] < v[2] and abs(k * 20 - 5.0) < 0.01, f"fall in 12 h by kW/K: {got} K; 0.25 kW/K at 20 K difference: {k * 20:.2f} kW"


def slab_transfer():
    """Hours after a 4 h run until the room gains most from it, against the same house without the run."""
    got = {}
    for h in (0.3, 0.8, 2.0):
        on, off = (_coast(f, 40, slab_heat_transfer=h) for f in (lambda q: 4.0 if q < 4 else 0.0, 0.0))
        got[h] = int(np.argmax([x.room_temperature - y.room_temperature for x, y in zip(on, off)])) / 4
    v = list(got.values()); return v[0] > v[1] > v[2], f"hours until the room gains most from a 4 h run, by kW/K from slab to room: {got}"


def open_plan():
    s, got = _s(), {}
    for h in (0.05, 0.3, 1.5):
        st = replace(s.start(), upper_floor_temperature=23.0, lower_floor_temperature=19.0)
        e = _coast(0.0, 3, two_zone=True, state=st, inter_zone_transfer=h)[-1]
        got[h] = round(e.upper_floor_temperature - e.lower_floor_temperature, 2)
    v = list(got.values()); return v[0] > v[1] > v[2], f"floor difference left of 4.0 K after 3 h, by kW/K between floors: {got}"


def modelled_drift():
    """Lower floor by a model whose loss is 20 % too low, against the house, over a cold week at the same power."""
    a = _coast(2.2, 168, two_zone=True, outdoor=-15.0); b = _coast(2.2, 168, two_zone=True, outdoor=-15.0, lower_floor_heat_loss=0.072)
    d = [round(abs(a[i].lower_floor_temperature - b[i].lower_floor_temperature), 2) for i in (47, 191, 671)]
    return d[0] < d[1] <= d[2] + 0.01 and d[2] > 0.5, f"gap after 12 h, 2 and 7 days: {d} K"


def finer_steps():
    """Steps, and model evaluations spent, for one day's plan by interval."""
    got = {}
    for m in (60, 30, 15):
        s = _s(); opt, _ = s.build(time_step_minutes=m); n = int(24 * 60 / m)
        given = s.inputs(9, s.start()); k = m // 15
        f = given.forecast
        cut = {x: getattr(f, x)[::k] for x in ("prices", "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation") if getattr(f, x, None) is not None}
        r = opt.optimize(inputs=replace(given, forecast=replace(f, **cut)))
        got[m] = [n, int(r.work_spent or 0)]
    return got[60][1] < got[15][1], f"interval in minutes: [steps, work spent]: {got}"


def emitters():
    """Minutes until the heat a run puts into the emitter store reaches 63 % of its steady flow to the room."""
    from heatpump_optimizer import thermal_model as tm
    s, got = _s(), {}
    for name, c in (("radiator circuit 0.15 kWh/K", 0.15), ("slab 8 kWh/K", 8.0)):
        _, p = s.build(); p.slab_thermal_mass = c; m = tm.ThermalModel(p)
        on = off = s.start(); gap = []
        for _ in range(int(72 * 20)):
            on, off = (m.simulate_step(x, w, 0.0, dt_hours=0.05) for x, w in ((on, 2.0), (off, 0.0)))
            gap.append((on.slab_temperature - on.room_temperature) - (off.slab_temperature - off.room_temperature))
        got[name] = 3 * (1 + next(i for i, g in enumerate(gap) if g >= 0.63 * max(gap)))
    v = list(got.values()); return v[0] < 60 and v[1] > 120, f"minutes to 63 % of the steady heat flow: {got}"


def pid_time():
    """Displacement reached 1 h into a 10 K request, by time constant."""
    from heatpump_optimizer.thermal_model import ThermalModel
    s, got = _s(), {}
    for tau in (0.5, 1.5, 4.0):
        _, p = s.build(); p.ecl110_pid_time_constant_hours = tau; m, st = ThermalModel(p), s.start()
        st.ecl110_effective_displace = 0.0
        for _ in range(4): st = m.update_ecl110_displace_state(st, 10.0, 0.25)
        got[tau] = round(st.ecl110_effective_displace, 2)
    v = list(got.values()); return v[0] > v[1] > v[2], f"K reached 1 h into a 10 K request, by time constant in hours: {got}"


def floor_binds(low=20.0):
    """A day degree cooler than the lowest allowed temperature permits: both ends of the range and the two plans' own difference."""
    from heatpump_optimizer import price_tiles, whatif
    s, got = _s(), {}
    opt, p = s.build(min_temp=low, comfort_temp_night=21.0)
    asked = {"comfort_temp_day": 20.0, "comfort_temp_night": 20.0}
    for h in (1, 9, 17):
        given = replace(s.inputs(h, s.start()), held_start=True)
        days = whatif.schedule_days(*whatif.reference_days((s.shadow(opt, p, {}), given), (s.shadow(opt, p, asked), given)))
        live, sim = (s.shadow(opt, p, a).optimize(inputs=given) for a in ({}, asked))
        own = float(np.dot(sim.power_schedule, sim.prices) / np.sum(sim.power_schedule))
        ends = [price_tiles.schedule_figure(*days, x, 0.0, 24.0)[whatif.STEADY_KEY] for x in (float(np.mean(given.forecast.prices)), own)]
        got[h] = [round(x, 1) for x in ends + [price_tiles.monthly_deltas(live, sim, 0.0, 24.0, steady=(live, sim))[whatif.STEADY_KEY]]]
    return all(g[2] > max(g[0], g[1]) for g in got.values()), f"a month, at 01, 09, 17: [average-price end, own-price end, the two plans' difference]: {got}"


def upper_mass():
    s, got = _s(), {}
    for c in (1.5, 3.0, 9.0): got[c] = round(21.0 - _coast(0.0, 12, two_zone=True, upper_floor_thermal_mass=c)[-1].upper_floor_temperature, 2)
    v = list(got.values()); return v[0] > v[1] > v[2], f"upper floor's fall in 12 h with the pump off, by its heat store in kWh/K: {got}"


def cop_ratio():
    """Heat delivered for each unit of electricity at the reference conditions, against the configured figure."""
    from heatpump_optimizer.thermal_model import ThermalModel
    _, p = _s().build(); p.cop_nominal = 4.0
    c = float(ThermalModel(p).compute_cop(p.cop_reference_temp)); return abs(c - 4.0) < 0.05, f"configured 4.0; the model's heat per unit of electricity at {p.cop_reference_temp} degC: {c:.2f}"


def two_floors():
    r = _solve(True, False, 9, (), ()); u, l = np.asarray(r.upper_temp_trajectory), np.asarray(r.lower_temp_trajectory)
    return len(u) > 1 and len(l) == len(u) and float(np.max(np.abs(u - l))) > 0.01, f"the plan carries both floors, {len(u)} steps each, at most {np.max(np.abs(u - l)):.2f} K apart"


def stove_heat():
    """The learned loss scale after one day's hourly samples of a house with 1 kW the model is not told of."""
    from heatpump_optimizer import fabric_learning as f
    s, got = _s(), {}
    for extra in (0.0, 1.0):
        _, p = s.build(); _, q = s.build(); q.internal_gains += extra
        from heatpump_optimizer.thermal_model import ThermalModel
        told, real, st, scale = ThermalModel(p), ThermalModel(q), s.start(), 1.0
        for _ in range(96):
            a, b = told.simulate_step(st, 1.0, 0.0), real.simulate_step(st, 1.0, 0.0)
            r = f.fold_house_heat_loss(scale, p, b.room_temperature - a.room_temperature, st.room_temperature, 0.25)
            if r: scale = r[1]
            st = b
        got[extra] = round(float(scale), 3)
    return got[1.0] < got[0.0], f"learned loss against the settings after a day, by kW of heat nobody measures: {got}"


def cold_tank():
    """A tank behind a throttling valve that keeps the house at its target, two days at full pump power, by outdoor temperature."""
    from heatpump_optimizer.thermal_model import ThermalModel
    s, got = _s(), {}
    for out in (5.0, -10.0, -25.0):
        _, p = s.build(two_zone=True, valve=True)
        p.wood_tank_configured, p.wood_tank_volume, p.mixing_valve_target = False, 0.0, 21.0
        m, st, top = ThermalModel(p), s.start(buffer=35.0), 0.0
        for _ in range(192):
            st = m.simulate_step(st, 3.0, out, valve_target=21.0); top = max(top, st.buffer_tank_temperature)
        got[out] = round(float(top), 1)
    v = list(got.values()); return v[0] >= v[1] > v[2] and v[2] < 60.0, f"warmest the tank gets, degC: {got}"


def week_away():
    """One week at the away temperature against a house held one degree cooler, by the integration's own monthly figure;
    the degree overtakes the week after ``weeks`` weeks of heating."""
    from heatpump_optimizer.const import DEFAULT_AWAY_TEMPERATURE as away
    s, got = _s(), {}
    opt, p = s.build(min_temp=14.0, comfort_temp_night=21.0)
    for h in (1, 9, 17):
        gone, cooler = (s.figure(opt, p, {"comfort_temp_day": t, "comfort_temp_night": t}, s.inputs(h, s.start())) for t in (away, 20.0))
        got[h] = {"away": round(gone * 7 / 30.4, 1), "degree": round(cooler * 7 / 30.4, 1), "weeks": round(gone / cooler, 1)}
    return all(g["weeks"] > 26 for g in got.values()), f"money a week at {away:g} degC and at 20 instead of 21, and the weeks after which the degree has saved more: {got}"


NAMES = ("week_away", "wider_band", "night_lower", "idle_lower", "heavy_house", "big_slab", "big_tank", "tight_tank", "sun_over_max", "mass_slows", "upper_mass", "loss_law",
         "slab_transfer", "open_plan", "modelled_drift", "emitters", "finer_steps", "pid_time", "floor_binds", "cop_ratio", "two_floors", "stove_heat", "cold_tank")
if __name__ == "__main__":
    import json
    sys.path[:0] = ["tests", "custom_components"]
    for n in sys.argv[1:] or NAMES:
        ok, text = globals()[n](); print("RUN", n, json.dumps([bool(ok), text]), sep="\t", flush=True)
