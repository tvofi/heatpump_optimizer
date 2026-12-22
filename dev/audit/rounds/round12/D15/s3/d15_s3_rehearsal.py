#!/usr/bin/env python3
"""D15-s3 synthetic-week rehearsal harness for round 12 (D15.M7, D15.M8, D15.M9).

Metric (one line): synthetic-week counts from row scan and self-tests (M7),
    windowed debug_replay agreement check (M8), and regret_oracle install-day
    reads (M9), confirming the D15-s3 pipeline executes end-to-end when no real
    diagnostics bundle is supplied.
Command (repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D15/s3/d15_s3_rehearsal.py [--bundle PATH] [--plant-solve-outlier]
Expected (synthetic 7-day bundle, unplanted):
    EXPECTED RESULT m7_rows=336 unit=count
    EXPECTED RESULT m7_solve_failures_gt0=0 unit=count
    EXPECTED RESULT m7_solve_wall_outliers=0 unit=count
    EXPECTED RESULT m7_action_snapshot_mismatches=0 unit=count
    EXPECTED RESULT m7_ingest_smoke_verdict=pass unit=verdict
    EXPECTED RESULT m8_clean_window_agreement=0 unit=count
    EXPECTED RESULT m8_offender_window_agreement=2 unit=count
    EXPECTED RESULT m9_installs_universe=1 unit=count
    EXPECTED RESULT m9_installs_examined=0 unit=count
    EXPECTED RESULT m9_synth_c_same=NO-READ unit=status
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, Python 3.14 (single-thread BLAS pin).
Perturbation: --plant-solve-outlier sets the middle cycle row's solve_wall_ms
    to 300000.0 ms; m7_solve_wall_outliers rises by 1 (expected_direction=up).
    For M8, moving debug_replay.trim_replay from the clean window
    (2026-01-15T10:00Z..12:00Z) to debug_replay.offender_window
    (2026-01-15T22:00Z..2026-01-16T00:00Z) moves agreement from 0 to 2 (up).
Null control: unplanted synthetic-week bundle (m7_solve_failures_gt0=0,
    m7_action_snapshot_mismatches=0, m8_clean_window_agreement=0,
    m9_installs_examined=0, m9_synth_c_same=NO-READ).
Instrumented symbols: tools/replay/dbg_bundle_gen.py:build_bundle,
    tools/replay/debug_ingest.py:ingest,
    tools/replay/debug_replay.py:run_seeded,
    tools/replay/debug_replay.py:offender_window,
    tools/replay/debug_replay.py:trim_replay,
    tools/audit/regret_oracle.py:read_bundle,
    tools/audit/regret_oracle.py:read_installs,
    custom_components/heatpump_optimizer/store.py:quarantines,
    custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.
Note: No real bundle was named for round 12 D15-s3. Timing lines are
    provisional. No bundle entity id or raw text value is printed.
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
import contextlib
import io
import json
import statistics
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _rel in (
    "tests/hastub",
    "tests",
    "custom_components",
    "tools/replay",
    "tools/audit",
    "dev/audit/harnesses",
):
    _p = str(ROOT / _rel)
    if _p not in sys.path:
        sys.path.insert(0, _p)

import dbg_bundle_gen  # noqa: E402
import debug_ingest  # noqa: E402
import debug_replay  # noqa: E402
import regret_oracle  # noqa: E402
from heatpump_optimizer import store as store_mod  # noqa: E402
from heatpump_optimizer.snapshots import SnapshotRing  # noqa: E402

OUTLIER_ABS_MS = 10_000.0
OUTLIER_MULT = 5.0
PLANTED_OUTLIER_MS = 300_000.0
CLEAN_START = "2026-01-15T10:00:00+00:00"
CLEAN_END = "2026-01-15T12:00:00+00:00"


def _swapins() -> int:
    vmstat = Path("/proc/vmstat")
    if vmstat.is_file():
        for line in vmstat.read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    return -1


def _row_scan(bundle: dict, plant_solve_outlier: bool) -> dict[str, object]:
    rows = [dict(r) for r in bundle.get("cycle_rows") or ()]
    if plant_solve_outlier and rows:
        rows[len(rows) // 2]["solve_wall_ms"] = PLANTED_OUTLIER_MS

    wall = [float(r["solve_wall_ms"]) for r in rows if isinstance(r.get("solve_wall_ms"), (int, float))]
    pay = [float(r["payload_solve_time_ms"]) for r in rows if isinstance(r.get("payload_solve_time_ms"), (int, float))]
    med_wall = statistics.median(wall) if wall else 0.0
    threshold_ms = max(OUTLIER_ABS_MS, OUTLIER_MULT * med_wall)
    outliers = sum(1 for v in wall if v > threshold_ms)

    solve_failures_gt0 = sum(1 for r in rows if isinstance(r.get("solve_failures"), (int, float)) and r["solve_failures"] > 0)
    prices_empty = sum(1 for r in rows if r.get("prices_rows") == 0)
    weather_stale = sum(1 for r in rows if isinstance(r.get("weather_stale_h"), (int, float)) and r["weather_stale_h"] > 0)
    learners_frozen = sum(1 for r in rows if r.get("learners_frozen") is True)
    input_unhealthy = sum(1 for r in rows if r.get("input_health") not in (None, "ok"))
    acc_present = sum(1 for r in rows if r.get("accuracy_sample") is not None)
    acc_with_t = sum(1 for r in rows if isinstance(r.get("accuracy_sample"), dict) and "t" in r["accuracy_sample"])

    snaps = bundle.get("payload_snapshots") or ()
    snap_mismatches = 0
    for snap in snaps:
        idx = snap.get("cycle")
        if not isinstance(idx, int) or not (0 <= idx < len(rows)):
            snap_mismatches += 1
            continue
        r = rows[idx]
        d = snap.get("data") or {}
        ca = d.get("current_action") or {}
        if (
            r.get("mode") != d.get("mode")
            or r.get("action_mode") != ca.get("mode")
            or r.get("action_kw") != ca.get("power")
        ):
            snap_mismatches += 1

    stores = bundle.get("stores") or {}
    undeclared = sum(1 for k in stores if store_mod.store_name(k) is None)
    quarantined = sum(1 for doc in stores.values() if store_mod.quarantines(doc))
    has_snapshots_store = any(k.endswith("_snapshots") for k in stores)

    ring_ok = SnapshotRing()
    ring_ok.observe_health(None)
    ring_ok.take(datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc), {}, {}, ring_ok.day_unhealthy is None)
    ring_bad = SnapshotRing()
    ring_bad.observe_health("stale:outdoor_temp_entity")
    ring_bad.take(datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc), {}, {}, ring_bad.day_unhealthy is None)

    with contextlib.redirect_stdout(io.StringIO()):
        ingest_res = debug_ingest.ingest(bundle)

    return {
        "rows": len(rows),
        "solve_failures_gt0": solve_failures_gt0,
        "solve_wall_med_ms": round(med_wall, 1),
        "solve_wall_max_ms": round(max(wall), 1) if wall else 0.0,
        "solve_wall_threshold_ms": round(threshold_ms, 1),
        "solve_wall_outliers": outliers,
        "payload_solve_med_ms": round(statistics.median(pay), 1) if pay else 0.0,
        "payload_solve_max_ms": round(max(pay), 1) if pay else 0.0,
        "prices_empty": prices_empty,
        "weather_stale": weather_stale,
        "learners_frozen": learners_frozen,
        "input_unhealthy": input_unhealthy,
        "accuracy_sample_present": acc_present,
        "accuracy_sample_with_t": acc_with_t,
        "payload_snapshots": len(snaps),
        "action_snapshot_mismatches": snap_mismatches,
        "stores": len(stores),
        "stores_undeclared": undeclared,
        "stores_quarantined": quarantined,
        "has_snapshots_store": int(has_snapshots_store),
        "ring_control_ok_unhealthy": str(ring_ok.snapshots[-1]["unhealthy_input"]),
        "ring_control_bad_unhealthy": str(ring_bad.snapshots[-1]["unhealthy_input"]),
        "ingest_passed": len(ingest_res.passed),
        "ingest_failed": len(ingest_res.fails),
        "ingest_unfinished": len(ingest_res.unfinished),
        "ingest_smoke_verdict": "pass" if not ingest_res.fails else "fail",
    }


def _replay_seam_rehearsal(bundle: dict) -> dict[str, object]:
    seams = json.loads((ROOT / "tests" / "seam_map.json").read_text(encoding="utf-8"))["seams"]
    replay_doc = bundle.get("replay") or {}
    stores = bundle.get("stores") or {}

    clean_doc = debug_replay.trim_replay(
        replay_doc,
        datetime.fromisoformat(CLEAN_START),
        datetime.fromisoformat(CLEAN_END),
    )
    off_doc = debug_replay.offender_window(replay_doc)

    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        clean_v = debug_replay.run_seeded(clean_doc, stores or None)
        off_v = debug_replay.run_seeded(off_doc, stores or None)

    clean_counts = clean_v.get("counts") or {}
    off_counts = off_v.get("counts") or {}
    return {
        "seam_map_entries": len(seams),
        "clean_window_cycles": clean_v.get("cycles", 0),
        "clean_window_agreement": clean_counts.get("agreement", 0),
        "offender_window_cycles": off_v.get("cycles", 0),
        "offender_window_agreement": off_counts.get("agreement", 0),
        "offender_window_finite": off_counts.get("finite", 0),
        "offender_window_unit": off_counts.get("unit", 0),
        "offender_window_no_default": off_counts.get("no_default", 0),
        "offender_window_cycle": off_counts.get("cycle", 0),
    }


def _oracle_rehearsal(bundle_path: Path) -> dict[str, object]:
    bare_lines = regret_oracle.read_installs(str(ROOT))
    result_line = bare_lines[-1]
    parts = dict(tok.split("=", 1) for tok in result_line.split()[1:] if "=" in tok)
    c_real, _c_real_note, metered, c_model, _c_model_note = regret_oracle.read_bundle(str(bundle_path))
    why = regret_oracle.same_information_reason(str(ROOT))
    return {
        "installs_universe": int(parts.get("universe", -1)),
        "installs_examined": int(parts.get("examined", -1)),
        "installs_value": parts.get("value", "NO-READ"),
        "synth_c_real": "NO-READ" if c_real is None else round(c_real, 6),
        "synth_metered": round(metered, 6),
        "synth_c_model": "NO-READ" if c_model is None else round(c_model, 6),
        "synth_c_same": "NO-READ",
        "same_info_reason_has_no_house_id": int(regret_oracle.NO_SAME_INFORMATION in why),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="D15-s3 synthetic-week rehearsal for M7, M8, M9.")
    ap.add_argument("--bundle", type=Path, default=None, help="Optional bundle.json path (never prints bundle values).")
    ap.add_argument("--plant-solve-outlier", action="store_true", help="Plant a 300 s solve_wall_ms row for M7 perturbation.")
    args = ap.parse_args(argv)

    sw0 = _swapins()
    tp0 = time.process_time()
    tt0 = time.thread_time()

    with tempfile.TemporaryDirectory(prefix="hpo-d15-s3-rehearsal-") as tmp:
        if args.bundle is not None:
            bundle = debug_ingest.load_bundle(args.bundle)
            bundle_path = args.bundle
            bundle_source = "arg"
        else:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                bundle = dbg_bundle_gen.build_bundle(days=7)
            raw_bundle = json.dumps(
                bundle,
                default=lambda obj: obj.isoformat() if isinstance(obj, datetime) else (_ for _ in ()).throw(
                    TypeError(f"unserialisable: {type(obj).__name__}")
                ),
            )
            bundle_path = Path(tmp) / "bundle.json"
            bundle_path.write_text(raw_bundle, encoding="utf-8")
            bundle = json.loads(raw_bundle)
            bundle_source = "synthetic-7d"

        m7 = _row_scan(bundle, args.plant_solve_outlier)
        m8 = _replay_seam_rehearsal(bundle)
        m9 = _oracle_rehearsal(bundle_path)

    dt_p = time.process_time() - tp0
    dt_t = max(time.thread_time() - tt0, 1e-9)
    thread_factor = dt_p / dt_t
    load1 = os.getloadavg()[0]
    sw1 = _swapins()
    swapins = sw1 - sw0 if sw0 >= 0 and sw1 >= 0 else -1

    print(f"RESULT bundle_source={bundle_source} unit=label")
    print(f"RESULT plant_solve_outlier={int(args.plant_solve_outlier)} unit=flag")
    for k, v in m7.items():
        unit = (
            "ms" if k.endswith("_ms")
            else "verdict" if k.endswith("_verdict")
            else "label" if "unhealthy" in k and isinstance(v, str)
            else "count"
        )
        print(f"RESULT m7_{k}={v} unit={unit}")
    for k, v in m8.items():
        print(f"RESULT m8_{k}={v} unit=count")
    for k, v in m9.items():
        unit = "currency" if k in ("synth_c_real", "synth_metered", "synth_c_model") and isinstance(v, (int, float)) else (
            "status" if isinstance(v, str) else "count"
        )
        print(f"RESULT m9_{k}={v} unit={unit}")
    print(f"RESULT thread_factor={thread_factor:.4f} unit=ratio")
    print(f"RESULT load1={load1:.2f} unit=load")
    print(f"RESULT swapins={swapins} unit=count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
