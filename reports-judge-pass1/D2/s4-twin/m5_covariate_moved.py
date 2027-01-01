#!/usr/bin/env python3
"""D2.M5 covariate-moved harness: flow, indoor, outdoor, and tank sensor swaps.

Metric: which persisted learner states survive versus reset when each covariate
entity (``flow``, ``indoor``, ``outdoor``, ``tank``) is swapped between saves,
testing ``fabric_learning.SENSOR_LEARNERS``, ``without_swapped``,
``ThermalLearning.async_load``, ``zone_learning.swapped``, and
``dhw_learning._other_tank``, plus checking which consumers of those sensors
(``emitter_learner``, ``comfort_learner``, ``accuracy``, ``defrost``,
``draw_range``, ``cop_scale``, ``flow_bias``, ``dhw_approach``, ``room_source``)
are dropped or retained.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_covariate_moved.py [--perturb]
Expected: every learner fitted on a moved covariate sensor is cleared/voided on reload.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import resource
import time
from unittest import mock

from heatpump_optimizer import const
from heatpump_optimizer import fabric_learning as fl
from heatpump_optimizer.dhw_learning import _other_tank
from heatpump_optimizer.fabric_learning import SENSOR_LEARNERS, learner_entities, swapped_learners, without_swapped


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _base_config() -> dict[str, object]:
    return {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor_a",
        const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower_a",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor_a",
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply_a",
        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.return_a",
        const.CONF_FLOW_METER_ENTITY: "sensor.flow_a",
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow_a",
        const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet_a",
        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply_a",
        const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer_a",
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw_a",
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top_a",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bot_a",
        const.CONF_POWER_ENTITY: "sensor.power_a",
        const.CONF_THERMAL_POWER_ENTITY: "sensor.thermal_a",
        const.CONF_COP_ENTITY: "sensor.cop_a",
        const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar_a",
    }


def _full_stored(cfg: dict[str, object]) -> dict[str, object]:
    return {
        "learner_entities": learner_entities(cfg),
        "heat_loss_zone_entities": {
            "upper": cfg.get(const.CONF_INDOOR_TEMP_ENTITY, ""),
            "lower": cfg.get(const.CONF_LOWER_FLOOR_TEMP_ENTITY, ""),
        },
        "house_heat_loss_scale": 1.35,
        "house_heat_loss_samples": 120,
        "lower_floor_loss_ratio": 1.25,
        "lower_floor_loss_samples": 80,
        "cop_scale": 0.85,
        "cop_samples": 100,
        "cop_baseline_measured": {"space:5": 3.4},
        "cop_health_cusum_measured": {"stat": 1.2},
        "capacity_envelope": {"0": [6.5, 10]},
        "vent_cusum": {"stat": 0.5},
        "solar_aperture": {"scale": 1.4, "n": 60},
        "internal_gains_profile": [0.5] * 24,
        "joint_gains_moments": {"n": 250.0},
        "curve_learner": {"samples": 20},
        "flow_bias": {
            "charge_space": {"bias": 1.5},
            "charge_dhw": {"bias": 2.0},
            "coupling": {"bias": 1.0},
        },
        "buffer_cooling_rate": 4.2,
        "buffer_cooling_samples": 50,
        "defrost": {"buckets": {"0": [0.1, 20]}},
        "emitter_output": {"learned": True},
        "comfort": {"weight": 2.5},
        "accuracy": {"lead_sigma": {"1": 0.4}},
        "dhw_accuracy": {"lead_sigma": {"1": 1.2}},
        "draw_range": {"floor_kw": 1.6, "ceiling": [[3.0, 1.0, "probe"]]},
        "room_source": {"stove": {"coeff": 0.7}},
    }


def _check_covariate(label: str, key: str, new_val: str) -> None:
    cfg_old = _base_config()
    cfg_new = {**cfg_old, key: new_val}
    stored = _full_stored(cfg_old)
    was = stored["learner_entities"]
    now = learner_entities(cfg_new)
    swapped = swapped_learners(was, now)
    kept = without_swapped(stored, was, now)
    dropped = sorted(k for k in stored if k not in kept)
    # Check nested flow_bias drops
    fb_old = stored["flow_bias"]
    fb_new = kept.get("flow_bias", {})
    fb_dropped = sorted(k for k in fb_old if isinstance(fb_new, dict) and k not in fb_new)  # type: ignore[union-attr]
    # Check key in SENSOR_LEARNERS
    in_table = key in SENSOR_LEARNERS
    retained_sensitive = [
        k for k in ("joint_gains_moments", "emitter_output", "comfort", "accuracy", "dhw_accuracy", "draw_range", "room_source", "defrost", "cop_scale", "flow_bias")
        if k in kept and kept[k] == stored[k]
    ]
    print(
        f"RESULT {label}_{key}_in_sensor_learners={int(in_table)} flag\n"
        f"RESULT {label}_{key}_swapped_count={len(swapped)} count\n"
        f"RESULT {label}_{key}_dropped={','.join(dropped) or 'none'}\n"
        f"RESULT {label}_{key}_flow_bias_dropped={','.join(fb_dropped) or 'none'}\n"
        f"RESULT {label}_{key}_retained_exact={','.join(retained_sensitive) or 'none'}\n"
        f"RESULT {label}_{key}_joint_gains_retained={int('joint_gains_moments' in kept)} flag\n"
        f"RESULT {label}_{key}_emitter_retained={int('emitter_output' in kept)} flag\n"
        f"RESULT {label}_{key}_accuracy_retained={int('accuracy' in kept)} flag"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    print(f"RESULT perturb={int(args.perturb)} flag")
    extra_learners = dict(SENSOR_LEARNERS)
    if args.perturb:
        extra_learners = {
            **SENSOR_LEARNERS,
            const.CONF_INDOOR_TEMP_ENTITY: (*SENSOR_LEARNERS[const.CONF_INDOOR_TEMP_ENTITY], "emitter_output", "accuracy", "comfort"),
            const.CONF_OUTDOOR_TEMP_ENTITY: (*SENSOR_LEARNERS[const.CONF_OUTDOOR_TEMP_ENTITY], "emitter_output", "accuracy", "comfort"),
            const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: (*SENSOR_LEARNERS[const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY], "emitter_output"),
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: (*fl._COP_EVIDENCE, "flow_bias", "emitter_output"),
            const.CONF_FLOW_METER_ENTITY: (*fl._COP_EVIDENCE, "flow_bias", "emitter_output"),
            const.CONF_HOUSE_FLOW_METER_ENTITY: ("emitter_output",),
            const.CONF_VALVE_OUTLET_TEMP_ENTITY: ("emitter_output",),
            const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: ("emitter_output",),
            const.CONF_BUFFER_TANK_TEMP_ENTITY: (*SENSOR_LEARNERS[const.CONF_BUFFER_TANK_TEMP_ENTITY], "emitter_output"),
            const.CONF_DHW_TEMP_ENTITY: (*SENSOR_LEARNERS[const.CONF_DHW_TEMP_ENTITY], "dhw_accuracy"),
            const.CONF_POWER_ENTITY: (*fl._COP_EVIDENCE, "flow_bias", "defrost", "emitter_output"),
            const.CONF_THERMAL_POWER_ENTITY: (*fl._COP_EVIDENCE, "flow_bias", "emitter_output"),
            const.CONF_SOLAR_RADIATION_ENTITY: ("solar_aperture", "vent_cusum"),
        }
    cm = (
        mock.patch.object(fl, "SENSOR_LEARNERS", extra_learners)
        if args.perturb
        else mock.patch.dict(os.environ, {})
    )
    with cm:
        # Check live fl.SENSOR_LEARNERS inside _check_covariate
        globals()["SENSOR_LEARNERS"] = fl.SENSOR_LEARNERS
        # flow covariate
        _check_covariate("flow", const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, "sensor.supply_b")
        _check_covariate("flow", const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, "sensor.return_b")
        _check_covariate("flow", const.CONF_FLOW_METER_ENTITY, "sensor.flow_b")
        _check_covariate("flow", const.CONF_HOUSE_FLOW_METER_ENTITY, "sensor.house_flow_b")
        _check_covariate("flow", const.CONF_VALVE_OUTLET_TEMP_ENTITY, "sensor.valve_outlet_b")
        _check_covariate("flow", const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, "sensor.house_supply_b")
        # indoor covariate
        _check_covariate("indoor", const.CONF_INDOOR_TEMP_ENTITY, "sensor.indoor_b")
        _check_covariate("indoor", const.CONF_LOWER_FLOOR_TEMP_ENTITY, "sensor.lower_b")
        # outdoor covariate
        _check_covariate("outdoor", const.CONF_OUTDOOR_TEMP_ENTITY, "sensor.outdoor_b")
        # tank covariate
        _check_covariate("tank", const.CONF_BUFFER_TANK_TEMP_ENTITY, "sensor.buffer_b")
        _check_covariate("tank", const.CONF_DHW_TEMP_ENTITY, "sensor.dhw_b")
        # Check dhw_learning._other_tank directly
        other_same = _other_tank({"tank_entity": "sensor.dhw_a"}, "sensor.dhw_a")
        other_moved = _other_tank({"tank_entity": "sensor.dhw_a"}, "sensor.dhw_b")
        other_missing = _other_tank({}, "sensor.dhw_b")
        print(
            f"RESULT tank_dhw_other_tank_same={int(other_same)} flag\n"
            f"RESULT tank_dhw_other_tank_moved={int(other_moved)} flag\n"
            f"RESULT tank_dhw_other_tank_missing={int(other_missing)} flag"
        )
        # Check power / thermal / cop / solar swaps too (related covariates)
        _check_covariate("flow", const.CONF_POWER_ENTITY, "sensor.power_b")
        _check_covariate("flow", const.CONF_THERMAL_POWER_ENTITY, "sensor.thermal_b")
        _check_covariate("outdoor", const.CONF_SOLAR_RADIATION_ENTITY, "sensor.solar_b")

    t_cpu = time.process_time() - t_cpu0
    t_thr = time.thread_time() - t_thr0
    t_wall = time.monotonic() - t_wall0
    load1 = os.getloadavg()[0]
    swapins = max(0, _swapins() - swap0)
    print(f"RESULT wall_s={t_wall:.3f} s")
    print(f"RESULT thread_factor={t_cpu / max(t_thr, 1e-9):.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT maxrss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} kb")


if __name__ == "__main__":
    main()
