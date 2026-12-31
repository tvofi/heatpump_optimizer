#!/usr/bin/env python3
"""D2.M5 cross-covariate harness: white, quantised_0.1C, and drifting noise.

Metric: error absorbed by ``house_heat_loss_scale``, ``internal_gains_profile``,
and ``solar_aperture`` when learners run together across ``white``,
``quantised_0.1C``, and ``drifting`` noise with:
  (a) zero genuine internal gains under ``JointGainsMoments`` /
      ``fold_house_heat_loss_step`` (checking whether ``house_heat_loss_samples``
      gates joint gains updates and EIV/drift bias in ``ua_hat`` and ``g_hat``),
  (b) a +20 % COP error or +1.0 K outdoor offset driving ``_fold_aperture``
      during sunlit intervals and feeding back into ``house_heat_loss_scale``.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_cross_covariate.py [--perturb]
Expected: under zero bias in covariates, ``house_heat_loss_scale`` ~ 1.0,
``internal_gains_profile`` ~ true gains, ``solar_aperture.scale`` ~ 1.0 across
all three noise regimes.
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
import math
import resource
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

import numpy as np

from heatpump_optimizer import const
from heatpump_optimizer import fabric_learning as fl
from heatpump_optimizer import thermal_learning as tl
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.heat_energy import HeatEnergyMeter
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _apply_noise(arr: np.ndarray, noise_mode: str, sigma: float, drift_per_step: float, rng: np.random.Generator) -> np.ndarray:
    if noise_mode == "white":
        return arr + rng.normal(0.0, sigma, arr.size)
    if noise_mode == "quantised_0.1C":
        return np.round((arr + rng.normal(0.0, sigma, arr.size)) * 10.0) / 10.0
    if noise_mode == "drifting":
        return arr + np.arange(arr.size, dtype=float) * drift_per_step + rng.normal(0.0, sigma * 0.5, arr.size)
    raise ValueError(noise_mode)


def _run_joint_regime(noise_mode: str, *, true_ua: float = 0.25, base_ua: float = 0.20, cap: float = 8.0, true_g: float = 0.35, cop_err: float = 1.0, out_err_c: float = 0.0, perturb: bool = False) -> None:
    rng = np.random.default_rng(42)
    n_steps = 480  # 10 days at 30 min dark steps
    dt_h = 0.5
    t_in_true = 21.0
    t_out_true = np.array([2.0 - 6.0 * math.sin(2.0 * math.pi * i / 48.0) - 4.0 * math.sin(2.0 * math.pi * i / 240.0) for i in range(n_steps + 1)])
    t_in_series = np.full(n_steps + 1, t_in_true, dtype=float)
    # Add realistic indoor variation so dT varies within hour-of-day
    t_in_series += 0.3 * np.sin(2.0 * math.pi * np.arange(n_steps + 1) / 96.0)
    t_in_meas = _apply_noise(t_in_series, noise_mode, sigma=0.05, drift_per_step=0.002, rng=rng)
    t_out_meas = t_out_true + out_err_c

    params = ThermalParameters(
        heat_loss_coefficient=base_ua,
        room_thermal_mass=cap,
        internal_gains=0.35,
        solar_aperture_scale=1.0,
        two_zone_enabled=False,
    )
    moments = fl.JointGainsMoments()
    scale = 1.0
    profile: list[float] | None = None
    t0 = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    for i in range(n_steps):
        prev_t = t0 + timedelta(hours=dt_h * i)
        # True room heat balance over interval i
        dT_true = t_in_series[i] - t_out_true[i]
        q_hp_true = max(0.0, true_ua * dT_true - true_g)
        q_hp_believed = q_hp_true * cop_err
        t_in_next_true = t_in_series[i] + (q_hp_true + true_g - true_ua * dT_true) * dt_h / cap
        # Predicted next room temp using believed (scale, profile, q_hp_believed, t_out_meas)
        hour = prev_t.hour
        g_cur = profile[hour] if profile is not None else params.internal_gains
        dT_meas = t_in_meas[i] - t_out_meas[i]
        t_pred = t_in_meas[i] + (q_hp_believed + g_cur - base_ua * scale * dT_meas) * dt_h / cap
        # Residual uses noisy measurement at i+1 (or clean if perturbed)
        t_obs_next = t_in_next_true if perturb else t_in_meas[i + 1]
        residual = float(t_obs_next - t_pred)
        step = fl.fold_house_heat_loss_step(
            moments,
            scale,
            profile,
            params,
            prev_t,
            residual,
            float(dT_meas),
            dt_h,
            joint_enabled=True,
            fallback=(lambda: None, lambda: profile),
        )
        if step is not None:
            _, scale, profile = step

    ua_hat = base_ua * scale
    ua_err_pct = (ua_hat - true_ua) / true_ua * 100.0
    g_mean = float(np.mean(profile)) if profile is not None else params.internal_gains
    g_err_kw = g_mean - true_g
    tag = f"{noise_mode}_cop{int(cop_err * 100)}_out{int(out_err_c * 10)}"
    print(
        f"RESULT joint_{tag}_ua_err_pct={ua_err_pct:.2f} pct\n"
        f"RESULT joint_{tag}_scale={scale:.4f} ratio\n"
        f"RESULT joint_{tag}_g_mean_kw={g_mean:.4f} kw\n"
        f"RESULT joint_{tag}_g_err_kw={g_err_kw:.4f} kw"
    )


def _run_aperture_cross(noise_mode: str, *, ua_err: float = 1.0, cop_err: float = 1.0, perturb: bool = False) -> None:
    cfg = {
        const.CONF_SOLAR_APERTURE_LEARNING_ENABLED: True,
        const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    }
    params = ThermalParameters.from_config(cfg)
    params.heat_loss_coefficient = 0.20
    params.room_thermal_mass = 8.0
    model = ThermalModel(params)
    ecfg = EntryConfig.from_mapping(cfg)
    ports = tl.LearningPorts(
        config=lambda: ecfg,
        params=lambda: model.params,
        state=lambda: SimpleNamespace(outdoor_temperature=0.0, buffer_tank_temperature=35.0),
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

    class _FakeStore:
        def __init__(self, *a: object, **kw: object) -> None:
            self.data = None

    rng = np.random.default_rng(7)
    with mock.patch.object(tl, "QuarantiningStore", _FakeStore):
        lrn = tl.ThermalLearning(None, "ap_cross", HeatEnergyMeter(), ports)  # type: ignore[arg-type]
        n = 120
        dt_h = 0.5
        irr = np.array([200.0 + 350.0 * abs(math.sin(2.0 * math.pi * i / 12.0)) for i in range(n)])
        noise = _apply_noise(np.zeros(n), noise_mode, sigma=0.05, drift_per_step=0.005, rng=rng)
        ua_true = 0.20 * (1.0 if perturb else ua_err)
        cop_b = 1.0 if perturb else cop_err
        q_hp = 3.0
        for i in range(n):
            q_sol_true = model.compute_solar_gain(float(irr[i]))
            q_sol_mod = model.compute_solar_gain(float(irr[i])) * lrn.solar_aperture["scale"]
            # Residual caused by unmodeled UA error + COP error (true solar == modelled base solar!)
            surplus_kw = (q_sol_true - q_sol_mod) + (0.20 - ua_true) * 20.0 + q_hp * (1.0 - cop_b)
            residual = surplus_kw * dt_h / 8.0 + float(noise[i])
            lrn._fold_aperture(SimpleNamespace(solar_radiation=float(irr[i])), residual, dt_h)  # type: ignore[arg-type]
        print(
            f"RESULT aperture_{noise_mode}_ua{int(ua_err*100)}_cop{int(cop_err*100)}_scale={lrn.solar_aperture['scale']:.4f} ratio\n"
            f"RESULT aperture_{noise_mode}_ua{int(ua_err*100)}_cop{int(cop_err*100)}_n={lrn.solar_aperture['n']:.0f} count"
        )


def _run_aperture_constant_offset(noise_mode: str, *, offset_kw: float = -1.0, perturb: bool = False) -> None:
    """Zero-slope constant surplus test isolating _fold_aperture's mx/my=0 warm-up bias."""
    cfg = {
        const.CONF_SOLAR_APERTURE_LEARNING_ENABLED: True,
        const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    }
    params = ThermalParameters.from_config(cfg)
    params.heat_loss_coefficient = 0.20
    params.room_thermal_mass = 8.0
    model = ThermalModel(params)
    ecfg = EntryConfig.from_mapping(cfg)
    ports = tl.LearningPorts(
        config=lambda: ecfg,
        params=lambda: model.params,
        state=lambda: SimpleNamespace(outdoor_temperature=0.0, buffer_tank_temperature=35.0),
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

    class _FakeStore:
        def __init__(self, *a: object, **kw: object) -> None:
            self.data = None

    rng = np.random.default_rng(11)
    n = 120
    noise = (
        np.zeros(n)
        if noise_mode == "clean"
        else _apply_noise(np.zeros(n), noise_mode, sigma=0.03, drift_per_step=0.0, rng=rng)
    )
    # Perturb: raise SOLAR_APERTURE_MIN_SAMPLES so the warm-up transient finishes before first update
    min_n_cm = (
        mock.patch.object(tl, "SOLAR_APERTURE_MIN_SAMPLES", 100)
        if perturb
        else mock.patch.dict(os.environ, {})
    )
    with min_n_cm, mock.patch.object(tl, "QuarantiningStore", _FakeStore):
        lrn = tl.ThermalLearning(None, "ap_const", HeatEnergyMeter(), ports)  # type: ignore[arg-type]
        scale_at_30 = 1.0
        for i in range(n):
            irr = 200.0 + 350.0 * abs(math.sin(2.0 * math.pi * i / 12.0))
            q_true = model.compute_solar_gain(irr)
            q_mod = q_true * lrn.solar_aperture["scale"]
            residual = (q_true - q_mod + offset_kw) * 0.5 / 8.0 + float(noise[i])
            lrn._fold_aperture(SimpleNamespace(solar_radiation=irr), residual, 0.5)  # type: ignore[arg-type]
            if i == 29:
                scale_at_30 = lrn.solar_aperture["scale"]
        print(
            f"RESULT aperture_const_{noise_mode}_n30_scale={scale_at_30:.4f} ratio\n"
            f"RESULT aperture_const_{noise_mode}_n120_scale={lrn.solar_aperture['scale']:.4f} ratio\n"
            f"RESULT aperture_const_{noise_mode}_n30_err_pct={(scale_at_30 - 1.0) * 100:.2f} pct"
        )


def _check_joint_bypass_gate() -> None:
    """Test whether fold_house_heat_loss_step checks house_heat_loss_samples gate."""
    params = ThermalParameters(heat_loss_coefficient=0.20, room_thermal_mass=8.0, internal_gains=0.35, two_zone_enabled=False)
    moments = fl.JointGainsMoments()
    t0 = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    for i in range(205):
        dt_val = 15.0 + 6.0 * math.sin(2.0 * math.pi * i / 37.0)
        moments.add(i % 24, t0 + timedelta(hours=0.5 * i), dt_val, 0.35 - 0.25 * dt_val, 0.5)
    out = fl.fold_house_heat_loss_step(
        moments, 1.0, None, params, t0 + timedelta(hours=103.0), 0.0, 20.0, 0.5,
        joint_enabled=True, fallback=(lambda: None, lambda: None),
    )
    moved = out is not None and out[2] is not None
    print(f"RESULT joint_updates_profile_without_house_sample_gate={int(moved)} flag")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    print(f"RESULT perturb={int(args.perturb)} flag")
    _run_aperture_constant_offset("clean", offset_kw=-1.0, perturb=args.perturb)
    for nm in ("white", "quantised_0.1C", "drifting"):
        _run_joint_regime(nm, perturb=args.perturb)
        _run_joint_regime(nm, cop_err=1.2, perturb=args.perturb)
        _run_joint_regime(nm, out_err_c=1.0, perturb=args.perturb)
        _run_aperture_cross(nm, ua_err=1.0, cop_err=1.0, perturb=args.perturb)
        _run_aperture_cross(nm, ua_err=1.25, cop_err=1.0, perturb=args.perturb)
        _run_aperture_cross(nm, ua_err=1.0, cop_err=1.2, perturb=args.perturb)
        _run_aperture_constant_offset(nm, offset_kw=-1.0, perturb=args.perturb)
    _check_joint_bypass_gate()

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
