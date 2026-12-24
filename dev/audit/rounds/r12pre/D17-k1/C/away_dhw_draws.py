"""D17-k1-C2: while away, the hot-water plan still charges the tank for the expected draws.

Metric (one line): planned hot-water electrical energy over the published
hot-water forecast, 0.25 h x sum of `data["dhw_plan"]["forecast"][*]["dhw_power"]`
kW, and the highest planned tank temperature `max(dhw_temp)`, after one real
`HeatPumpOptimizerCoordinator._async_update_data` cycle (in-process solve);
tank reading 40 C, `away_dhw_min_temperature` 20 C saved on the options
flow's Away page, anti-legionella cycle not due (last cycle 2 days ago).
Key of the count: the plan's own `dhw_power` and `dhw_temp` per step.

Oracle (docs, before reading code): docs/how-it-works.md "Away and holiday
mode": "a deep setback plus hot water held only at its away minimum (20 C
unless you change it), while the legionella cycle keeps its usual interval";
strings.json options.step.away data.away_dhw_min_temperature "Hot water
minimum while away". A tank at 40 C, above a 20 C away minimum, with the
legionella cycle days away, needs no charge while away.

Instrumented symbols: heatpump_optimizer.dhw_planner:DhwPlanner (its window
"ready" temperatures, built from heatpump_optimizer.thermal_model:
ThermalModel.dhw_draw_rates) through the coordinator's away setback
(heatpump_optimizer.away:solve_bands).

Perturbation: `--perturb` makes ThermalModel.dhw_draw_rates return zeros in
memory (the expected draws an empty house does not make); the away arm's
planned kWh must fall to ~0 and its max planned temperature to <= 40 C.
Null control: the same house at home (person `home`), where the windows and
draws must be charged for (kWh > 0) on the baseline reading.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/C/away_dhw_draws.py [--perturb]
Expected (baseline): RESULT away_dhw_kwh ~ 1.68 kWh (> 0.5); RESULT away_dhw_max_temp ~ 47 C;
                     RESULT home_dhw_kwh > away_dhw_kwh. --perturb: away_dhw_kwh ~ 0.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64 shared box.
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import itertools  # noqa: E402
from contextlib import nullcontext  # noqa: E402

import numpy as np  # noqa: E402

from rig import (  # noqa: E402
    FakeState, _inline, asyncio, cmod, const, coordinator, datetime, freeze, mock,
    new_entry, new_hass, save, tail, timedelta, timezone,
)
from heatpump_optimizer.thermal_model import ThermalModel  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
_ids = itertools.count()


def cycle(presence: str) -> tuple[float, float, bool, list[str]]:
    freeze(NOW)
    hass = new_hass({"person.me": FakeState(presence),
                     "sensor.tank": FakeState("40", attributes={"unit_of_measurement": "°C"})})
    entry = new_entry(hass, data={const.CONF_DHW_TANK_VOLUME: 180.0,
                                  const.CONF_DHW_TEMP_ENTITY: "sensor.tank"},
                      entry_id=f"adw{next(_ids)}")
    res = save(hass, entry, "away", {const.CONF_AWAY_PRESENCE_ENTITY: "person.me",
                                    const.CONF_AWAY_DHW_MIN_TEMP: 20.0},
               after_save=const.AFTER_SAVE_CLOSE)
    assert res.get("type") == "create_entry", res
    coord = coordinator(hass, entry, NOW)
    coord._legionella.last_cycle = NOW - timedelta(days=2)
    with mock.patch.object(cmod, "_await_optimize", _inline):
        data = asyncio.run(coord._async_update_data())
    fc = (data.get("dhw_plan") or {}).get("forecast") or []
    kwh = 0.25 * sum(float(f.get("dhw_power") or 0.0) for f in fc)
    tmax = max((float(f.get("dhw_temp") or 0.0) for f in fc), default=0.0)
    reasons = sorted({f.get("reason") for f in fc if (f.get("dhw_power") or 0) > 0.05})
    return kwh, tmax, bool(data["away_active"]), reasons


def main() -> None:
    perturb = "--perturb" in sys.argv
    patch = (mock.patch.object(ThermalModel, "dhw_draw_rates",
                               lambda self, h: np.zeros(len(np.asarray(h)), dtype=float))
             if perturb else nullcontext())
    if perturb:
        print("PERTURBATION ThermalModel.dhw_draw_rates -> zeros")
    with patch:
        away = cycle("not_home")
    home = cycle("home")
    print(f"RESULT away_active={int(away[2])} bool")
    print(f"RESULT away_dhw_kwh={away[0]:.3f} kWh")
    print(f"RESULT away_dhw_max_temp={away[1]:.2f} C")
    print(f"RESULT away_charge_reasons={','.join(away[3]) or '-'}")
    print(f"RESULT home_dhw_kwh={home[0]:.3f} kWh")
    print(f"RESULT home_dhw_max_temp={home[1]:.2f} C")
    tail()


if __name__ == "__main__":
    main()
