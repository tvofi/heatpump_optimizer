#!/usr/bin/env python3
"""R13-ONE-ENGINE-END: which house loss do zone groups learn, where the true level is 1?

The plant is the product's own model at 5-minute steps, each group's thermostat opening
under 20.6 degC and closing over 21.0. The learner sees it as the coordinator does: one
replay per half hour (zone_learning.replay_params on the calling's mean, slabs carried from
replay to replay), folded by fabric_learning.fold_house_heat_loss. 30 days, two groups.

RESULT level_<valve>_<emitters>_<conductance>: the learned level at the end; 1 is the truth.
"nameplate" houses have learned nothing of their emitters, "first" ones run on the first figure
their loss gives. Without a valve the conductance does not enter: those rows are the null control.

Command:
  python3 dev/audit/harnesses/r13_group_level.py
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

DAYS, DT_H, SUB = 30, 0.5, 6
CASES = [(valve, kinds, first) for valve in ("none", "manual") for kinds in (("direct", "direct"), ("slab", "slab"), ("slab", "direct"))
         for first in ((False, True) if valve == "manual" else (False,))]


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def learned(case):
    valve, kinds, first = case
    root = repo_root(__file__)
    sys.path[:0] = [str(root / part) for part in ("tests/hastub", "tests", "custom_components")]
    import numpy as np
    from heatpump_optimizer import fabric_learning as fl, zone_groups as zg, zone_learning as zl
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    slab = {"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.5}
    p = ThermalParameters(
        mixing_valve_mode=valve, buffer_tank_volume=300.0, heat_loss_coefficient=0.18, internal_gains=0.3, mixing_valve_target=21.0,
        emitter_output=(("g0", 1.0), ("g1", 1.0)) if first else (), zone_groups=tuple(
            zg.ZoneGroupSpec(f"g{k}", f"g{k}", thermal_mass_kwh_per_k=3.0, **(slab if kind == "slab" else {})) for k, kind in enumerate(kinds)))
    house = ThermalState(room_temperature=20.5, zone_temperatures=(20.5,) * 2, zone_slab_temperatures=(22.0,) * 2, buffer_tank_temperature=32.0)
    carried, level, on = house, 1.0, np.ones(2, bool)
    for i in range(int(DAYS * 24 / DT_H)):
        outdoor = 6.0 * np.sin(2 * np.pi * i * DT_H / 24) + 5.0 * np.sin(2 * np.pi * i * DT_H / 170)
        asked, opening, called, drawn = 1.3 - 0.06 * outdoor + (0.8 if (i // 4) % 2 else -0.4), house, np.zeros(2), 0.0
        for _ in range(SUB):
            air = np.array(house.zone_temperatures)
            on = np.where(air < 20.6, True, np.where(air > 21.0, False, on))
            called += on / SUB
            plant = zl.replay_params(p, tuple(on.astype(float).tolist())) if on.any() else replace(p, emitter_open_part=0.0)
            rests = house.buffer_tank_temperature > 42.0 if valve != "none" else not on.any()
            power = 0.0 if rests else max(0.0, asked)
            drawn += power / SUB
            house = ThermalModel(plant).simulate_step(house, power, outdoor, dt_hours=DT_H / SUB)
        seen = replace(zl.replay_params(p, tuple(called.tolist())), house_heat_loss_scale=level)
        end = ThermalModel(seen).simulate_step(
            replace(opening, zone_slab_temperatures=carried.zone_slab_temperatures), drawn, outdoor, dt_hours=DT_H)
        residual = fl.learned_zone_temperature(house, seen) - fl.learned_zone_temperature(end, seen)
        if abs(residual) <= fl.HOUSE_LOSS_MAX_RESIDUAL and (got := fl.fold_house_heat_loss(
                level, seen, residual, fl.learned_zone_temperature(opening, seen, by_loss=True) - outdoor, DT_H)):
            level = float(np.clip(got[1], 0.3, 3.0))
        carried = end
    return f"RESULT level_{valve}_{'+'.join(kinds)}_{'first' if first else 'nameplate'}={level:.3f} ratio"


def main():
    with ProcessPoolExecutor(max_workers=4) as pool:
        print(*pool.map(learned, CASES), "RESULT thread_factor=1.0 ratio", sep="\n")


if __name__ == "__main__":
    main()
