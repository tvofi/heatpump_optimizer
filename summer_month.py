"""A summer month of a house that buys no room heat, booked as the cycle books it and read as the Savings page reads it.

Run from the repository's root: PYTHONPATH=tests/hastub python3 summer_month.py [scenario] [days]
Every day starts from the state the last plan ended in.  Prints the kWh behind the row, then the row's parts.
"""
import logging, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
logging.disable(logging.CRITICAL)
import golden as G
from heatpump_optimizer import ledger as L, optimizer as O

T0, LATER = datetime(2026, 7, 1, tzinfo=timezone.utc), datetime(2026, 8, 2, tzinfo=timezone.utc)
NAME = sys.argv[1] if len(sys.argv) > 1 else "summer_dhw_only"
DAYS = int(sys.argv[2]) if len(sys.argv) > 2 else 30
ENDS = {"room_temperature": "room_temp_trajectory", "slab_temperature": "slab_temp_trajectory", "buffer_tank_temperature": "buffer_temp_trajectory",
        "dhw_temperature": "dhw_temp_trajectory", "upper_floor_temperature": "upper_temp_trajectory", "lower_floor_temperature": "lower_temp_trajectory",
        "upper_slab_temperature": "upper_slab_temp_trajectory"}
C, orig = O.HeatPumpOptimizer, O.HeatPumpOptimizer.optimize


def month(self, *, inputs):
    f, led = inputs.forecast, L.MonthlyLedger()
    price, dt, room, water = np.asarray(f.prices, float), self.config.dt_hours, 0.0, 0.0
    for day in range(DAYS):
        r = orig(self, inputs=inputs)
        for i, step in enumerate(r.settlement_schedule[:round(24 / dt)]):
            s, h = float(r.power_schedule[i]), float(r.dhw_power_schedule[i]) if len(r.dhw_power_schedule) else 0.0
            room, water = room + s * dt, water + h * dt
            led.observe_spot_and_settle_savings(
                T0 + timedelta(days=day, hours=i * dt), float(price[i]),
                {**step, "power": s + h, "paid_pieces": ((dt, float(price[i]), None),), "pv_export_price": 0.0, "grid_fee": 0.0}, (s + h) * dt, dt)
        inputs = replace(inputs, state=replace(inputs.state, **{
            k: float(getattr(r, v)[-1]) for k, v in ENDS.items() if len(getattr(r, v)) and hasattr(inputs.state, k)}))
    row, base, act = L.build_savings_row(led, "2026-07", LATER), led.line("2026-07", "savings_baseline"), led.line("2026-07", "savings_actual")
    spared = base["kwh"] - act["kwh"]
    print(f"{NAME}, {DAYS} days: room heat bought {room:.2f} kWh, hot water {water:.2f} kWh, the thermostat's {base['kwh']:.2f} kWh")
    print(f"kWh not bought {spared:.2f}, at the thermostat's mean price {spared * base['sek'] / base['kwh']:.2f}")
    print({k: row.get(k) for k in ("savings_sek", "cheaper_hours_sek", "less_energy_sek", "cooler_rooms_sek", "comfort_sek", "stored_heat_sek")})
    return r


C.optimize = month
try:
    G.capture(NAME, G.SCENARIOS[NAME])
except (SystemExit, Exception) as err:
    print("note", repr(err)[:120])
