#!/usr/bin/env python3
"""D15.M6 synthetic-week monitor rehearsal (no real bundle supplied).

Metric (one line): per-UTC-day temperature bias and MAE, AccuracyTracker
store-window vs cycle-row vs live-deque values, SnapshotRing.observe_bias
alarm state against the recorded snapshots store latch, and Cusum
(vent_cusum, cop_health_cusum_measured) replay/load consistency and
perturbation response on the synthetic week bundle.
Command (repository root):
    PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round12/D15/s2/m6_monitor_rehearsal.py --days 7
Expected (baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, synthetic 7-day bundle):
    RESULT days_with_samples=8 unit=count (+/- 0)
    RESULT store_window_samples=192 unit=count (+/- 0)
    RESULT rows_distinct_samples=335 unit=count (+/- 0)
    RESULT store_vs_rows_bias_delta=0.0 unit=celsius (+/- 0.001)
    RESULT store_vs_rows_mae_delta=0.0 unit=celsius (+/- 0.001)
    RESULT ring_alarmed_recorded=False unit=bool (exact)
    RESULT ring_alarmed_rerun=False unit=bool (exact)
    RESULT vent_cusum_stat_rerun=0.0 unit=celsius (+/- 0.001)
    RESULT vent_cusum_stat_peak=1.8 unit=celsius (+/- 0.001)
    RESULT vent_cusum_tripped_rerun=False unit=bool (exact)
    RESULT vent_cusum_transitions_rerun=12 unit=count (+/- 0)
    RESULT cop_cusum_tripped_recorded=False unit=bool (exact)
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
Perturbation: --perturb bias_shift adds +1.0 C to predicted_temp on every
    sample (store_window_bias 0.065 -> 1.065, store_window_mae 0.227 -> 1.065,
    ring_bias_days_rerun 0 -> 8, ring_alarmed_rerun False -> True); --perturb
    cusum_spike subtracts 1.0 C from actual_temp on the second half of vent
    Cusum replay (vent_cusum_transitions_rerun 12 -> 8) and feeds
    shortfall=0.25 to the COP health Cusum probe (cop_cusum_probe_stat
    0.0 -> 1.2, cop_cusum_probe_tripped False -> True).
Null control: --perturb none (unmodified synthetic week from
    tools/replay/dbg_bundle_gen.py).
Instrumented symbols: accuracy:AccuracyTracker.from_dict,
    accuracy:AccuracyTracker.temperature_bias,
    accuracy:AccuracyTracker.temperature_mae,
    snapshots:SnapshotRing.observe_bias,
    snapshots:SnapshotRing.from_dict,
    drift:Cusum.update, drift:Cusum.load.
Note: slim cycle_rows carry no solar_radiation or per-cycle observed_cop
    baseline history; vent_cusum replay uses regressors=() as a slim-row
    proxy and cop_health_cusum_measured is verified via store load and a
    constant-shortfall perturbation probe.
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
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components", ROOT / "tools" / "replay"):
    s = str(_p)
    if s not in sys.path:
        sys.path.insert(0, s)

import debug_ingest  # noqa: E402
from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    COP_HEALTH_DRIFT,
    COP_HEALTH_THRESHOLD,
    VENT_CUSUM_CLIP_C,
    VENT_CUSUM_DRIFT_C,
    VENT_CUSUM_REFERENCE_HOURS,
    VENT_CUSUM_THRESHOLD_C,
)
from heatpump_optimizer.drift import Cusum  # noqa: E402
from heatpump_optimizer.snapshots import BIAS_BAND_C, BIAS_TRIP_DAYS, SnapshotRing  # noqa: E402


def _load1() -> float:
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _collect_distinct_samples(bundle: dict, bias_shift: float) -> list[AccuracySample]:
    by_time: dict[datetime, AccuracySample] = {}
    for row in bundle.get("cycle_rows", ()):
        raw = row.get("accuracy_sample")
        if not raw:
            continue
        payload = {**raw, "t": raw.get("t") or row.get("t")}
        parsed = AccuracySample.from_dict(payload)
        if parsed is None:
            continue
        if bias_shift != 0.0 and parsed.predicted_temp is not None:
            parsed = AccuracySample(
                when=parsed.when,
                predicted_power_kw=parsed.predicted_power_kw,
                actual_power_kw=parsed.actual_power_kw,
                predicted_temp=parsed.predicted_temp + bias_shift,
                actual_temp=parsed.actual_temp,
                outdoor_temp=parsed.outdoor_temp,
                predicted_cost=parsed.predicted_cost,
                actual_cost=parsed.actual_cost,
            )
        by_time.setdefault(parsed.when, parsed)
    return [by_time[t] for t in sorted(by_time)]


def _tracker_from_samples(samples: list[AccuracySample]) -> AccuracyTracker:
    tracker = AccuracyTracker()
    tracker.samples.extend(samples)
    return tracker


def _run_monitor(bundle: dict, perturb: str) -> None:
    bias_shift = 1.0 if perturb == "bias_shift" else 0.0
    vent_shift = -1.0 if perturb == "cusum_spike" else 0.0
    cop_shortfall = 0.25 if perturb == "cusum_spike" else 0.0

    stores = bundle.get("stores") or {}
    acc_key = next((k for k in stores if k.endswith("_accuracy")), None)
    snap_key = next((k for k in stores if k.endswith("_snapshots")), None)
    therm_key = next((k for k in stores if k.endswith("_thermal_learning")), None)

    store_doc = stores.get(acc_key) if acc_key else {}
    store_payload = store_doc.get("accuracy", store_doc) if isinstance(store_doc, dict) else {}
    store_tracker = AccuracyTracker.from_dict(store_payload)
    if bias_shift != 0.0:
        shifted_store = []
        for s in store_tracker.samples:
            shifted_store.append(
                AccuracySample(
                    when=s.when,
                    predicted_power_kw=s.predicted_power_kw,
                    actual_power_kw=s.actual_power_kw,
                    predicted_temp=(s.predicted_temp + bias_shift) if s.predicted_temp is not None else None,
                    actual_temp=s.actual_temp,
                    outdoor_temp=s.outdoor_temp,
                    predicted_cost=s.predicted_cost,
                    actual_cost=s.actual_cost,
                )
            )
        store_tracker = _tracker_from_samples(shifted_store)

    all_row_samples = _collect_distinct_samples(bundle, bias_shift)
    full_row_tracker = _tracker_from_samples(all_row_samples)

    store_by_time = {s.when: s for s in store_tracker.samples}
    row_by_time = {s.when: s for s in all_row_samples}
    shared_times = sorted(set(store_by_time) & set(row_by_time))
    shared_store = _tracker_from_samples([store_by_time[t] for t in shared_times])
    shared_rows = _tracker_from_samples([row_by_time[t] for t in shared_times])

    store_bias = shared_store.temperature_bias()
    rows_bias = shared_rows.temperature_bias()
    store_mae = shared_store.temperature_mae()
    rows_mae = shared_rows.temperature_mae()
    diag_acc = (bundle.get("diagnostics") or {}).get("accuracy") or {}
    live_bias = diag_acc.get("temperature_bias")
    live_mae = diag_acc.get("temperature_mae")

    bias_delta = abs(store_bias - rows_bias) if store_bias is not None and rows_bias is not None else None
    mae_delta = abs(store_mae - rows_mae) if store_mae is not None and rows_mae is not None else None

    print(f"RESULT perturb={perturb} unit=label")
    print(f"RESULT store_window_samples={len(store_tracker.samples)} unit=count")
    print(f"RESULT rows_distinct_samples={len(all_row_samples)} unit=count")
    print(f"RESULT shared_samples={len(shared_times)} unit=count")
    print(f"RESULT store_window_bias={store_bias} unit=celsius")
    print(f"RESULT rows_shared_bias={rows_bias} unit=celsius")
    print(f"RESULT rows_all_bias={full_row_tracker.temperature_bias()} unit=celsius")
    print(f"RESULT live_deque_bias={live_bias} unit=celsius")
    print(f"RESULT store_vs_rows_bias_delta={round(bias_delta, 4) if bias_delta is not None else 'none'} unit=celsius")
    print(f"RESULT store_window_mae={store_mae} unit=celsius")
    print(f"RESULT rows_shared_mae={rows_mae} unit=celsius")
    print(f"RESULT rows_all_mae={full_row_tracker.temperature_mae()} unit=celsius")
    print(f"RESULT live_deque_mae={live_mae} unit=celsius")
    print(f"RESULT store_vs_rows_mae_delta={round(mae_delta, 4) if mae_delta is not None else 'none'} unit=celsius")

    by_day: dict[str, list[AccuracySample]] = defaultdict(list)
    for s in all_row_samples:
        by_day[s.when.astimezone(timezone.utc).date().isoformat()].append(s)

    days = sorted(by_day)
    print(f"RESULT days_with_samples={len(days)} unit=count")
    snap_doc = stores.get(snap_key) if snap_key else None
    recorded_ring = SnapshotRing.from_dict(snap_doc if isinstance(snap_doc, dict) else None)
    rerun_ring = SnapshotRing()
    transitions = 0
    for day in days:
        day_samples = by_day[day]
        day_tracker = _tracker_from_samples(day_samples)
        d_bias = day_tracker.temperature_bias()
        d_mae = day_tracker.temperature_mae()
        when = day_samples[-1].when.astimezone(timezone.utc)
        if rerun_ring.observe_bias(when, d_bias, healthy=True):
            transitions += 1
        print(f"RESULT day_{day}_samples={len(day_samples)} bias={d_bias} mae={d_mae} unit=celsius")

    print(f"RESULT bias_band_c={BIAS_BAND_C} unit=celsius")
    print(f"RESULT bias_trip_days={BIAS_TRIP_DAYS} unit=count")
    print(f"RESULT ring_snapshots_recorded={len(recorded_ring.snapshots)} unit=count")
    print(f"RESULT ring_bias_days_recorded={recorded_ring._bias_days} unit=count")
    print(f"RESULT ring_alarmed_recorded={recorded_ring.alarmed} unit=bool")
    print(f"RESULT ring_bias_days_rerun={rerun_ring._bias_days} unit=count")
    print(f"RESULT ring_alarmed_rerun={rerun_ring.alarmed} unit=bool")
    print(f"RESULT ring_transitions_rerun={transitions} unit=count")

    therm_doc = stores.get(therm_key) if therm_key else {}
    therm_dict = therm_doc if isinstance(therm_doc, dict) else {}

    vent_recorded = Cusum(
        threshold=VENT_CUSUM_THRESHOLD_C,
        drift=VENT_CUSUM_DRIFT_C,
        side=-1,
        clip=VENT_CUSUM_CLIP_C,
        reference_hours=VENT_CUSUM_REFERENCE_HOURS,
    )
    vent_recorded.load(therm_dict.get("vent_cusum"))

    vent_rerun = Cusum(
        threshold=VENT_CUSUM_THRESHOLD_C,
        drift=VENT_CUSUM_DRIFT_C,
        side=-1,
        clip=VENT_CUSUM_CLIP_C,
        reference_hours=VENT_CUSUM_REFERENCE_HOURS,
    )
    vent_trips = 0
    vent_peak = 0.0
    vent_tripped_any = False
    midpoint = len(all_row_samples) // 2
    for idx, s in enumerate(all_row_samples):
        if s.actual_temp is None or s.predicted_temp is None:
            continue
        shift = vent_shift if idx >= midpoint else 0.0
        residual = (s.actual_temp + shift) - s.predicted_temp
        if vent_rerun.update(s.when.astimezone(timezone.utc), float(residual)):
            vent_trips += 1
        vent_peak = max(vent_peak, vent_rerun.stat)
        vent_tripped_any = vent_tripped_any or vent_rerun.tripped

    cop_recorded = Cusum(threshold=COP_HEALTH_THRESHOLD, drift=COP_HEALTH_DRIFT, side=1)
    cop_recorded.load(therm_dict.get("cop_health_cusum_measured"))
    cop_probe = Cusum(threshold=COP_HEALTH_THRESHOLD, drift=COP_HEALTH_DRIFT, side=1)
    cop_trips = 0
    for s in all_row_samples:
        if cop_probe.update(s.when.astimezone(timezone.utc), cop_shortfall):
            cop_trips += 1

    print(f"RESULT vent_cusum_stat_recorded={round(vent_recorded.stat, 4)} unit=celsius")
    print(f"RESULT vent_cusum_tripped_recorded={vent_recorded.tripped} unit=bool")
    print(f"RESULT vent_cusum_stat_rerun={round(vent_rerun.stat, 4)} unit=celsius")
    print(f"RESULT vent_cusum_stat_peak={round(vent_peak, 4)} unit=celsius")
    print(f"RESULT vent_cusum_tripped_rerun={vent_rerun.tripped} unit=bool")
    print(f"RESULT vent_cusum_tripped_any={vent_tripped_any} unit=bool")
    print(f"RESULT vent_cusum_transitions_rerun={vent_trips} unit=count")
    print(f"RESULT cop_cusum_stat_recorded={round(cop_recorded.stat, 4)} unit=ratio")
    print(f"RESULT cop_cusum_tripped_recorded={cop_recorded.tripped} unit=bool")
    print(f"RESULT cop_cusum_probe_stat={round(cop_probe.stat, 4)} unit=ratio")
    print(f"RESULT cop_cusum_probe_tripped={cop_probe.tripped} unit=bool")
    print(f"RESULT cop_cusum_probe_transitions={cop_trips} unit=count")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bundle", type=Path, help="existing hpo-debug bundle JSON[.gz]")
    parser.add_argument("--days", type=int, default=7, help="synthetic days if --bundle omitted")
    parser.add_argument("--perturb", choices=("none", "bias_shift", "cusum_spike"), default="none")
    args = parser.parse_args(argv)

    swap_before = _swapins()
    proc_before = time.process_time()
    thr_before = time.thread_time()
    if args.bundle is not None:
        bundle = debug_ingest.load_bundle(args.bundle)
    else:
        import dbg_bundle_gen
        bundle = dbg_bundle_gen.build_bundle(args.days)

    _run_monitor(bundle, args.perturb)
    proc_dt = max(time.process_time() - proc_before, 1e-9)
    thr_dt = max(time.thread_time() - thr_before, 1e-9)
    swap_after = _swapins()
    rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(f"RESULT max_rss_kb={rss_kb} unit=kilobyte")
    print(f"RESULT thread_factor={round(proc_dt / thr_dt, 3)} unit=ratio")
    print(f"RESULT load1={_load1()} unit=ratio")
    print(f"RESULT swapins={max(0, swap_after - swap_before)} unit=count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
