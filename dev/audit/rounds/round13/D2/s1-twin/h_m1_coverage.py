#!/usr/bin/env python3
"""D2.M1 coverage harness: 177 fast enumerator cells (all except store-bounds x50).

Covers:
  - energy-conservation x50 (zero-loss exact per-step enthalpy check + DHW store check + wood_coil no-draw check)
  - dt-invariance x50 (4x15min vs 1x1h + O(dt) refinement on throttled layouts)
  - power-monotone x50 (11-point sweep across [0, max_electrical_power])
  - buffer-cap-rate x5 (all 5 layouts above cap at P=0 and P=max)
  - batch-parity x7 (space_only, dhw, valve, wood, coil, external_heat, pv)
  - switch-back-slab x15 (5 layouts x 3 combi_tank presets: coordinator/meter checks)

Note: store-bounds x50 runs in h_m1_store_bounds.py via golden.capture.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s1-twin/h_m1_coverage.py
Expected: zero failures on energy-conservation, power-monotone, buffer-cap-rate, batch-parity.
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
from datetime import datetime, timedelta, timezone

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np
import tests.golden as g
from profiles import DT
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
from heatpump_optimizer.emitters import buffer_capacity
from heatpump_optimizer.inputs import InputReading
from heatpump_optimizer.pump_mode import MODE_DHW, MODE_HEAT, ModeCapability
from heatpump_optimizer.pump_signals import MODE_SOURCE_LIVE, PumpSignals
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
    WeatherSeries,
    delivered_heat_kw,
    dhw_charge_kw,
    dhw_draw_scale,
    outlet_bounded_kw,
    store_as_two_tanks,
)
from heatpump_optimizer.valve_store import buffer_loss_kw, two_tank_active
from heatpump_optimizer.zone_groups import zone_arrays, zone_temperatures
from heatpump_optimizer.zone_physics import nzone_substeps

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


def _enthalpy(model: ThermalModel, state: ThermalState) -> float:
    p = model.params
    zones = zone_arrays(p.zones)
    air, slab = zone_temperatures(p, state)
    e = float(np.dot(zones.c_air, air))
    for k in range(len(zones.c_air)):
        if zones.is_slab[k]:
            e += float(zones.c_slab[k] * slab[k])
    e += buffer_capacity(p) * float(state.buffer_tank_temperature)
    if two_tank_active(p, state):
        e += float(p.wood_tank_thermal_mass * state.wood_tank_temperature)
    return e


def _check_energy_conservation() -> tuple[int, int, float, float]:
    fails = 0
    max_err = 0.0
    for name, spec in g.SCENARIOS.items():
        built = g.make(**spec)
        p = built["optimizer"].model.params
        st0 = built["state"]
        out0 = float(built["outdoor"][0])
        ext0 = 2.0 if name in g.EXTERNAL_HEAT_SCENARIOS else 0.0
        pw0 = float(p.max_electrical_power * 0.7)
        p_zero = replace(
            p,
            heat_loss_coefficient=0.0,
            upper_floor_heat_loss=0.0,
            lower_floor_heat_loss=0.0,
            internal_gains=0.0,
            internal_gains_profile=None,
        )
        st_z = replace(st0, solar_radiation=0.0)
        throttled = p_zero.mixing_valve_mode in ("manual", "smart_read", "smart_write")
        two_tank = two_tank_active(p_zero, st_z)
        n_sub = nzone_substeps(p_zero, zone_arrays(p_zero.zones), DT, two_tank)
        if not throttled:
            m = ThermalModel(p_zero)
            s1 = m.simulate_step(st_z, pw0, out0, 0.0, 0.0, 0.0, DT, ext0)
            cop = m.compute_cop(out0, None, None)
            q_hp = float(delivered_heat_kw(p_zero, cop, pw0))
            bl = float(buffer_loss_kw(p_zero, st_z.buffer_tank_temperature))
            err = (_enthalpy(m, s1) - _enthalpy(m, st_z)) - (q_hp + ext0 - m._step_buffer_refused - bl) * DT
        else:
            p_z2 = replace(
                p_zero,
                cop_flow_carnot=False,
                buffer_room_current=float(st_z.buffer_tank_temperature),
                tank_room_temp=float(st_z.wood_tank_temperature or p_zero.tank_room_temp),
            )
            m = ThermalModel(p_z2)
            # Use dt_small so explicit-Euler tank has n_sub=1 (exact step-start standing loss)
            sub_dt = DT / n_sub
            s_cur = st_z
            err = 0.0
            for _ in range(n_sub):
                s_nxt = m.simulate_step(s_cur, pw0, out0, 0.0, 0.0, 0.0, sub_dt, ext0)
                cop = m.compute_cop(out0, None, None)
                q_hp = float(delivered_heat_kw(p_z2, cop, pw0))
                bl = float(buffer_loss_kw(p_z2, s_cur.buffer_tank_temperature))
                wl = float(m._step_wood_loss_kw) if two_tank else 0.0
                rhs = (q_hp + ext0 - m._step_buffer_refused - m._step_wood_refused - bl - wl) * sub_dt
                err += (_enthalpy(m, s_nxt) - _enthalpy(m, s_cur)) - rhs
                s_cur = s_nxt
        max_err = max(max_err, abs(err))
        if not math.isfinite(err) or abs(err) > 1e-9:
            fails += 1
            print(f"  ENERGY FAIL {name}: err={err:+.3e} n_sub={n_sub}")

    dhw_fails = 0
    for name, spec in g.SCENARIOS.items():
        built = g.make(**spec)
        model = built["optimizer"].model
        p = model.params
        st0 = built["state"]
        out0 = float(built["outdoor"][0])
        dw0 = float(p.max_electrical_power * 0.5)
        q_in = dhw_charge_kw(model, st0.dhw_temperature, dw0, out0, None, dw0)
        store = p.dhw_store
        t1 = model.simulate_dhw_step(st0.dhw_temperature, q_in, 8.0, DT)
        q_in_eff = outlet_bounded_kw(p, store, q_in, st0.dhw_temperature, DT) if p.pump_max_outlet_c is not None else q_in
        loss = store.ua_kw_per_c * (st0.dhw_temperature - store.ambient_c)
        dE = store.capacity_kwh_per_c * (t1 - st0.dhw_temperature)
        rhs = (q_in_eff - model._step_dhw_draw_kw - loss - model._step_dhw_refused + model._step_dhw_floor_injected) * DT
        if abs(dE - rhs) > 1e-9:
            dhw_fails += 1

    # Pure wood_coil conservation with zero emitter draw
    bc = g.make(**g.SCENARIOS["wood_coil"])
    p_cz = replace(
        bc["optimizer"].model.params,
        heat_loss_coefficient=0.0,
        upper_floor_heat_loss=0.0,
        lower_floor_heat_loss=0.0,
        internal_gains=0.0,
        buffer_room_current=40.0,
        tank_room_temp=55.0,
        dhw_cooling_rate=0.0,
        cop_flow_carnot=False,
    )
    mc = ThermalModel(p_cz)
    st_cz = replace(
        bc["state"],
        room_temperature=55.0,
        slab_temperature=55.0,
        upper_floor_temperature=55.0,
        lower_floor_temperature=55.0,
        dhw_temperature=35.0,
        wood_tank_temperature=55.0,
        buffer_tank_temperature=40.0,
        solar_radiation=0.0,
    )
    tr_c = mc.simulate_trajectory_with_dhw(
        st_cz, np.array([0.0]), np.array([0.0]), WeatherSeries(outdoor_temps=np.array([0.0])), dt_hours=DT, dhw_draw_rates=np.array([2.0])
    )
    sc = dhw_draw_scale(35.0, p_cz.dhw_inlet_reference)
    dhw_loss = p_cz.dhw_store.ua_kw_per_c * (35.0 - p_cz.dhw_store.ambient_c) * DT
    dE_wc = (
        p_cz.wood_tank_thermal_mass * (tr_c.wood[1] - tr_c.wood[0])
        + p_cz.dhw_store.capacity_kwh_per_c * (tr_c.dhw[1] - tr_c.dhw[0])
    )
    wc_err = abs(dE_wc - (-sc * 2.0 * DT - dhw_loss))
    if wc_err > 1e-9:
        fails += 1
        print(f"  WOOD_COIL NO-DRAW FAIL: err={wc_err:.3e}")
    return len(g.SCENARIOS), fails + dhw_fails, max_err, float(wc_err)


def _check_dt_invariance() -> tuple[int, float, float, float]:
    max_unthrottled_room = 0.0
    max_unthrottled_buf = 0.0
    max_throttled = 0.0
    for name, spec in g.SCENARIOS.items():
        built = g.make(**spec)
        model = built["optimizer"].model
        p = model.params
        st0 = built["state"]
        out0 = float(built["outdoor"][0])
        w0, r0, sun0 = float(built["wind"][0]), float(built["rain"][0]), float(built["solar"][0])
        ext0 = 2.0 if name in g.EXTERNAL_HEAT_SCENARIOS else 0.0
        pw0 = float(p.max_electrical_power * 0.6)
        s1 = model.simulate_step(st0, pw0, out0, w0, r0, sun0, 1.0, ext0)
        s4 = st0
        for _ in range(4):
            s4 = model.simulate_step(s4, pw0, out0, w0, r0, sun0, 0.25, ext0)
        throttled = p.mixing_valve_mode in ("manual", "smart_read", "smart_write")
        room_d = max(
            abs(s1.room_temperature - s4.room_temperature),
            abs(s1.slab_temperature - s4.slab_temperature),
            abs(s1.upper_floor_temperature - s4.upper_floor_temperature),
            abs(s1.lower_floor_temperature - s4.lower_floor_temperature),
        )
        buf_d = abs(s1.buffer_tank_temperature - s4.buffer_tank_temperature)
        wood_d = 0.0 if s1.wood_tank_temperature is None or s4.wood_tank_temperature is None else abs(s1.wood_tank_temperature - s4.wood_tank_temperature)
        if throttled:
            max_throttled = max(max_throttled, room_d, buf_d, wood_d)
        else:
            max_unthrottled_room = max(max_unthrottled_room, room_d)
            max_unthrottled_buf = max(max_unthrottled_buf, buf_d)

    # Check O(dt) convergence on worst throttled scenario (valve_upper_direct_slab)
    b_vu = g.make(**g.SCENARIOS["valve_upper_direct_slab"])
    m_vu = b_vu["optimizer"].model
    st_vu = b_vu["state"]
    pw_vu = float(m_vu.params.max_electrical_power * 0.6)
    o_vu, w_vu, r_vu, sun_vu = float(b_vu["outdoor"][0]), float(b_vu["wind"][0]), float(b_vu["rain"][0]), float(b_vu["solar"][0])
    prev = None
    ref = st_vu
    for _ in range(256):
        ref = m_vu.simulate_step(ref, pw_vu, o_vu, w_vu, r_vu, sun_vu, 1.0 / 256, 0.0)
    gaps = []
    for k in (1, 4, 16, 64):
        s = st_vu
        for _ in range(k):
            s = m_vu.simulate_step(s, pw_vu, o_vu, w_vu, r_vu, sun_vu, 1.0 / k, 0.0)
        gaps.append(abs(s.buffer_tank_temperature - ref.buffer_tank_temperature))
    print(f"  dt-convergence valve_upper_direct_slab buffer gap vs k=256: {[round(x, 4) for x in gaps]}")
    return len(g.SCENARIOS), max_unthrottled_room, max_unthrottled_buf, max_throttled


def _check_power_monotone() -> tuple[int, int]:
    fails = 0
    for name, spec in g.SCENARIOS.items():
        built = g.make(**spec)
        model = built["optimizer"].model
        p = model.params
        st0 = built["state"]
        out0 = float(built["outdoor"][0])
        w0, r0, sun0 = float(built["wind"][0]), float(built["rain"][0]), float(built["solar"][0])
        ext0 = 2.0 if name in g.EXTERNAL_HEAT_SCENARIOS else 0.0
        powers = np.linspace(0.0, p.max_electrical_power, 11)
        states = [model.simulate_step(st0, float(pw), out0, w0, r0, sun0, DT, ext0) for pw in powers]
        for field in ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature", "buffer_tank_temperature", "wood_tank_temperature"):
            vals = [getattr(s, field) for s in states]
            if any(v is None for v in vals):
                continue
            if float(np.min(np.diff(vals))) < -1e-12:
                fails += 1
                print(f"  MONO FAIL {name} {field}: min_diff={float(np.min(np.diff(vals))):.3e}")
    return len(g.SCENARIOS), fails


def _check_buffer_cap_rate() -> tuple[int, int]:
    fails = 0
    cases = {
        TOPOLOGY_NO_VALVE: ("winter_single_no_dhw", False),
        TOPOLOGY_SINGLE_TANK_VALVE: ("valve_storage", False),
        TOPOLOGY_SLAB_SHUNT: ("valve_storage", False),
        TOPOLOGY_TWO_TANK_4WAY: ("wood_two_tank", True),
        TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: ("valve_upper_direct_slab", False),
    }
    for layout, (sc_name, is_2t) in cases.items():
        built = g.make(**g.SCENARIOS[sc_name])
        p = built["optimizer"].model.params
        st0 = built["state"]
        cap = p.buffer_charge_max_c
        p_l = replace(p, topology_layout_override=layout)
        m = ThermalModel(p_l)
        st_hi = replace(st0, buffer_tank_temperature=cap + 5.0, wood_tank_temperature=(100.0 if is_2t else None))
        s_off = m.simulate_step(st_hi, 0.0, 0.0, dt_hours=DT, external_heat_kw=0.0)
        off_ref = m._step_buffer_refused
        if s_off.buffer_tank_temperature > cap + 5.0 + 1e-12 or off_ref > 1e-12:
            fails += 1
            print(f"  CAP FAIL {layout} P=0: buf={s_off.buffer_tank_temperature:.4f} ref={off_ref:.4f}")
        s_on = m.simulate_step(st_hi, p_l.max_electrical_power, 0.0, dt_hours=DT, external_heat_kw=(10.0 if is_2t else 0.0))
        on_ref = m._step_buffer_refused
        if s_on.buffer_tank_temperature > cap + 5.0 + 1e-12:
            fails += 1
            print(f"  CAP FAIL {layout} P=max: buf={s_on.buffer_tank_temperature:.4f} > {cap+5.0}")
        print(f"  cap-rate {layout:24s} cap={cap:.1f} | P=0: buf1={s_off.buffer_tank_temperature:.2f} ref={off_ref:.3f} | P=max: buf1={s_on.buffer_tank_temperature:.2f} ref={on_ref:.3f}")
    return len(cases), fails


def _check_batch_parity_7() -> tuple[int, int]:
    fails = 0
    mapping = [
        ("space_only", "winter_single_no_dhw"),
        ("dhw", "winter_single_dhw"),
        ("valve", "valve_storage"),
        ("wood", "wood_two_tank"),
        ("coil", "wood_coil"),
        ("external_heat", "external_heat_active"),
        ("pv", "shoulder"),
    ]
    for input_name, sc_name in mapping:
        built = g.make(**g.SCENARIOS[sc_name])
        model = built["optimizer"].model
        p = model.params
        st0 = built["state"]
        n = len(built["prices"]) if input_name == "pv" else min(16, len(built["prices"]))
        pw = np.linspace(0.0, p.max_electrical_power, n)
        pw[::3] = 0.0
        out = np.asarray(built["outdoor"][:n], dtype=float)
        wind = np.asarray(built["wind"][:n], dtype=float)
        rain = np.asarray(built["rain"][:n], dtype=float)
        sun = np.asarray(built["solar"][:n], dtype=float)
        ext = g.external_heat_for(n) if input_name in ("wood", "coil", "external_heat") else None
        pv = g.pv_surplus_for(n, built["solar"]) if input_name == "pv" else None
        w = WeatherSeries(outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, external_heat_kw=ext)

        # Scalar step loop vs simulate_trajectory_batch (B=1 and B=5)
        s = st0
        sc = {k: [getattr(s, f)] for k, f in (("room", "room_temperature"), ("slab", "slab_temperature"), ("upper", "upper_floor_temperature"), ("lower", "lower_floor_temperature"), ("buffer", "buffer_tank_temperature"))}
        if s.wood_tank_temperature is not None:
            sc["wood"] = [s.wood_tank_temperature]
        for i in range(n):
            s = model.simulate_step(s, float(pw[i]), float(out[i]), float(wind[i]), float(rain[i]), float(sun[i]), DT, 0.0 if ext is None else float(ext[i]))
            sc["room"].append(s.room_temperature)
            sc["slab"].append(s.slab_temperature)
            sc["upper"].append(s.upper_floor_temperature)
            sc["lower"].append(s.lower_floor_temperature)
            sc["buffer"].append(s.buffer_tank_temperature)
            if "wood" in sc:
                sc["wood"].append(s.wood_tank_temperature)

        bmat = np.tile(pw, (5, 1))
        bmat[1] = pw * 0.5
        bmat[2] = 0.0
        bmat[4] = np.roll(pw, 1)
        tr1 = model.simulate_trajectory_batch(st0, pw[None], w, dt_hours=DT)
        tr5 = model.simulate_trajectory_batch(st0, bmat, w, dt_hours=DT)
        ok = True
        max_d = 0.0
        for tag, tr in (("B=1", tr1), ("B=5", tr5)):
            for k, arr in sc.items():
                if tr[k] is None:
                    ok = False
                    fails += 1
                    print(f"  PARITY FAIL {input_name} ({tag}) {k} is None")
                    continue
                d = float(np.max(np.abs(np.asarray(arr) - tr[k][0])))
                max_d = max(max_d, d)
                if d > 1e-12:
                    ok = False
                    fails += 1
                    print(f"  PARITY FAIL {input_name} ({tag}) {k} max_diff={d:.3e}")
        # Extra check for coil & dhw: simulate_dhw_only vs simulate_trajectory_with_dhw
        extra_note = f" max_diff={max_d:.3e}"
        if input_name in ("dhw", "coil"):
            dw = np.full(n, 1.5)
            dr = np.full(n, 0.4)
            tr_w = model.simulate_trajectory_with_dhw(st0, np.zeros(n), dw, w, dt_hours=DT, dhw_draw_rates=dr)
            if input_name == "dhw":
                dhw_only = model.simulate_dhw_only(st0.dhw_temperature, dw, out, dr, dt_hours=DT)
                if not np.array_equal(dhw_only, tr_w.dhw):
                    ok = False
                    fails += 1
                    print(f"  PARITY FAIL {input_name} dhw_only vs with_dhw")
                extra_note += " +dhw_only_exact"
            else:
                extra_note += f" +with_dhw_end={tr_w.dhw[-1]:.2f}"
        if input_name == "pv" and pv is not None:
            extra_note += f" +pv_max={float(np.max(pv)):.2f}kW"
        print(f"  batch-parity {input_name:14s} ({sc_name:22s}): ok={ok}{extra_note}")
    return len(mapping), fails


def _check_switch_back_slab_15() -> int:
    t0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
    t1 = t0 + timedelta(minutes=15)
    t2 = t1 + timedelta(minutes=15)
    sig_h = lambda since: PumpSignals(mode=ModeCapability(key=MODE_HEAT, space_heat=True, dhw=False, cooling=False, label="h"), mode_observed=True, mode_source=MODE_SOURCE_LIVE, mode_changed_at=since)
    sig_d = lambda since: PumpSignals(mode=ModeCapability(key=MODE_DHW, space_heat=False, dhw=True, cooling=False, label="d"), mode_observed=True, mode_source=MODE_SOURCE_LIVE, mode_changed_at=since)
    checked = 0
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
            meter = heat_energy.HeatEnergyMeter()
            meter.observe_cycle(t0, sig_h(t0 - timedelta(hours=1)), InputReading("h", "sensor.h", 10.0), None, 15, (0.1, 1.0), p, 50.0, False)
            meter.observe_cycle(t1, sig_d(t0 + timedelta(minutes=2)), InputReading("h", "sensor.h", 11.0), None, 15, (0.1, 1.0), p, 52.0, False)
            meter.observe_cycle(t2, sig_h(t1 + timedelta(minutes=10)), InputReading("h", "sensor.h", 12.0), None, 15, (0.1, 1.0), p, 53.0, False)
            s_mid = meter.slab_space_split((0.0, 2.0), space_heat=True, mode_observed=True, capacity_kwh_per_c=p.dhw_store.capacity_kwh_per_c)
            kw_mid = float(draw_range.space_draw_kw(None, 3.0, (s_mid.space, s_mid.dhw), shared=False, space_served=s_mid.served))
            assert abs(kw_mid - 1.0) < 1e-9, (layout, combi, kw_mid)
            checked += 1
    return checked


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    sw0 = _swapins()

    print("=== energy-conservation (50 + wood_coil no-draw) ===")
    n_ec, ec_fails, ec_max_err, wc_err = _check_energy_conservation()
    print("=== dt-invariance (50) ===")
    n_dt, dt_u_room, dt_u_buf, dt_thr_max = _check_dt_invariance()
    print("=== power-monotone (50) ===")
    n_pm, pm_fails = _check_power_monotone()
    print("=== buffer-cap-rate (5) ===")
    n_bc, bc_fails = _check_buffer_cap_rate()
    print("=== batch-parity (7) ===")
    n_bp, bp_fails = _check_batch_parity_7()
    print("=== switch-back-slab (15 dated control) ===")
    n_sb = _check_switch_back_slab_15()

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-12)
    tf = dt_proc / dt_thr
    sw = max(0, _swapins() - sw0)
    total_cells = n_ec + n_dt + n_pm + n_bc + n_bp + n_sb

    print(f"RESULT cells_examined={total_cells} count")
    print(f"RESULT energy_conservation_fails={ec_fails} count")
    print(f"RESULT energy_conservation_max_err_kwh={ec_max_err:.3e} kWh")
    print(f"RESULT wood_coil_nodraw_err_kwh={wc_err:.3e} kWh")
    print(f"RESULT dt_unthrottled_room_max_k={dt_u_room:.3e} K")
    print(f"RESULT dt_unthrottled_buf_max_k={dt_u_buf:.3e} K")
    print(f"RESULT dt_throttled_max_k={dt_thr_max:.4f} K")
    print(f"RESULT power_monotone_fails={pm_fails} count")
    print(f"RESULT buffer_cap_rate_fails={bc_fails} count")
    print(f"RESULT batch_parity_fails={bp_fails} count")
    print(f"RESULT switchback_dated_cells_ok={n_sb} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={sw} count")


if __name__ == "__main__":
    main()
