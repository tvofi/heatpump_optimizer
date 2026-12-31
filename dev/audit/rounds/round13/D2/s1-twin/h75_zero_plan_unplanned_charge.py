#!/usr/bin/env python3
"""D2-s1-75: Unobserved mode + (0.0, 0.0) plan bypasses unplanned_charge.

Metric: space_draw_kw attributed to space/slab on an unobserved interval with
plan_split=(0.0, 0.0), tank_rise=+2.0 K (> UNPLANNED_CHARGE_RISE_K), and
drawn_kw=3.0 kW across all 15 (layout x combi_tank) cells.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h75_zero_plan_unplanned_charge.py
Expected (baseline): space_draw_kw = 3.0000 kW on all 15 cells; tolerance ±1e-3 kW.
Perturbation: change plan_split from (0.0, 0.0) to (1e-3, 0.0) -> space_draw_kw drops to 0.0000 kW.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64-4cpu
"""
import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from heatpump_optimizer import draw_range, heat_energy
from heatpump_optimizer.const import (
    COMBI_TANK_PRESETS,
    CONF_COMBI_DHW_EFFECTIVENESS,
    CONF_COMBI_POTABLE_VOLUME_L,
    CONF_DHW_COMBI_TANK_ENABLED,
    CONF_DHW_COMBI_TANK_TYPE,
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SINGLE_TANK_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
)
from heatpump_optimizer.inputs import InputReading
from heatpump_optimizer.pump_mode import ModeCapability
from heatpump_optimizer.pump_signals import PumpSignals
from heatpump_optimizer.thermal_model import ThermalParameters, store_as_two_tanks

LAYOUTS = (
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SINGLE_TANK_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
)
COMBI_TANKS = ("external_station", "internal_coil", "tank_in_tank")


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    sw0 = _swapins()
    uc_calls = 0
    ss_calls = 0
    orig_uc = heat_energy.unplanned_charge
    orig_ss = draw_range.space_share

    def spy_uc(*args, **kwargs):
        nonlocal uc_calls
        uc_calls += 1
        return orig_uc(*args, **kwargs)

    def spy_ss(*args, **kwargs):
        nonlocal ss_calls
        ss_calls += 1
        return orig_ss(*args, **kwargs)

    t1 = datetime(2026, 1, 15, 6, 15, tzinfo=timezone.utc)
    t2 = t1 + timedelta(minutes=15)
    sig_nomode = PumpSignals(
        mode=ModeCapability(key="unknown", space_heat=True, dhw=True, cooling=False, label="unknown"),
        mode_observed=False,
        mode_source="none",
        mode_changed_at=None,
    )

    affected_cells = 0
    base_kws = []
    pert_kws = []
    with (
        mock.patch.object(heat_energy, "unplanned_charge", side_effect=spy_uc),
        mock.patch.object(draw_range, "space_share", side_effect=spy_ss),
    ):
        for layout in LAYOUTS:
            for combi in COMBI_TANKS:
                preset = COMBI_TANK_PRESETS[combi]
                cfg = {
                    "dhw_enabled": True,
                    "dhw_tank_volume": 200.0,
                    "buffer_tank_volume": 300.0,
                    "mixing_valve_mode": "none" if layout == TOPOLOGY_NO_VALVE else "manual",
                    "two_zone_enabled": layout in (TOPOLOGY_TWO_TANK_4WAY, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB),
                    "upper_floor_emitter": "radiators" if layout == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB else "floor",
                    "lower_floor_emitter": "floor",
                    "topology_layout_override": layout,
                    CONF_DHW_COMBI_TANK_ENABLED: True,
                    CONF_DHW_COMBI_TANK_TYPE: combi,
                    CONF_COMBI_DHW_EFFECTIVENESS: preset.effectiveness,
                    CONF_COMBI_POTABLE_VOLUME_L: preset.potable_volume_l,
                }
                if layout == TOPOLOGY_TWO_TANK_4WAY:
                    cfg["wood_tank_top_entity"] = "sensor.wood_top"
                p = ThermalParameters.from_config(store_as_two_tanks(cfg))
                cap = p.dhw_store.capacity_kwh_per_c

                meter = heat_energy.HeatEnergyMeter()
                meter.observe_cycle(t1, sig_nomode, InputReading("h", "sensor.h", 11.0), None, 15, (0.1, 1.0), p, 50.0, False)
                meter.observe_cycle(t2, sig_nomode, InputReading("h", "sensor.h", 12.0), None, 15, (0.1, 1.0), p, 52.0, False)

                s_base = meter.slab_space_split((0.0, 0.0), space_heat=True, mode_observed=False, capacity_kwh_per_c=cap)
                kw_base = float(draw_range.space_draw_kw(None, 3.0, (s_base.space, s_base.dhw), shared=False, space_served=s_base.served))
                uc_base = meter.unplanned_charge((0.0, 0.0), cap)

                s_pert = meter.slab_space_split((1e-3, 0.0), space_heat=True, mode_observed=False, capacity_kwh_per_c=cap)
                kw_pert = float(draw_range.space_draw_kw(None, 3.0, (s_pert.space, s_pert.dhw), shared=False, space_served=s_pert.served))
                uc_pert = meter.unplanned_charge((1e-3, 0.0), cap)

                base_kws.append(kw_base)
                pert_kws.append(kw_pert)
                if kw_base > 0.0 and not uc_base:
                    affected_cells += 1
                print(
                    f"  {layout:24s} {combi:16s} | plan=(0,0): uc={uc_base} kw={kw_base:.2f} split={s_base} "
                    f"| plan=(1e-3,0): uc={uc_pert} kw={kw_pert:.2f} split={s_pert}"
                )

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(f"RESULT unplanned_charge_calls={uc_calls} count")
    print(f"RESULT space_share_calls={ss_calls} count")
    print(f"RESULT affected_cells={affected_cells} count")
    print(f"RESULT space_draw_kw={min(base_kws):.4f} kW")
    print(f"RESULT pert_space_draw_kw={max(pert_kws):.4f} kW")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    main()
