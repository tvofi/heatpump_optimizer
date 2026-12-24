"""One stored zone group against the same house without groups: where the two part.

    PYTHONPATH=tests/hastub:tests:custom_components python3 one_group_parity/parity.py

1 the inputs of the two scheduled solves; 2 one fixed plan walked in both, no solver; 3 each house's own plan priced by both;
4 the walk at finer steps. No solver change: it only reads.
"""
import asyncio, dataclasses
from datetime import datetime, timezone
from dataclasses import replace
import numpy as np
from homeassistant.util import dt
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as cm, zone_groups as zg
T0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc); N = 48


def groups(k):
    if k == 1:
        plain = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(entry_id="l", data={"tibber_token": "x"}))
        return [replace(zg.legacy_zone_groups(plain._thermal_params)[0], rooms=("climate.r0",), sensor_entity="sensor.g0")]
    own = [{}, {"comfort_day_c": 19.5, "comfort_night_c": 18.5, "comfort_min_c": 17.0, "comfort_max_c": 22.0},
           {"emitter_share": 0.0, "comfort_day_c": 14.0, "comfort_night_c": 14.0, "comfort_min_c": 5.0, "comfort_max_c": 20.0}]
    return [zg.ZoneGroupSpec(f"g{i}", f"G{i}", thermal_mass_kwh_per_k=8.0 / k, sensor_entity=f"sensor.g{i}", rooms=(f"climate.r{i}",),
                             **(own[i] if i < 3 and k > 2 else {})) for i in range(k)]


def solve(k, floors=False, lift=False, dhw=True):
    dt.freeze(T0)
    gs = groups(k) if k else []
    data = {"tibber_token": "x", "weather_entity": "weather.h", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "target_temperature": 21.0, "min_temperature": 19.0, "dhw_enabled": dhw, "room_lift_enabled": lift,
            "room_temperature_entities": [f"climate.r{i}" for i in range(max(k, 2))],
            **({"zone_groups": zg.serialize_zone_groups(gs)} if k else {}), **({"two_zone_mode": "on"} if floors else {})}
    c = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(entry_id=f"n{k}{floors}{lift}", data=data))
    c.hass.states._states.update({**{n: FakeState(v, unit="°C") for n, v in (("sensor.indoor", "20.6"), ("sensor.outdoor", "-3.0"),
                                     *((f"sensor.g{i}", str(20.6 - (0.5 * i if i != 2 else 6.0))) for i in range(6)))},
                                  **{f"climate.r{i}": FakeState("heat", attributes={"current_temperature": 20.6 - i, "temperature": 21.0}) for i in range(6)}})
    asyncio.run(c._update_current_state())
    i = np.arange(N)
    h = cm.ForecastArrays(1.0 + 0.6 * np.sin(i / 7.0), -3.0 + 2.0 * np.sin(i / 11.0), np.full(N, 2.0), np.zeros(N), np.zeros(N), np.ones(N, dtype=bool), np.zeros(N))
    rec = c._solve_record(T0, h)
    return rec


from heatpump_optimizer.thermal_model import WeatherSeries
A, B = solve(0, dhw=False), solve(1, dhw=False)


def diff(name, a, b):
    for f in dataclasses.fields(a):
        x, y = getattr(a, f.name), getattr(b, f.name)
        if repr(x) != repr(y):
            print(' ', name, f.name, repr(x)[:150], '|', repr(y)[:330])


