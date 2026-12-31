"""D2.M5 booked-against-metered: the plan's booked space energy against what the followed plant's stores and house took.

Metric: (each side priced at its own run's tank temperature) heat the plan books (Sum power x plan COP x dt) / heat an independent enthalpy balance finds delivered in the
        followed plant (store enthalpy change + envelope loss - gains, still-air dark run of the same schedule, plus what that run's tank ceiling refused), space circuit; 1.0 = booked energy is delivered.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/booked_metered.py
Expected: +-0.01. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: optimizer.HeatPumpOptimizer.optimize, thermal_model.ThermalModel.simulate_trajectory (Tracks.refused).
Perturbation: --cap K sets buffer_max_temperature to K, forcing refusal; refused share must rise.
Sample: each cell is days of a month (cold, mild, shoulder weather), not a 30-day solve: a valve solve takes 6-18 s.
"""
import _pin
from _pin import result, close
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
CAPK = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 70.0
V = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": CAPK}
LAY = {"no_valve": {}, "single_tank_valve": V, "slab_shunt": {**V, "topology_layout": "slab_shunt"},
       "two_tank_4way": {**V, "wood_tank_top_entity": "sensor.w", "wood_tank_volume": 500.0},
       "valve_upper_direct_slab": {**V, "topology_layout": "valve_upper_direct_slab"}}
DAYS = (("winter_cold", "winter_typical"), ("winter_mild", "winter_extreme"), ("shoulder", "shoulder"))

def cell(a):
    lay, emit, day = a
    import golden
    from profiles import solve_inputs
    from heatpump_optimizer.thermal_model import WeatherSeries
    m = golden.make(two_zone=True, dhw=False, weather_profile=DAYS[day][0], price_profile=DAYS[day][1],
                    config_overrides={**LAY[lay], "upper_floor_emitter": emit, "lower_floor_emitter": emit},
                    state_overrides={"buffer_tank_temperature": 32.0, "wood_tank_temperature": 32.0})
    o = m["optimizer"]; r = o.optimize(inputs=solve_inputs(initial_state=m["state"], prices=m["prices"], outdoor_temps=m["outdoor"],
        wind_speeds=m["wind"], precipitation=m["rain"], solar_radiation=m["solar"], start_time=golden.START))
    P = np.asarray(r.power_schedule); model = o.model if hasattr(o, "model") else o._model
    tr = model.simulate_trajectory(m["state"], P, WeatherSeries(outdoor_temps=m["outdoor"], wind_speeds=m["wind"], precipitation=m["rain"], solar_radiation=m["solar"]))
    cop = np.asarray(r.space_cop, dtype=float) if r.space_cop is not None else np.array([model.compute_cop(x) for x in m["outdoor"]])
    booked = float(np.sum(P * cop[: len(P)]) * .25); refused = float(np.sum(np.asarray(tr.refused, dtype=float).ravel()) * .25)
    # independent balance: no model call but the wind/rain-free, sun-free step losses, trapezoid over the step ends
    still = np.zeros(len(P)); tq = model.simulate_trajectory(m["state"], P, WeatherSeries(outdoor_temps=m["outdoor"], wind_speeds=still, precipitation=still, solar_radiation=still))
    p = model.params; tr_ = lambda x: np.asarray(x, dtype=float).ravel(); mid = lambda x: (x[1:] + x[:-1]) / 2
    up, lo, buf, slab = tr_(tq.upper), tr_(tq.lower), tr_(tq.buffer), tr_(tq.slab); out = np.asarray(m["outdoor"], dtype=float)[: len(P)]
    room_b = p.buffer_room_temp
    loss = .25 * float(np.sum(p.upper_floor_heat_loss * (mid(up) - out) + p.lower_floor_heat_loss * (mid(lo) - out)))
    dE = p.upper_floor_thermal_mass * (up[-1] - up[0]) + p.lower_floor_thermal_mass * (lo[-1] - lo[0])
    from heatpump_optimizer import emitters as em
    names = [x.field for x in em.slabs(p)]
    for x in em.slabs(p):
        q = slab if x.field == "slab_temperature" else tr_(tq.upper_slab); dE += x.mass * (q[-1] - q[0])
    if model.params.topology_layout != "no_valve":
        dE += p.buffer_tank_thermal_mass * (buf[-1] - buf[0]); loss += .25 * float(np.sum(p.buffer_tank_heat_loss_coefficient * (mid(buf) - room_b)))
        if tq.wood is not None:
            w = tr_(tq.wood); dE += p.wood_tank_thermal_mass * (w[-1] - w[0]); loss += .25 * float(np.sum(p.wood_tank_heat_loss_coefficient * (mid(w) - room_b)))
    balance = loss + dE - p.internal_gains * .25 * len(P) + float(np.sum(tr_(tq.refused)) * .25)  # what the still-air run's ceilings refused was asked too
    valved = p.topology_layout != "no_valve"
    price = lambda o_, b_: model.compute_cop(float(o_), flow_temp=float(b_)) if valved else model.compute_cop(float(o_))
    booked_still = .25 * sum(P[i] * price(out[i], buf[i]) for i in range(len(P)))  # the same schedule priced at this run's own tank
    own = np.asarray(tr.buffer, dtype=float).ravel()
    cop_gap = max([abs(cop[i] - price(out[i], own[i])) / cop[i] for i in range(len(P)) if P[i] > .05] or [0.0])
    still_refused, bmax = float(np.sum(tr_(tq.refused)) * .25), float(buf.max())
    plan_buf = np.asarray(r.buffer_temp_trajectory if r.buffer_temp_trajectory is not None else [], dtype=float); b = np.asarray(tr.buffer, dtype=float).ravel()
    gap = float(np.max(np.abs(plan_buf[: len(b)] - b[: len(plan_buf)]))) if plan_buf.size else float("nan")
    return a, model.params.topology_layout, float(P.sum() * .25), booked, refused, gap, booked / booked_still * balance, (names, f'still_refused={still_refused:.2f} buffer_max={bmax:.1f} booked_at_own_tank={booked_still:.2f} published_cop_gap={100 * cop_gap:.2f}%'), month(lay, emit) if day == 0 else None, r.status

