#!/usr/bin/env python3
"""D7.M4 harness: objective implied-order/parity + CoordinatorContext holder/mutability audit.

Metric definition:
  1) Max |objective(p) - objective_batch(p[None])[0]| across 7 topologies (currency).
  2) Reordering / second-call / interleaved-call drift (currency).
  3) CoordinatorContext holder visibility & old_ctx.publish clobber count after async_update_thermal_params.

Command (run from repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2-twin/m4_implied_order.py

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Expected value:
  upper_slab_scalar_vs_batch_diff_floor_rad=26.275325 currency (perturbed=0.000000)
  upper_slab_scalar_vs_batch_diff_floor_floor=26.275325 currency (perturbed=0.000000)
  second_call_max_drift=0.000000 currency
  reversed_order_max_drift=0.000000 currency
  old_ctx_publish_clobbered_params=1 flag (perturbed=0)
  old_model_sees_new_params=1 flag
  old_ctx_shares_mutable_defrost_and_tanks=2 count
Machine: Linux x86_64 container (shared container).
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import asyncio
import resource
import sys
import time
from dataclasses import replace
from datetime import datetime, timezone
from unittest import mock

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "custom_components")

from tests.harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer.const import CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY  # noqa: E402
from heatpump_optimizer.coordinator import CoordinatorContext, HeatPumpOptimizerCoordinator, _publish_params  # noqa: E402
from heatpump_optimizer.optimizer import ForecastSeries, HeatPumpOptimizer, OptimizationConfig, SolveInputs  # noqa: E402
from heatpump_optimizer.presets import (  # noqa: E402
    BuildingPreset,
    EMITTER_FLOOR,
    EMITTER_RADIATORS,
    ERA_1980_2005,
    STRUCTURE_CONCRETE_SLAB,
    derive,
)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402


def _thread_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    dp = time.process_time() - t_proc0
    dt = time.thread_time() - t_thr0
    tf = dp / dt if dt > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    return tf, load1, swapins


def _build_topo(name: str) -> tuple[ThermalParameters, ThermalState]:
    if name == "single_zone_radiators":
        bp = BuildingPreset(structure=STRUCTURE_CONCRETE_SLAB, era=ERA_1980_2005, heated_area_m2=150, lower_emitter=EMITTER_RADIATORS, two_zone=False)
        d = derive(bp)
        p = ThermalParameters.from_config({**d, "lower_floor_emitter": EMITTER_RADIATORS, "heated_area_m2": 150.0})
        return p, ThermalState(room_temperature=21.0, outdoor_temperature=0.0)
    if name == "single_zone_floor":
        bp = BuildingPreset(structure=STRUCTURE_CONCRETE_SLAB, era=ERA_1980_2005, heated_area_m2=150, lower_emitter=EMITTER_FLOOR, two_zone=False)
        d = derive(bp)
        p = ThermalParameters.from_config({**d, "lower_floor_emitter": EMITTER_FLOOR, "heated_area_m2": 150.0})
        return p, ThermalState(room_temperature=21.0, slab_temperature=25.0, outdoor_temperature=0.0)
    if name == "single_zone_buffer_store":
        bp = BuildingPreset(structure=STRUCTURE_CONCRETE_SLAB, era=ERA_1980_2005, heated_area_m2=150, lower_emitter=EMITTER_FLOOR, two_zone=False)
        d = derive(bp)
        p = ThermalParameters.from_config({
            **d, "lower_floor_emitter": EMITTER_FLOOR, "heated_area_m2": 150.0,
            "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0,
        })
        return p, ThermalState(room_temperature=21.0, slab_temperature=25.0, buffer_tank_temperature=45.0, outdoor_temperature=0.0)
    ue, le = {
        "two_zone_rad_rad": (EMITTER_RADIATORS, EMITTER_RADIATORS),
        "two_zone_rad_floor": (EMITTER_RADIATORS, EMITTER_FLOOR),
        "two_zone_floor_rad": (EMITTER_FLOOR, EMITTER_RADIATORS),
        "two_zone_floor_floor": (EMITTER_FLOOR, EMITTER_FLOOR),
    }[name]
    bp = BuildingPreset(structure=STRUCTURE_CONCRETE_SLAB, era=ERA_1980_2005, heated_area_m2=150, upper_emitter=ue, lower_emitter=le, two_zone=True, upper_area_ratio=0.5)
    d = derive(bp)
    p = ThermalParameters.from_config({**d, "two_zone_enabled": True, "upper_floor_emitter": ue, "lower_floor_emitter": le, "heated_area_m2": 150.0})
    return p, ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0, slab_temperature=25.0, upper_slab_temperature=25.0, outdoor_temperature=0.0)


def probe_objectives() -> dict[str, float]:
    topos = (
        "single_zone_radiators",
        "single_zone_floor",
        "two_zone_rad_rad",
        "two_zone_rad_floor",
        "two_zone_floor_rad",
        "two_zone_floor_floor",
        "single_zone_buffer_store",
    )
    n = 12
    p1 = np.full(n, 1.5)
    p2 = np.linspace(0.5, 3.0, n)
    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    out: dict[str, float] = {}
    max_second = 0.0
    max_rev = 0.0
    max_interleave = 0.0
    max_repeat_opt = 0.0
    scratch_attrs = 0

    for name in topos:
        params, st = _build_topo(name)
        model = ThermalModel(params)
        opt = HeatPumpOptimizer(model, OptimizationConfig(horizon_hours=6, time_step_minutes=30))
        captured: dict[str, object] = {}
        orig = opt._solve_objectives

        def wrap(h):
            res_obj = orig(h)
            captured["h"] = h
            captured["out"] = res_obj
            return res_obj

        opt._solve_objectives = wrap
        inp = SolveInputs(state=st, forecast=ForecastSeries(prices=np.full(n, 1.0), outdoor_temps=np.full(n, 0.0)), start_time=t0)
        res1 = opt.optimize(inputs=inp)
        res2 = opt.optimize(inputs=inp)
        max_repeat_opt = max(max_repeat_opt, abs(float(res1.predicted_cost) - float(res2.predicted_cost)))

        traj_fn, obj, obj_b, _paid = captured["out"]
        before_dict = {k: v for k, v in model.__dict__.items() if k.startswith("_step_") or k.startswith("_last_")}
        vs1 = float(obj(p1))
        vb1 = float(obj_b(p1[None])[0])
        vs2 = float(obj(p1))
        vb2 = float(obj_b(p1[None])[0])
        after_dict = {k: v for k, v in model.__dict__.items() if k.startswith("_step_") or k.startswith("_last_")}
        if before_dict != after_dict:
            scratch_attrs += 1

        # Reversed order (fresh closure)
        traj_fn2, obj2, obj_b2, _ = orig(captured["h"])
        vb_rev = float(obj_b2(p1[None])[0])
        vs_rev = float(obj2(p1))
        # Interleaved schedules
        _ = float(obj(p2))
        vs_inter = float(obj(p1))

        diff = vs1 - vb1
        max_second = max(max_second, abs(vs2 - vs1), abs(vb2 - vb1))
        max_rev = max(max_rev, abs(vs_rev - vs1), abs(vb_rev - vb1))
        max_interleave = max(max_interleave, abs(vs_inter - vs1))
        out[name] = diff
        print(f"DETAIL {name:26s}: scalar={vs1:.6f} batch={vb1:.6f} diff={diff:+.6f}")

        # Perturbation: pass Tracks.upper_slab (index 8) explicitly to _terminal_cost closure.
        if name in ("two_zone_floor_rad", "two_zone_floor_floor"):
            h = captured["h"]
            tc, tc_b = opt._terminal_cost(h.prices, h.outdoor_temps, h.solar_gains, h.humidity, None, h.room_heat_kw)
            tr = traj_fn(p1)
            t_without = float(tc(tr[0], tr[1], tr[2], tr[3], tr[4]))
            t_with = float(tc(tr[0], tr[1], tr[2], tr[3], tr[4], tr[8]))
            t_batch = float(tc_b({"room": tr[0][None], "slab": tr[1][None], "upper": tr[2][None], "lower": tr[3][None], "buffer": tr[4][None], "upper_slab": tr[8][None]})[0])
            out[f"{name}_perturbed_diff"] = t_with - t_batch
            print(f"DETAIL {name:26s} PERTURBED: tc_without={t_without:.6f} tc_with_upper_slab={t_with:.6f} tc_batch={t_batch:.6f} diff={t_with - t_batch:+.6f}")

    out["second_call_max_drift"] = max_second
    out["reversed_order_max_drift"] = max_rev
    out["interleaved_max_drift"] = max_interleave
    out["repeated_optimize_max_drift"] = max_repeat_opt
    out["model_scratch_mutated_topos"] = float(scratch_attrs)
    return out


def probe_context_holders() -> dict[str, int]:
    hass = FakeHass({})
    entry = FakeEntry(data={CONF_INDOOR_TEMP_ENTITY: "sensor.in", CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", "house_heat_loss_coefficient": 0.15})
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    old_ctx = coord._ctx
    old_model = coord._thermal_model
    old_ua = old_ctx._thermal_params.heat_loss_coefficient

    async def _run():
        with mock.patch.object(coord, "async_request_refresh", new=mock.AsyncMock()), \
             mock.patch.object(coord._learned, "async_wait_for_keys", new=mock.AsyncMock()), \
             mock.patch.object(coord._dhw_learner, "async_wait_for_read", new=mock.AsyncMock()):
            await coord.async_update_thermal_params({"house_heat_loss_coefficient": 0.25})

    asyncio.run(_run())
    new_ctx = coord._ctx
    old_ctx_ua_after = old_ctx._thermal_params.heat_loss_coefficient
    new_ctx_ua_after = new_ctx._thermal_params.heat_loss_coefficient
    old_model_ua_after = old_model.params.heat_loss_coefficient
    shared_mutable = int(old_ctx.tanks is new_ctx.tanks) + int(old_ctx._thermal_params.defrost_derate is new_ctx._thermal_params.defrost_derate)
    # Check whether old_ctx.publish silently clobbers new_ctx._thermal_params back to old_ua.
    old_ctx.publish(coord, room_temperature=22.0)
    clobbered = int(coord._ctx._thermal_params.heat_loss_coefficient == old_ua)
    # Perturbation: re-read current _ctx before publishing (as _ctx_of(coord).publish does).
    _publish_params(coord, heat_loss_coefficient=0.25)
    fresh_ctx = coord._ctx
    fresh_ctx.publish(coord, room_temperature=22.5)
    clobbered_perturbed = int(coord._ctx._thermal_params.heat_loss_coefficient == old_ua)
    print(f"DETAIL ctx old_ua={old_ua} old_ctx_after={old_ctx_ua_after} new_ctx_after={new_ctx_ua_after} old_model_after={old_model_ua_after} shared_mutable={shared_mutable} clobbered={clobbered} clobbered_perturbed={clobbered_perturbed}")
    return {
        "old_ctx_keeps_old_ua": int(old_ctx_ua_after == old_ua),
        "old_model_sees_new_params": int(old_model_ua_after == 0.25),
        "old_ctx_shares_mutable_defrost_and_tanks": shared_mutable,
        "old_ctx_publish_clobbered_params": clobbered,
        "old_ctx_publish_clobbered_perturbed": clobbered_perturbed,
    }


def main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    obj_res = probe_objectives()
    ctx_res = probe_context_holders()

    print(f"RESULT upper_slab_scalar_vs_batch_diff_floor_rad={obj_res['two_zone_floor_rad']:.6f} currency")
    print(f"RESULT upper_slab_scalar_vs_batch_diff_floor_rad_perturbed={obj_res['two_zone_floor_rad_perturbed_diff']:.6f} currency")
    print(f"RESULT upper_slab_scalar_vs_batch_diff_floor_floor={obj_res['two_zone_floor_floor']:.6f} currency")
    print(f"RESULT upper_slab_scalar_vs_batch_diff_floor_floor_perturbed={obj_res['two_zone_floor_floor_perturbed_diff']:.6f} currency")
    print(f"RESULT second_call_max_drift={obj_res['second_call_max_drift']:.6f} currency")
    print(f"RESULT reversed_order_max_drift={obj_res['reversed_order_max_drift']:.6f} currency")
    print(f"RESULT interleaved_max_drift={obj_res['interleaved_max_drift']:.6f} currency")
    print(f"RESULT repeated_optimize_max_drift={obj_res['repeated_optimize_max_drift']:.6f} currency")
    print(f"RESULT model_scratch_mutated_topos={int(obj_res['model_scratch_mutated_topos'])} count")
    for k, v in ctx_res.items():
        print(f"RESULT {k}={v} {'count' if 'shares' in k else 'flag'}")

    tf, load1, swapins = _thread_stats(t_proc0, t_thr0)
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
