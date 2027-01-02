#!/usr/bin/env python3
"""D2-s1-76: Joined two-tank coupling lets buffer end below wood and cool on power.

Metric: wood_minus_buf_overshoot_k = max(0, wood1 - buf1) under draw on 35L/500L
joined tanks (contradicting coupling_flux_kw's docstring guarantee), and
buf_drop_on_power_k = max(0, buf1(P=0) - buf1(P>0)) with zero draw.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h76_coupled_two_tank.py
Expected (baseline): wood_minus_buf_overshoot_k > 0 (~0.8278 K) and buf_drop_on_power_k > 0; tolerance ±1e-3 K.
Perturbation: set tank_coupling = "separate" -> both metrics drop to 0.0 K.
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
from dataclasses import replace
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np
import tests.golden as g
from heatpump_optimizer import valve_store
from heatpump_optimizer.const import (
    PUMP_INLET_JOINING_PIPE,
    TANK_COUPLING_JOINED,
    TANK_COUPLING_SEPARATE,
)
from heatpump_optimizer.emitters import buffer_capacity
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.zone_groups import zone_arrays, zone_temperatures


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


def _enthalpy(model: ThermalModel, state) -> float:
    p = model.params
    za = zone_arrays(p.zones)
    air, slab = zone_temperatures(p, state)
    e = float(np.dot(za.c_air, air) + np.dot(za.c_slab, slab * za.is_slab))
    e += buffer_capacity(p) * float(state.buffer_tank_temperature)
    if state.wood_tank_temperature is not None:
        e += float(p.wood_tank_thermal_mass * state.wood_tank_temperature)
    return e


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    sw0 = _swapins()
    calls = 0
    orig_flux = valve_store.coupling_flux_kw

    def spy_flux(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig_flux(*args, **kwargs)

    with mock.patch.object(valve_store, "coupling_flux_kw", side_effect=spy_flux):
        base = g.make(**g.SCENARIOS["wood_two_tank"])
        p_w, st_w = base["optimizer"].model.params, base["state"]

        # Case A: 35L/500L joined with default phi=None under normal space draw (P=1.0 kW)
        p_a = replace(
            p_w,
            buffer_tank_volume=35.0,
            wood_tank_volume=500.0,
            tank_coupling=TANK_COUPLING_JOINED,
            pump_inlet=PUMP_INLET_JOINING_PIPE,
            charge_offset_space_k=5.0,
            coupling_phi=None,
            buffer_max_temp=70.0,
        )
        m_a = ThermalModel(p_a)
        st_a = replace(st_w, buffer_tank_temperature=55.0, wood_tank_temperature=25.0, solar_radiation=0.0)
        s_a = m_a.simulate_step(st_a, 1.0, 0.0, dt_hours=0.25)
        overshoot_base = max(0.0, float(s_a.wood_tank_temperature - s_a.buffer_tank_temperature))

        # Perturbation for Case A: separate tanks
        p_a_sep = replace(p_a, tank_coupling=TANK_COUPLING_SEPARATE)
        m_a_sep = ThermalModel(p_a_sep)
        s_a_sep = m_a_sep.simulate_step(st_a, 1.0, 0.0, dt_hours=0.25)
        overshoot_pert = max(0.0, float(s_a_sep.wood_tank_temperature - s_a_sep.buffer_tank_temperature))

        # Case B: 35L/500L joined, zero emitter draw (room/slab=55), P=0 vs P=1 kW
        p_b = replace(
            p_a,
            heat_loss_coefficient=0.0,
            upper_floor_heat_loss=0.0,
            lower_floor_heat_loss=0.0,
            internal_gains=0.0,
            buffer_room_current=55.0,
            tank_room_temp=25.0,
        )
        m_b = ThermalModel(p_b)
        st_b = replace(
            st_a,
            room_temperature=55.0,
            slab_temperature=55.0,
            upper_floor_temperature=55.0,
            lower_floor_temperature=55.0,
            buffer_tank_temperature=55.0,
            wood_tank_temperature=25.0,
        )
        s_b0 = m_b.simulate_step(st_b, 0.0, 55.0, dt_hours=0.25)
        s_b1 = m_b.simulate_step(st_b, 1.0, 55.0, dt_hours=0.25)
        drop_35_base = max(0.0, float(s_b0.buffer_tank_temperature - s_b1.buffer_tank_temperature))

        p_b_sep = replace(p_b, tank_coupling=TANK_COUPLING_SEPARATE)
        m_b_sep = ThermalModel(p_b_sep)
        s_b0_sep = m_b_sep.simulate_step(st_b, 0.0, 55.0, dt_hours=0.25)
        s_b1_sep = m_b_sep.simulate_step(st_b, 1.0, 55.0, dt_hours=0.25)
        drop_35_pert = max(0.0, float(s_b0_sep.buffer_tank_temperature - s_b1_sep.buffer_tank_temperature))

        # Case C: 500L/500L joined, default phi=None (0.5) and explicit phi=0.4, buf0=60, wood0=25, P=0 vs P=3 kW
        p_c = replace(
            p_b,
            buffer_tank_volume=500.0,
            wood_tank_volume=500.0,
            coupling_phi=None,
            buffer_room_current=20.0,
            tank_room_temp=20.0,
        )
        m_c = ThermalModel(p_c)
        st_c = replace(
            st_b,
            room_temperature=60.0,
            slab_temperature=60.0,
            upper_floor_temperature=60.0,
            lower_floor_temperature=60.0,
            buffer_tank_temperature=60.0,
            wood_tank_temperature=25.0,
        )
        s_c0 = m_c.simulate_step(st_c, 0.0, 60.0, dt_hours=0.25)
        s_c3 = m_c.simulate_step(st_c, 3.0, 60.0, dt_hours=0.25)
        drop_500_def = max(0.0, float(s_c0.buffer_tank_temperature - s_c3.buffer_tank_temperature))
        e_c0 = _enthalpy(m_c, s_c0)
        e_c3 = _enthalpy(m_c, s_c3)

        p_c_sep = replace(p_c, tank_coupling=TANK_COUPLING_SEPARATE)
        m_c_sep = ThermalModel(p_c_sep)
        s_c0_sep = m_c_sep.simulate_step(st_c, 0.0, 60.0, dt_hours=0.25)
        s_c3_sep = m_c_sep.simulate_step(st_c, 3.0, 60.0, dt_hours=0.25)
        drop_500_pert = max(0.0, float(s_c0_sep.buffer_tank_temperature - s_c3_sep.buffer_tank_temperature))

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(
        f"Case A (35L/500L draw, P=1): joined buf1={s_a.buffer_tank_temperature:.4f} wood1={s_a.wood_tank_temperature:.4f} "
        f"(wood-buf={s_a.wood_tank_temperature - s_a.buffer_tank_temperature:+.4f} K) | "
        f"sep buf1={s_a_sep.buffer_tank_temperature:.4f} wood1={s_a_sep.wood_tank_temperature:.4f}"
    )
    print(
        f"Case B (35L/500L no-draw, P=0->1): joined buf1={s_b0.buffer_tank_temperature:.4f}->{s_b1.buffer_tank_temperature:.4f} "
        f"(d={s_b1.buffer_tank_temperature - s_b0.buffer_tank_temperature:+.4f} K) | "
        f"sep d={s_b1_sep.buffer_tank_temperature - s_b0_sep.buffer_tank_temperature:+.4f} K"
    )
    print(
        f"Case C (500L/500L no-draw, default phi=0.5, P=0->3): joined buf1={s_c0.buffer_tank_temperature:.4f}->{s_c3.buffer_tank_temperature:.4f} "
        f"(d={s_c3.buffer_tank_temperature - s_c0.buffer_tank_temperature:+.4f} K) | "
        f"total enthalpy P=0:{e_c0:.4f} -> P=3:{e_c3:.4f} kWh (dE={e_c3 - e_c0:+.4f}) | "
        f"sep d={s_c3_sep.buffer_tank_temperature - s_c0_sep.buffer_tank_temperature:+.4f} K"
    )
    print(f"RESULT coupling_flux_calls={calls} count")
    print(f"RESULT wood_minus_buf_overshoot_k={overshoot_base:.4f} K")
    print(f"RESULT pert_sep_overshoot_k={overshoot_pert:.4f} K")
    print(f"RESULT buf_drop_35l_p1_k={drop_35_base:.4f} K")
    print(f"RESULT pert_sep_buf_drop_35l_k={drop_35_pert:.4f} K")
    print(f"RESULT buf_drop_500l_p3_k={drop_500_def:.4f} K")
    print(f"RESULT pert_sep_buf_drop_500l_k={drop_500_pert:.4f} K")
    print(f"RESULT enthalpy_delta_500l_kwh={e_c3 - e_c0:.4f} kWh")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    main()
