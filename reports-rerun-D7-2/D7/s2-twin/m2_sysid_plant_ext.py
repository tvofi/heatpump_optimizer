#!/usr/bin/env python3
"""D7.M2 extended harness: remaining 86 of 114 enumerated sysid plant cells.

Completes enumerate_d7_s2.py M2 without re-running the 28 cells already
measured by m2_sysid_plant.py.

Metric definition: percent UA bias ((ua_fit - ua_true) / ua_true * 100) and
adoption_decision(result, cfg_params).admit across the 86 extended
mismatch, sensor-error, continuous-ODE, and light_new-weather cells.

Command (run from repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2-twin/m2_sysid_plant_ext.py

Resumable execution (flushes one JSON line per cell):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2-twin/m2_sysid_plant_ext.py \
    --results /tmp/m2_ext_results.jsonl --resume

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Expected value:
  86/86 cells measured; exact values printed per cell and summarized in RESULT lines.
Machine: Linux x86_64 4-core container.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import hashlib
import json
import resource
import sys
import tempfile
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
from scipy.linalg import expm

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
from heatpump_optimizer.zone_groups import zone_arrays, zone_loss  # noqa: E402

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

OUTDOOR_C = {
    ("light_new", "single_zone"): 5.0,
    ("light_new", "two_zone"): 5.0,
    ("heavy_old", "single_zone"): -5.0,
    ("heavy_old", "two_zone"): 0.0,
    ("typical_slab", "single_zone"): -10.0,
    ("typical_slab", "two_zone"): 0.0,
}

# Exact 28 cells already executed by m2_sysid_plant.py (never re-run here).
ALREADY_MEASURED_28 = frozenset(
    [
        f"{preset}/{topo}/{case}"
        for preset in ("light_new", "heavy_old", "typical_slab")
        for topo in ("single_zone", "two_zone")
        for case in ("null_5min", "two_exp_fit_comparison", "one_state_fit_comparison")
    ]
    + [
        "heavy_old/single_zone/cont_expm",
        "typical_slab/single_zone/cont_expm",
        "heavy_old/single_zone/wind_5ms",
        "heavy_old/single_zone/rain_2mm",
        "heavy_old/two_zone/wind_5ms",
        "heavy_old/two_zone/rain_2mm",
        "typical_slab/single_zone/wind_5ms",
        "typical_slab/single_zone/rain_2mm",
        "typical_slab/two_zone/wind_5ms",
        "typical_slab/two_zone/rain_2mm",
    ]
)

ALL_CASES = (
    "null_5min",
    "cont_expm",
    "two_exp_fit_comparison",
    "one_state_fit_comparison",
    "slab_mass_x1.3",
    "slab_mass_x0.7",
    "slab_transfer_x1.3",
    "slab_transfer_x0.7",
    "outdoor_offset_+0.5K",
    "gains_prior_+0.3kW",
    "room_drift_+0.02C_h",
    "room_drift_+0.05C_h",
    "quantized_0.1C",
    "noise_0.02C",
    "two_zone_loss_split_skew",
    "two_zone_interzone_x2.0",
    "two_zone_rad_frac_skew",
    "wind_5ms",
    "rain_2mm",
)

ALL_114 = sorted(
    f"{preset}/{topo}/{case}"
    for preset in ("light_new", "heavy_old", "typical_slab")
    for topo in ("single_zone", "two_zone")
    for case in ALL_CASES
)

EXT_86 = [cid for cid in ALL_114 if cid not in ALREADY_MEASURED_28]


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


def _cell_seed(cell_id: str) -> int:
    return int.from_bytes(hashlib.sha256(cell_id.encode("utf-8")).digest()[:8], "big")


def _cont_init_vector(model: ThermalModel, state: object) -> tuple[np.ndarray, list[int]]:
    z = zone_arrays(model.params.zones)
    k_n = len(z.c_air)
    slab_idx = [i for i in range(k_n) if z.is_slab[i]]
    v = np.zeros(k_n + len(slab_idx) + 1, dtype=float)
    zt = getattr(state, "zone_temperatures")
    v[:k_n] = zt if zt else (float(getattr(state, "upper_floor_temperature")),)
    for j in range(len(slab_idx)):
        v[k_n + j] = float(getattr(state, "slab_temperature"))
    v[-1] = 1.0
    return v, slab_idx


def _cont_step_general(model: ThermalModel, v_state: np.ndarray, slab_idx: list[int], q: float, t_out: float, dt: float) -> np.ndarray:
    p = model.params
    z = zone_arrays(p.zones)
    loss = zone_loss(model, [0.0], [0.0])[0]
    k_n = len(z.c_air)
    s_map = {i: k_n + j for j, i in enumerate(slab_idx)}
    dim = k_n + len(slab_idx) + 1
    mat = np.zeros((dim, dim), dtype=float)
    for i in range(k_n):
        c_i = float(z.c_air[i])
        mat[i, i] -= float(loss[i]) / c_i
        mat[i, -1] += (float(loss[i]) * t_out + float(p.internal_gains) * float(z.area_share[i])) / c_i
        for j in range(k_n):
            if i != j:
                g_ij = float(z.conductance[i, j])
                mat[i, i] -= g_ij / c_i
                mat[i, j] += g_ij / c_i
        if z.is_slab[i]:
            si = s_map[i]
            ks = float(z.k_slab[i])
            cs = float(z.c_slab[i])
            mat[i, i] -= ks / c_i
            mat[i, si] += ks / c_i
            mat[si, i] += ks / cs
            mat[si, si] -= ks / cs
            mat[si, -1] += (float(z.emitter_share[i]) * q) / cs
        else:
            mat[i, -1] += (float(z.emitter_share[i]) * q) / c_i
    return expm(mat * dt) @ v_state


def _build_case_setup(cfg_p: ThermalParameters, case: str) -> tuple[ThermalParameters, SysIdConfig, dict[str, object]]:
    """Return (true_params, sysid_config, opts) for a single enumerated case."""
    true_p = cfg_p
    cfg = SysIdConfig()
    opts: dict[str, object] = {
        "wind_ms": 0.0,
        "rain_mm_h": 0.0,
        "use_cont_ode": False,
        "outdoor_offset_k": 0.0,
        "room_drift_c_h": 0.0,
        "quantize_c": 0.0,
        "noise_sigma_c": 0.0,
    }
    if case == "cont_expm":
        opts["use_cont_ode"] = True
    elif case == "wind_5ms":
        opts["wind_ms"] = 5.0
    elif case == "rain_2mm":
        opts["rain_mm_h"] = 2.0
    elif case == "slab_mass_x1.3":
        true_p = replace(cfg_p, slab_thermal_mass=cfg_p.slab_thermal_mass * 1.3)
    elif case == "slab_mass_x0.7":
        true_p = replace(cfg_p, slab_thermal_mass=cfg_p.slab_thermal_mass * 0.7)
    elif case == "slab_transfer_x1.3":
        true_p = replace(cfg_p, slab_heat_transfer=cfg_p.slab_heat_transfer * 1.3)
    elif case == "slab_transfer_x0.7":
        true_p = replace(cfg_p, slab_heat_transfer=cfg_p.slab_heat_transfer * 0.7)
    elif case == "outdoor_offset_+0.5K":
        opts["outdoor_offset_k"] = 0.5
    elif case == "gains_prior_+0.3kW":
        cfg = SysIdConfig(gains_prior_kw=cfg_p.internal_gains + 0.3)
    elif case == "room_drift_+0.02C_h":
        opts["room_drift_c_h"] = 0.02
    elif case == "room_drift_+0.05C_h":
        opts["room_drift_c_h"] = 0.05
    elif case == "quantized_0.1C":
        opts["quantize_c"] = 0.1
    elif case == "noise_0.02C":
        opts["noise_sigma_c"] = 0.02
    elif case == "two_zone_loss_split_skew":
        ua_t = cfg_p.upper_floor_heat_loss + cfg_p.lower_floor_heat_loss
        true_p = replace(cfg_p, upper_floor_heat_loss=0.35 * ua_t, lower_floor_heat_loss=0.65 * ua_t)
    elif case == "two_zone_interzone_x2.0":
        true_p = replace(cfg_p, inter_zone_transfer=cfg_p.inter_zone_transfer * 2.0)
    elif case == "two_zone_rad_frac_skew":
        true_p = replace(cfg_p, radiator_power_fraction=cfg_p.radiator_power_fraction - 0.15)
    else:
        raise ValueError(f"unexpected extended case: {case}")
    return true_p, cfg, opts


def run_cell(cell_id: str, *, dt_h: float = 0.5, baseline_c: float = 21.0) -> dict[str, object]:
    preset, topo, case = cell_id.split("/")
    tz = topo == "two_zone"
    outdoor_c = OUTDOOR_C[(preset, topo)]
    cfg_p = _make_params(BUILDINGS[preset], tz)
    true_p, cfg, opts = _build_case_setup(cfg_p, case)

    hp_c = HousePlant.of_params(cfg_p)
    hp_t = HousePlant.of_params(true_p)
    sysid = SystemIdentification(cfg)
    assert sysid.seed_from_plant("fit", cfg_p) is None
    if case == "gains_prior_+0.3kW":
        # seed_from_plant() resets config.gains_prior_kw from cfg_p (sysid.py:1946);
        # apply the +0.3 kW prior mismatch after seeding so identify_slab() sees it.
        sysid.config.gains_prior_kw = cfg_p.internal_gains + 0.3
    step_e = sysid._size_step_power(10.0, 3.0, baseline_c, outdoor_c, hp_c)
    if step_e is None:
        return {
            "cell_id": cell_id,
            "preset": preset,
            "topo": topo,
            "case": case,
            "outdoor_c": outdoor_c,
            "status": "skipped_no_step",
            "completed": False,
            "admit": False,
            "bias_pct": None,
        }
    step_q = hp_c.delivered_heat(3.0, step_e)

    wind_ms = float(opts["wind_ms"])
    rain_mm_h = float(opts["rain_mm_h"])
    use_cont_ode = bool(opts["use_cont_ode"])
    outdoor_offset_k = float(opts["outdoor_offset_k"])
    room_drift_c_h = float(opts["room_drift_c_h"])
    quantize_c = float(opts["quantize_c"])
    noise_sigma_c = float(opts["noise_sigma_c"])

    m_raw = ThermalModel(true_p)
    eff_mult = float(m_raw.effective_heat_loss_coefficient(1.0, wind_ms, rain_mm_h))
    settled_p = replace(true_p, house_heat_loss_scale=true_p.house_heat_loss_scale * eff_mult)
    m_settled = ThermalModel(settled_p)
    st0, q_hold = _held_equilibrium(m_settled, baseline_c, outdoor_c)
    house_true, st = opened_house(m_settled.params, st0)
    hold_q = max(q_hold, 0.0)

    t0 = datetime(2026, 1, 15, 1, 0, tzinfo=timezone.utc)
    t = t0
    n_settle = int(round(cfg.settle_hours / dt_h))
    n_step = int(round(cfg.step_hours / dt_h))
    n_relax = int(round(cfg.relax_hours / dt_h))
    phases = [(PHASE_SETTLING, hold_q)] * n_settle + [(PHASE_STEP, step_q)] * n_step + [(PHASE_RELAX, 0.0)] * (n_relax + 1)

    v_state, slab_idx = _cont_init_vector(m_settled, st)
    rng = np.random.default_rng(_cell_seed(cell_id)) if noise_sigma_c > 0.0 else None

    samples: list[SysIdSample] = []
    for i, (ph, q) in enumerate(phases):
        room_true = float(v_state[0]) if use_cont_ode else float(st.upper_floor_temperature)
        elapsed_h = (t - t0).total_seconds() / 3600.0
        room_obs = room_true + room_drift_c_h * elapsed_h
        if rng is not None:
            room_obs += float(rng.normal(0.0, noise_sigma_c))
        if quantize_c > 0.0:
            room_obs = round(room_obs / quantize_c) * quantize_c
        samples.append(SysIdSample(t, room_obs, outdoor_c + outdoor_offset_k, q, ph))
        if i < len(phases) - 1:
            if use_cont_ode:
                v_state = _cont_step_general(m_settled, v_state, slab_idx, q, outdoor_c, dt_h)
            else:
                for _ in range(6):
                    st = _valve_drive(m_settled, st, q, outdoor_c, dt_h / 6.0, False, house_true)
            t += timedelta(hours=dt_h)

    t_start = time.perf_counter()
    sysid.samples = samples
    res = sysid.identify_slab()
    dec = adoption_decision(res, cfg_p)
    elapsed_s = time.perf_counter() - t_start

    ua_t = float(hp_t.ua)
    bias_pct = (res.heat_loss_kw_per_c - ua_t) / ua_t * 100.0 if (res.completed and res.heat_loss_kw_per_c is not None) else None
    hw = slab_ua_adoption_halfwidth(res.ua_profile_halfwidth, res.ua_prior_halfwidth, res.ua_told_halfwidth, res.ua_noise_halfwidth) if res.completed else None
    cs_c, ks_c = declared_slab(cfg_p)
    cs_t, ks_t = declared_slab(true_p)
    inactive_note = ""
    if case in ("slab_mass_x1.3", "slab_mass_x0.7", "slab_transfer_x1.3", "slab_transfer_x0.7") and cs_c == 0.0 and ks_c == 0.0:
        inactive_note = "no_slab"
    elif case.startswith("two_zone_") and not tz:
        inactive_note = "single_zone_inactive"

    return {
        "cell_id": cell_id,
        "preset": preset,
        "topo": topo,
        "case": case,
        "outdoor_c": outdoor_c,
        "status": "measured",
        "inactive_note": inactive_note,
        "ua_true": round(ua_t, 6),
        "ua_fit": round(float(res.heat_loss_kw_per_c), 6) if res.heat_loss_kw_per_c is not None else None,
        "bias_pct": round(float(bias_pct), 4) if bias_pct is not None else None,
        "completed": bool(res.completed),
        "fit_reason": str(res.reason),
        "hw": round(float(hw), 6) if hw is not None else None,
        "hw_profile": round(float(res.ua_profile_halfwidth), 6) if res.ua_profile_halfwidth is not None else None,
        "hw_prior": round(float(res.ua_prior_halfwidth), 6) if res.ua_prior_halfwidth is not None else None,
        "hw_told": round(float(res.ua_told_halfwidth), 6) if res.ua_told_halfwidth is not None else None,
        "hw_noise": round(float(res.ua_noise_halfwidth), 6) if res.ua_noise_halfwidth is not None else None,
        "admit": bool(dec.admit),
        "weight": round(float(dec.weight), 4),
        "admit_reason": str(dec.reason),
        "slab_cfg": [cs_c, ks_c],
        "slab_true": [cs_t, ks_t],
        "eff_mult": eff_mult,
        "fit_wall_s": round(elapsed_s, 3),
    }


def _load_existing(path: Path) -> dict[str, dict[str, object]]:
    seen: dict[str, dict[str, object]] = {}
    if not path.exists():
        return seen
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            seen[str(row["cell_id"])] = row
    return seen


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the 86 remaining D7.M2 sysid plant cells.")
    parser.add_argument("--results", type=Path, default=None, help="JSONL path for flushed per-cell results.")
    parser.add_argument("--resume", action="store_true", help="Skip cells already present in --results.")
    parser.add_argument("--cell", action="append", default=None, help="Run only specific cell_id(s).")
    parser.add_argument("--progress", type=Path, default=None, help="Optional PROGRESS.txt file updated periodically.")
    args = parser.parse_args(argv)

    assert len(ALREADY_MEASURED_28) == 28, len(ALREADY_MEASURED_28)
    assert len(ALL_114) == 114, len(ALL_114)
    assert len(EXT_86) == 86, len(EXT_86)
    assert len(ALREADY_MEASURED_28 | set(EXT_86)) == 114

    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    tmp_dir: Path | None = None
    if args.results is None:
        tmp_dir = Path(tempfile.mkdtemp(prefix="hpo_m2_ext_"))
        results_path = tmp_dir / "m2_ext_results.jsonl"
    else:
        results_path = args.results
        results_path.parent.mkdir(parents=True, exist_ok=True)

    targets = list(args.cell) if args.cell else list(EXT_86)
    rows: dict[str, dict[str, object]] = _load_existing(results_path) if args.resume else {}
    mode = "a" if args.resume and results_path.exists() else "w"
    last_progress = time.monotonic()

    with results_path.open(mode, encoding="utf-8") as fh:
        for idx, cid in enumerate(targets, 1):
            if args.resume and cid in rows:
                continue
            row = run_cell(cid)
            rows[cid] = row
            fh.write(json.dumps(row, sort_keys=True) + "\n")
            fh.flush()
            bp = f"{row['bias_pct']:+.4f}%" if row["bias_pct"] is not None else "None"
            hw = f"{row['hw']:.4f}" if row["hw"] is not None else "None"
            note = f" [{row['inactive_note']}]" if row.get("inactive_note") else ""
            print(
                f"CELL {idx}/{len(targets)} {cid} bias={bp} hw={hw} admit={row['admit']} w={row['weight']:.4f} "
                f"reason={row['admit_reason']}{note}",
                flush=True,
            )
            if args.progress is not None and (time.monotonic() - last_progress >= 600.0 or idx == len(targets)):
                args.progress.write_text(
                    f"D7.M2 ext: {len(rows)}/{len(EXT_86)} completed at {datetime.now(timezone.utc).isoformat()}\n",
                    encoding="utf-8",
                )
                last_progress = time.monotonic()

    measured = [rows[cid] for cid in EXT_86 if cid in rows]
    admitted = [r for r in measured if r.get("admit")]
    admitted_over_5 = [r for r in admitted if r.get("bias_pct") is not None and abs(float(r["bias_pct"])) >= 5.0]
    admitted_over_10 = [r for r in admitted if r.get("bias_pct") is not None and abs(float(r["bias_pct"])) >= 10.0]

    print(f"RESULT ext_cells_measured={len(measured)} count")
    print(f"RESULT ext_cells_total={len(EXT_86)} count")
    print(f"RESULT ext_admitted={len(admitted)} count")
    print(f"RESULT ext_admitted_abs_bias_ge_5pct={len(admitted_over_5)} count")
    print(f"RESULT ext_admitted_abs_bias_ge_10pct={len(admitted_over_10)} count")
    print(f"RESULT bar_log={UA_ADOPTION_HALFWIDTH_BAR:.6f} log_ratio")
    if admitted_over_5:
        worst = max(admitted_over_5, key=lambda r: abs(float(r["bias_pct"])))
        print(f"RESULT ext_worst_admitted_bias_pct={float(worst['bias_pct']):.4f} pct")
        print(f"RESULT ext_worst_admitted_cell={worst['cell_id']} id")
    for r in sorted(admitted_over_5, key=lambda x: -abs(float(x["bias_pct"]))):
        print(
            f"ADMITTED_GE5 {r['cell_id']} bias={float(r['bias_pct']):+.4f}% hw={r['hw']} "
            f"(prof={r['hw_profile']}, prior={r['hw_prior']}, told={r['hw_told']}, noise={r['hw_noise']}) w={r['weight']}",
            flush=True,
        )

    tf, load1, swapins = _thread_stats(t_proc0, t_thr0)
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
