#!/usr/bin/env python3
"""Whether the walk a plan is scored by and the walk it is published with say the same of one house.

  python3 walks_agree.py SECONDS SEED        from the root of a tree that holds the group's harness

For random houses and random plans (space heat and hot water in the same or in other steps, several schedules at once):
  rooms, buffer   the objective's batch walk (`_with_dhw_power` and `simulate_trajectory_batch`) against the published joint walk
  alone           a schedule's row in company against the same schedule walked alone, to the bit
ZONE_GROUPS=1 gives every house two to four zone groups (slab past the valve, radiators, one without an emitter) in place of its floors.
"""
import inspect
import os
import random
import sys
import time
from dataclasses import replace

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import r13_hot_water_step as hs  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402

NEW, READS = hasattr(om, "_tank_under"), "state" in inspect.signature(om._with_dhw_power).parameters


def grouped(params, k):
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    slab = dict(emitter_kind="slab", slab_mass_kwh_per_k=4.0, slab_transfer_kw_per_k=0.5, bypasses_valve=True)
    kinds = (slab, {}, dict(emitter_share=0.0), dict(emitter_share=0.5))
    return replace(params, two_zone_enabled=False, zone_groups=tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0, **kinds[i]) for i in range(k)))


def carried(model, state, weather, dhw, space, hours, dt):
    if READS:
        return om._with_dhw_power(weather, dhw, model, state, hours, dt, space)
    if NEW:
        return om._with_dhw_power(weather, dhw, model, om._tank_under(model, state, dhw.size, dt, hours), dt, space)
    return om._with_dhw_power(weather, dhw, model, space_power_kw=space)


def main():
    seconds, seed = float(sys.argv[1]), int(sys.argv[2])
    rng, gen, began = random.Random(seed), np.random.default_rng(seed), time.time()
    worst, apart, n, by = {}, 0, 0, {}
    while time.time() - began < seconds:
        pick = rng.choice
        store = pick(("uniform", "uniform", "uniform", "layered", "tank_in_tank", "own"))
        h = hs.house(store, rng.random() < 0.5, pick((150.0, 200.0, 300.0)), pick((0.1, 0.15, 0.22)), pick((2.0, 3.0, 6.0)),
                     pick((None, None, 45.0, 55.0, 60.0)), pick((-12.0, -2.0, 4.0, 12.0)), since_h=24.0, derate=pick((0.0, 0.0, 0.2, 0.35)))
        opt, state, _price, outdoor = hs.built(h, rng.randrange(1, 40))
        opt.model.params = replace(opt.model.params, dhw_charge_below=pick((0.3, 0.7, 0.95)) if store == "uniform" else opt.model.params.dhw_charge_below)
        if os.environ.get("ZONE_GROUPS"):
            opt.model.params = grouped(opt.model.params, rng.randrange(2, 5))
        p = opt.model.params
        state = replace(state, dhw_temperature=pick((20.0, 38.0, 44.0, 50.0, 58.0)))
        hum = None if rng.random() < 0.5 else gen.uniform(40.0, 99.0, hs.N)
        weather = WeatherSeries(outdoor_temps=outdoor, humidity=hum)
        hours = np.arange(hs.N) * hs.DT % 24
        both = pick((True, False))
        dhw = np.where(gen.random(hs.N) < pick((0.1, 0.3)), gen.uniform(0.1, p.max_electrical_power, hs.N), 0.0)
        space = np.where(gen.random((5, hs.N)) < 0.5, gen.uniform(0.2, p.max_electrical_power, (5, hs.N)), 0.0)
        space = np.minimum(space, p.max_electrical_power - dhw) if both else np.where(dhw > 0, 0.0, space)
        run = opt.model.simulate_trajectory_batch(
            state, space, carried(opt.model, state, weather, dhw, space, hours, hs.DT), dt_hours=hs.DT, step_hours=hours)
        for k in range(len(space)):
            joint = opt.model.simulate_trajectory_with_dhw(state, space[k], dhw, weather, step_hours=hours, dt_hours=hs.DT)
            for name, at in (("room", 0), ("upper", 2), ("lower", 3), ("buffer", 5)):
                mine, theirs = (np.asarray(run[name])[k] if name in run and np.ndim(run[name]) > 1 else None), np.asarray(joint[at])
                gap = float(np.max(np.abs(mine - theirs))) if mine is not None and theirs.shape == mine.shape else 0.0
                key = (store, name, bool(h["derate"]), h["outlet"] is not None)
                if gap > worst.get(key, (-1.0,))[0]:
                    worst[key] = (gap, h, k)
            one = opt.model.simulate_trajectory_batch(
                state, space[k:k + 1], carried(opt.model, state, weather, dhw, space[k:k + 1], hours, hs.DT), dt_hours=hs.DT, step_hours=hours)
            if any(not np.array_equal(np.asarray(one[t])[0], np.asarray(run[t])[k]) for t in run if np.ndim(run[t]) and len(run[t]) == len(space)):
                apart += 1
                by[(store, bool(h["derate"]), h["outlet"])] = by.get((store, bool(h["derate"]), h["outlet"]), 0) + 1
            n += 1
    print("keys", sorted(run))
    print(f"RESULT schedules={n} rows that differ alone and in company={apart} {by}")
    for key in sorted(worst):
        print(key, f"{worst[key][0]:.2e}")


if __name__ == "__main__":
    main()
