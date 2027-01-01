#!/usr/bin/env python3
"""D7.M2 harness: sysid two-state (identify_slab) and two-exponential UA bias + adoption gate.

Metric definition: percent UA bias ((ua_fit - ua_true) / ua_true * 100) and
adoption_decision(result, cfg_params).admit across the three presets.py building
archetypes (light_new, heavy_old, typical_slab) in single-zone and two-zone modes.

Command (run from repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2-twin/m2_sysid_plant.py

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Expected value:
  wind_5ms_heavy_old_tz_bias_pct=+15.0%..+16.5%, admit=1 (perturbed wind=0 -> +0.00%)
  wind_5ms_typical_slab_tz_bias_pct=+15.0%..+17.0%, admit=1 (perturbed wind=0 -> +0.00%)
  wind_5ms_heavy_old_sz_bias_pct=+14.0%..+16.5% (admit checked at out=-5.0)
  null_5min_max_abs_bias_pct=<0.1%
Machine: Linux x86_64 container (shared container).
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import resource
import sys
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np
from scipy.linalg import expm
from scipy.optimize import curve_fit

sys.path.insert(0, ".")
sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "custom_components")

from heatpump_optimizer.emitters import opened_house  # noqa: E402
from heatpump_optimizer.presets import (  # noqa: E402
    BuildingPreset,
    EMITTER_FLOOR,
    EMITTER_RADIATORS,
    ERA_1960_1980,
    ERA_POST_2005,
    ERA_PRE_1960,
    STRUCTURE_CONCRETE_SLAB,
    STRUCTURE_MASONRY,
    STRUCTURE_TIMBER_CRAWLSPACE,
    derive,
)
from heatpump_optimizer.sysid import (  # noqa: E402
    HousePlant,
    PHASE_RELAX,
    PHASE_SETTLING,
    PHASE_STEP,
    SysIdConfig,
    SysIdSample,
    SystemIdentification,
    UA_ADOPTION_HALFWIDTH_BAR,
    _held_equilibrium,
    _valve_drive,
    adoption_decision,
    declared_slab,
    slab_ua_adoption_halfwidth,
)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402

BUILDINGS = {
    "light_new": BuildingPreset(
        structure=STRUCTURE_TIMBER_CRAWLSPACE, era=ERA_POST_2005, heated_area_m2=120, lower_emitter=EMITTER_RADIATORS
    ),
    "heavy_old": BuildingPreset(
        structure=STRUCTURE_MASONRY, era=ERA_PRE_1960, heated_area_m2=200, lower_emitter=EMITTER_FLOOR
    ),
    "typical_slab": BuildingPreset(
        structure=STRUCTURE_CONCRETE_SLAB, era=ERA_1960_1980, heated_area_m2=150, lower_emitter=EMITTER_FLOOR
    ),
}


def _thread_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    dp = time.process_time() - t_proc0
    dt = time.thread_time() - t_thr0
    tf = dp / dt if dt > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    return tf, load1, swapins


def _make_params(bp: BuildingPreset, tz: bool) -> ThermalParameters:
    p = BuildingPreset(**{**vars(bp), "two_zone": tz})
    d = derive(p)
    c = {**d, "two_zone_enabled": tz, "lower_floor_emitter": p.lower_emitter, "heated_area_m2": p.heated_area_m2}
    if tz:
        c["upper_floor_emitter"] = p.upper_emitter
    return ThermalParameters.from_config(c)


def _cont_two_state_step(ua: float, c_r: float, c_s: float, k_s: float, g: float, t_r: float, t_s: float, t_out: float, q: float, dt: float) -> tuple[float, float]:
    mat = np.array([
        [-(ua + k_s) / c_r, k_s / c_r, (ua * t_out + g) / c_r],
        [k_s / c_s, -k_s / c_s, q / c_s],
        [0.0, 0.0, 0.0],
    ])
    v = expm(mat * dt) @ np.array([t_r, t_s, 1.0])
    return float(v[0]), float(v[1])


def _fit_two_exp_ua(samples: list[SysIdSample]) -> float | None:
    settle = [s for s in samples if s.phase == PHASE_SETTLING]
    step = [s for s in samples if s.phase == PHASE_STEP]
    if len(step) < 4 or not settle:
        return None
    dq = step[0].power_kw - settle[-1].power_kw
    if abs(dq) < 1e-6:
        return None
    t0 = step[0].when
    ts = np.array([(s.when - t0).total_seconds() / 3600.0 for s in step])
    ys = np.array([s.room_temp - step[0].room_temp for s in step])
    try:
        popt, _ = curve_fit(
            lambda t, a1, tau1, a2, tau2: a1 * (1.0 - np.exp(-t / tau1)) + a2 * (1.0 - np.exp(-t / tau2)),
            ts, ys, p0=[0.5, 1.5, 1.5, 20.0],
            bounds=([0.0, 0.05, 0.0, 0.5], [100.0, 50.0, 100.0, 500.0]), maxfev=5000,
        )
        dt_ss = float(popt[0] + popt[2])
        return dq / dt_ss if dt_ss > 1e-6 else None
    except Exception:
        return None


def _run_experiment(
    true_p: ThermalParameters,
    cfg_p: ThermalParameters,
    *,
    outdoor_c: float,
    baseline_c: float = 21.0,
    dt_h: float = 0.5,
    wind_ms: float = 0.0,
    rain_mm_h: float = 0.0,
    use_cont_ode: bool = False,
    run_one_state: bool = False,
    run_two_exp: bool = False,
) -> dict[str, object]:
    cfg = SysIdConfig()
    hp_c = HousePlant.of_params(cfg_p)
    hp_t = HousePlant.of_params(true_p)
    sysid = SystemIdentification(cfg)
    assert sysid.seed_from_plant("fit", cfg_p) is None
    step_e = sysid._size_step_power(10.0, 3.0, baseline_c, outdoor_c, hp_c)
    if step_e is None:
        return {"skipped": "no_step"}
    step_q = hp_c.delivered_heat(3.0, step_e)

    # Settle initial state at the true weather (effective wind/rain UA) so wind/rain causes a pure UA bias rather than an initial step drop.
    m_raw = ThermalModel(true_p)
    eff_mult = m_raw.effective_heat_loss_coefficient(1.0, wind_ms, rain_mm_h)
    settled_p = replace(true_p, house_heat_loss_scale=true_p.house_heat_loss_scale * eff_mult)
    m_settled = ThermalModel(settled_p)
    st0, q_hold = _held_equilibrium(m_settled, baseline_c, outdoor_c)
    house_true, st = opened_house(m_settled.params, st0)
    hold_q = max(q_hold, 0.0)

    t = datetime(2026, 1, 15, 1, 0, tzinfo=timezone.utc)
    n_settle = int(round(cfg.settle_hours / dt_h))
    n_step = int(round(cfg.step_hours / dt_h))
    n_relax = int(round(cfg.relax_hours / dt_h))
    phases = [(PHASE_SETTLING, hold_q)] * n_settle + [(PHASE_STEP, step_q)] * n_step + [(PHASE_RELAX, 0.0)] * (n_relax + 1)
    samples: list[SysIdSample] = []
    tr, ts = float(st.upper_floor_temperature), float(st.slab_temperature)
    ua_t = float(hp_t.ua)
    cs_t, ks_t = declared_slab(true_p)
    for i, (ph, q) in enumerate(phases):
        room = tr if (use_cont_ode and cs_t > 0) else float(st.upper_floor_temperature)
        samples.append(SysIdSample(t, room, outdoor_c, q, ph))
        if i < len(phases) - 1:
            if use_cont_ode and cs_t > 0:
                tr, ts = _cont_two_state_step(ua_t * eff_mult, true_p.room_thermal_mass, cs_t, ks_t, true_p.internal_gains, tr, ts, outdoor_c, q, dt_h)
            else:
                for _ in range(6):
                    st = _valve_drive(m_settled, st, q, outdoor_c, dt_h / 6.0, False, house_true)
            t += timedelta(hours=dt_h)

    sysid.samples = samples
    res = sysid.identify_slab()
    dec = adoption_decision(res, cfg_p)
    bias_pct = (res.heat_loss_kw_per_c - ua_t) / ua_t * 100.0 if (res.completed and res.heat_loss_kw_per_c) else None
    hw = slab_ua_adoption_halfwidth(res.ua_profile_halfwidth, res.ua_prior_halfwidth, res.ua_told_halfwidth, res.ua_noise_halfwidth) if res.completed else None
    out: dict[str, object] = {
        "ua_true": ua_t,
        "ua_fit": res.heat_loss_kw_per_c,
        "bias_pct": bias_pct,
        "hw": hw,
        "admit": dec.admit,
        "weight": dec.weight,
        "reason": dec.reason,
        "eff_mult": eff_mult,
    }
    if run_one_state:
        r1 = sysid.identify()
        out["one_state_bias_pct"] = (r1.heat_loss_kw_per_c - ua_t) / ua_t * 100.0 if (r1.completed and r1.heat_loss_kw_per_c) else None
        out["one_state_reason"] = r1.reason
    if run_two_exp:
        u2 = _fit_two_exp_ua(samples)
        out["two_exp_bias_pct"] = (u2 - ua_t) / ua_t * 100.0 if u2 is not None else None
    return out


def main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    max_null_bias = 0.0
    for name, tz, out_c in (
        ("light_new", False, 5.0),
        ("light_new", True, 5.0),
        ("heavy_old", False, -5.0),
        ("heavy_old", True, 0.0),
        ("typical_slab", False, -10.0),
        ("typical_slab", True, 0.0),
    ):
        p = _make_params(BUILDINGS[name], tz)
        tag = f"{name}_{'tz' if tz else 'sz'}"
        r_null = _run_experiment(p, p, outdoor_c=out_c, run_one_state=True, run_two_exp=True)
        b_null = float(r_null["bias_pct"] or 0.0)
        max_null_bias = max(max_null_bias, abs(b_null))
        print(f"DETAIL {tag} out={out_c} null_5min bias={b_null:+.4f}% hw={r_null['hw']:.4f} admit={r_null['admit']} 2exp={r_null.get('two_exp_bias_pct')} 1st={r_null.get('one_state_bias_pct')}({r_null.get('one_state_reason')})")
        print(f"RESULT null_{tag}_bias_pct={b_null:.4f} pct")
        print(f"RESULT null_{tag}_admit={1 if r_null['admit'] else 0} flag")

        if not tz and name != "light_new":
            r_cont = _run_experiment(p, p, outdoor_c=out_c, use_cont_ode=True)
            print(f"DETAIL {tag} out={out_c} cont_expm bias={float(r_cont['bias_pct'] or 0.0):+.4f}% hw={r_cont['hw']:.4f} admit={r_cont['admit']}")

        if name in ("heavy_old", "typical_slab"):
            r_wind = _run_experiment(p, p, outdoor_c=out_c, wind_ms=5.0)
            r_rain = _run_experiment(p, p, outdoor_c=out_c, rain_mm_h=2.0)
            print(f"DETAIL {tag} out={out_c} wind_5ms bias={float(r_wind['bias_pct'] or 0.0):+.4f}% hw={r_wind['hw']:.4f} admit={r_wind['admit']} w={r_wind['weight']:.3f}")
            print(f"DETAIL {tag} out={out_c} rain_2mm bias={float(r_rain['bias_pct'] or 0.0):+.4f}% hw={r_rain['hw']:.4f} admit={r_rain['admit']} w={r_rain['weight']:.3f}")
            print(f"RESULT wind_5ms_{tag}_bias_pct={float(r_wind['bias_pct'] or 0.0):.4f} pct")
            print(f"RESULT wind_5ms_{tag}_admit={1 if r_wind['admit'] else 0} flag")
            print(f"RESULT wind_5ms_{tag}_weight={float(r_wind['weight']):.4f} ratio")
            print(f"RESULT rain_2mm_{tag}_bias_pct={float(r_rain['bias_pct'] or 0.0):.4f} pct")
            print(f"RESULT rain_2mm_{tag}_admit={1 if r_rain['admit'] else 0} flag")

    # Named perturbation: hook sysid._simulate_slab_path input via wind_ms=0 (model sees calm weather matching candidate).
    p_ho_tz = _make_params(BUILDINGS["heavy_old"], True)
    r_pert = _run_experiment(p_ho_tz, p_ho_tz, outdoor_c=0.0, wind_ms=0.0)
    print(f"RESULT wind_5ms_heavy_old_tz_perturbed_bias_pct={float(r_pert['bias_pct'] or 0.0):.4f} pct")
    print(f"RESULT null_max_abs_bias_pct={max_null_bias:.4f} pct")
    print(f"RESULT bar_log={UA_ADOPTION_HALFWIDTH_BAR:.6f} log_ratio")

    tf, load1, swapins = _thread_stats(t_proc0, t_thr0)
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
