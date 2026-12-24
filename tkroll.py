"""A winter stretch in closed loop for a combi store: what each form of the repair costs and what it buys.

Run from the root of a checkout: python3 tkroll.py <house> <variant> <cycles>
Each cycle solves 24 h from the reached state, applies the first STEP_H hours of the plan, and hands the plan on as the
next cycle's warm start as the coordinator does. One line per cycle, one RESULT line last.
Variants: as_is (the tree as it stands), exchange (no serving arm), one_arm (only the first serving arm),
cap1 (one solve instead of two in each round of the cap repair), rounds1 / rounds2 (at most so many rounds of it),
one_arm_cap1, exchange_cap1, prev (the first serving arm starts from the last cycle's plan, no second arm),
prev_only (with a last plan, that one arm replaces the others).
"""
import os, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import numpy as np
from datetime import datetime, timedelta
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.dhw_planner import hot_water_gaps
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries

STEP_H, DT = 3, 0.25
HOUSES = {  # plant, mean outdoor temperature
    "cap55": (dict(buffer_tank_volume=300.0, buffer_max_temp=70.0, pump_max_outlet_c=55.0, heat_loss_coefficient=0.15, max_electrical_power=5.0, combi_potable_volume_l=40.0), 0.0),
    "free504": (dict(buffer_tank_volume=504.0, buffer_max_temp=65.0, heat_loss_coefficient=0.13, max_electrical_power=3.0, combi_potable_volume_l=40.0), 3.0),
    "valve750": (dict(buffer_tank_volume=750.0, buffer_max_temp=65.0, pump_max_outlet_c=60.0, heat_loss_coefficient=0.18, max_electrical_power=6.0, combi_potable_volume_l=150.0, mixing_valve_mode="smart_write", valve_write_configured=True), -4.0),
    "cold500": (dict(buffer_tank_volume=500.0, buffer_max_temp=70.0, heat_loss_coefficient=0.15, max_electrical_power=5.0, combi_potable_volume_l=200.0), -15.0),
}


def variant(name, box):
    """Bends the tree to one form of the repair."""
    if name == "as_is":
        return
    if name in ("exchange", "exchange_cap1"):
        O._served_arm = lambda opt, through, entry, shipped: shipped
    if name in ("one_arm", "one_arm_cap1", "prev", "prev_only"):
        def served(opt, through, entry, shipped):
            if opt.model.params.combi_tank_active and shipped.dhw_breach_cost > 0.0:
                O._arm_state(opt, entry)
                start = box["prev"] if name.startswith("prev") and box["prev"] is not None else shipped.space
                shipped = O._better_objective(shipped, through(O._BOTH, serve=start, again=False))
                O._arm_state(opt, shipped.kept)
            return shipped
        O._served_arm = served
    if name == "prev_only":
        lowest, inner = O._lowest_arm, O._served_arm

        def only(opt, through, branch):
            if box["prev"] is None:
                return lowest(opt, through, branch)
            got = through(O._BOTH, serve=box["prev"], again=False)
            O._arm_state(opt, got.kept)
            return got
        O._lowest_arm = only
        O._served_arm = lambda opt, through, entry, shipped: inner(opt, through, entry, shipped) if box["prev"] is None else shipped
    if name.startswith("rounds"):
        O._SAFETY_REPAIR_ROUNDS = int(name[-1])
    if name.endswith("cap1"):
        def repair(self, weather, initial_state, result, power_caps, dt, prices, step_hours, valve_targets, solve):
            for _ in range(O._SAFETY_REPAIR_ROUNDS):
                if not self._tighten_buffer_caps(weather, initial_state, result, power_caps, dt, valve_targets=valve_targets, step_hours=step_hours):
                    break
                result = solve(O._cap_tighten_starts(np.asarray(result.power_schedule, dtype=float), power_caps, prices, dt, self.model.params.max_electrical_power))
            return result
        O.HeatPumpOptimizer._repair_throttled_buffer_caps = repair


