#!/usr/bin/env python3
"""D2.M5 sysid-bias harness: white, quantised_0.1C, and drifting noise.

Metric: UA relative bias, adoption rate, and halfwidth coverage of
``sysid.SystemIdentification.identify_slab`` (production path) and
``identify`` (labeled harness-only path) across noise regimes
``white``, ``quantised_0.1C``, and ``drifting``, plus:
  (a) single 0.01 C step collapsing ``_reading_noise_attenuation`` on a
      0.1 C-quantised series (and flipping ``adoption_decision``),
  (b) unmeasured-COP bias (``power_bias``) and outdoor offset passing
      ``adoption_decision`` with small reported ``ua_told_halfwidth``,
  (c) negative ``gains_kw`` in ``[-0.5, 0.0)`` clipped to ``0.0`` while
      interval terms evaluate at unclipped ``best_x``.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_sysid_bias.py [--perturb]
Expected (zero bias): UA error ~0 %, adoption gate blocks >= 10 % biased fits.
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
import resource
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

import numpy as np

from heatpump_optimizer import sysid as sysid_mod
from heatpump_optimizer.sysid import (
    SysIdConfig,
    SysIdSample,
    SystemIdentification,
    UA_ADOPTION_HALFWIDTH_BAR,
    _reading_noise_attenuation,
    _simulate_slab_path,
    adoption_decision,
    slab_ua_adoption_halfwidth,
)
from heatpump_optimizer.thermal_model import ThermalParameters


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _sim(
    *,
    ua: float = 0.18,
    c_r: float = 4.0,
    c_s: float = 8.0,
    k_s: float = 1.0,
    gains_kw: float = 0.3,
    t_out: float = -5.0,
    step_kw: float = 6.0,
    dt_h: float = 0.25,
    n_settle: int = 4,
    n_step: int = 8,
    n_relax: int = 8,
    t_r0: float = 20.5,
    power_bias: float = 1.0,
    out_bias: float = 0.0,
    noise_mode: str = "clean",
    sigma: float = 0.02,
    drift_c_per_h: float = 0.04,
    outlier_step: bool = False,
    seed: int = 1,
) -> tuple[list[SysIdSample], ThermalParameters]:
    rng = np.random.default_rng(seed)
    phases = (
        [(sysid_mod.PHASE_SETTLING, 0.0)] * n_settle
        + [(sysid_mod.PHASE_STEP, step_kw)] * n_step
        + [(sysid_mod.PHASE_RELAX, 0.0)] * n_relax
    )
    t0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
    n_int = len(phases)
    times = [t0 + timedelta(hours=dt_h * i) for i in range(n_int + 1)]
    rooms = np.asarray(
        _simulate_slab_path(
            ua,
            c_r,
            gains_kw,
            (c_s, k_s),
            t_r0,
            np.full(n_int, t_out, dtype=float),
            np.array([p for _, p in phases], dtype=float),
            np.full(n_int, dt_h, dtype=float),
            None,
            np.zeros(n_int, dtype=bool),
        ),
        dtype=float,
    )
    if noise_mode == "white":
        rooms = rooms + rng.normal(0.0, sigma, rooms.size)
    elif noise_mode == "quantised_0.1C":
        rooms = np.round((rooms + rng.normal(0.0, sigma, rooms.size)) * 10.0) / 10.0
        if outlier_step and rooms.size > 4:
            rooms[3] = round(rooms[3] + 0.01, 4)
    elif noise_mode == "drifting":
        rooms = rooms + drift_c_per_h * np.arange(rooms.size, dtype=float) * dt_h + rng.normal(0.0, sigma, rooms.size)
    elif noise_mode != "clean":
        raise ValueError(noise_mode)

    pows = [p * power_bias for _, p in phases] + [0.0]
    phs = [ph for ph, _ in phases] + ["relax"]
    samples = [
        SysIdSample(
            when=times[i],
            room_temp=float(rooms[i]),
            outdoor_temp=float(t_out + out_bias),
            power_kw=float(pows[i]),
            phase=phs[i],
        )
        for i in range(rooms.size)
    ]
    emitter = "radiators" if c_s == 0.0 else "floor"
    params = ThermalParameters(
        heat_loss_coefficient=ua,
        room_thermal_mass=c_r,
        slab_thermal_mass=c_s,
        slab_heat_transfer=k_s,
        two_zone_enabled=False,
        lower_floor_emitter=emitter,
        upper_floor_emitter=emitter,
    )
    return samples, params


def _fit_one(label: str, samples: list[SysIdSample], params: ThermalParameters, gains_prior: float = 0.3) -> None:
    si = SystemIdentification(SysIdConfig(gains_prior_kw=gains_prior))
    si.samples = samples
    si._slab_pair = (params.slab_thermal_mass, params.slab_heat_transfer)
    si._slab_prior = (params.heat_loss_coefficient, params.room_thermal_mass)
    res = si.identify_slab()
    dec = adoption_decision(res, params)
    hw = (
        slab_ua_adoption_halfwidth(
            res.ua_profile_halfwidth, res.ua_prior_halfwidth, res.ua_told_halfwidth, res.ua_noise_halfwidth
        )
        if res.completed
        else None
    )
    err = (res.heat_loss_kw_per_c - params.heat_loss_coefficient) / params.heat_loss_coefficient * 100.0 if res.heat_loss_kw_per_c else float("nan")
    hw_pct = float(np.expm1(hw)) * 100.0 if hw is not None else float("nan")
    told_pct = float(np.expm1(res.ua_told_halfwidth)) * 100.0 if res.completed and res.ua_told_halfwidth is not None else float("nan")
    noise_pct = float(np.expm1(res.ua_noise_halfwidth)) * 100.0 if res.completed and res.ua_noise_halfwidth is not None else float("nan")
    print(
        f"RESULT {label}_completed={int(res.completed)} flag\n"
        f"RESULT {label}_admit={int(dec.admit)} flag\n"
        f"RESULT {label}_weight={dec.weight:.4f} ratio\n"
        f"RESULT {label}_ua_err_pct={err:.2f} pct\n"
        f"RESULT {label}_hw_pct={hw_pct:.2f} pct\n"
        f"RESULT {label}_told_hw_pct={told_pct:.2f} pct\n"
        f"RESULT {label}_noise_hw_pct={noise_pct:.2f} pct\n"
        f"RESULT {label}_gains_kw={res.internal_gains_kw}",
        flush=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    print(f"RESULT perturb={int(args.perturb)} flag", flush=True)
    # Perturb: remove power bias / disable drift halfwidth and tighten quantisation step via robust median
    cm_drift = (
        mock.patch.object(sysid_mod, "_slab_drift_bias_halfwidth", return_value=0.0)
        if args.perturb
        else mock.patch.dict(os.environ, {})
    )
    orig_att = sysid_mod._reading_noise_attenuation

    def _median_att(rooms: np.ndarray, error: np.ndarray) -> float:
        steps = np.abs(np.diff(rooms))
        steps = steps[steps > 0.0]
        if steps.size == 0:
            return orig_att(rooms, error)
        q_var = float(np.median(steps)) ** 2 / 12.0
        spread = float(np.var(rooms))
        return sysid_mod.READING_NOISE_WEIGHT * max(float(np.var(error)), q_var) / spread if spread > 0 else float("inf")

    cm_att = (
        mock.patch.object(sysid_mod, "_reading_noise_attenuation", _median_att)
        if args.perturb
        else mock.patch.dict(os.environ, {})
    )

    with cm_drift, cm_att:
        # 1. Three core noise regimes (radiators, high-signal night so fits complete and test the gate)
        for nm, kw in [
            ("white_s002", dict(noise_mode="white", sigma=0.02, seed=10)),
            ("white_s005", dict(noise_mode="white", sigma=0.05, seed=11)),
            ("quant01_clean", dict(noise_mode="quantised_0.1C", sigma=0.0, outlier_step=False)),
            ("quant01_001step", dict(noise_mode="quantised_0.1C", sigma=0.0, outlier_step=True)),
            ("drift_p04", dict(noise_mode="drifting", sigma=0.0, drift_c_per_h=0.04)),
            ("drift_p08", dict(noise_mode="drifting", sigma=0.0, drift_c_per_h=0.08)),
            ("drift_m08", dict(noise_mode="drifting", sigma=0.0, drift_c_per_h=-0.08)),
        ]:
            s, p = _sim(**kw)
            _fit_one(f"rad_{nm}", s, p)

        # 2. Quantisation attenuation collapse (multi-step 0.1 C series where one 0.01 C blip collapses steps.min())
        s_clean_q, p_q = _sim(c_s=8.0, k_s=0.35, c_r=4.0, t_out=-5.0, step_kw=5.5, noise_mode="quantised_0.1C", sigma=0.0, outlier_step=False)
        s_out_q, _ = _sim(c_s=8.0, k_s=0.35, c_r=4.0, t_out=-5.0, step_kw=5.5, noise_mode="quantised_0.1C", sigma=0.0, outlier_step=True)
        r_clean = np.array([x.room_temp for x in s_clean_q])
        r_out = np.array([x.room_temp for x in s_out_q])
        att_clean = sysid_mod._reading_noise_attenuation(r_clean, np.zeros(r_clean.size - 1))
        att_out = sysid_mod._reading_noise_attenuation(r_out, np.zeros(r_out.size - 1))
        print(
            f"RESULT quant_attenuation_clean={att_clean:.6f} log_ua\n"
            f"RESULT quant_attenuation_single_001_step={att_out:.6f} log_ua\n"
            f"RESULT quant_attenuation_drop_ratio={att_out / max(att_clean, 1e-12):.4f} ratio",
            flush=True,
        )

        # 3. Unmeasured-COP bias and outdoor offset bias on admitted radiator plant
        for label, kw in [
            ("cop_bias_p20", dict(power_bias=1.0 if args.perturb else 1.20)),
            ("cop_bias_m20", dict(power_bias=1.0 if args.perturb else 0.80)),
            ("out_bias_p10", dict(out_bias=0.0 if args.perturb else 1.0)),
            ("out_bias_p20", dict(out_bias=0.0 if args.perturb else 2.0)),
        ]:
            s, p = _sim(noise_mode="clean", **kw)
            _fit_one(label, s, p)

        # 4. Slab plant sanity + unmeasured COP bias
        s_sl, p_sl = _sim(c_s=8.0, k_s=1.0, c_r=4.0, t_out=-5.0, step_kw=6.0, noise_mode="clean")
        _fit_one("slab_clean", s_sl, p_sl)

        # 5. Negative gains clipping consistency (best_x[2] in [-0.5, 0.0) passes _slab_refusal)
        s_neg, p_neg = _sim(gains_kw=-0.4, noise_mode="clean")
        _fit_one("gains_neg_clip", s_neg, p_neg, gains_prior=-0.4)

        # 6. Harness-only one-state identify() across all 3 noise regimes (non-production path)
        for nm, extra in [
            ("white", dict(noise_mode="white", sigma=0.05)),
            ("quantised_0.1C", dict(noise_mode="quantised_0.1C", sigma=0.02)),
            ("drifting", dict(noise_mode="drifting", sigma=0.02, drift_c_per_h=0.08)),
        ]:
            errs = []
            for seed in range(5):
                s1, _ = _sim(c_r=10.0, c_s=0.0, k_s=0.0, seed=200 + seed, **extra)
                si = SystemIdentification(SysIdConfig(gains_prior_kw=0.3))
                si.samples = s1
                si._slab_pair = None
                si._slab_prior = None
                r1 = si.identify()
                if r1.completed and r1.heat_loss_kw_per_c is not None:
                    errs.append((r1.heat_loss_kw_per_c - 0.18) / 0.18)
            print(
                f"RESULT harness_only_onestate_{nm}_completed={len(errs)}/5 count\n"
                f"RESULT harness_only_onestate_{nm}_ua_bias_mean_pct={(float(np.mean(errs)) * 100) if errs else float('nan'):.2f} pct",
                flush=True,
            )

        print(f"RESULT adoption_bar_pct={np.expm1(UA_ADOPTION_HALFWIDTH_BAR) * 100:.2f} pct")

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
