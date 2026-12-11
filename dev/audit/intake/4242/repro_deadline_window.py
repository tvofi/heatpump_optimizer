#!/usr/bin/env python3
"""#4242: is a "hot water by 10:40" deadline expressible today as a short window?

    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/intake/4242/repro_deadline_window.py

One full ``HeatPumpOptimizer.optimize`` from 06:00 on a Friday, the reporter's
hot-water settings (charge limit 55, minimum 45, idle minimum 40, 250 l/day,
the default 200 l tank at 32 degC), and a price curve whose cheapest block opens five minutes after
the shower. Three arms, one solve each:

  morning   windows ``07:00-09:00``: the reporter's Friday before the workaround;
  deadline  the morning window plus ``HH:40-HH:55``: the deadline typed as a window;
  aligned   the morning window plus ``HH:30-HH:45``: that window started on the
            15-minute boundary at or before the shower;
  wide      ``06:00`` to the hour after the shower: the reporter's widened workaround.

Run twice: a shower at 10:40 (the reporter's; printed, not judged: the plan
coasts the tank from the morning window to 45.0 degC there on its own) and
at 13:40 (judged). Per arm: the planned tank at HH:30 and HH:45, the last
charge step before the shower, the first after it, the charge steps, the
hot-water kWh and cost. VERDICT ``deadline_expressible=yes`` when at 13:40 the
aligned arm reads >= 45 degC at the shower and the morning arm does not;
``offgrid_window_binds_late=yes`` when the deadline arm reads under 45 degC at
the shower and at or over it at HH:45: a window opening between boundaries
binds at the next one. The shower's reading is the lower of HH:30 and HH:45.

Perturbation: ``--no-window`` drops the added window from the deadline and
aligned arms, which then read as the morning arm: VERDICT ``no``, exit 1.
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

import numpy as np

from profiles import solve_inputs  # tests/profiles.py

from heatpump_optimizer.dhw_schedule import parse_windows
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

START = datetime(2026, 12, 4, 6, 0, tzinfo=timezone.utc)  # a Friday
N = 96
DT_H = 0.25
# The trajectory has N+1 boundary entries; boundary k is 06:00 + k*15 min.
# A shower at HH:40 lies inside the step HH:30-HH:45; the tank at those two
# boundaries brackets it, and the lower one is what the shower gets.


def prices(shower: float) -> np.ndarray:
    hours = 6.0 + DT_H * np.arange(N)
    p = 1.2 + 0.4 * np.cos(2 * np.pi * (hours % 24 - 3.0) / 24.0)  # dear mornings and evenings
    p[(hours >= shower + 5 / 60) & (hours < shower + 50 / 60)] = 0.35  # cheap from 5 min after the shower
    return p


def solve(spec: str, shower: float) -> tuple[dict, list[float], list[float]]:
    shower_step = int(round((shower - 10 / 60 - 6.0) / DT_H))
    params = ThermalParameters()
    params.mixing_valve_mode = "none"
    params.min_electrical_power, params.max_electrical_power = 1.0, 4.0
    params.dhw_enabled = True
    params.dhw_schedule_enabled = True
    params.dhw_windows = parse_windows(spec)
    params.dhw_setpoint, params.dhw_min_temp, params.dhw_idle_min_temp = 55.0, 45.0, 40.0
    params.dhw_daily_consumption = 250.0  # the reporter's 250 l/day
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig())
    hours = 6.0 + DT_H * np.arange(N)
    outdoor = 3.0 + 3.0 * np.sin(2 * np.pi * (hours % 24 - 9.0) / 24.0)
    res = opt.optimize(inputs=solve_inputs(
        initial_state=ThermalState(
            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
            slab_temperature=21.5, outdoor_temperature=float(outdoor[0]),
            dhw_temperature=32.0, dhw_hours_since_legionella=20.0),
        prices=prices(shower), outdoor_temps=outdoor, start_time=START))
    sched = list(res.dhw_power_schedule)
    temps = list(res.dhw_temp_trajectory)
    on = [i for i, p in enumerate(sched) if p > 0.05]
    before = [i for i in on if i < shower_step]
    after = [i for i in on if i >= shower_step]

    def at(i):
        return (START + timedelta(minutes=15 * i)).strftime("%H:%M")

    row = {
        "tank_h30": round(temps[shower_step], 1),
        "tank_h45": round(temps[shower_step + 1], 1),
        "last_charge_before": at(before[-1]) if before else "none",
        "first_charge_after": at(after[0]) if after else "none",
        "charge_steps": len(on),
        "dhw_kwh": round(sum(sched) * DT_H, 2),
        "dhw_cost": round(float(res.dhw_heating_cost), 3),
    }
    return row, sched, temps


def run(hour: int, perturb: bool) -> dict:
    shower = hour + 40 / 60
    arms = {
        "morning": "07:00-09:00",
        "deadline": "07:00-09:00" if perturb else f"07:00-09:00, {hour:02d}:40-{hour:02d}:55",
        "aligned": "07:00-09:00" if perturb else f"07:00-09:00, {hour:02d}:30-{hour:02d}:45",
        "wide": f"06:00-{hour + 1:02d}:00",
    }
    out = {}
    for name, spec in arms.items():
        row, _, _ = solve(spec, shower)
        out[name] = row
        print(f"RESULT shower={hour:02d}:40 arm={name} windows={spec.replace(' ', '')!s} "
              + " ".join(f"{k}={v}" for k, v in row.items()))
    return out


def at_shower(r: dict) -> float:
    return min(r["tank_h30"], r["tank_h45"])


def main(argv: list[str]) -> int:
    perturb = "--no-window" in argv
    run(10, perturb)  # the reporter's time: reported, not judged (the tank coasts to it)
    out = run(13, perturb)  # the judged arm: far enough from the window that the tank does not coast to 45
    yes = at_shower(out["aligned"]) >= 45.0 - 0.05 and at_shower(out["morning"]) < 45.0 - 0.05
    late = at_shower(out["deadline"]) < 45.0 - 0.05 <= out["deadline"]["tank_h45"]
    print(f"VERDICT deadline_expressible={'yes' if yes else 'no'} offgrid_window_binds_late={'yes' if late else 'no'} "
          f"shower=13:40 morning={at_shower(out['morning'])} deadline_1340={at_shower(out['deadline'])} "
          f"aligned_1330={at_shower(out['aligned'])}")
    return 0 if yes else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
