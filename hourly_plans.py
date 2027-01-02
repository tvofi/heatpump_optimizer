"""The Savings row of a house planned anew every hour, each plan's first hour booked, as the cycle does it.

Run from the repository's root: PYTHONPATH=tests/hastub python3 hourly_plans.py SCENARIO ARM DAYS LEAD CAP FEE
ARM: plan (its own prices) or flat (one price all day).  LEAD: first days not counted.  FEE: SEK/kWh on top.
CAP: open windows, the measured room and floor never above it at the start of an hour (0: the house follows the model).
Prints the kWh per day, the row's parts, and the heat the house itself held at the end beside the start.
"""
import logging, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import fields, replace
from datetime import datetime, timedelta, timezone
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import ledger as L, optimizer as O, thermal_model as T

NAME, ARM, DAYS, LEAD, CAP, FEE = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
T0, LATER = datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 2, 2, tzinfo=timezone.utc)
ENDS = {"room_temperature": "room_temp_trajectory", "slab_temperature": "slab_temp_trajectory", "upper_slab_temperature": "upper_slab_temp_trajectory",
        "upper_floor_temperature": "upper_temp_trajectory", "lower_floor_temperature": "lower_temp_trajectory",
        "buffer_tank_temperature": "buffer_temp_trajectory", "dhw_temperature": "dhw_temp_trajectory", "wood_tank_temperature": "wood_temp_trajectory"}
AIR = ("room_temperature", "slab_temperature", "upper_slab_temperature", "upper_floor_temperature", "lower_floor_temperature")
C, orig = O.HeatPumpOptimizer, O.HeatPumpOptimizer.optimize


def after(state, r, j):
    return replace(state, **{k: float(getattr(r, v)[j]) for k, v in ENDS.items() if len(getattr(r, v)) and hasattr(state, k)})


def turned(f, k, day):
    """The forecast k steps later, the same day over and over."""
    kw = {}
    for x in fields(f):
        v = getattr(f, x.name)
        if isinstance(v, (np.ndarray, list)) and len(v) >= day:
            a = np.asarray(v)
            whole = len(a) // day * day
            kw[x.name] = np.concatenate([np.roll(a[:whole], -k, axis=0), a[whole:]])
    return replace(f, **kw)


def loop(self, *, inputs):
    f, dt, p = inputs.forecast, self.config.dt_hours, self.model.params
    day, hour = round(24 / dt), max(1, round(1 / dt))
    if ARM in ("flat",):
        f = replace(f, prices=np.full(len(f.prices), float(np.mean(f.prices))))
    led, cur, n = L.MonthlyLedger(), inputs, DAYS - LEAD
    s = dict.fromkeys(("thermostat", "room", "water", "heat", "comfort"), 0.0)
    rooms, held = [], None
    for d in range(DAYS):
        for k in range(0, day, hour):
            g = turned(f, k, day)
            cur = replace(cur, forecast=g, start_time=inputs.start_time + timedelta(days=d, hours=k * dt))
            r = orig(self, inputs=cur)
            if d >= LEAD and held is None:
                held = self._stored_thermal_energy(cur.state)
            for i, step in enumerate(r.settlement_schedule[:hour] if d >= LEAD else ()):
                room, water = float(r.power_schedule[i]), float(r.dhw_power_schedule[i]) if len(r.dhw_power_schedule) else 0.0
                cop = self.model.compute_cop(float(g.outdoor_temps[i]))
                for key, kw in (("thermostat", step["baseline_kw"]), ("room", room), ("water", water), ("comfort", step["comfort_kw"]),
                                ("heat", float(T.heat_per_cop_kw(p, room, cop)) * cop)):
                    s[key] += kw * dt / n
                price = float(g.prices[i])
                led.observe_spot_and_settle_savings(
                    T0 + timedelta(days=d - LEAD, hours=(k + i) * dt), price,
                    {**step, "power": room + water, "paid_pieces": ((dt, price + FEE, None),), "pv_export_price": 0.0, "grid_fee": FEE}, (room + water) * dt, dt)
                rooms.append(float(r.room_temp_trajectory[i]))
            st = after(cur.state, r, hour)
            if CAP:
                st = replace(st, **{a: min(getattr(st, a), CAP) for a in AIR if getattr(st, a, None) is not None})
            cur = replace(cur, state=st)
    row, base, act = L.build_savings_row(led, "2026-01", LATER), led.line("2026-01", "savings_baseline"), led.line("2026-01", "savings_actual")
    spared = (base["kwh"] - act["kwh"]) * base["sek"] / base["kwh"] if base["kwh"] else 0.0
    own = self._stored_thermal_energy(cur.state) - held
    print(f"{NAME} {ARM} cap {CAP:g} fee {FEE:g}, {n} days: kWh a day " + ", ".join(f"{k} {v:.2f}" for k, v in s.items()) + f"; room {min(rooms):.1f} to {max(rooms):.1f}")
    print(f"   heat booked as kept in the house {led.line('2026-01', 'savings_stored')['kwh']:.1f} kWh, kept by the house itself {own:.1f} kWh; kWh not bought, in money {spared:.2f}")
    print("   row: " + ", ".join(f"{k} {row[k]:.2f}" for k in ("actual_sek", "savings_sek", "cheaper_hours_sek", "less_energy_sek", "cooler_rooms_sek", "comfort_sek", "stored_heat_sek") if row.get(k) is not None), flush=True)
    return r


C.optimize = loop
try:
    G.capture(NAME, G.SCENARIOS[NAME])
except (SystemExit, Exception) as err:
    print("note", repr(err)[:120])
