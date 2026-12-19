#!/usr/bin/env python3
"""D12 k3-C: a short boost (15 min, the shortest `set_boost` length) across plants.

Metric: bad_cells = cells (plant x channel) failing the D12 "usable" bar on a
  15-minute boost driven through `boost.set_channel` and real
  `_async_update_data` cycles at a 30-minute cadence: a cycle raised; the
  boost cycle's published action (`data["current_action"]`) names a hot-water
  duty (dhw_power > 0, boost_dhw, mode hot_water) on a plant without DHW; the
  boost is still on the action one cycle after its end; or no plan is
  published after it.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_C_short_boost.py [--perturb]
Expected (baseline): RESULT bad_cells=0 (a non-finding); --perturb -> >= 1.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container (shared box).
Count key: the action dict `HeatPumpOptimizerCoordinator._async_update_data`
  returns under `current_action`, and `FakeServices.async_call` records.
Perturbation: `--perturb` swaps `heatpump_optimizer.boost.has_hot_water` for
  `lambda c: True` (the #1527 guard removed): the DHW-absent cells must fail.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, "dev/audit/rounds/round12/D12")
sys.path.insert(0, "tests")
import k3_cycle as k  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import boost  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

cm = k.cm
T0 = k.FROZEN_NOW
SC = golden.coordinator_scenarios()
PLANTS = {
    "minimal_no_actuator": (dict(SC["coord_minimal"]), {}),
    "minimal_switch": (dict(SC["coord_minimal"], heat_pump_switch_entity="switch.hp"), {"switch.hp": "on"}),
    "dhw_no_switch": (dict(SC["coord_dhw"]), {}),
    "dhw_switch": (dict(SC["coord_dhw"], heat_pump_switch_entity="switch.hp"), {"switch.hp": "on"}),
    "all_features": (dict(SC["coord_all_features"]), {}),
}


def _dhw_on(a):
    return bool((a.get("dhw_power") or 0) > 0 or a.get("boost_dhw") or a.get("mode") == "hot_water")


def run(plant, channel):
    cfg, states = PLANTS[plant]
    saved = cm._run_in_process
    cm._run_in_process = k._inline_run
    dt_util.freeze(T0)
    out = {"err": None, "acts": [], "plans": [], "calls": 0}
    try:
        hass, coord = k.build(cfg, states)
        has_dhw = bool(coord.thermal_params.dhw_enabled)

        async def go():
            await asyncio.gather(*getattr(hass, "_tasks", []))
            for i in range(3):
                t = T0 + timedelta(minutes=30 * i)
                dt_util.freeze(t)
                if i == 1:
                    await boost.set_channel(coord, channel, True, refresh=False, duration=timedelta(minutes=15))
                d = await coord._async_update_data()
                out["acts"].append(dict((d or {}).get("current_action") or {}))
                out["plans"].append(k.plan_published(d))
            await asyncio.gather(*getattr(hass, "_tasks", []))
        asyncio.run(go())
        out["calls"] = len(hass.services.calls)
    except Exception as e:  # noqa: BLE001
        out["err"] = f"{type(e).__name__}: {e}"
        out["tb"] = traceback.format_exc()
        has_dhw = None
    finally:
        dt_util.freeze(None)
        cm._run_in_process = saved
    bad = []
    if out["err"]:
        bad.append("raised")
    else:
        boosted, after = out["acts"][1], out["acts"][2]
        if not has_dhw and _dhw_on(boosted):
            bad.append("invented_dhw")
        if boosted.get("boost_" + channel) is not True and (channel == "space" or has_dhw):
            bad.append("boost_not_applied")
        if after.get("boost_space") or after.get("boost_dhw") or after.get("mode") == "boost":
            bad.append("boost_outlived")
        if not out["plans"][2]:
            bad.append("no_plan_after")
    return bad, out


if __name__ == "__main__":
    t0, c0 = time.time(), time.process_time()
    if "--perturb" in sys.argv:
        boost.has_hot_water = lambda c: True
        print("PERTURBED: boost.has_hot_water -> True")
    nbad = 0
    for plant in PLANTS:
        for channel in ("space", "dhw"):
            bad, out = run(plant, channel)
            nbad += bool(bad)
            a1 = out["acts"][1] if len(out["acts"]) > 1 else {}
            a2 = out["acts"][2] if len(out["acts"]) > 2 else {}
            print(f"{plant}/{channel}: bad={bad} err={out['err']} boost_cycle(mode={a1.get('mode')}, "
                  f"dhw_power={a1.get('dhw_power')}, boost_dhw={a1.get('boost_dhw')}, boost_space={a1.get('boost_space')}) "
                  f"after(mode={a2.get('mode')}, boost_space={a2.get('boost_space')}, boost_dhw={a2.get('boost_dhw')}) "
                  f"plans={out['plans']} calls={out['calls']}")
            if out["err"]:
                print(out["tb"][-1500:])
    print(f"RESULT bad_cells={nbad} cells")
    k.footer(t0, c0)
