#!/usr/bin/env python3
"""D17-s1-twin harness for C3: metered multi-cycle learning with electric-heat flags
(backup_heater, dhw_booster, capacity_limited) plus defrost/fault/online signals.

Metric: deltas across 6 metered 30-min cycles in cop_scale / measured_cop samples,
capacity_curve samples, house_heat_loss_samples, immersion_events, energy_totals,
and learner_freeze_reason, comparing flag OFF (control) vs flag ON (perturbed).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h2_pump_signals_learning.py
Expected: backup_heater stops COP learning & keeps house learning; dhw_booster stops
COP learning & records immersion rescue on False->True; capacity_limited stops COP &
capacity learning while booking measured energy.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util


def _run_metered_arm(
    flag_entity_key: str | None,
    flag_sequence: list[str],
    *,
    run_tag: str,
    use_thermal_meter: bool = True,
    use_cop_sensor: bool = False,
    immersion_feedback: bool = True,
    power_kw: float = 2.5,
    thermal_kw: float = 5.0,
    outdoor_c: float = 2.0,
    dhw_enabled: bool = True,
    extra_cfg: dict | None = None,
) -> dict:
    t0 = datetime(2026, 1, 15, 2, 0, tzinfo=timezone.utc)
    clock = [t0]

    cfg = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_POWER_ENTITY: "sensor.power",
        const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.20,
        const.CONF_HOUSE_THERMAL_MASS: 5.0,
        const.CONF_SLAB_THERMAL_MASS: 4.0,
        const.CONF_SLAB_HEAT_TRANSFER: 0.8,
        const.CONF_HEAT_PUMP_MAX_POWER: 4.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 0.8,
        const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5,
        const.CONF_OPTIMIZATION_INTERVAL: 30,
        const.CONF_CAPACITY_CURVE_ENABLED: True,
        const.CONF_IMMERSION_FEEDBACK_ENABLED: immersion_feedback,
        const.CONF_COP_LEARNING_ENABLED: True,
    }
    if dhw_enabled:
        cfg[const.CONF_DHW_TANK_VOLUME] = 180.0
        cfg[const.CONF_DHW_TEMP_ENTITY] = "sensor.dhw"
    if use_thermal_meter:
        cfg[const.CONF_THERMAL_POWER_ENTITY] = "sensor.thermal_power"
    if use_cop_sensor:
        cfg[const.CONF_COP_ENTITY] = "sensor.cop"
    if flag_entity_key is not None:
        cfg[flag_entity_key] = "binary_sensor.flag"
    if extra_cfg:
        cfg.update(extra_cfg)

    def _states(now_dt: datetime, room_c: float, flag_state: str):
        st = {
            "sensor.indoor": FakeState(f"{room_c:.2f}", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
            "sensor.outdoor": FakeState(f"{outdoor_c:.1f}", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
            "sensor.power": FakeState(f"{power_kw:.2f}", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
            "sensor.thermal_power": FakeState(f"{thermal_kw:.2f}", attributes={"unit_of_measurement": "kW"}, last_updated=now_dt),
            "sensor.cop": FakeState(f"{thermal_kw / max(power_kw, 0.1):.2f}", last_updated=now_dt),
            "sensor.dhw": FakeState("48.0", attributes={"unit_of_measurement": "°C"}, last_updated=now_dt),
        }
        if flag_entity_key is not None:
            st["binary_sensor.flag"] = FakeState(flag_state, last_updated=now_dt)
        return st

    async def _go():
        with mock.patch.object(dt_util, "now", side_effect=lambda: clock[0]), \
             mock.patch.object(dt_util, "utcnow", side_effect=lambda: clock[0]):
            hass = FakeHass(_states(t0, 21.0, flag_sequence[0]))
            entry = FakeEntry(data=cfg, entry_id=f"h2_{run_tag}")
            coord = HeatPumpOptimizerCoordinator(hass, entry)
            coord._prices = [
                {"total": 0.8, "starts_at": (t0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                for h in range(48)
            ]
            coord._weather_forecast = [
                {"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": outdoor_c,
                 "wind_speed": 2.0, "precipitation": 0.0, "humidity": 75.0}
                for h in range(48)
            ]
            coord._solar_radiation_forecast = [0.0] * 48

            cop_scale_0 = float(coord._learned.cop_scale)
            cop_samples_0 = int(coord._learned.cop_samples)
            house_samples_0 = int(coord._learned.house_heat_loss_samples)
            cap_samples_0 = int(coord._learned.capacity_curve_samples) if hasattr(coord._learned, "capacity_curve_samples") else len(getattr(coord._learned, "_capacity_curve", {}).get("samples", []))
            immersion_0 = len(coord._immersion_events)
            energy_0 = float(coord._energy_totals["total_energy_kwh"])
            freeze_reasons = []
            sig_seen = []
            cap_info_list = []

            for i, flg in enumerate(flag_sequence):
                now_dt = t0 + timedelta(minutes=30 * i)
                clock[0] = now_dt
                # Room warms gently by 0.15 K per step so house learner gets a clean signal
                room_c = 21.0 + 0.05 * i
                for eid, st_obj in _states(now_dt, room_c, flg).items():
                    hass.states.set(eid, st_obj)
                await coord._update_current_state()
                # Set a commanded action matching metered draw (space-only heat at nameplate) so COP and capacity envelope both learn
                coord._current_action.clear()
                coord._current_action.update({
                    "power": power_kw,
                    "dhw_power": 0.0,
                    "action": "normal",
                    "reason": "plan",
                    "space_reason": "normal",
                    "dhw_reason": "off",
                })
                if i > 0:
                    coord._record_accuracy()
                # Record pending prediction for the next cycle to settle
                coord._pending_prediction = {
                    "when": now_dt,
                    "room_temp": room_c,
                    "predicted_room_temp": room_c + 0.04,
                    "outdoor_temp": outdoor_c,
                    "split": (power_kw, 0.0),
                    "space_power_kw": power_kw,
                    "dhw_power_kw": 0.0,
                    "spot_price": 0.8,
                    "grid_fee": 0.0,
                    "scenario_price": None,
                    "mode": "normal",
                    "flow_command": None,
                    "action": dict(coord._current_action),
                    "dhw_temp": 48.0,
                    "predicted_dhw_temp": 48.0,
                    "solar": 0.0,
                    "wind": 2.0,
                    "rain": 0.0,
                    "humidity": 75.0,
                    "cop": 3.5,
                    "room_source_heat": 0.0,
                    "hybrid_kw": 0.0,
                }
                data = coord._build_data_dict()
                freeze_reasons.append(data.get("learner_freeze_reason"))
                sig_seen.append(data.get("heat_pump_signals", {}).get("backup_heater"))

            cap_env = dict(getattr(coord._learned, "capacity_envelope", {}))
            cap_samples_1 = sum(int(v[1]) for v in cap_env.values())
            return {
                "cop_scale_0": cop_scale_0,
                "cop_scale_1": float(coord._learned.cop_scale),
                "cop_scale_delta": float(coord._learned.cop_scale) - cop_scale_0,
                "cop_samples_delta": int(coord._learned.cop_samples) - cop_samples_0,
                "cop_refusal": coord._learned.measured_cop.refusal,
                "house_samples_delta": int(coord._learned.house_heat_loss_samples) - house_samples_0,
                "house_loss_scale": float(coord._learned.house_heat_loss_scale),
                "cap_samples_1": cap_samples_1,
                "cap_summary": cap_env,
                "immersion_delta": len(coord._immersion_events) - immersion_0,
                "energy_delta_kwh": float(coord._energy_totals["total_energy_kwh"]) - energy_0,
                "freeze_reasons": freeze_reasons,
                "pump_signals_last": data.get("heat_pump_signals"),
                "learners_frozen": data.get("learners_frozen"),
                "immersion_active": bool(coord._immersion_active),
            }

    return asyncio.run(_go())


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    off_seq = ["off"] * 6
    on_seq = ["on"] * 6
    edge_seq = ["off", "on", "on", "off", "on", "on"]
    kw_args = dict(outdoor_c=8.0, power_kw=4.0, thermal_kw=8.0)

    # Control: power + thermal meter, no flag on, outside frost band, near nameplate
    ctrl = _run_metered_arm(None, off_seq, run_tag="ctrl", use_thermal_meter=True, **kw_args)
    # 1. Backup heater ON (with thermal meter: COP=2.0 vs nominal 3.5 -> moves cop_scale in off, NOT when backup ON)
    bh_off = _run_metered_arm(const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, off_seq, run_tag="bh_off", use_thermal_meter=True, **kw_args)
    bh_on = _run_metered_arm(const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, on_seq, run_tag="bh_on", use_thermal_meter=True, **kw_args)
    # Also backup heater ON WITHOUT thermal meter (power meter only!)
    bh_notm_off = _run_metered_arm(const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, off_seq, run_tag="bh_notm_off", use_thermal_meter=False, **kw_args)
    bh_notm_on = _run_metered_arm(const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, on_seq, run_tag="bh_notm_on", use_thermal_meter=False, **kw_args)
    # 2. DHW booster: rising edge off->on->on->off->on->on, and always-on
    bo_off = _run_metered_arm(const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, off_seq, run_tag="bo_off", use_thermal_meter=True, **kw_args)
    bo_edge = _run_metered_arm(const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, edge_seq, run_tag="bo_edge", use_thermal_meter=True, **kw_args)
    bo_on = _run_metered_arm(const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, on_seq, run_tag="bo_on", use_thermal_meter=True, **kw_args)
    # 3. Capacity limited: ON vs OFF
    cl_off = _run_metered_arm(const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, off_seq, run_tag="cl_off", use_thermal_meter=True, **kw_args)
    cl_on = _run_metered_arm(const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, on_seq, run_tag="cl_on", use_thermal_meter=True, **kw_args)
    # 4. Defrost / fault / online quick confirmation
    df_on = _run_metered_arm(const.CONF_HEAT_PUMP_DEFROST_ENTITY, on_seq, run_tag="df_on", use_thermal_meter=True, **kw_args)
    ft_on = _run_metered_arm(const.CONF_HEAT_PUMP_FAULT_ENTITY, on_seq, run_tag="ft_on", use_thermal_meter=True, **kw_args)
    ol_off = _run_metered_arm(const.CONF_HEAT_PUMP_ONLINE_ENTITY, off_seq, run_tag="ol_off", use_thermal_meter=True, **kw_args)

    for label, res in [
        ("ctrl", ctrl),
        ("bh_off", bh_off), ("bh_on", bh_on),
        ("bh_notm_off", bh_notm_off), ("bh_notm_on", bh_notm_on),
        ("bo_off", bo_off), ("bo_edge", bo_edge), ("bo_on", bo_on),
        ("cl_off", cl_off), ("cl_on", cl_on),
        ("df_on", df_on), ("ft_on", ft_on), ("ol_off", ol_off),
    ]:
        print(f"INFO {label}: cop_d={res['cop_samples_delta']} scale_d={res['cop_scale_delta']:.4f} cop_ref={res['cop_refusal']} house_d={res['house_samples_delta']} cap={res['cap_samples_1']} imm_d={res['immersion_delta']} kwh={res['energy_delta_kwh']:.2f} freeze={res['freeze_reasons'][-1]} cap_sum={res['cap_summary']}")

    print(f"RESULT ctrl_cop_samples_delta={ctrl['cop_samples_delta']} count")
    print(f"RESULT ctrl_house_samples_delta={ctrl['house_samples_delta']} count")
    print(f"RESULT bh_on_cop_samples_delta={bh_on['cop_samples_delta']} count")
    print(f"RESULT bh_on_house_samples_delta={bh_on['house_samples_delta']} count")
    print(f"RESULT bh_notm_on_cop_samples_delta={bh_notm_on['cop_samples_delta']} count")
    print(f"RESULT bh_notm_on_house_samples_delta={bh_notm_on['house_samples_delta']} count")
    print(f"RESULT bo_on_cop_samples_delta={bo_on['cop_samples_delta']} count")
    print(f"RESULT bo_edge_immersion_delta={bo_edge['immersion_delta']} count")
    print(f"RESULT bo_on_house_samples_delta={bo_on['house_samples_delta']} count")
    print(f"RESULT cl_on_cop_samples_delta={cl_on['cop_samples_delta']} count")
    print(f"RESULT cl_off_cap_samples={cl_off['cap_samples_1']} count")
    print(f"RESULT cl_on_cap_samples={cl_on['cap_samples_1']} count")
    print(f"RESULT cl_on_energy_kwh={cl_on['energy_delta_kwh']:.2f} kWh")
    print(f"RESULT df_on_freeze={df_on['freeze_reasons'][-1]} state")
    print(f"RESULT ft_on_freeze={ft_on['freeze_reasons'][-1]} state")
    print(f"RESULT ol_off_freeze={ol_off['freeze_reasons'][-1]} state")

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