print('params'); diff('p', A.params, B.params)
print('config'); diff('c', A.config, B.config)
print('inputs'); diff('i', A.inputs, B.inputs)
print('state'); diff('s', A.inputs.state, B.inputs.state)
print('limits'); diff('l', A.inputs.limits, B.inputs.limits)
get = lambda r: r.optimizer() if callable(r.optimizer) else r.optimizer
oa, ob = get(A), get(B)
n = 48
i = np.arange(n)
w = WeatherSeries(outdoor_temps=-3.0 + 2.0 * np.sin(i / 11.0), wind_speeds=np.full(n, 2.0), precipitation=np.zeros(n), solar_radiation=np.zeros(n))
for label, plan in (('off', np.zeros(n)), ('1 kW', np.full(n, 1.0)), ('steps', np.where(i % 8 < 4, 2.0, 0.0))):
    ta = oa.model.simulate_trajectory(A.inputs.state, plan, w, dt_hours=0.25)
    tb = ob.model.simulate_trajectory(B.inputs.state, plan, w, dt_hours=0.25)
    for name, x, y in zip(('room', 'slab', 'upper', 'lower', 'buffer', 'refused', 'wood', 'source'), ta, tb):
        if x is None or y is None:
            print(label, name, x is None, y is None); continue
        d = np.abs(np.asarray(x, float) - np.asarray(y, float))
        first = int(np.argmax(d > 1e-9)) if (d > 1e-9).any() else None
        print(label, name, 'max gap', float(d.max()), 'first at', first, '' if first is None else (float(np.asarray(x)[first]), float(np.asarray(y)[first])), 'end', float(np.asarray(x)[-1]), float(np.asarray(y)[-1]))
from heatpump_optimizer import optimizer as om
out = {}
for name, rec in (('none', A), ('k1', B)):
    o, seen, desc = get(rec), {}, []
    real, multi = o._solve_objectives, om._multi_start_minimize

    def keep(h, real=real, seen=seen):
        got = real(h)
        seen.update(h=h, traj=got[0], obj=got[1], paid=got[3])
        return got

    def many(f, starts, *a, desc=desc, multi=multi, **k):
        res = multi(f, starts, *a, **k)
        desc.append((len(starts), [round(float(f(np.asarray(s))), 4) for s in starts], round(float(res.fun), 4)))
        return res
    o._solve_objectives, om._multi_start_minimize = keep, many
    res = o.optimize(inputs=rec.inputs)
    om._multi_start_minimize = multi
    out[name] = (o, seen, np.asarray(res.power_schedule), res, desc)
for name, (o, seen, plan, res, desc) in out.items():
    print(name, 'objective', res.objective_value, 'cost', res.predicted_cost, 'deferred', res.deferred_energy_cost, 'baseline', res.baseline_cost, 'savings', res.predicted_savings, 'run steps', int((plan > 0.01).sum()), 'descents', desc[:4])
for judge, (_o, seen, _p, _r, _d) in out.items():
    for owner, (_o2, _s, plan, _r2, _d2) in out.items():
        t = seen['traj'](plan)
        print(f"plan of {owner} judged by {judge}: objective {float(seen['obj'](plan)):.5f} paid {float(seen['paid'](plan)):.5f} end room {t[0][-1]:.4f} slab {t[1][-1]:.4f} energy {plan.sum() * .25:.4f} kWh")
np.set_printoptions(precision=2, suppress=True, linewidth=200)
print('none', out['none'][2]); print('k1  ', out['k1'][2])
i, n = np.arange(48), 48
for name, (o, seen, plan, _r, _d) in out.items():
    m, st = o.model, (A if name == 'none' else B).inputs.state
    for fine in (1, 2, 4, 16, 64):
        rep = lambda x: np.repeat(np.asarray(x, float), fine)
        w = WeatherSeries(outdoor_temps=rep(-3.0 + 2.0 * np.sin(i / 11.0)), wind_speeds=np.full(n * fine, 2.0), precipitation=np.zeros(n * fine), solar_radiation=np.zeros(n * fine))
        t = m.simulate_trajectory(st, rep(np.where(i % 8 < 4, 2.0, 0.0)), w, dt_hours=0.25 / fine)
        print(name, 'step', 15 / fine, 'min: room', round(float(t[0][-1]), 5), 'slab', round(float(t[1][-1]), 5), 'room after 1 h', round(float(t[0][4 * fine]), 5), 'slab after 1 h', round(float(t[1][4 * fine]), 5))
