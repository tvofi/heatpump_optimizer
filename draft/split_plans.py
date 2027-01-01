"""The split of the saving over every golden house, in three arms, and over drawn months.

Each scenario's own plan is settled hour by hour into a ledger month the way the coordinator books it (baseline, metered
draw, stored heat, comfort, COP, price pieces with the PV surplus), then published by ``build_savings_row``.
Arms: plan (as solved), flat (one price all day), thermostat (the pump draws what the thermostat would: the null control).
Run from the prototype's tree: PYTHONPATH=tests/hastub python3 split_plans.py [--chained] --shard i/n | --months N
"""
import os, sys, random, logging
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
logging.disable(logging.CRITICAL)
from heatpump_optimizer import ledger as L

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
LATER = datetime(2026, 2, 2, tzinfo=timezone.utc)   # January is closed: no scaling to the month


def parts(row):
    fuel = sum((row.get("fuel_sek") or {}).values())
    return (row["cheaper_hours_sek"], row["less_energy_sek"], row["cooler_rooms_sek"], row["stored_heat_sek"], -fuel)


def gap(row):
    return round(abs(sum(parts(row)) - row["savings_sek"]), 6)


def settle(res, prices, surplus, export, dt, arm):
    led, mix = L.MonthlyLedger(), 0.0
    for i, step in enumerate(res.settlement_schedule):
        power = res.power_schedule[i] + res.dhw_power_schedule[i] if len(res.dhw_power_schedule) else res.power_schedule[i]
        kw = float(step["baseline_kw"] if arm == "thermostat" else power)
        sur = None if surplus is None else float(surplus[i])
        pending = {**step, "power": kw, "paid_pieces": ((dt, float(prices[i]), sur),), "pv_export_price": export, "grid_fee": 0.0}
        if arm == "thermostat":
            pending.update(stored_kw_th=0.0, comfort_kw=0.0)
        led.observe_spot_and_settle_savings(T0 + timedelta(hours=i * dt), float(prices[i]), pending, kw * dt, dt)
    return L.build_savings_row(led, "2026-01", LATER)


def scenarios(i, n):
    import golden as G
    from heatpump_optimizer import optimizer as O
    C, orig = O.HeatPumpOptimizer, O.HeatPumpOptimizer.optimize
    for name in list(G.SCENARIOS)[i::n]:
        for arm in ("plan", "flat"):
            box = {}

            def opt(self, *, inputs):
                f = inputs.forecast
                if arm == "flat":
                    f = replace(f, prices=np.full(len(f.prices), float(np.mean(f.prices))))
                r = orig(self, inputs=replace(inputs, forecast=f))
                box.update(r=r, p=np.asarray(f.prices, float), s=getattr(f, "pv_surplus", None), e=self.config.pv_export_price, dt=self.config.dt_hours)
                return r
            C.optimize = opt
            try:
                G.capture(name, G.SCENARIOS[name])
            except (SystemExit, Exception) as err:
                if "r" not in box:
                    print(f"SKIP\t{name}\t{arm}\t{err!r}"[:150], flush=True); continue
            finally:
                C.optimize = orig
            for a in ((arm, "thermostat") if arm == "plan" else (arm,)):
                row = settle(box["r"], box["p"], box["s"], box["e"], box["dt"], a)
                if row["savings_sek"] is None:
                    print(f"NONE\t{name}\t{a}\told={row['old_basis']} floor={row['below_meter_floor']}", flush=True); continue
                print("ROW", name, a, f"{row['baseline_sek']:.2f}", f"{row['savings_sek']:.2f}", *(f"{x:.2f}" for x in parts(row)), f"{gap(row):.4f}", sep="\t", flush=True)
    print("END")


KINDS = ("winter_single_dhw", "winter_single_no_dhw", "winter_two_zone_dhw", "valve_storage", "wood_two_tank", "shoulder",
         "narrow_band", "summer_dhw_only", "direct_flow_carnot", "capacity_tariff", "extreme_prices", "mild_windy_rain")


