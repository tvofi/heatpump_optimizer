#!/usr/bin/env python3
"""D2.M5 power-entity-own-estimate harness: metered vs pump_estimate.

Metric: ``InstallCapability`` flags (``cop_estimated``, ``heat_estimated``,
``metered_heat_basis``, ``cop_measured``, ``cop_sample``), ``cop_observability``,
``heat_loss_basis``, and ``ThermalLearning._fold_cop_evidence`` outcomes
(``cop_scale``, ``measured_cop.cop``, ``cop_baseline``, ``capacity_envelope``)
when ``CONF_POWER_SOURCE`` is ``meter`` vs ``estimate`` (and ``auto`` with
``"estimat"`` in the entity ID), plus ``CONF_THERMAL_POWER_ENTITY`` and
``CONF_COP_ENTITY`` combinations.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_power_source.py [--perturb]
Expected: under ``pump_estimate`` no health-watch, measured_cop, capacity_envelope,
or metered HEAT_LOSS_BASES[2] evidence is minted from the vendor's model.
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
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from homeassistant.util import dt as dt_util

from heatpump_optimizer import const
from heatpump_optimizer import thermal_learning as tl
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.accuracy import cop_observability
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, heat_loss_basis, probe_install


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


class _FakeStore:
    def __init__(self, *args: object, **kwargs: object) -> None:
        self.data: dict[str, object] | None = None

    async def async_load(self) -> dict[str, object] | None:
        return self.data

    async def async_save(self, data: dict[str, object]) -> None:
        self.data = data


def _probe_arm(label: str, cfg: dict[str, object]) -> None:
    cap = probe_install(cfg)
    obs = cop_observability(
        electric=cap.cop_electric(),
        measured_heat=cap.measured_heat,
        estimated=cap.cop_estimated,
        sensor=cap.cop_sensor,
    )
    basis = heat_loss_basis(cfg, earned=True)
    # Drive ThermalLearning._fold_cop_evidence directly
    params = ThermalParameters.from_config(cfg)
    model = ThermalModel(params)
    state = SimpleNamespace(outdoor_temperature=5.0, buffer_tank_temperature=35.0)
    ecfg = EntryConfig.from_mapping(cfg)

    ports = tl.LearningPorts(
        config=lambda: ecfg,
        params=lambda: model.params,
        state=lambda: state,
        model=lambda: model,
        publish=lambda **kw: None,
        frozen=lambda *a, **kw: None,
        measured_power=lambda: 2.0,
        commanded_power=lambda: 2.0,
        commanded_split=lambda: (2.0, 0.0),
        draw_distorted=lambda: False,
        action=lambda: {},
        draw=lambda: None,
        defrost_window=lambda: None,
        weather=lambda: (0.0, 0.0),
        target_c=lambda: 21.0,
        external_heat=lambda: None,
        planned_slab=lambda: None,
        rooms_whole_since=lambda *a: True,
        advance_rooms=lambda *a: None,
        room_sources=lambda: {},
        room_report=lambda: None,
        replay=None,  # type: ignore[arg-type]
        interval_closed=None,  # type: ignore[arg-type]
        interval_learned=None,  # type: ignore[arg-type]
        cop_watch=lambda *a: None,
        refresh_corrections=lambda: None,
        memory=lambda: {},
        load_memory=lambda *a: None,
        comfort_floor_c=lambda: 19.0,
        freezes=lambda: SimpleNamespace(note_freeze=lambda *a: None),
        signals=lambda: SimpleNamespace(mode=SimpleNamespace(cooling=False)),
        mean_power=lambda *a: None,
        immersion_active=lambda: False,
        space_power=lambda: 2.0,
    )
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    from heatpump_optimizer.heat_energy import HeatEnergyMeter
    meter = HeatEnergyMeter()
    with mock.patch.object(tl, "QuarantiningStore", _FakeStore), mock.patch.object(dt_util, "now", return_value=now):
        lrn = tl.ThermalLearning(None, "audit_ps", meter, ports)  # type: ignore[arg-type]
        scale0 = lrn.cop_scale
        ref = (3.5, False, None)
        if cfg.get(const.CONF_COP_ENTITY):
            lrn._fold_cop_evidence(2.0, 2.0, None, ref, observed_cop=4.2)
        else:
            lrn._fold_cop_evidence(2.0, 2.0, 8.4, ref)
    basis = heat_loss_basis(cfg, earned=True)
    emitter_metered = bool(cap.measured_power or cap.measured_heat)
    print(
        f"RESULT {label}_cop_estimated={int(cap.cop_estimated)} flag\n"
        f"RESULT {label}_heat_estimated={int(cap.heat_estimated)} flag\n"
        f"RESULT {label}_cop_measured_space={int(cap.cop_measured(False))} flag\n"
        f"RESULT {label}_cop_sample_space={cap.cop_sample(8.4, False)}\n"
        f"RESULT {label}_metered_heat_basis={int(cap.metered_heat_basis)} flag\n"
        f"RESULT {label}_heat_loss_basis_earned={basis}\n"
        f"RESULT {label}_emitter_metered_flag={int(emitter_metered)} flag\n"
        f"RESULT {label}_cop_observability={obs}\n"
        f"RESULT {label}_cop_scale_delta={lrn.cop_scale - scale0:.5f} ratio\n"
        f"RESULT {label}_measured_cop_recorded={int(lrn.measured_cop.cop is not None)} flag\n"
        f"RESULT {label}_cop_baseline_keys={len(lrn.cop_baseline)} count\n"
        f"RESULT {label}_capacity_env_keys={len(lrn.capacity_envelope)} count"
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
    base = {
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_thermal_power",
        const.CONF_COP_LEARNING_ENABLED: True,
    }
    orig_probe = tm.probe_install

    def _probe_est_unmetered(config: object) -> tm.InstallCapability:
        cap0 = orig_probe(config)
        cfg_d = config or {}
        if hasattr(cfg_d, "get") and tm._estimated(
            cfg_d.get(const.CONF_POWER_SOURCE, const.DEFAULT_METER_SOURCE),
            cfg_d.get(const.CONF_POWER_ENTITY),
        ):
            from dataclasses import replace

            return replace(cap0, measured_power=False)
        return cap0

    cm = (
        mock.patch.object(tm, "probe_install", _probe_est_unmetered)
        if args.perturb
        else mock.patch.dict(os.environ, {})
    )
    with cm:
        globals()["probe_install"] = tm.probe_install
        # 1. Core pair: metered vs pump_estimate (with metered thermal power)
        _probe_arm("metered", {**base, const.CONF_POWER_SOURCE: const.METER_SOURCE_METER, const.CONF_THERMAL_POWER_SOURCE: const.METER_SOURCE_METER})
        _probe_arm("pump_estimate", {**base, const.CONF_POWER_SOURCE: const.METER_SOURCE_ESTIMATE, const.CONF_THERMAL_POWER_SOURCE: const.METER_SOURCE_METER})
        # 2. Auto detection from entity_id carrying "estimat"
        _probe_arm(
            "auto_estimated_power_id",
            {
                **base,
                const.CONF_POWER_ENTITY: "sensor.hp_estimated_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_AUTO,
                const.CONF_THERMAL_POWER_SOURCE: const.METER_SOURCE_METER,
            },
        )
        # 3. pump_estimate power + metered heat counter (electric counter absent/present)
        _probe_arm(
            "pump_est_with_heat_counter_no_elec_ctr",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_ESTIMATE,
                const.CONF_HEAT_ENERGY_ENTITY: "sensor.hp_heat_kwh",
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )
        _probe_arm(
            "pump_est_with_heat_and_elec_counter",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_ESTIMATE,
                const.CONF_HEAT_ENERGY_ENTITY: "sensor.hp_heat_kwh",
                const.CONF_ENERGY_ENTITY: "sensor.hp_elec_kwh",
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )
        # 4. pump_estimate power + flow_heat (flow meter + supply/return probes)
        _probe_arm(
            "pump_est_with_flow_heat",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_ESTIMATE,
                const.CONF_FLOW_METER_ENTITY: "sensor.flow",
                const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup",
                const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret",
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )
        # 5. pump_estimate power + NO thermal entity (plan inference)
        _probe_arm(
            "pump_est_no_heat_entity",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_ESTIMATE,
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )
        # 6. pump_estimate power + explicit CONF_COP_ENTITY marked meter vs estimate
        _probe_arm(
            "pump_est_with_cop_sensor_meter",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_ESTIMATE,
                const.CONF_COP_ENTITY: "sensor.hp_cop",
                const.CONF_COP_SOURCE: const.METER_SOURCE_METER,
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )
        _probe_arm(
            "pump_est_with_cop_sensor_auto_est",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_METER,
                const.CONF_COP_ENTITY: "sensor.hp_estimated_cop",
                const.CONF_COP_SOURCE: const.METER_SOURCE_AUTO,
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )
        # 7. Heat counter + estimated thermal power entity present together
        _probe_arm(
            "heat_counter_plus_est_thermal",
            {
                const.CONF_POWER_ENTITY: "sensor.hp_power",
                const.CONF_POWER_SOURCE: const.METER_SOURCE_METER,
                const.CONF_HEAT_ENERGY_ENTITY: "sensor.hp_heat_kwh",
                const.CONF_ENERGY_ENTITY: "sensor.hp_elec_kwh",
                const.CONF_THERMAL_POWER_ENTITY: "sensor.hp_estimated_thermal",
                const.CONF_THERMAL_POWER_SOURCE: const.METER_SOURCE_ESTIMATE,
                const.CONF_COP_LEARNING_ENABLED: True,
            },
        )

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
