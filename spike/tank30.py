"""Thirty days of one tank with the pump's own thermostat, the real planner and a second source: who ends up making the hot water.

Command (root of a tree with prototype.patch): PYTHONPATH=tests:tests/hastub python3 spike/tank30.py --arms today,reviewed,new --sources s48 --starts quiet,charge
Arms: today (the option ignored); reviewed (31558c940b: a running charge the plan does not ask for is unasked, an idle step writes the full
set-point as soon as the answer is No); flag (only the new flag: a charge counts that began under a gate that stood); newfree (that, and the idle
step stays at the gate while handed back above the minimum); new (the design: newfree, but no gate for a day after the tank read within 3 K
of the minimum: one try a day); new+N (the gate only while the tank is N K above the minimum); newout (the gate only outside the use windows).
The pump's thermostat starts 5 K under the written set-point (55 C; 30 C at the gate) and runs to 55 C with 6 kW of heat at COP 3; a planned step charges as
planned. --supply: a supply switch keeps the pump off on idle steps, so its thermostat never starts a charge.
Sources: s46, s48, s51 (start at, 56 C, 12 kW), near (45 to 50 C), day (s48, out for day 10), dead (s48, out from day 2 on).
Starts: quiet (52 C, no charge); charge (48 C, the order before is charging to 55 C as the setting becomes Yes); boost (day 3, 18:00: a boost
of half an hour whose charge runs on to 55 C).
Metrics: share of time the source is trusted, the pump's hot-water kWh a day (heat planned or started by it, electric), K h a day under 45 C in the
use windows, lowest tank, hand-backs, last day trusted. Null control: arm today does not depend on the source being trusted (held = 0).
A held tank's plan is empty (spike/due.py), so it is solved once every 12 h; every other plan every half hour.
"""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
from handback import DT, START, HeatPumpOptimizer, ThermalModel, WeatherSeries, draws, house, hs, np, replace, series, solve_inputs, store_short_of_tap, timedelta

SRC = {"s46": (46.0, 56.0, ()), "s48": (48.0, 56.0, ()), "s51": (51.0, 56.0, ()), "near": (45.0, 50.0, ()), "day": (48.0, 56.0, (10, 11)), "dead": (48.0, 56.0, (2, 9999))}
FULL, GATE, HYST, PUMP_KW, PUMP_COP = 55.0, 30.0, 5.0, 6.0, 3.0


