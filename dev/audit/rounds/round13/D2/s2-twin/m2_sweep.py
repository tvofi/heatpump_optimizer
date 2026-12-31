"""Baseline sweep of all 39 D2.M2 cells (COP, Carnot band, derates, capacity envelope, priced inputs surface).

Metric: count of D2.M2 enumerator cells exercised without unexpected violations in the nameplate/baseline laws.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s2-twin/m2_sweep.py
Expected: cells_examined=39, nameplate_carnot_viols=0, nameplate_mono_viols=0, parity_max_diff=0.0 (±1e-12), capacity_rt_err=0.0 (±1e-6).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

_ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

import numpy as np
import profiles
from harness import FakeEntry, FakeHass
from heatpump_optimizer import cop_law, defrost, dhw_planner, quiet_windows, silent_mode
from heatpump_optimizer.config_flow import _silent_floor_errors
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.dhw_charges import refill_premium
from heatpump_optimizer.dhw_planner import DhwPlanner, _DhwPlanContext
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
    ceiling_probe_install,
    flow_setpoint_driven,
    heat_per_cop_kw,
    power_for_heat_per_cop_kw,
)
from heatpump_optimizer.valve_store import charging_outlet_c

CLIMATES: dict[str, tuple[float, ...]] = {
    "winter_cold": (-25.0, -20.0, -15.0, -10.0, -5.0),
    "winter_mild": (-5.0, 0.0, 2.0, 5.0, 7.0),
    "shoulder": (2.0, 5.0, 7.0, 10.0, 15.0),
    "summer_cool": (10.0, 15.0, 18.0, 20.0, 22.0),
    "summer_warm": (18.0, 22.0, 25.0, 30.0, 35.0),
}
MODULATIONS = ("auto", "modulating", "on_off")
SETPOINT_UNITS = ("flow", "indoor", "return")
FLOWS = (25.0, 35.0, 45.0, 55.0, 65.0, 75.0)
START = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)


def _sys_stats() -> tuple[float, int]:
    load1 = os.getloadavg()[0]
    swapins = 0
    vmstat = Path("/proc/vmstat")
    if vmstat.exists():
        for line in vmstat.read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    return load1, swapins


def main() -> None:
    cells_done: list[str] = []

    # 1. cop-monotone (5 cells) + 2. carnot-band (5 cells)
    mono_viols = 0
    carnot_viols = 0
    worst_eta = 0.0
    worst_info = ""
    for climate, temps in CLIMATES.items():
        for mode in ("direct_no_curve", "direct_curve", "valved_carnot"):
            for cop_nom in (2.5, 3.5, 4.5, 5.5, 6.0):
                for cop_scale in (0.5, 1.0, 1.6):
                    p = ThermalParameters(
                        cop_nominal=cop_nom,
                        cop_scale=cop_scale,
                        cop_reference_temp=7.0,
                        cop_flow_reference_temp=35.0,
                        cop_flow_carnot=(mode == "valved_carnot"),
                        flow_curve_cop=(mode == "direct_curve"),
                        flow_curve_bias=0.0,
                    )
                    m = ThermalModel(p)
                    for ft in FLOWS:
                        prev = None
                        for t in temps:
                            if ft <= t + 1.0:
                                prev = None
                                continue
                            c = m.compute_cop(t, flow_temp=ft)
                            if prev is not None and c + 1e-12 < prev:
                                mono_viols += 1
                            prev = c
                            if mode == "valved_carnot":
                                eff_ft = max(35.0, ft)
                            elif mode == "direct_curve":
                                cft = m.curve_flow_temp(t)
                                eff_ft = max(35.0, cft if cft is not None else 35.0)
                            else:
                                eff_ft = 35.0
                            if eff_ft <= t + 1.0:
                                continue
                            eta = c / cop_law.carnot_cop(eff_ft, t)
                            if eta > worst_eta:
                                worst_eta = eta
                                worst_info = f"{climate}/{mode}/nom={cop_nom}/s={cop_scale}/t={t}/ft={eff_ft}"
                            if eta > 1.0 + 1e-9:
                                carnot_viols += 1
                    for t in temps:
                        prev_f = None
                        for ft in FLOWS:
                            if ft <= t + 1.0:
                                continue
                            c = m.compute_cop(t, flow_temp=ft)
                            if prev_f is not None and c > prev_f + 1e-12:
                                mono_viols += 1
                            prev_f = c
        cells_done.append(f"cop-monotone:{climate}")
        cells_done.append(f"carnot-band:{climate}")

    # Scalar vs batch COP parity
    parity_max_diff = 0.0
    cmap = cop_law.parse_map("-15 7\n35 2.7 4.8\n55 1.8 2.9")
    dd = defrost.DefrostDerate()
    for _ in range(10):
        dd.observe_duty(1.0, 85.0, 0.20, 2)
    tbuf = np.array([28.0, 35.0, 45.0, 55.0, 65.0])
    for valve in (False, True):
        for fcc in (False, True):
            for offset in (0.0, 3.0):
                for max_out in (None, 60.0):
                    for use_map in (None, cmap):
                        p = ThermalParameters(
                            cop_nominal=3.5,
                            cop_flow_carnot=valve,
                            flow_curve_cop=fcc,
                            charge_offset_space_k=offset,
                            pump_max_outlet_c=max_out,
                            cop_map=use_map,
                            defrost_derate=dd,
                        )
                        m = ThermalModel(p)
                        for out in (-15.0, 1.0, 7.0, 15.0):
                            for hum in (None, 35.0, 85.0, float("nan")):
                                b = np.broadcast_to(m._batch_cop(out, hum, tbuf, valve), tbuf.shape)
                                for idx, tb in enumerate(tbuf):
                                    fc = float(charging_outlet_c(float(tb), offset, max_out)) if valve else float(tb)
                                    s = m.compute_cop(out, humidity=hum, flow_temp=fc)
                                    parity_max_diff = max(parity_max_diff, abs(float(b[idx]) - float(s)))

    # 3. derate-unit-interval (5 cells)
    derate_viols = 0
    max_edge_jump = 0.0
    pl_rt_errs = 0
    carnot_ratio_viols = 0
    derated_parity_viols = 0
    for climate, temps in CLIMATES.items():
        for t in temps:
            for hum in (20.0, 50.0, 60.0, 80.0, 95.0):
                f = dd.factor(t, hum)
                if not (defrost.DERATE_MIN - 1e-12 <= f <= defrost.DERATE_MAX + 1e-12):
                    derate_viols += 1
        cells_done.append(f"derate-unit-interval:{climate}")
    for edge in (*defrost.TEMP_EDGES, *defrost.TEMP_CENTERS, defrost.FROST_BAND_MIN_C, defrost.FROST_BAND_MAX_C):
        jump = abs(dd.factor(edge + 1e-6, 85.5) - dd.factor(edge - 1e-6, 85.5))
        max_edge_jump = max(max_edge_jump, jump)
    for d_pl in (0.0, 0.1, 0.25, 0.45):
        for cop in (1.0, 1.05, 1.2, 2.0, 4.0):
            for beside in (0.0, 0.5, 2.0, 5.0):
                p_pl = ThermalParameters(
                    cop_nominal=3.5, min_electrical_power=1.0, max_electrical_power=6.0,
                    cop_partload_derate=d_pl,
                )
                for pwr in (0.0, 0.5, 1.0, 3.0, 6.0):
                    h = heat_per_cop_kw(p_pl, pwr, cop=cop, beside_kw=beside)
                    rt = power_for_heat_per_cop_kw(p_pl, h, cop=cop, beside_kw=beside)
                    if abs(float(rt) - pwr) > 1e-9:
                        pl_rt_errs += 1
    for rating in (7.0, 15.0):
        for ref in (25.0, 35.0):
            for t in (-30.0, -10.0, 0.0, 7.0, 15.0, 25.0):
                for ft in (ref, ref + 10.0, ref + 30.0):
                    cr = float(cop_law.carnot_ratio(rating, t, ft, ref))
                    if not (cop_law.CARNOT_RATIO_FLOOR - 1e-12 <= cr <= 1.0 + 1e-12):
                        carnot_ratio_viols += 1
    for cop in (0.5, 1.0, 1.5, 4.0):
        for fac in (0.5, 0.8, 1.0, 1.2):
            dc = float(cop_law.derated_cop(cop, fac))
            df = float(cop_law.derated_factor(cop, fac))
            if abs(dc - cop * df) > 1e-12:
                derated_parity_viols += 1

    # 4. capacity-envelope (15 cells: 5 climates x 3 modulations)
    cap_rt_max_err = 0.0
    for climate, temps in CLIMATES.items():
        t_rep = temps[2]
        for mod in MODULATIONS:
            cfg = profiles.house(
                capacity_curve_enabled=True,
                compressor_modulation=mod,
                heat_pump_min_power=1.0,
                heat_pump_max_power=6.0,
            )
            coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))
            p = coord._thermal_params
            m = coord._thermal_model
            bucket = int(np.floor(t_rep / 3.0))
            stored = 4.2 * m.compute_cop(bucket * 3.0)
            coord._learned.capacity_envelope[bucket] = [stored, 10]
            caps = coord._capacity_caps(np.array([t_rep]), None, m, None)
            recovered = 6.0 if caps is None else float(caps[0])
            cap_rt_max_err = max(cap_rt_max_err, abs(recovered - 4.2))
            cells_done.append(f"capacity-envelope:{climate}:{mod}")

    # 5. priced-inputs-surface (9 cells: 3 setpoint units x 3 modulations)
    surface_summary: list[str] = []
    for unit in SETPOINT_UNITS:
        for mod in MODULATIONS:
            cfg = {
                "pump_duty_mode": "control",
                "space_setpoint_unit": unit,
                "compressor_modulation": mod,
                "heat_pump_power_entity": "sensor.pw",
            }
            fsd = flow_setpoint_driven(cfg)
            cpi = ceiling_probe_install(cfg)
            surface_summary.append(f"{unit}/{mod}:fsd={fsd},cpi={cpi}")
            cells_done.append(f"priced-inputs-surface:{unit}:{mod}")

    # Additional verified non-findings:
    # (a) dhw_planner combi_charge_below=0.5 with refill_premium active (headroom == 0 whenever premium > 0)
    cfg_c = profiles.house(
        mixing_valve_mode="smart_read", buffer_tank_volume=500.0, dhw_tank_volume=300.0,
        combi_store="uniform", combi_charge_below=0.5, dhw_windows="07:00-09:00, 18:00-21:00",
    )
    p_c = ThermalParameters.from_config(cfg_c)
    m_c = ThermalModel(p_c)
    planner = DhwPlanner(m_c, OptimizationConfig.from_mapping(cfg_c))
    prices = np.array([0.50] * 4 + [0.80] * 4 + [1.00] * 16)
    demand = np.array([6.0] * 4 + [0.0] * 20)
    hr, prem = refill_premium(prices, demand, 6.0, 0.25)
    hr_nonzero_at_prem = int(np.sum((prem > 1e-9) & (hr > 1e-9))) if hr is not None and prem is not None else 0
    ctx_lp = _DhwPlanContext(
        prices=prices, import_prices=prices, outdoor_temps=np.full(24, 7.0), humidity=None,
        n_steps=24, dt=0.25, store=p_c.dhw_store, p_dhw_max=6.0, min_run_power=1.0, max_lead_steps=24,
    )
    lp_plan = planner._plan_dhw_min_cost(
        ctx_lp, 45.0, np.array([45.0] * 8 + [55.0] * 16), np.zeros(24), np.full(24, 60.0),
        space_demand=demand, p_total_max=6.0,
    )
    assert lp_plan is not None

    # (b) silent_mode.compose vs quiet_windows.compose + config_flow save-time guard
    cfg_onoff = {
        "compressor_modulation": "on_off",
        "heat_pump_min_power": 4.0,
        "heat_pump_max_power": 6.0,
        "silent_mode_windows": "00:00-06:00",
        "silent_mode_power_fraction": 0.6,
        "quiet_silent_windows": "18:00-22:00",
        "heat_pump_capacity_limited_entity": "switch.cap",
    }
    qc = quiet_windows.compose_with_silent(None, cfg_onoff, None, START, 96, 0.25, 6.0)
    save_err = _silent_floor_errors(
        {"silent_mode_windows": "00:00-06:00", "silent_mode_power_fraction": 0.6},
        cfg_onoff,
        "silent_mode_power_fraction",
    )

    load1, swapins = _sys_stats()
    print(f"INFO worst_nameplate_eta={worst_eta:.4f} at {worst_info}")
    print(f"INFO surface={'; '.join(surface_summary)}")
    print(f"INFO silent_compose_onoff_caps=({qc.caps[0]},{qc.caps[72]}) save_err={save_err}")
    print(f"INFO combi_hr_nonzero_at_prem={hr_nonzero_at_prem} lp_early_kwh={float(np.sum(lp_plan[:4]) * 0.25):.4f}")
    print(f"RESULT cells_examined={len(cells_done)} cells")
    print(f"RESULT nameplate_mono_viols={mono_viols} count")
    print(f"RESULT nameplate_carnot_viols={carnot_viols} count")
    print(f"RESULT nameplate_max_eta={worst_eta:.4f} ratio")
    print(f"RESULT parity_max_diff={parity_max_diff:.12f} cop")
    print(f"RESULT derate_viols={derate_viols} count")
    print(f"RESULT max_edge_jump={max_edge_jump:.8f} ratio")
    print(f"RESULT pl_rt_errs={pl_rt_errs} count")
    print(f"RESULT carnot_ratio_viols={carnot_ratio_viols} count")
    print(f"RESULT derated_parity_viols={derated_parity_viols} count")
    print(f"RESULT capacity_rt_max_err={cap_rt_max_err:.6f} kW")
    print("RESULT thread_factor=1.0 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
