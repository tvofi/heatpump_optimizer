"""eff_zone's harness on a plant that departs from the model.

    cd <tree> && PYTHONPATH=tests/hastub python3 <this file>
Env: ROWS (comma list), GATE=neighbour_unread|calling_unknown|separability puts that
one learning gate back on top of the tree's own held_back (for the heldback arm).

Metrics and instrumentation are eff_zone's; this file only hooks it: the plant step
(true emitter shares, solar gain, true coupling), the configured adjacency, and the
thermostats' hvac_action. g1..g3 below are eff_zone's g0..g2.
  emitter_off        true emitter shares 1.00/1.25/0.75, configured equal; calls differ
  emitter_off_pair   the same, g2 and g3 calling together
  solar_g2_pair      0.5 kW peak half-sine 08-16 into g2, unmodelled; g2+g3 together
  no_action_g3       g3's thermostat reports no hvac_action; g3 idle 2 days in 4
  coupled_drop       adjacency 0.3 kW/K configured and true, g2 thermometer unread half the time
  coupled_unconf_drop the same, but 0.3 true and 0.03 configured
  null_pair          g2+g3 together, no mismatch, all true ratios 1
"""
import math, os
from dataclasses import replace
from multiprocessing import get_context
from types import SimpleNamespace

import numpy as np

import eff_zone as e

ROWS = {
    "emitter_off": {"emitter": True}, "emitter_off_pair": {"emitter": True, "together": True},
    "solar_g2_pair": {"solar": True, "together": True}, "no_action_g3": {"mute": True, "away": True},
    "coupled_drop": {"configured_x": 10.0, "drop": True}, "coupled_unconf_drop": {"true_x": 10.0, "drop": True},
    "null_pair": {"together": True, "true": (1.0, 1.0, 1.0)},
}
e.ROWS.update(ROWS)
_step, _coordinator, _groups = e.step, e.coordinator, e.zone_groups
_held_back = e.zone_learning.held_back
ACTIVE = {}


def scaled(groups, factor):
    return tuple(replace(g, adjacency=tuple((peer, k * factor) for peer, k in g.adjacency)) for g in groups)


def step(params, state, power, out, calls, valve, dt, hour):
    truth = params.house_heat_loss_scale == e.LEVEL
    if truth and ACTIVE.get("emitter"):
        params = replace(params, zone_groups=tuple(
            replace(g, emitter_share=g.emitter_share * f) for g, f in zip(params.zone_groups, (1.0, 1.25, 0.75))))
    if truth and ACTIVE.get("true_x"):
        params = replace(params, zone_groups=scaled(params.zone_groups, ACTIVE["true_x"]))
    after = _step(params, state, power, out, calls, valve, dt, hour)
    if truth and ACTIVE.get("solar") and 8.0 <= hour < 16.0:
        air = list(after.zone_temperatures)
        air[1] += 0.5 * math.sin(math.pi * (hour - 8.0) / 8.0) * dt / params.zone_groups[1].thermal_mass_kwh_per_k
        after = replace(after, zone_temperatures=tuple(air))
    return after


def coordinator(row):
    coord = _coordinator(row)
    if row.get("mute"):
        cycle = coord._update_current_state

        async def muted():
            coord.hass.states.get("climate.r2").attributes.pop("hvac_action", None)
            await cycle()

        coord._update_current_state = muted
    return coord


def gated(gate):
    def held_back(params, calls, read, report):
        held = dict(_held_back(params, calls, read, report))
        groups = params.zone_groups
        joined = e.zone_learning.zone_arrays(groups).conductance > 0.0
        for i, group in enumerate(groups[1:], 1):
            own = group.group_id
            verdict = ({} if report is None else report["groups"]).get(own, {}).get("verdict", "short_history")
            if gate == "neighbour_unread" and any(not read[j] for j in np.flatnonzero(joined[i]).tolist()):
                held.setdefault(own, gate)
            elif gate == "calling_unknown" and None in calls:
                held.setdefault(own, gate)
            elif gate == "separability" and group.emitter_share and verdict != "separable":
                held.setdefault(own, gate)
        return held

    return held_back


def one(job):
    name, seed = job
    ACTIVE.clear()
    ACTIVE.update(ROWS[name])
    e.zone_groups = SimpleNamespace(
        ZoneGroupSpec=_groups.ZoneGroupSpec,
        serialize_zone_groups=lambda g: _groups.serialize_zone_groups(scaled(g, ROWS[name].get("configured_x", 1.0))))
    return e.one(job)


e.step, e.coordinator = step, coordinator
if os.environ.get("GATE"):
    e.zone_learning.held_back = gated(os.environ["GATE"])


def main():
    names = [n for n in os.environ.get("ROWS", ",".join(ROWS)).split(",") if n]
    jobs = [(n, s) for n in names for s in (1, 2, 3)]
    with get_context("fork").Pool(min(len(jobs), os.cpu_count() or 1)) as pool:
        results = pool.map(one, jobs, chunksize=1)
    for k, name in enumerate(names):
        runs = results[3 * k:3 * k + 3]
        v = np.array([r[0] for r in runs])
        mean, spread = v.mean(axis=0), np.ptp(v, axis=0)
        samples = "/".join(str(int(round(float(np.mean([r[2][i] for r in runs]))))) for i in range(3))
        print(f"RESULT {name} ratio_err={mean[0]:.3f} level_err={mean[1]:.3f} pred_rmse_k={mean[2]:.3f} "
              f"samples={samples} unlearned_rmse_k={runs[0][1][2]:.3f}")
        print(f"  SPREAD {name} ratio_err={spread[0]:.3f} level_err={spread[1]:.3f} pred_rmse_k={spread[2]:.3f} "
              f"ratios_seed1={tuple(round(x, 2) for x in runs[0][3])}")


if __name__ == "__main__":
    main()
