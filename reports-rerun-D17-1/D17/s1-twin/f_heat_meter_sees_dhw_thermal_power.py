#!/usr/bin/env python3
"""D17-s1-twin finding harness (D17-s1-73): flow_meter.read_heat_output_kw
ignores run == RUN_UNSEEN on its CONF_THERMAL_POWER_ENTITY branch, so
entities_metering.heat_meter_sees_dhw=False still records a measured COP on
DHW-only runs when using a thermal power meter (unlike the flow-meter branch,
which returns None on RUN_UNSEEN).

Metric: recorded measured_cop sample count and heat_output_kw (kW) during a
DHW-only run (running=True, duty='dhw') with heat_meter_sees_dhw=False vs True,
comparing thermal_power_entity against flow_meter_entity (hooking
flow_meter.read_heat_output_kw).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_heat_meter_sees_dhw_thermal_power.py
Expected: with heat_meter_sees_dhw=False and running=True, duty='dhw',
flow_meter_entity yields heat_output_kw=None (0 COP samples), while
thermal_power_entity yields heat_output_kw=9.0 kW and records measured_cop=3.0
(1 sample per cycle, 3 samples across 3 DHW intervals).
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

import harness
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const, flow_meter, running_signal
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


async def _run_arm(use_thermal_power: bool, sees_dhw: bool, eid: str) -> dict:
    cfg: dict = {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_HEAT_PUMP_DUTY_ENTITY: "sensor.hp_duty",
        const.CONF_HEAT_METER_SEES_DHW: sees_dhw,
        const.CONF_DHW_ENABLED: True,
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_DHW_TANK_VOLUME: 200.0,
    }
    st = {
        "sensor.price": FakeState("0.5", last_updated=T0),
        "weather.home": FakeState("cloudy", attributes={"temperature": -5.0, "humidity": 80.0}, last_updated=T0),
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
        "sensor.hp_power": FakeState("3.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0),
        "sensor.hp_duty": FakeState("dhw", last_updated=T0),
        "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0),
    }
    if use_thermal_power:
        cfg[const.CONF_THERMAL_POWER_ENTITY] = "sensor.hp_thermal"
        st["sensor.hp_thermal"] = FakeState("9.0", attributes={"unit_of_measurement": "kW"}, last_updated=T0)
    else:
        cfg[const.CONF_FLOW_METER_ENTITY] = "sensor.flow"
        cfg[const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = "sensor.sup"
        cfg[const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = "sensor.ret"
        st["sensor.flow"] = FakeState("0.3", attributes={"unit_of_measurement": "kg/s"}, last_updated=T0)
        st["sensor.sup"] = FakeState("50.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)
        st["sensor.ret"] = FakeState("42.0", attributes={"unit_of_measurement": "°C"}, last_updated=T0)

    hass = FakeHass(st)
    entry = FakeEntry(data=cfg, entry_id=eid)
    coord = HeatPumpOptimizerCoordinator(hass, entry)

    seen_reads: list[tuple[str | None, float | None]] = []
    orig_read = flow_meter.read_heat_output_kw

    def _spy(reader, config, temps=None, run=None):
        val = orig_read(reader, config, temps, run)
        seen_reads.append((run, val))
        return val

    # Hold running_signal settled at True (compressor actively running DHW)
    with mock.patch.object(running_signal, "running_now", return_value=True), \
         mock.patch.object(flow_meter, "read_heat_output_kw", _spy):
        for i in range(4):
            ti = T0 + timedelta(minutes=30 * i)
            for k, v in st.items():
                hass.states.set(k, FakeState(v.state, attributes=v.attributes, last_updated=ti))
            with mock.patch.object(dt_util, "now", return_value=ti), mock.patch.object(dt_util, "utcnow", return_value=ti):
                await coord._update_current_state()
                coord._current_action.clear()
                coord._current_action.update({
                    "power": 0.0, "dhw_power": 3.0, "action": "dhw",
                    "reason": "plan", "space_reason": "off", "dhw_reason": "heat",
                })
                if i > 0:
                    coord._record_accuracy()
                coord._pending_prediction = {
                    "when": ti, "room_temp": 20.0, "predicted_room_temp": 20.0,
                    "outdoor_temp": -5.0, "split": (0.0, 3.0),
                    "space_power_kw": 0.0, "dhw_power_kw": 3.0,
                    "spot_price": 0.5, "grid_fee": 0.0, "scenario_price": None,
                    "cop_scale": float(coord._learned.cop_scale),
                    "cop_expected": 3.0, "dt_hours": 0.5,
                    "dhw_temp": 50.0, "duty": "dhw",
                }

    return {
        "cop": coord._learned.measured_cop.cop,
        "cop_samples": int(coord._learned.cop_samples),
        "refusal": coord._learned.measured_cop.refusal,
        "last_heat_kw": seen_reads[-1][1] if seen_reads else None,
        "last_run": seen_reads[-1][0] if seen_reads else None,
    }


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    tp_off = asyncio.run(_run_arm(True, False, "tp_off"))
    tp_on = asyncio.run(_run_arm(True, True, "tp_on"))
    fm_off = asyncio.run(_run_arm(False, False, "fm_off"))
    fm_on = asyncio.run(_run_arm(False, True, "fm_on"))

    print(f"INFO tp_off={tp_off}")
    print(f"INFO tp_on={tp_on}")
    print(f"INFO fm_off={fm_off}")
    print(f"INFO fm_on={fm_on}")

    print(f"RESULT tp_sees_dhw_false_cop_samples={tp_off['cop_samples']} count")
    print(f"RESULT tp_sees_dhw_false_heat_kw={tp_off['last_heat_kw'] if tp_off['last_heat_kw'] is not None else 0.0:.3f} kW")
    print(f"RESULT tp_sees_dhw_true_cop_samples={tp_on['cop_samples']} count")
    print(f"RESULT fm_sees_dhw_false_cop_samples={fm_off['cop_samples']} count")
    print(f"RESULT fm_sees_dhw_false_heat_kw={fm_off['last_heat_kw'] if fm_off['last_heat_kw'] is not None else 0.0:.3f} kW")
    print(f"RESULT fm_sees_dhw_true_cop_samples={fm_on['cop_samples']} count")

    # Perturbation: switch read_heat_output_kw to also drop RUN_UNSEEN on thermal_power_entity
    orig_read = flow_meter.read_heat_output_kw
    def _fixed_read(reader, config, temps=None, run=None):
        if run == flow_meter.RUN_UNSEEN:
            return None
        return orig_read(reader, config, temps, run)

    with mock.patch.object(flow_meter, "read_heat_output_kw", _fixed_read):
        tp_off_pert = asyncio.run(_run_arm(True, False, "tp_off_pert"))
    print(f"INFO tp_off_perturbed={tp_off_pert}")
    print(f"RESULT tp_sees_dhw_false_perturbed_cop_samples={tp_off_pert['cop_samples']} count")

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
