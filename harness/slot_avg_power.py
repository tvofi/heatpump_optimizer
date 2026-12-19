"""D8 seat s1 (M2): merged plan slots' ``avg_power_kw`` on a non-modulating (on/off) pump with a minimum power.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/slot_avg_power.py

Metric (one line): per published merged slot of the Space and DHW Heating Plan
sensors (``slots``), whether ``avg_power_kw`` equals the energy-weighted mean of
its own steps' channel draw (the same entity's ``forecast`` rows), and -- on an
``compressor_modulation: on_off`` pump -- whether the pump's real draw in the
slot, ``avg_power_kw + shared_kwh / duration_hours`` (own channel plus the
other channel's time-shared energy, i.e. space + DHW), lies in [p_min, p_max],
with a channel average under p_min only where ``shared_kwh`` labels the share.

Count key: the slot dicts the production entities deliver
(``SpaceHeatingPlanSensor`` / ``DHWHeatingPlanSensor``
``extra_state_attributes['slots']``) against the same entities' ``forecast``
rows; never a config label. Instrumented symbols: ``plan_slots:plan_slots`` and
``coordinator:HeatPumpOptimizerCoordinator._build_plan_views`` driven through two
real ``_async_update_data`` cycles (light, then a real solve on changed inputs).

Grid: compressor_modulation {on_off, modulating (null control)} x
heat_pump_min_power {0.8, 1.5, 2.0} kW (max 3.0) x cell {minimal, dhw, two_zone,
valve_storage, coil, tuya_dhw_only} = 36 cells.

RESULT lines (each counted per arm, ``<class>_<arm>``):
  slots                  merged slots read
  avg_not_step_mean      |avg_power_kw - mean of the slot's forecast channel draw| > 0.02 kW
  below_min_unlabelled   avg_power_kw < p_min - 0.01 with no shared_kwh
  real_draw_out_of_range (avg_power_kw + shared_kwh/duration) outside [p_min-0.01, p_max+0.01]
  step_total_below_min   forecast steps whose space+DHW total is in (0.05, p_min-0.01)
  below_min_shared       avg_power_kw < p_min - 0.01 WITH shared_kwh (informational: a
                         time-share, labelled)
Expected at baseline 20d2f3a on the on_off arm: avg_not_step_mean=0,
below_min_unlabelled=0, real_draw_out_of_range=0, step_total_below_min=0.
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

os.environ.setdefault("HPO_STATE_DIR", tempfile.mkdtemp(prefix="d8s1-slots-"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
logging.disable(logging.WARNING)

import matrix as M  # noqa: E402  (real coordinator builder, cycle and entity setup)
from homeassistant.util import dt as dt_util  # noqa: E402

P_MAX = 3.0
P_MINS = (0.8, 1.5, 2.0)
ARMS = ("on_off", "modulating")
BASE = {**M.coordinator_scenarios()["coord_minimal"], **M.BASE_IO}
CELLS = {
    "minimal": {},
    "dhw": M.FEATURES["dhw"],
    "two_zone": M.FEATURES["two_zone"],
    "valve_storage": M.FEATURES["valve_storage"],
    "coil": M.FEATURES["coil"],
    "tuya_dhw_only": M.FEATURES["tuya_dhw_only"],
}
CHANNELS = (("space_heating_plan", "space_power", "dhw_heating_plan", "dhw_power"),
            ("dhw_heating_plan", "dhw_power", "space_heating_plan", "space_power"))


def one(config: dict) -> dict:
    dt_util.freeze(M.START)
    hass, entry, coord = M.build(config)
    asyncio.run(M.cycle(coord, solve=False))
    dt_util.freeze(M.START + timedelta(minutes=15))
    M.put(hass, M.SENSORS2, M.START + timedelta(minutes=15))
    coord._prices = M._prices(3)
    coord._weather_forecast = M._weather(4.0)
    asyncio.run(M.cycle(coord, solve=True))
    ents = {M.key_of(e): e for _p, e in M.entities(hass, entry)}
    out = {}
    for key in ("space_heating_plan", "dhw_heating_plan"):
        e = ents.get(key)
        out[key] = e.extra_state_attributes if e is not None else {}
    out["p_min"] = coord._thermal_model.params.min_electrical_power
    return out


def audit(arm: str, cell: str, p_min: float, plans: dict, viol: dict, rows_out: list) -> None:
    for key, pk, okey, opk in CHANNELS:
        plan = plans.get(key) or {}
        fc = plan.get("forecast") or []
        idx = {r.get("t"): i for i, r in enumerate(fc)}
        own = [float(r.get(pk) or 0.0) for r in fc]
        ofc = (plans.get(okey) or {}).get("forecast") or []
        other = [float(r.get(opk) or 0.0) for r in ofc] + [0.0] * max(0, len(fc) - len(ofc))
        if key == "space_heating_plan":
            for i in range(len(own)):
                tot = own[i] + other[i]
                if 0.05 < tot < p_min - 0.01:
                    viol[f"step_total_below_min_{arm}"] += 1
                    rows_out.append(f"{arm}\t{cell}\tpmin={p_min}\tstep {fc[i].get('t')} total={tot:.2f}")
        for s in plan.get("slots") or []:
            viol[f"slots_{arm}"] += 1
            a = idx.get(s["start"])
            b = idx.get(s["end"], len(fc))
            span = own[a:b] if a is not None else []
            mean = sum(span) / len(span) if span else float("nan")
            avg = float(s["avg_power_kw"])
            dur = float(s["duration_hours"]) or 1e-9
            shared = float(s.get("shared_kwh", 0.0))
            real = avg + shared / dur
            tag = f"{arm}\t{cell}\tpmin={p_min}\t{key}\t{s['start']}..{s['end']}\tavg={avg}\tshared={shared}\treal={real:.2f}"
            if not span or abs(avg - mean) > 0.02:
                viol[f"avg_not_step_mean_{arm}"] += 1
                rows_out.append(f"avg_not_step_mean\t{tag}\tstep_mean={mean:.3f}")
            if avg < p_min - 0.01:
                if shared > 0:
                    viol[f"below_min_shared_{arm}"] += 1
                else:
                    viol[f"below_min_unlabelled_{arm}"] += 1
                    rows_out.append(f"below_min_unlabelled\t{tag}")
            if not (p_min - 0.01 <= real <= P_MAX + 0.01):
                viol[f"real_draw_out_of_range_{arm}"] += 1
                rows_out.append(f"real_draw_out_of_range\t{tag}")


def main() -> None:
    t0, c0 = time.thread_time(), time.process_time()
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    viol: dict = defaultdict(int)
    rows: list = []
    per_cell: dict = {}
    try:
        for arm in ARMS:
            for p_min in P_MINS:
                for cell, overlay in CELLS.items():
                    cfg = {**BASE, **overlay, "compressor_modulation": arm,
                           "heat_pump_min_power": p_min, "heat_pump_max_power": P_MAX}
                    plans = one(cfg)
                    assert abs(plans["p_min"] - p_min) < 1e-9, plans["p_min"]
                    before = dict(viol)
                    audit(arm, cell, p_min, plans, viol, rows)
                    per_cell[(arm, cell, p_min)] = sum(
                        viol[k] - before.get(k, 0) for k in viol
                        if k.startswith(("below_min_unlabelled", "real_draw_out", "avg_not_step", "step_total")))
    finally:
        dt_util.freeze(None)
    print(f"RESULT cells={len(per_cell)}")
    for arm in ARMS:
        for cls in ("slots", "avg_not_step_mean", "below_min_unlabelled", "real_draw_out_of_range",
                    "step_total_below_min", "below_min_shared"):
            print(f"RESULT {cls}_{arm}={viol[f'{cls}_{arm}']}")
        vals = sorted(v for k, v in per_cell.items() if k[0] == arm)
        print(f"RESULT per_cell_violations_{arm}_range={vals[0]}..{vals[-1]} "
              f"drop_max={sum(vals) - vals[-1]}")
    for r in rows:
        print("  " + r)
    wall, cpu = time.thread_time() - t0, time.process_time() - c0
    print(f"RESULT thread_factor={cpu / max(wall, 1e-9):.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
