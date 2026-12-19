"""D8 seat s1 (M2): a plan step's published reason under FLAT weather, learned heat-loss scale 1.0 vs 1.3.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/reason_flat_weather.py

Metric (one line): number of published "preheat_weather" ("Pre-heating before
colder weather") readings -- Space Heating Plan forecast rows, its merged slots'
``reason``, and the Plan Narrative state -- on a horizon whose outdoor
temperature, wind and precipitation are CONSTANT at every step (nothing turns
colder, windier or wetter), read through the real entities after two real
``_async_update_data`` cycles (cycle 1 light, cycle 2 a real solve).

Count key: the reason the production seam delivers on the entity
(``SpaceHeatingPlanSensor.extra_state_attributes['forecast'|'slots']``,
``PlanNarrativeSensor.native_value``), never an input label.
Instrumented symbols: ``optimizer:_weather_loss_factors`` and
``optimizer:classify_space_steps`` driven through
``coordinator:HeatPumpOptimizerCoordinator._async_update_data``.

Grid: cell (coord_minimal, coord_two_zone-like overlay) x learned
``house_heat_loss_scale`` {1.0, 1.3} (set through the coordinator's own
``_apply_house_heat_loss_scale`` after cycle 1) x constant wind {0, 2, 4, 6} m/s.

RESULT lines:
  scale_flat_preheat      preheat_weather readings at wind 0, scale 1.3 (the
                          brief's case: learned scale above 1.1, flat calm weather)
  scale_delta             readings(scale 1.3) - readings(scale 1.0), summed over the grid
  breeze_flat_preheat     preheat_weather readings at constant wind > 0 (flat,
                          steady breeze), any scale
  null_calm_scale1        readings at wind 0, scale 1.0 (null control, expected 0)
Expected at baseline 20d2f3a: scale_flat_preheat=0, scale_delta=0,
breeze_flat_preheat>0 (constant wind >= 4 m/s), null_calm_scale1=0.
Machine: shared audit box (counts are contention-immune).
Thread pin: OMP/OPENBLAS/MKL/NUMEXPR/VECLIB threads = 1.  Temp: private mkdtemp.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import logging  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from datetime import timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

os.environ.setdefault("HPO_STATE_DIR", tempfile.mkdtemp(prefix="d8s1-reason-"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
logging.disable(logging.WARNING)

import matrix as M  # noqa: E402  (real coordinator builder, cycle and entity setup)
from homeassistant.util import dt as dt_util  # noqa: E402

CELLS = {
    "minimal": {**M.coordinator_scenarios()["coord_minimal"], **M.BASE_IO},
    "two_zone": {**M.coordinator_scenarios()["coord_minimal"], **M.BASE_IO, **M.TWO_ZONE},
}
SCALES = (1.0, 1.3)
WINDS = (0.0, 2.0, 4.0, 6.0)
TEMP = -3.0


def flat_weather(wind: float) -> list[dict]:
    return [{"datetime": (M.START + timedelta(hours=h)).isoformat(), "temperature": TEMP,
             "wind_speed": wind, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]


def one(config: dict, scale: float, wind: float) -> dict:
    dt_util.freeze(M.START)
    hass, entry, coord = M.build(config)
    coord._weather_forecast = flat_weather(wind)
    asyncio.run(M.cycle(coord, solve=False))
    coord._apply_house_heat_loss_scale(scale)
    dt_util.freeze(M.START + timedelta(minutes=15))
    M.put(hass, M.SENSORS, M.START + timedelta(minutes=15))
    coord._weather_forecast = flat_weather(wind)
    asyncio.run(M.cycle(coord, solve=True))
    assert abs(coord._thermal_model.params.house_heat_loss_scale - scale) < 1e-9
    ents = {M.key_of(e): (p, e) for p, e in M.entities(hass, entry)}
    plan = ents["space_heating_plan"][1].extra_state_attributes
    narrative = ents["plan_narrative"][1].native_value
    rows = plan.get("forecast") or []
    outdoor = {r.get("outdoor") for r in rows}
    heating = [r for r in rows if (r.get("space_power") or 0) > 0.05]
    return {
        "rows_preheat": sum(r.get("reason") == "preheat_weather" for r in rows),
        "slots_preheat": sum(s.get("reason") == "preheat_weather" for s in plan.get("slots") or []),
        "narr_preheat": int(narrative == "preheat_weather"),
        "heating_rows": len(heating),
        "outdoor_values": sorted(x for x in outdoor if x is not None),
        "narrative": narrative,
    }


def main() -> None:
    t0, c0 = time.thread_time(), time.process_time()
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    res = {}
    try:
        for cell, cfg in CELLS.items():
            for scale in SCALES:
                for wind in WINDS:
                    r = one(cfg, scale, wind)
                    res[(cell, scale, wind)] = r
                    tot = r["rows_preheat"] + r["slots_preheat"] + r["narr_preheat"]
                    print(f"  cell={cell} scale={scale} wind={wind} preheat_readings={tot} "
                          f"(rows={r['rows_preheat']}/{r['heating_rows']} heating, slots={r['slots_preheat']}, "
                          f"narrative={r['narrative']}) outdoor_distinct={len(r['outdoor_values'])}")
    finally:
        dt_util.freeze(None)

    def tot(k):
        r = res[k]
        return r["rows_preheat"] + r["slots_preheat"] + r["narr_preheat"]

    scale_flat = sum(tot((c, 1.3, 0.0)) for c in CELLS)
    null = sum(tot((c, 1.0, 0.0)) for c in CELLS)
    delta = sum(tot((c, 1.3, w)) - tot((c, 1.0, w)) for c in CELLS for w in WINDS)
    breeze_cells = {k: tot(k) for k in res if k[2] > 0}
    breeze = sum(breeze_cells.values())
    vals = sorted(breeze_cells.values())
    print(f"RESULT cells={len(res)}")
    print(f"RESULT scale_flat_preheat={scale_flat}")
    print(f"RESULT scale_delta={delta}")
    print(f"RESULT breeze_flat_preheat={breeze}")
    print(f"RESULT breeze_cells={len(vals)} breeze_range={vals[0]}..{vals[-1]} "
          f"breeze_drop_max={breeze - vals[-1]}")
    per_wind = defaultdict(int)
    for k, v in breeze_cells.items():
        per_wind[k[2]] += v
    print("RESULT breeze_by_wind=" + ",".join(f"{w}:{per_wind[w]}" for w in sorted(per_wind)))
    print(f"RESULT null_calm_scale1={null}")
    wall, cpu = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={cpu / max(wall, 1e-9):.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
