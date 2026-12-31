#!/usr/bin/env python3
"""D2.M5 draw-range-censored harness: uncensored vs censored_at_minimum_power.

Metric: learned electrical power floor, ceiling, min/max sources,
``at_running_floor``, ``ceiling_contradicted``, ``ask_evidence``, and
``dhw_approach.km_median`` under uncensored samples versus samples censored
at minimum compressor power.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_draw_range.py [--perturb]
Expected: censored draws at minimum power learn the true floor without
poisoning ``ask_evidence`` or letting a plan-written power ratchet the band.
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
from types import SimpleNamespace
from unittest import mock

from heatpump_optimizer import const
from heatpump_optimizer import dhw_approach
from heatpump_optimizer import draw_range as dr
from heatpump_optimizer.thermal_model import ThermalParameters, probe_install


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _drive(label: str, *, censored: bool, perturb: bool) -> None:
    cfg = {
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
        const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.freq",
        const.CONF_PUMP_DUTY_MODE: const.PUMP_DUTY_MODES[2],
    }
    cap = probe_install(cfg)
    params = ThermalParameters.from_config({**cfg, const.CONF_HEAT_PUMP_MIN_POWER: 0.8, const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
    state = dr.DrawRange()
    t0 = 1_768_435_200.0
    p_min = 0.8 if perturb else 1.6

    for i in range(64):
        ts = t0 + i * 900.0
        if censored:
            asked = 0.8 + (i % 12) * 0.25  # spans [0.8, 3.55] kW; below p_min=1.6 censored at p_min
            drawn = max(p_min, asked)
        else:
            asked = 0.8 + (i % 12) * 0.25
            drawn = asked + (0.04 if i % 2 == 0 else -0.04)
        span = dr.Span(start_s=ts, end_s=ts + 900.0, plan_idle=True, experiment=False, charged=False)
        dr.fold(
            state,
            drawn,
            (asked, 0.0),
            params,
            frozen=False,
            distorted=False,
            defrost=False,
            command=SimpleNamespace(written_c=35.0, gate_c=20.0, ceiling_c=55.0),
            span=span,
        )

    now_s = t0 + 65 * 900.0
    band_off = dr.solve_band(state, params, cap, now_s, applies_floor=False)
    band_on = dr.solve_band(state, params, cap, now_s, applies_floor=True)
    obs_floor = dr.power_floor_kw(state, params)
    ev = dr.ask_evidence(state)
    fl_ev = dr.floor_evidence(state)
    rf = dr.at_running_floor(state, p_min, 0.8)
    print(
        f"RESULT {label}_band_on_min_kw={band_on.min_kw:.4f} kw\n"
        f"RESULT {label}_band_on_min_src={band_on.min_source}\n"
        f"RESULT {label}_band_on_min_reason={band_on.min_reason}\n"
        f"RESULT {label}_band_off_min_kw={band_off.min_kw:.4f} kw\n"
        f"RESULT {label}_band_max_kw={band_on.max_kw:.4f} kw\n"
        f"RESULT {label}_learned_floor_kw={state.floor_kw}\n"
        f"RESULT {label}_floor_evidence={fl_ev}\n"
        f"RESULT {label}_power_floor_kw={obs_floor:.4f} kw\n"
        f"RESULT {label}_ask_evidence={ev}\n"
        f"RESULT {label}_follows_ask={dr.follows_ask(state)}\n"
        f"RESULT {label}_at_running_floor={int(rf)} flag\n"
        f"RESULT {label}_window_len={len(state.samples)} count"
    )

    # Also test plan_writes_power=True (freq control mode) with censored samples
    cfg_freq = {
        **cfg,
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.freq",
        const.CONF_FREQ_CONTROL_MODE: "control",
    }
    cap_freq = probe_install(cfg_freq)
    band_freq = dr.solve_band(state, params, cap_freq, now_s, applies_floor=True)
    print(
        f"RESULT {label}_freq_min_kw={band_freq.min_kw:.4f} kw\n"
        f"RESULT {label}_freq_min_reason={band_freq.min_reason}\n"
        f"RESULT {label}_freq_max_reason={band_freq.reason}"
    )

    # Test floor lifting: 60 samples asked at cfg_min=0.8 (drawn=p_min), then 60 mixed samples [0.8..3.6]
    st_mix = dr.DrawRange()
    for i in range(60):
        ts = t0 + i * 900.0
        asked, drawn = 0.85, p_min
        dr.fold(
            st_mix,
            drawn,
            (asked, 0.0),
            params,
            frozen=False,
            distorted=False,
            defrost=False,
            command=SimpleNamespace(written_c=35.0, gate_c=20.0, ceiling_c=55.0),
            span=dr.Span(start_s=ts, end_s=ts + 900.0, plan_idle=True, experiment=False, charged=False),
        )
    floor_after_60 = st_mix.floor_kw
    for i in range(60, 140):
        ts = t0 + i * 900.0
        asked = 0.85 + (i % 8) * 0.4
        drawn = max(p_min, asked)
        dr.fold(
            st_mix,
            drawn,
            (asked, 0.0),
            params,
            frozen=False,
            distorted=False,
            defrost=False,
            command=SimpleNamespace(written_c=35.0, gate_c=20.0, ceiling_c=55.0),
            span=dr.Span(start_s=ts, end_s=ts + 900.0, plan_idle=True, experiment=False, charged=False),
        )
    bm = dr.solve_band(st_mix, params, cap, t0 + 141 * 900.0, applies_floor=True)
    print(
        f"RESULT {label}_floor_after_60={floor_after_60}\n"
        f"RESULT {label}_mix_min_kw={bm.min_kw:.4f} kw\n"
        f"RESULT {label}_mix_min_reason={bm.min_reason}\n"
        f"RESULT {label}_mix_ask_evidence={dr.ask_evidence(st_mix)}\n"
        f"RESULT {label}_mix_follows_ask={dr.follows_ask(st_mix)}\n"
        f"RESULT {label}_mix_power_floor_kw={dr.power_floor_kw(st_mix, params):.4f} kw"
    )

    # Test ceiling_contradicted with >= 12 ceiling samples (12 at 2.4 kW + 2 at 3.8 kW vs all at 2.4 kW)
    st_ceil = dr.DrawRange()
    for i in range(14):
        ts = t0 + i * 900.0
        d = 2.4 if i < 12 else (2.4 if perturb else 3.8)
        dr.fold(
            st_ceil,
            d,
            (5.0, 0.0),
            params,
            frozen=False,
            distorted=False,
            defrost=False,
            command=SimpleNamespace(written_c=55.0, gate_c=20.0, ceiling_c=55.0),
            ceiling_frozen=False,
            span=dr.Span(start_s=ts, end_s=ts + 900.0, plan_idle=True, experiment=True, charged=False),
        )
    bc = dr.solve_band(st_ceil, params, cap, t0 + 15 * 900.0, applies_floor=True)
    print(
        f"RESULT {label}_ceil_exp_len={len(st_ceil.ceiling)} count\n"
        f"RESULT {label}_ceil_exp_max_kw={bc.max_kw:.4f} kw\n"
        f"RESULT {label}_ceil_exp_max_src={bc.source}\n"
        f"RESULT {label}_ceil_exp_max_reason={bc.reason}\n"
        f"RESULT {label}_ceil_contradicted={int(dr.ceiling_contradicted(st_ceil))} flag"
    )


def _check_km_median(perturb: bool) -> None:
    unc = tuple(dhw_approach.Sample(v, True, True) for v in (1.0, 2.0, 3.0, 4.0, 5.0))
    cen_hi = tuple(
        dhw_approach.Sample(v, p, True)
        for v, p in ((1.0, True), (2.0, True), (3.0, False), (4.0, False), (5.0, False))
    )
    cen_all = tuple(dhw_approach.Sample(v, False, True) for v in (1.0, 2.0, 3.0, 4.0))
    tie_same = tuple(
        dhw_approach.Sample(v, p, True)
        for v, p in ((2.0, False), (2.0, True), (4.0, True), (6.0, True))
    )
    # Exactly S=0.5 with only censored samples later (no later pass)
    half_tail_cen = tuple(
        dhw_approach.Sample(v, p, True)
        for v, p in ((2.0, True), (4.0, False), (10.0, False))
    )
    # Exactly S=0.5 with a later pass at 8.0
    half_tail_pass = tuple(
        dhw_approach.Sample(v, p, True)
        for v, p in ((2.0, True), (4.0, False), (8.0, True))
    )
    # All passed at 3.0
    est_raised = dhw_approach.estimate(cen_all, raised=True)
    est_unraised = dhw_approach.estimate(cen_all, raised=False)
    print(
        f"RESULT km_unc={dhw_approach.km_median(unc)}\n"
        f"RESULT km_cen_hi={dhw_approach.km_median(cen_hi)}\n"
        f"RESULT km_cen_all={dhw_approach.km_median(cen_all)}\n"
        f"RESULT km_tie={dhw_approach.km_median(tie_same)}\n"
        f"RESULT km_half_tail_cen={dhw_approach.km_median(half_tail_cen)}\n"
        f"RESULT km_half_tail_pass={dhw_approach.km_median(half_tail_pass)}\n"
        f"RESULT km_est_all_cen_raised={est_raised}\n"
        f"RESULT km_est_all_cen_unraised={est_unraised}\n"
        f"RESULT km_perturb={int(perturb)} flag"
    )


def _check_post_lift_recovery(perturb: bool) -> None:
    cfg = {
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.flow_sp",
        const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.freq",
        const.CONF_PUMP_DUTY_MODE: const.PUMP_DUTY_MODES[2],
    }
    params = ThermalParameters.from_config({**cfg, const.CONF_HEAT_PUMP_MIN_POWER: 0.8, const.CONF_HEAT_PUMP_MAX_POWER: 5.0})
    st = dr.DrawRange()
    t0 = 1_768_435_200.0
    orig_run_asked = dr.DrawRange._run_asked

    def _run_asked_floor_in_force(
        self_dr: dr.DrawRange, *, ask: tuple[float, float] = (0.0, float("inf")), last: int = dr.WINDOW
    ) -> list[tuple[float, float]]:
        floor = dr.floor_in_force_kw(self_dr)
        start = len(self_dr.samples) - min(last, len(self_dr.samples))
        return [
            (d, a) for d, a, _ in self_dr._evidence(start)
            if a >= floor and a > 0.0 and ask[0] <= a <= ask[1]
        ]

    cm = mock.patch.object(dr.DrawRange, "_run_asked", _run_asked_floor_in_force) if perturb else mock.patch.dict(os.environ, {})
    with cm:
        for i in range(60):
            dr.fold(
                st, 1.6, (0.85, 0.0), params,
                frozen=False, distorted=False, defrost=False,
                command=SimpleNamespace(written_c=35.0, gate_c=20.0, ceiling_c=55.0),
                span=dr.Span(t0 + i * 900.0, t0 + (i + 1) * 900.0, False, False, True),
            )
        floor_60 = st.floor_kw
        ev_by_extra: dict[int, str] = {}
        idx = 60
        for extra in (50, 150, 276, 336):
            target_len = 60 + extra
            while idx < target_len:
                a = 1.6 + (idx % 8) * 0.3
                dr.fold(
                    st, a, (a, 0.0), params,
                    frozen=False, distorted=False, defrost=False,
                    command=SimpleNamespace(written_c=35.0, gate_c=20.0, ceiling_c=55.0),
                    span=dr.Span(t0 + idx * 900.0, t0 + (idx + 1) * 900.0, False, False, True),
                )
                idx += 1
            ev_by_extra[extra] = dr.ask_evidence(st)
        print(
            f"RESULT post_lift_floor_kw={floor_60}\n"
            f"RESULT post_lift_50_ask_evidence={ev_by_extra[50]}\n"
            f"RESULT post_lift_150_ask_evidence={ev_by_extra[150]}\n"
            f"RESULT post_lift_276_ask_evidence={ev_by_extra[276]}\n"
            f"RESULT post_lift_336_ask_evidence={ev_by_extra[336]}\n"
            f"RESULT post_lift_blocked_at_276={int(ev_by_extra[276] == dr.ASK_IGNORED)} flag"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    print(f"RESULT perturb={int(args.perturb)} flag")
    _drive("uncensored", censored=False, perturb=args.perturb)
    _drive("censored_at_minimum_power", censored=True, perturb=args.perturb)
    _check_post_lift_recovery(args.perturb)
    _check_km_median(args.perturb)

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