def carried(state, r):
    """The state a plan ends in, as the next day's start."""
    end = {"room_temperature": r.room_temp_trajectory, "slab_temperature": r.slab_temp_trajectory, "upper_slab_temperature": r.upper_slab_temp_trajectory,
           "upper_floor_temperature": r.upper_temp_trajectory, "lower_floor_temperature": r.lower_temp_trajectory, "buffer_tank_temperature": r.buffer_temp_trajectory,
           "dhw_temperature": r.dhw_temp_trajectory, "wood_tank_temperature": r.wood_temp_trajectory}
    return replace(state, **{k: float(v[-1]) for k, v in end.items() if len(v) and hasattr(state, k)})


def chained(i, n, days=7, lead=2):
    """The same day over and over, each from where the last plan ended; the first ``lead`` days are not counted."""
    import golden as G
    from heatpump_optimizer import optimizer as O
    C, orig = O.HeatPumpOptimizer, O.HeatPumpOptimizer.optimize
    for name in KINDS[i::n]:
        for arm in ("plan", "flat"):
            total, cap = np.zeros(7), 0.0

            def opt(self, *, inputs):
                nonlocal total, cap
                f = inputs.forecast
                if arm == "flat":
                    f = replace(f, prices=np.full(len(f.prices), float(np.mean(f.prices))))
                inputs = replace(inputs, forecast=f)
                for day in range(days):
                    r = orig(self, inputs=inputs)
                    row = settle(r, np.asarray(f.prices, float), getattr(f, "pv_surplus", None), self.config.pv_export_price, self.config.dt_hours, arm)
                    if day >= lead and row["savings_sek"] is not None:
                        total += np.array([row["baseline_sek"], row["savings_sek"], *parts(row)]); cap += 1
                    inputs = replace(inputs, state=carried(inputs.state, r))
                return r
            C.optimize = opt
            try:
                G.capture(name, G.SCENARIOS[name])
            except (SystemExit, Exception) as err:
                print(f"note\t{name}\t{arm}\t{err!r}"[:150], flush=True)
            finally:
                C.optimize = orig
            print("ROW", name, arm, *(f"{x:.2f}" for x in total), f"{abs(total[1] - total[2:].sum()):.4f}", f"{cap:.0f} days", sep="\t", flush=True)
    print("END")


def months(n):
    """Drawn months: wood, a hybrid source, calibration, an open month, PV, negative prices."""
    rng, worst, seen, none, held = random.Random(13), 0.0, 0, 0, 0
    for _ in range(n):
        led, now = L.MonthlyLedger(), LATER if rng.random() < .5 else T0 + timedelta(days=rng.randint(5, 30))
        level, wood, hybrid, pv = rng.choice((.02, 1., 15.)), rng.random() < .4, rng.random() < .3, rng.random() < .4
        for h in range(rng.randint(60, 120)):
            base = rng.uniform(0, 4); act = rng.uniform(0, 4); p = level * rng.uniform(-.3, 3)
            fuel = {**({"wood": [rng.uniform(0, 3), None if rng.random() < .001 else level * .6]} if wood else {}), **({"hybrid": [rng.uniform(0, 2), level]} if hybrid else {})}
            led.observe_spot_and_settle_savings(T0 + timedelta(hours=h), p, {
                "baseline_kw": base, "stored_kw_th": rng.uniform(-3, 3), "comfort_kw": rng.uniform(-.3, .6), "steady_cop": rng.uniform(1.5, 5),
                "power": act * rng.uniform(.7, 1.4), "fuel": fuel, "wood_heated": wood and rng.random() < .5,
                "paid_pieces": ((.5, p, rng.uniform(0, 5) if pv else None), (.5, p * 1.2, 0. if pv else None)), "pv_export_price": level * .4}, act, 1.0)
        row = L.build_savings_row(led, "2026-01", now, wood_configured=wood, hybrid_configured=hybrid)
        if row is None or row["savings_sek"] is None:
            none += 1; assert row is None or "cheaper_hours_sek" not in row; continue
        seen += 1; held += row["cooler_rooms_sek"] != row["comfort_sek"]; worst = max(worst, gap(row))
    print(f"RESULT months={seen} withheld={none} capped={held} worst_gap={worst:.6f}")


if __name__ == "__main__":
    a = sys.argv
    shard = (lambda f: f(*map(int, a[a.index("--shard") + 1].split("/"))))
    months(int(a[a.index("--months") + 1])) if "--months" in a else shard(chained if "--chained" in a else scenarios)
