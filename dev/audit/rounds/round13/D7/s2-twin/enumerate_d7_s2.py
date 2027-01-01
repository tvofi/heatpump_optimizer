#!/usr/bin/env python3
"""Deterministic enumerator for audit round 13, dimension D7, seat D7-s2 (M2, M3, M4).

Usage (from repository root with PYTHONPATH=tests/hastub:custom_components):
  python3 dev/audit/rounds/round13/D7/s2-twin/enumerate_d7_s2.py M2
  python3 dev/audit/rounds/round13/D7/s2-twin/enumerate_d7_s2.py M3
  python3 dev/audit/rounds/round13/D7/s2-twin/enumerate_d7_s2.py M4

Prints one universe item per line (sorted, deduplicated), exit 0.
"""
from __future__ import annotations

import ast
import pathlib
import sys

PKG = pathlib.Path("custom_components/heatpump_optimizer")

M2_PRESETS = ("light_new", "heavy_old", "typical_slab")
M2_TOPOLOGIES = ("single_zone", "two_zone")
M2_CASES = (
    "null_5min",
    "cont_expm",
    "two_exp_fit_comparison",
    "one_state_fit_comparison",
    "slab_mass_x1.3",
    "slab_mass_x0.7",
    "slab_transfer_x1.3",
    "slab_transfer_x0.7",
    "outdoor_offset_+0.5K",
    "gains_prior_+0.3kW",
    "room_drift_+0.02C_h",
    "room_drift_+0.05C_h",
    "quantized_0.1C",
    "noise_0.02C",
    "two_zone_loss_split_skew",
    "two_zone_interzone_x2.0",
    "two_zone_rad_frac_skew",
    "wind_5ms",
    "rain_2mm",
)

M3_LEARNERS = (
    "thermal_learning.py:ThermalLearning._async_learn_house",
    "thermal_learning.py:ThermalLearning._async_learn_splits",
    "thermal_learning.py:ThermalLearning._fold_aperture",
    "thermal_learning.py:ThermalLearning._fold_gains",
    "thermal_learning.py:ThermalLearning._fold_cop",
    "thermal_learning.py:ThermalLearning._observe_cop_health",
    "thermal_learning.py:ThermalLearning._fold_capacity",
    "thermal_learning.py:ThermalLearning.async_learn_buffer",
    "thermal_learning.py:ThermalLearning.fold_flow_lift[bias]",
    "thermal_learning.py:ThermalLearning.fold_flow_lift[charge_offset]",
    "thermal_learning.py:ThermalLearning.fold_flow_lift[coupling_share]",
    "thermal_learning.py:ThermalLearning._async_learn_emitters[day]",
    "thermal_learning.py:ThermalLearning._async_learn_emitters[store]",
    "thermal_learning.py:ThermalLearning.track_comfort",
    "thermal_learning.py:ThermalLearning.observe_valve_shift",
    "thermal_learning.py:ThermalLearning._async_learn_span",
    "dhw_learning.py:DhwProfileLearner.standby.async_learn",
    "dhw_learning.py:DhwProfileLearner.async_learn_usage",
    "dhw_learning.py:DhwProfileLearner.async_fold_draw_stats",
    "dhw_learning.py:DhwProfileLearner.unflagged.step",
    "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[accuracy.record]",
    "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[accuracy.score_lead_predictions]",
    "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[dhw_accuracy.score_lead_predictions]",
    "coordinator.py:HeatPumpOptimizerCoordinator._settle_defrost[observe]",
    "coordinator.py:HeatPumpOptimizerCoordinator._settle_defrost[observe_duty]",
    "coordinator.py:HeatPumpOptimizerCoordinator._observe_frequency[freq_map.observe]",
    "coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy[draw_range.fold]",
    "coordinator.py:HeatPumpOptimizerCoordinator.record_setpoint_override",
    "coordinator.py:HeatPumpOptimizerCoordinator._record_quiet_comfort_period",
    "coordinator.py:HeatPumpOptimizerCoordinator._run_system_identification",
)

M3_SIGNALS = (
    "ventilation",
    "space_pump_still",
    "space_pump_mixed",
    "external_heat",
    "defrosting",
    "away",
    "away_recovery",
    "pump_offline",
    "boost_space",
    "hybrid_source",
    "hybrid_store_charge",
    "hybrid_owns_dhw",
    "room_source_releasing",
    "room_source_unknown",
    "unplanned_charge",
    "stale_indoor",
    "stale_lower_floor",
    "stale_outdoor",
    "stale_thermal_power",
    "stale_power",
    "stale_dhw_temp",
    "stale_buffer_temp",
    "stale_solar",
)

M4_OBJECTIVE_TOPOS = (
    "single_zone_radiators",
    "single_zone_floor",
    "two_zone_rad_rad",
    "two_zone_rad_floor",
    "two_zone_floor_rad",
    "two_zone_floor_floor",
    "single_zone_buffer_store",
)

M4_OBJECTIVE_CHECKS = (
    "scalar_vs_batch_parity",
    "second_call_idempotence",
    "reversed_order_batch_then_scalar",
    "interleaved_schedules_p1_p2_p1",
    "repeated_optimize_same_instance",
    "model_scratch_mutation",
)

M4_CONTEXT_FIELDS = (
    "_config",
    "_thermal_params",
    "hass",
    "_current_state",
    "_opt_config",
    "tanks",
)


def m2_items() -> list[str]:
    return sorted(
        f"{preset}/{topo}/{case}"
        for preset in M2_PRESETS
        for topo in M2_TOPOLOGIES
        for case in M2_CASES
    )


def m3_items() -> list[str]:
    return sorted(
        f"{learner}|{sig}"
        for learner in M3_LEARNERS
        for sig in M3_SIGNALS
    )


def m4_items() -> list[str]:
    items = [
        f"objective:{topo}|{chk}"
        for topo in M4_OBJECTIVE_TOPOS
        for chk in M4_OBJECTIVE_CHECKS
    ]
    items += [
        f"context:CoordinatorContext.{fld}"
        for fld in M4_CONTEXT_FIELDS
    ]
    coord_tree = ast.parse((PKG / "coordinator.py").read_text())
    for n in ast.walk(coord_tree):
        if isinstance(n, ast.Assign):
            for tg in n.targets:
                if isinstance(tg, ast.Attribute) and tg.attr == "_ctx":
                    items.append(f"context_write:coordinator.py:{n.lineno}")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("publish", "publish_config"):
            if isinstance(n.func.value, ast.Name) and n.func.value.id in ("ctx", "CoordinatorContext"):
                items.append(f"context_publish:coordinator.py:{n.lineno}")
            elif isinstance(n.func.value, ast.Call) and isinstance(n.func.value.func, ast.Name) and n.func.value.func.id == "_ctx_of":
                items.append(f"context_publish:coordinator.py:{n.lineno}")
    items.append("context_holder:async_update_thermal_params_old_ctx")
    items.append("context_holder:async_update_thermal_params_old_model")
    items.append("context_holder:old_ctx_publish_clobber")
    items.append("context_holder:update_current_state_ctx_across_await")
    return sorted(set(items))


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in ("M2", "M3", "M4"):
        print("usage: enumerate_d7_s2.py M2|M3|M4", file=sys.stderr)
        return 2
    step = argv[1]
    out = m2_items() if step == "M2" else m3_items() if step == "M3" else m4_items()
    for line in out:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
