#!/usr/bin/env python3
"""D2-s1-71: series_lift negative store draw and emitter delivery loss.

Metric: negative_store_kw = max(0, source_kw - emitter_kw) when series_lift
is active with a capped second source (positive when the second source dumps
heat into the buffer tank and cuts emitter delivery below the source-off case).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h71_series_lift.py
Expected (baseline): negative_store_kw > 0 (5.0000 kW on 1z-floor, emit=0.0000 vs 3.0829 source-off); tolerance ±1e-3 kW.
Perturbation: raise buf0 from 24.0 C to 35.0 C (above ret) -> negative_store_kw drops to 0.0 kW.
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

import math
import sys
import time
from dataclasses import replace
from unittest import mock

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import tests.golden as g
from profiles import DT
from heatpump_optimizer import valve_store
from heatpump_optimizer.thermal_model import ThermalModel
from heatpump_optimizer.valve_store import SourceStep, nzone_flow_set
from heatpump_optimizer.zone_groups import zone_loss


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
    orig_series_lift = valve_store.series_lift

    def spy_series_lift(*args, **kwargs):
        nonlocal calls
        calls += 1
        return orig_series_lift(*args, **kwargs)

    with mock.patch.object(valve_store, "series_lift", side_effect=spy_series_lift):
        base_vs = g.make(**g.SCENARIOS["valve_storage"])
        p_vs, st_vs = base_vs["optimizer"].model.params, base_vs["state"]
        p_s = replace(
            p_vs,
            buffer_max_temp=70.0,
            heat_loss_coefficient=0.0,
            upper_floor_heat_loss=0.0,
            lower_floor_heat_loss=0.0,
            internal_gains=0.0,
            cop_flow_carnot=False,
            buffer_room_current=28.0,
        )

        # Case 1: 1z-floor, hold_temp_c=None, buf0=24.0 < ret
        p_1f = replace(
            p_s,
            two_zone_enabled=False,
            lower_floor_emitter="floor",
            mixing_valve_mode="manual",
            buffer_tank_volume=300.0,
            heat_loss_coefficient=0.25,
            slab_heat_transfer=0.8,
            buffer_room_current=24.0,
        )
        m_1f = ThermalModel(p_1f)
        st_1f = replace(
            st_vs,
            room_temperature=20.0,
            slab_temperature=21.0,
            buffer_tank_temperature=24.0,
            solar_radiation=0.0,
        )
        fl_f = nzone_flow_set(p_1f, zone_loss(m_1f, [0.0], [0.0]), [-10.0], [None])[0]
        ret_f = fl_f - max(0.0, fl_f - 21.0) * (5.0 / p_1f.emitter_design_delta_t_floored)

        s_off = m_1f.simulate_step(st_1f, 0.0, -10.0, dt_hours=DT, source=None)
        emit_off = m_1f._step_emitter_kwh / DT
        s_cap5 = m_1f.simulate_step(
            st_1f, 0.0, -10.0, dt_hours=DT, source=SourceStep(5.0, None, 5.0)
        )
        emit_cap5 = m_1f._step_emitter_kwh / DT
        src_cap5 = m_1f._step_source_kw
        store_cap5 = emit_cap5 - src_cap5
        neg_store_base = max(0.0, -store_cap5)

        s_inf = m_1f.simulate_step(
            st_1f, 0.0, -10.0, dt_hours=DT, source=SourceStep(math.inf, None, 5.0)
        )
        emit_inf = m_1f._step_emitter_kwh / DT
        src_inf = m_1f._step_source_kw

        # Perturbation: raise buf0 above ret (24.0 -> 35.0 C)
        st_1f_hi = replace(st_1f, buffer_tank_temperature=35.0)
        m_1f.simulate_step(
            st_1f_hi, 0.0, -10.0, dt_hours=DT, source=SourceStep(5.0, None, 5.0)
        )
        emit_hi = m_1f._step_emitter_kwh / DT
        src_hi = m_1f._step_source_kw
        neg_store_pert = max(0.0, -(emit_hi - src_hi))

        # Case 2: 1z-rad, hold_temp_c=45.0, buf0=28.0, cap=0.1 vs None
        p_1r = replace(
            p_s,
            two_zone_enabled=False,
            lower_floor_emitter="radiators",
            mixing_valve_mode="manual",
            buffer_tank_volume=300.0,
            heat_loss_coefficient=0.25,
        )
        m_1r = ThermalModel(p_1r)
        st_1r = replace(st_vs, room_temperature=20.0, buffer_tank_temperature=28.0, solar_radiation=0.0)
        s_1r_off = m_1r.simulate_step(st_1r, 0.0, -10.0, dt_hours=DT, source=None)
        emit_1r_off = m_1r._step_emitter_kwh / DT
        s_1r_01 = m_1r.simulate_step(
            st_1r, 0.0, -10.0, dt_hours=DT, source=SourceStep(0.1, 45.0, 5.0)
        )
        emit_1r_01 = m_1r._step_emitter_kwh / DT

        # Case 3: valve_storage (2z), hold_temp_c=45.0, buf0=28.0, cap=0.1 vs None
        m_vs = ThermalModel(p_s)
        st_2z = replace(
            st_vs,
            room_temperature=21.0,
            slab_temperature=22.0,
            upper_floor_temperature=21.0,
            lower_floor_temperature=21.0,
            buffer_tank_temperature=28.0,
            solar_radiation=0.0,
        )
        m_vs.simulate_step(st_2z, 0.0, -10.0, dt_hours=DT, source=None)
        emit_2z_off = m_vs._step_emitter_kwh / DT
        m_vs.simulate_step(st_2z, 0.0, -10.0, dt_hours=DT, source=SourceStep(0.1, 45.0, 5.0))
        emit_2z_01 = m_vs._step_emitter_kwh / DT

        # Case 4: 35L small buffer, hold_temp_c=45.0, buf0=22.0, cap=0.5 vs None
        p_sm = replace(p_1r, buffer_tank_volume=35.0)
        m_sm = ThermalModel(p_sm)
        st_sm = replace(st_1r, buffer_tank_temperature=22.0)
        m_sm.simulate_step(st_sm, 0.0, -10.0, dt_hours=DT, source=None)
        emit_sm_off = m_sm._step_emitter_kwh / DT
        s_sm_05 = m_sm.simulate_step(
            st_sm, 0.0, -10.0, dt_hours=DT, source=SourceStep(0.5, 45.0, 5.0)
        )
        emit_sm_05 = m_sm._step_emitter_kwh / DT
        src_sm_05 = m_sm._step_source_kw

        # Case 5: Direct series_lift call with single circuit below return
        d_st, d_src = valve_store.series_lift(
            [(5.0, 22.0)], 40.0, 22.0, lambda d: min(d, 0.5), SourceStep(1.0, 40.0, 5.0), 14.0
        )

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)

    print(
        f"1z-floor flow_set={fl_f:.2f} ret={ret_f:.2f} buf0=24.0 | "
        f"off: emit={emit_off:.4f} buf1={s_off.buffer_tank_temperature:.4f} slab1={s_off.slab_temperature:.4f} | "
        f"cap5: emit={emit_cap5:.4f} src={src_cap5:.4f} store={store_cap5:+.4f} "
        f"buf1={s_cap5.buffer_tank_temperature:.4f} slab1={s_cap5.slab_temperature:.4f}"
    )
    print(
        f"1z-floor cap=inf: emit={emit_inf:.4f} src={src_inf:.4f} "
        f"store={emit_inf - src_inf:+.4f} buf1={s_inf.buffer_tank_temperature:.4f}"
    )
    print(
        f"1z-rad buf0=28.0: off emit={emit_1r_off:.4f} room1={s_1r_off.room_temperature:.4f} | "
        f"cap0.1 emit={emit_1r_01:.4f} room1={s_1r_01.room_temperature:.4f}"
    )
    print(f"2z valve_storage buf0=28.0: off emit={emit_2z_off:.4f} | cap0.1 emit={emit_2z_01:.4f}")
    print(
        f"35L buf0=22.0: off emit={emit_sm_off:.4f} | "
        f"cap0.5 emit={emit_sm_05:.4f} src={src_sm_05:.4f} buf1={s_sm_05.buffer_tank_temperature:.4f}"
    )
    print(f"direct series_lift: store={float(d_st[0]):+.4f} src={float(d_src[0]):.4f} sum={float(d_st[0] + d_src[0]):.4f}")
    print(f"RESULT series_lift_calls={calls} count")
    print(f"RESULT negative_store_kw={neg_store_base:.4f} kW")
    print(f"RESULT negative_store_pert_buf35_kw={neg_store_pert:.4f} kW")
    print(f"RESULT floor_emit_off_kw={emit_off:.4f} kW")
    print(f"RESULT floor_emit_cap5_kw={emit_cap5:.4f} kW")
    print(f"RESULT floor_emit_deficit_kw={emit_off - emit_cap5:.4f} kW")
    print(f"RESULT floor_buf_rise_k={s_cap5.buffer_tank_temperature - 24.0:.4f} K")
    print(f"RESULT rad_emit_drop_pct={(emit_1r_01 - emit_1r_off) / emit_1r_off * 100.0:.2f} %")
    print(f"RESULT valve2z_emit_drop_pct={(emit_2z_01 - emit_2z_off) / emit_2z_off * 100.0:.2f} %")
    print(f"RESULT direct_store_kw={float(d_st[0]):.4f} kW")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    main()
