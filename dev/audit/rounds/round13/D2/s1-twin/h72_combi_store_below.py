#!/usr/bin/env python3
"""D2-s1-72: _with_dhw_power static midpoint tank_c and missing outlet_bounded_kw.

Metric: max_buffer_gap_k = max(|batch_buffer - with_dhw_buffer|) over a 96-step
combi-uniform day comparing optimizer._with_dhw_power + simulate_trajectory_batch
against ThermalModel.simulate_trajectory_with_dhw.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h72_combi_store_below.py
Expected (baseline): max_buffer_gap_k > 0 (~2.7951 K, +0.8106 kWh); tolerance ±1e-3 K.
Perturbation: set dhw_charge_below = 0.0 -> max_buffer_gap_k drops to 0.0 K.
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
from profiles import DT
from heatpump_optimizer import optimizer
from heatpump_optimizer.const import COMBI_CHARGE_BELOW_UNIFORM
from heatpump_optimizer.emitters import buffer_capacity
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries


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
    calls = 0
    orig_fn = optimizer._with_dhw_power

    def spy_with_dhw_power(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig_fn(*args, **kwargs)

    with mock.patch.object(optimizer, "_with_dhw_power", side_effect=spy_with_dhw_power):
        base_vs = g.make(**g.SCENARIOS["valve_storage"])
        p_vs, st_vs = base_vs["optimizer"].model.params, base_vs["state"]
        p_cb = replace(
            p_vs,
            one_store=True,
            dhw_enabled=True,
            dhw_charge_below=COMBI_CHARGE_BELOW_UNIFORM,
            dhw_effectiveness=0.85,
            dhw_tank_volume=250.0,
            buffer_tank_volume=250.0,
            pump_max_outlet_c=60.0,
            charge_offset_dhw_k=5.0,
            buffer_max_temp=65.0,
            cop_flow_carnot=True,
            dhw_cooling_rate=0.1,
            buffer_cooling_rate=0.1,
        )
        m_cb = ThermalModel(p_cb)
        n = 96
        sp = np.full(n, 1.0)
        dw = np.zeros(n)
        dw[8:20] = 2.5
        dw[52:64] = 2.5
        w_base = WeatherSeries(outdoor_temps=np.full(n, -5.0))
        st_cb = replace(st_vs, dhw_temperature=58.0, buffer_tank_temperature=35.0, solar_radiation=0.0)
        w_opt = optimizer._with_dhw_power(w_base, dw, m_cb, sp)
        tr_batch = m_cb.simulate_trajectory_batch(st_cb, sp[None], w_opt, dt_hours=DT)
        tr_dhw = m_cb.simulate_trajectory_with_dhw(
            st_cb, sp, dw, w_base, dt_hours=DT, dhw_draw_rates=np.full(n, 0.2)
        )
        buf_gap = tr_batch["buffer"][0] - tr_dhw.buffer
        idx = int(np.argmax(np.abs(buf_gap)))
        max_buf_gap_k = float(abs(buf_gap[idx]))
        signed_buf_gap_k = float(buf_gap[idx])
        buf_gap_kwh = float(buffer_capacity(p_cb) * signed_buf_gap_k)
        max_room_gap_k = float(np.max(np.abs(tr_batch["room"][0] - tr_dhw.room)))

        # 8-step sweep across initial DHW tank temperatures
        dw8 = np.array([3.0, 3.0, 3.0, 3.0, 0.0, 0.0, 0.0, 0.0])
        sp8 = np.full(8, 1.0)
        w8 = WeatherSeries(outdoor_temps=np.full(8, -5.0))
        sweep_gaps = {}
        for dhw0 in (35.0, 58.0, 59.5):
            st8 = replace(st_cb, dhw_temperature=dhw0)
            w8_opt = optimizer._with_dhw_power(w8, dw8, m_cb, sp8)
            tb8 = m_cb.simulate_trajectory_batch(st8, sp8[None], w8_opt, dt_hours=DT)
            td8 = m_cb.simulate_trajectory_with_dhw(st8, sp8, dw8, w8, dt_hours=DT)
            g8 = tb8["buffer"][0] - td8.buffer
            i8 = int(np.argmax(np.abs(g8)))
            sweep_gaps[dhw0] = float(g8[i8])

        # Perturbation: dhw_charge_below = 0.0
        p_pert = replace(p_cb, dhw_charge_below=0.0)
        m_pert = ThermalModel(p_pert)
        w_pert = optimizer._with_dhw_power(w_base, dw, m_pert, sp)
        tb_pert = m_pert.simulate_trajectory_batch(st_cb, sp[None], w_pert, dt_hours=DT)
        td_pert = m_pert.simulate_trajectory_with_dhw(
            st_cb, sp, dw, w_base, dt_hours=DT, dhw_draw_rates=np.full(n, 0.2)
        )
        pert_gap_k = float(np.max(np.abs(tb_pert["buffer"][0] - td_pert.buffer)))

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(
        f"96-step combi uniform max buffer gap: {signed_buf_gap_k:+.4f} K "
        f"({buf_gap_kwh:+.4f} kWh) at step {idx} "
        f"(batch={tr_batch['buffer'][0, idx]:.3f}, with_dhw={tr_dhw.buffer[idx]:.3f}, dhw={tr_dhw.dhw[idx]:.3f})"
    )
    for dhw0, val in sweep_gaps.items():
        print(f"8-step dhw0={dhw0:.1f}: signed_buf_gap={val:+.4f} K")
    print(f"RESULT with_dhw_power_calls={calls} count")
    print(f"RESULT max_buffer_gap_k={max_buf_gap_k:.4f} K")
    print(f"RESULT signed_buffer_gap_k={signed_buf_gap_k:.4f} K")
    print(f"RESULT buffer_gap_kwh={buf_gap_kwh:.4f} kWh")
    print(f"RESULT max_room_gap_k={max_room_gap_k:.4f} K")
    print(f"RESULT pert_below0_buffer_gap_k={pert_gap_k:.4f} K")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    main()