def main(house, name, cycles):
    kw, mean = HOUSES[house]
    p = ThermalParameters(dhw_enabled=True, dhw_combi_tank_enabled=True, combi_dhw_effectiveness=0.85, **{"mixing_valve_mode": "manual", **kw})
    model, box, count = ThermalModel(p), {"prev": None}, {"solves": 0, "descents": 0, "serve": 0}
    variant(name, box)
    real, run, exo = O.HeatPumpOptimizer._optimize_with_dhw, O._lbfgsb_run, O._at_exo

    def one(self, *a, **k):
        count["solves"] += 1
        return real(self, *a, **k)

    def descent(*a, **k):
        count["descents"] += 1
        return run(*a, **k)

    def at_exo(flux, *rest):
        count["serve"] += bool(len(rest) == 4 and rest[0])
        return exo(flux, *rest)
    O.HeatPumpOptimizer._optimize_with_dhw, O._lbfgsb_run, O._at_exo = one, descent, at_exo
    rng, total = np.random.default_rng(7), (cycles * STEP_H + 48) * 4
    t = np.arange(total) / 4
    day = np.repeat(rng.normal(0, 3.0, total // 96 + 1), 96)[:total]
    out_all = mean + np.convolve(day, np.ones(48) / 48, "same") + 2 * np.sin(2 * np.pi * (t - 9) / 24)
    level = np.repeat(rng.uniform(0.6, 1.8, total // 96 + 1), 96)[:total]
    pr_all = np.maximum(0.05, level * (1 + 0.45 * np.sin(2 * np.pi * (t - 14) / 12) + 0.25 * np.sin(2 * np.pi * (t - 14) / 24)))
    st = ThermalState(room_temperature=21.0, slab_temperature=24.0, buffer_tank_temperature=52.0, dhw_temperature=52.0, outdoor_temperature=float(out_all[0]))
    T0, step, n = datetime(2026, 1, 12), STEP_H * 4, 96
    rows, missed, money, peaks = [], 0.0, 0.0, []
    for c in range(cycles):
        a = c * step
        s = slice(a, a + n)
        o = O.HeatPumpOptimizer(ThermalModel(p), O.OptimizationConfig(target_temp=21.0, min_temp=20.0, max_temp=22.5, clamp_planned_levels=True))
        if box["prev"] is not None:
            o._prev_shipped_plan = box["prev"].copy()
        for k in count:
            count[k] = 0
        start = T0 + timedelta(hours=float(t[a]))
        cpu = time.process_time()
        r = o.optimize(inputs=O.SolveInputs(state=st, start_time=start, forecast=O.ForecastSeries(
            prices=pr_all[s], outdoor_temps=out_all[s], wind_speeds=np.full(n, 2.0), precipitation=np.zeros(n), solar_radiation=np.zeros(n))))
        cpu = time.process_time() - cpu
        space, dhw = np.asarray(r.power_schedule, dtype=float), np.asarray(r.dhw_power_schedule, dtype=float)
        box["prev"], tank = space.copy(), np.asarray(r.buffer_temp_trajectory, dtype=float)
        req = np.asarray(o._dhw_requirement, dtype=float)
        gap = np.maximum(0.0, hot_water_gaps(req, tank))[:step]
        gap[gap <= 0.05] = 0.0
        hours = np.array([(start + timedelta(minutes=15 * i)).hour + (start + timedelta(minutes=15 * i)).minute / 60 for i in range(n)])
        draws = model.dhw_draw_rates(hours)
        walk = o.model.simulate_trajectory_with_dhw(
            initial_state=st, space_power_schedule=space[:step], dhw_power_schedule=dhw[:step], dt_hours=DT, step_hours=hours[:step],
            weather=WeatherSeries(outdoor_temps=out_all[a:a + step], wind_speeds=np.full(step, 2.0), precipitation=np.zeros(step), solar_radiation=np.zeros(step)),
            dhw_draw_rates=np.asarray(draws)[:step])
        room, slab, buf = float(walk[0][-1]), float(walk[1][-1]), float(tank[step] if tank.size > n else tank[step - 1])
        st = ThermalState(room_temperature=room, slab_temperature=slab, buffer_tank_temperature=buf, dhw_temperature=buf, outdoor_temperature=float(out_all[a + step]))
        sek = float(np.sum((space + dhw)[:step] * pr_all[a:a + step]) * DT)
        missed, money = missed + float(gap.sum()) * DT * p.dhw_store.capacity_kwh_per_c, money + sek
        rows.append((cpu, count["serve"] > 0, count["solves"]))
        peaks.append((float(tank.max()), float(tank[:step + 1].max())))
        print(f"{house} {name} {c:3d} cpu {cpu:5.1f} solves {count['solves']} descents {count['descents']:3d} serving {count['serve']} plan-miss {r.dhw_breach_cost:.0f} "
              f"missed-K {gap.max():.2f} room {room:.2f} tank {buf:.1f} planned-peak {tank.max():.1f}", flush=True)
    cpus = np.array([x[0] for x in rows])
    held = sum(x * 0 + 1 for x, *_ in rows)
    end_kwh = (st.buffer_tank_temperature - 40.0) * p.dhw_store.capacity_kwh_per_c
    print(f"RESULT {house} {name} cycles {held} cpu mean {cpus.mean():.1f} median {np.median(cpus):.1f} max {cpus.max():.1f} served-share {np.mean([x[1] for x in rows]):.2f} "
          f"cap-repair-share {np.mean([x[2] > 1 for x in rows]):.2f} missed-kWh {missed:.3f} money {money:.2f} end-room {st.room_temperature:.2f} end-tank-kWh {end_kwh:.2f} "
          f"highest planned {max(x[0] for x in peaks):.1f} reached {max(x[1] for x in peaks):.1f}", flush=True)


main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
