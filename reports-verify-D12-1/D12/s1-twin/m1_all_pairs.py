#!/usr/bin/env python3
"""All-28425-pairs static/model/topology/validator consistency sweep for D12.M1.

Metric: count of canonical population two-axis pairs failing EntryConfig,
ThermalParameters, GridFeeSchedule, presets, topology.describe_setup, or
config-flow refusal consistency (excluding the optimizer solve plane).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/m1_all_pairs.py
Expected: fails=0 (or printed mismatch count) on baseline; perturbation swaps
COMBI_STORE mapping or drops a validator check and moves mismatch count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio  # noqa: E402
import collections  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generality_matrix as gm  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    config_flow,
    const,
    entry_config,
    grid_fee,
    inputs,
    mixing_valve,
    presets,
    services,
    topology,
)
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def _finite_tree(obj) -> bool:
    if isinstance(obj, float):
        return math.isfinite(obj)
    if isinstance(obj, dict):
        return all(_finite_tree(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return all(_finite_tree(v) for v in obj)
    return True


def run_sweep(fix_combi_axis: bool = False) -> tuple[int, int, int, int, dict[str, int], list[str]]:
    axes, totals, obj = gm.load_population(ROOT)
    names = sorted(axes)
    base_row = {a: axes[a][0] for a in names}
    # Use a valid base for orthogonal pairs so pairs aren't masked by unrelated refusals:
    base_row.update({
        "price_source": const.PRICE_SOURCE_TIBBER,
        "layout": const.TOPOLOGY_SINGLE_TANK_VALVE,
        "mixing_valve_mode": mixing_valve.MODE_MANUAL,
        "valve_write_target": mixing_valve.WRITE_TARGET_INDOOR,
        "two_zone_mode": const.TWO_ZONE_MODE_OFF,
        "solar_source": const.SOLAR_SOURCE_WEATHER,
        "grid_fee_mode": grid_fee.MODE_NONE,
    })

    total_pairs = 0
    crashes = 0
    non_finite = 0
    combi_missed = 0
    by_kind: collections.Counter[str] = collections.Counter()
    samples: list[str] = []

    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            for x in axes[a]:
                for y in axes[b]:
                    total_pairs += 1
                    row = {**base_row, a: x, b: y}
                    cfg = gm.row_to_config(row, obj)
                    if fix_combi_axis:
                        cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_LAYERED
                    try:
                        ec = entry_config.EntryConfig.from_mapping(cfg)
                        p = ThermalParameters.from_config(cfg)
                        _ = grid_fee.GridFeeSchedule.from_config(cfg)
                        derived = presets.derive(presets.preset_from_config(cfg, cfg))
                        st = topology.describe_setup(cfg, language=row["language"])
                        if not _finite_tree(derived):
                            non_finite += 1
                            by_kind["preset_non_finite"] += 1
                            if len(samples) < 20:
                                samples.append(f"non_finite preset {a}={x} & {b}={y}")
                        if row["combi_tank"] in ("external_station", "internal_coil"):
                            if p.dhw_enabled and p.buffer_is_store and not p.dhw_coil_active and not p.one_store:
                                combi_missed += 1
                                if len(samples) < 5:
                                    samples.append(f"combi_missed {a}={x} & {b}={y}")
                        # Check layout catalog consistency vs expected_refusals
                        if cfg.get(const.CONF_TOPOLOGY_LAYOUT) is not None:
                            cat = {item["key"]: bool(item["valid"]) for item in st.get("catalog", [])}
                            cat_valid = cat.get(str(cfg[const.CONF_TOPOLOGY_LAYOUT]), False)
                            want = gm.expected_refusals(cfg, p)
                            want_valid = const.CONF_TOPOLOGY_LAYOUT not in want
                            if cat_valid != want_valid:
                                by_kind["layout_valid_mismatch"] += 1
                                if len(samples) < 20:
                                    samples.append(
                                        f"layout_valid_mismatch {a}={x} & {b}={y} "
                                        f"cat={cat_valid} want={want_valid} "
                                        f"layout={cfg.get(const.CONF_TOPOLOGY_LAYOUT)} "
                                        f"tz={p.two_zone_enabled} several={p.several_zones}"
                                    )
                        # Check unit conversions if either axis is a unit
                        if a in ("power_unit", "flow_unit", "temperature_unit", "energy_unit") or b in ("power_unit", "flow_unit", "temperature_unit", "energy_unit"):
                            ok_u, detail_u = gm.check_unit_conversions(row)
                            if not ok_u:
                                by_kind["unit_fail"] += 1
                                if len(samples) < 20:
                                    samples.append(f"unit_fail {a}={x} & {b}={y}: {detail_u}")
                        # Check operation_mode schema if touched
                        if a == "operation_mode" or b == "operation_mode":
                            services.SERVICE_SCHEMA_SET_MODE({"mode": row["operation_mode"]})
                        # Check summary rendering when layout or language changes
                        if a in ("language", "layout", "two_zone_mode", "combi_tank") or b in ("language", "layout", "two_zone_mode", "combi_tank"):
                            _ = topology.render_text_summary(st)
                    except Exception as exc:
                        crashes += 1
                        by_kind[type(exc).__name__] += 1
                        if len(samples) < 20:
                            samples.append(f"EXC {a}={x} & {b}={y}: {type(exc).__name__}: {exc}")

    return total_pairs, crashes, non_finite, combi_missed, dict(by_kind), samples


def main() -> int:
    t0_wall = time.monotonic()
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()

    total, crashes, non_finite, combi_missed, by_kind, samples = run_sweep(fix_combi_axis=False)
    for s in samples:
        print(f"SAMPLE {s}")
    print(f"RESULT pairs_total={total} count")
    print(f"RESULT pairs_crashes={crashes} count")
    print(f"RESULT pairs_non_finite={non_finite} count")
    print(f"RESULT pairs_combi_store_missed_baseline={combi_missed} count")
    print(f"RESULT pairs_by_kind={by_kind} map")
    print(f"RESULT elapsed_s={time.monotonic() - t0_wall:.2f} s")
    _telemetry(t0_cpu, t0_thr)
    return 0 if crashes == 0 and non_finite == 0 and by_kind.get("unit_fail", 0) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