def life(job):
    arm, source, start, supply, days, seed, lag = job
    p, cfg, st = house(True, 2.0)
    price, outdoor = series(seed, 2.0, days * 96 + 96)
    use = draws(seed, days + 2, p.dhw_draw_power * 24.0)
    plant, c = ThermalModel(p), p.dhw_store.capacity_kwh_per_c
    on_c, off_c, out = SRC[source]
    st = replace(st, dhw_temperature=48.0 if start == "charge" else 52.0)
    own = start == "charge"          # the pump's own thermostat is charging
    firing = pump = charged = unasked = stood = False
    fall = dip = plan = None
    age, held, why, handed, log, tried = 0, False, None, 0, [], -999
    for k in range(days * 96):
        hour, tank = (k / 4) % 24, round(st.dhw_temperature * 2) / 2
        # what the passes since the last solve saw: a charge running now
        if k % 2 == 0:
            if arm != "today":
                short = store_short_of_tap(p, tank)
                news = unasked
                was, seen = held, hs.Observed(fall=fall, dip=dip)
                dip = None if news else hs._dip(seen, p, tank)
                short = short and dip is None
                fall = hs._fall(seen, tank, short, None, charged, news)
                why = hs._tank_reason(p, tank, short, news, fall)
                held, dip = why is None, dip if why is None else None
                handed += was and not held
                if fall is not None and store_short_of_tap(p, tank - 3.0):
                    tried = k          # a try of the source has failed (hs._rest)
                charged = unasked = False
            if plan is None or not (held and dip is None) or held != solved_held or solved_dip is not None or age >= 48:
                q = replace(p, **{**hs.HELD_TANK, **({} if dip is None else dict(dhw_min_temp=dip, dhw_idle_min_temp=dip))}) if held else p
                plan = HeatPumpOptimizer(ThermalModel(q), cfg).optimize(inputs=solve_inputs(
                    initial_state=replace(st, dhw_charge_under_way=pump, dhw_hours_since_legionella=24.0), prices=price[k:k + 96], outdoor_temps=outdoor[k:k + 96],
                    start_time=START + timedelta(minutes=15 * k), space_blocked=True))
                age, solved_held, solved_dip = 0, held, dip
        ask = float(plan.dhw_power_schedule[age])
        boost = start == "boost" and 3 * 96 + 72 <= k < 3 * 96 + 74
        asked = ask > 0 or boost
        in_use = 6.0 <= hour < 9.0 or 17.0 <= hour < 23.0
        room = float(arm.split("+")[1]) if "+" in arm else 0.0  # new+3: only while the tank is that far above the minimum
        gate = held or (arm.startswith("new") and why == "handed_back" and not store_short_of_tap(p, tank - room)
                        and not (arm == "new" and k - tried < 96) and not (arm == "newout" and in_use))
        target = FULL if asked or not gate else GATE
        end = []
        w = plant.simulate_trajectory_with_dhw(st, np.array([0.0]), np.array([ask]), WeatherSeries(outdoor_temps=outdoor[k:k + 1]),
                                               step_hours=np.array([hour]), dt_hours=DT, dhw_draw_rates=use[k:k + 1], end_state=end)
        temp = drawn = float(w.dhw[-1])
        # the pump's own thermostat, on the tank the draw left: it starts on the way down, before a source that starts lower;
        # a charge under way runs to the full set-point it began with
        own = (own or boost or temp <= target - HYST) and not (supply and not asked)
        kw = ask
        if own:
            heat = min(PUMP_KW * DT, c * max(0.0, FULL - temp))
            temp += heat / c
            kw += heat / DT / PUMP_COP
            own = temp < FULL - 0.05
        running = kw > 0
        if running and not asked and (stood or (arm == "reviewed" and held)):
            unasked = True
        charged |= running
        stood = gate and not asked and not running
        alive = not out or not out[0] <= k / 96 < out[1]
        was = firing
        firing = alive and (firing or drawn <= on_c)
        if firing:
            temp += min(12.0 * DT * (1.0 if was else 1.0 - lag / 15.0), c * max(0.0, off_c - temp)) / c
            firing = temp < off_c - 0.05
        st = replace(st, dhw_temperature=temp, outdoor_temperature=float(outdoor[k + 1]))
        inside = 6.0 <= hour < 9.0 or 17.0 <= hour < 23.0
        log.append((held, kw * DT, max(0.0, 45.0 - temp) * DT * inside, temp))
        pump, age = running, age + 1
    a = np.array(log, float)
    last = np.flatnonzero(a[:, 0])
    return (f"{source:5s} lag={lag:2.0f} start={start:6s} supply={'yes' if supply else 'no ':3s} {arm:9s} trusted={100 * a[:, 0].mean():5.1f} % pump={a[:, 1].sum() / days:5.2f} kWh/d "
            f"short={a[:, 2].sum() / days:5.2f} K h/d lowest={a[:, 3].min():4.1f} hand-backs={handed} last trusted day={last[-1] / 96 if last.size else -1:.1f}")


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--arms", default="today,reviewed,flag,new"); a.add_argument("--sources", default="s48")
    a.add_argument("--starts", default="quiet"); a.add_argument("--supply", default="no"); a.add_argument("--days", type=int, default=30); a.add_argument("--seed", type=int, default=0)
    a.add_argument("--lag", type=float, default=0.0, help="minutes a burner needs to start")
    a = a.parse_args()
    jobs = [(m, s, t, y == "yes", a.days, a.seed, a.lag) for s in a.sources.split(",") for t in a.starts.split(",") for y in a.supply.split(",") for m in a.arms.split(",")]
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(life, jobs):
            print(line, flush=True)