def month(lay, emit):
    """30 days of 30 min intervals booked by coordinator._record_accuracy: space kWh booked / kWh the meter integrates."""
    import _coord
    from datetime import datetime, timedelta, timezone
    c = _coord.coord(dhw_enabled=False, heat_pump_power_entity="sensor.p", indoor_temp_entity="sensor.i",
                     upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=4.5, two_zone_enabled=True, **{**LAY[lay], "upper_floor_emitter": emit, "lower_floor_emitter": emit})
    t = datetime(2026, 1, 1, tzinfo=timezone.utc); meter = 0.0
    for i in range(1440):
        ask = 2.0 if i % 8 < 5 else 0.0; kw = ask * .93 + .03
        c._pending_prediction = {"when": t, "power": ask, "space_power": ask, "dhw_power": 0.0, "split": (ask, 0.0), "price": 1.0, "spot_price": 1.0, "predicted_temp": 21.0}
        t += timedelta(minutes=30); _coord.freeze(t); c._measured_power = kw; meter += kw * .5
        c._record_accuracy()
    _coord.freeze(None)
    return c._energy_totals["space_energy_kwh"] / meter

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--layouts") + 1].split(",") if "--layouts" in sys.argv else list(LAY)
    grid = [(l, e, d) for l in only for e in ("floor", "radiators") for d in range(len(DAYS))]
    agg = {}
    with ProcessPoolExecutor(3) as ex:
        for a, topo, el, bk, rf, gap, bal, names, mon, st in ex.map(cell, grid):
            print(f"  {a} resolves={topo} electric={el:.1f}kWh booked_heat={bk:.1f} refused={rf:.3f} plan_vs_plant_buffer_gap={gap:.4f}K independent_balance={bal:.1f}kWh slabs={names} {st}", flush=True)
            agg.setdefault(a[:2], []).append((bk, rf, bal, mon))
    for k, v in agg.items(): result(f"{k[0]}.{k[1]}.booked_over_delivered", round(sum(x[0] for x in v) / sum(x[2] for x in v), 4), f"ratio (refused {sum(x[1] for x in v):.3f} kWh)"); result(f"{k[0]}.{k[1]}.month_ledger_over_meter", round(v[0][3], 6), "ratio")
    close()
