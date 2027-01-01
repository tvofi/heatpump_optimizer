#!/usr/bin/env python3
"""Full-plane pairwise execution harness across all enumerate.py d12-cells --pairs.

Metric: count of canonical population two-axis pairs failing unit scaling,
metadata, mode schema, config/thermal/fee/preset/topology builders, options-flow
validators vs expected_refusals, profile finiteness, HeatPumpOptimizer.optimize()
(1h/60m smoke horizon), or HeatPumpOptimizerCoordinator._build_data_dict() /
_forecast_arrays() (count, exact).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/m1_all_pairs_solve.py --jobs 2
Expected: pairs_total=28425, pairs_failed=0, pairs_coord_failed=0 (exact);
combi_missed drops to 0 under --fix-combi on combi_tank pairs.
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

import argparse  # noqa: E402
import collections  # noqa: E402
import concurrent.futures  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generality_matrix as gm  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, grid_fee, mixing_valve  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

START = datetime(2026, 1, 15, 0, 0)
_WORKER_STATE: dict[str, object] = {}


def _init_worker(base_row: dict[str, str], obj: dict[str, object], horizon_h: float, step_min: int, fix_combi: bool) -> None:
    for _var in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    ):
        os.environ.setdefault(_var, "1")
    logging.disable(logging.WARNING)
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    _WORKER_STATE["base_row"] = base_row
    _WORKER_STATE["obj"] = obj
    _WORKER_STATE["horizon_h"] = horizon_h
    _WORKER_STATE["step_min"] = step_min
    _WORKER_STATE["fix_combi"] = fix_combi
    _WORKER_STATE["prices"] = [
        {"total": 1.0, "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    _WORKER_STATE["weather"] = [
        {
            "datetime": (START + timedelta(hours=h)).isoformat(),
            "temperature": -2.0,
            "wind_speed": 2.0,
            "precipitation": 0.0,
            "humidity": 80.0,
        }
        for h in range(48)
    ]
    _WORKER_STATE["solar"] = [100.0] * 48


def _eval_pair(item: tuple[int, str, str, str, str]) -> dict[str, object]:
    idx, a, x, b, y = item
    t0 = time.monotonic()
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()
    base_row: dict[str, str] = _WORKER_STATE["base_row"]  # type: ignore[assignment]
    obj: dict[str, object] = _WORKER_STATE["obj"]  # type: ignore[assignment]
    horizon_h: float = _WORKER_STATE["horizon_h"]  # type: ignore[assignment]
    step_min: int = _WORKER_STATE["step_min"]  # type: ignore[assignment]
    fix_combi: bool = _WORKER_STATE["fix_combi"]  # type: ignore[assignment]

    row = {**base_row, a: x, b: y}
    plant = None
    if fix_combi and row.get("combi_tank") in ("external_station", "internal_coil"):
        plant = {const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED}

    pair_key = f"pair {a}={x} & {b}={y}"
    ok = False
    was_refused = False
    detail = ""
    err_kind = ""
    coord_ok = False
    coord_err = ""
    combi_missed = False

    try:
        ok, detail, was_refused = gm.execute_row(
            idx, row, obj, horizon_h=horizon_h, step_min=step_min, plant=plant
        )
        if not ok:
            err_kind = detail.split(":", 1)[0] if ":" in detail else "row_fail"
    except Exception as exc:  # noqa: BLE001
        ok = False
        err_kind = f"exc:{type(exc).__name__}"
        detail = f"{type(exc).__name__}: {exc}"

    try:
        cfg = {k: v for k, v in {**gm.row_to_config(row, obj), **(plant or {})}.items() if v is not None}
        params = ThermalParameters.from_config(cfg)
        if row.get("combi_tank") in ("external_station", "internal_coil"):
            if params.dhw_enabled and params.buffer_is_store and not params.dhw_coil_active and not params.one_store:
                combi_missed = True
        coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
        coord._prices = _WORKER_STATE["prices"]  # type: ignore[assignment]
        coord._weather_forecast = _WORKER_STATE["weather"]  # type: ignore[assignment]
        coord._solar_radiation_forecast = _WORKER_STATE["solar"]  # type: ignore[assignment]
        data = coord._build_data_dict()
        fa = coord._forecast_arrays()
        if "mode" in data and len(fa.prices) > 0:
            coord_ok = True
        else:
            coord_err = f"missing_mode_or_prices mode={'mode' in data} n_prices={len(fa.prices)}"
    except Exception as exc:  # noqa: BLE001
        coord_ok = False
        coord_err = f"{type(exc).__name__}: {exc}"

    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    return {
        "idx": idx,
        "pair": pair_key,
        "ok": ok,
        "ref": was_refused,
        "err_kind": err_kind,
        "detail": "" if ok else detail[:300],
        "coord_ok": coord_ok,
        "coord_err": "" if coord_ok else coord_err[:300],
        "combi_missed": combi_missed,
        "ms": round((time.monotonic() - t0) * 1000.0, 2),
        "tf": round(tf, 4),
    }


def _write_progress(path: Path, t0: float, done: int, total: int, counts: dict[str, int], last_pair: str) -> None:
    elapsed = max(0.001, time.monotonic() - t0)
    rate = done / elapsed
    eta_s = (total - done) / rate if rate > 0 else -1.0
    pct = (100.0 * done / total) if total else 100.0
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(
        f"updated={datetime.now(timezone.utc).isoformat()}\n"
        f"done={done}/{total} ({pct:.2f}%)\n"
        f"failed={counts['failed']} coord_failed={counts['coord_failed']} "
        f"refused={counts['refused']} combi_missed={counts['combi_missed']}\n"
        f"elapsed_s={elapsed:.1f} rate={rate:.2f} pairs/s eta_s={eta_s:.0f}\n"
        f"last_pair={last_pair}\n"
    )
    tmp.replace(path)


def _telemetry(t0_cpu: float, t0_thr: float, worker_max_tf: float) -> None:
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
    print(f"RESULT worker_max_thread_factor={worker_max_tf:.4f} ratio")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def _build_base_row(axes: dict[str, list[str]]) -> dict[str, str]:
    base_row = {a: axes[a][0] for a in sorted(axes)}
    base_row.update({
        "price_source": const.PRICE_SOURCE_TIBBER,
        "layout": const.TOPOLOGY_SINGLE_TANK_VALVE,
        "mixing_valve_mode": mixing_valve.MODE_MANUAL,
        "valve_write_target": mixing_valve.WRITE_TARGET_INDOOR,
        "two_zone_mode": const.TWO_ZONE_MODE_OFF,
        "solar_source": const.SOLAR_SOURCE_WEATHER,
        "grid_fee_mode": grid_fee.MODE_NONE,
    })
    return base_row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--horizon-h", type=float, default=gm.DEFAULT_HORIZON_H)
    ap.add_argument("--step-min", type=int, default=gm.DEFAULT_STEP_MIN)
    ap.add_argument("--fix-combi", action="store_true")
    ap.add_argument("--only-axis", type=str, default="")
    ap.add_argument("--out", type=str, default="")
    ap.add_argument("--progress", type=str, default="")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    t0_wall = time.monotonic()
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()

    axes, _totals, obj = gm.load_population(ROOT)
    names = sorted(axes)
    base_row = _build_base_row(axes)

    all_items: list[tuple[int, str, str, str, str]] = []
    idx = 0
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            if args.only_axis and a != args.only_axis and b != args.only_axis:
                continue
            for x in axes[a]:
                for y in axes[b]:
                    all_items.append((idx, a, x, b, y))
                    idx += 1
    if args.limit > 0:
        all_items = all_items[: args.limit]

    tmp_dir: Path | None = None
    if args.out:
        out_path = Path(args.out)
    else:
        tmp_dir = Path(tempfile.mkdtemp(prefix="d12_pairs_solve_"))
        out_path = tmp_dir / "results.jsonl"
    progress_path = Path(args.progress) if args.progress else out_path.with_suffix(".PROGRESS.txt")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    progress_path.parent.mkdir(parents=True, exist_ok=True)

    counts = {"failed": 0, "coord_failed": 0, "refused": 0, "combi_missed": 0}
    by_kind: collections.Counter[str] = collections.Counter()
    by_coord_err: collections.Counter[str] = collections.Counter()
    samples: list[str] = []
    done_keys: set[str] = set()
    worker_max_tf = 1.0

    if args.resume and out_path.is_file():
        with out_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                pk = str(rec["pair"])
                if pk in done_keys:
                    continue
                done_keys.add(pk)
                if not rec["ok"]:
                    counts["failed"] += 1
                    by_kind[str(rec.get("err_kind", "row_fail"))] += 1
                    if len(samples) < 30:
                        samples.append(f"FAIL {pk}: {rec.get('detail', '')}")
                if not rec["coord_ok"]:
                    counts["coord_failed"] += 1
                    by_coord_err[str(rec.get("coord_err", "coord_err"))[:120]] += 1
                    if len(samples) < 30:
                        samples.append(f"COORD_FAIL {pk}: {rec.get('coord_err', '')}")
                if rec.get("ref"):
                    counts["refused"] += 1
                if rec.get("combi_missed"):
                    counts["combi_missed"] += 1
                worker_max_tf = max(worker_max_tf, float(rec.get("tf", 1.0)))

    todo = [it for it in all_items if f"pair {it[1]}={it[2]} & {it[3]}={it[4]}" not in done_keys]
    total = len(all_items)
    done = len(done_keys)
    last_prog = time.monotonic()
    last_pair = ""

    mode = "a" if args.resume and out_path.is_file() else "w"
    with out_path.open(mode, encoding="utf-8") as out_fh:
        _write_progress(progress_path, t0_wall, done, total, counts, "(starting)")
        if todo:
            if args.jobs <= 1:
                _init_worker(base_row, obj, args.horizon_h, args.step_min, args.fix_combi)
                for it in todo:
                    rec = _eval_pair(it)
                    out_fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                    out_fh.flush()
                    done += 1
                    last_pair = str(rec["pair"])
                    if not rec["ok"]:
                        counts["failed"] += 1
                        by_kind[str(rec["err_kind"])] += 1
                        if len(samples) < 30:
                            samples.append(f"FAIL {last_pair}: {rec['detail']}")
                    if not rec["coord_ok"]:
                        counts["coord_failed"] += 1
                        by_coord_err[str(rec["coord_err"])[:120]] += 1
                        if len(samples) < 30:
                            samples.append(f"COORD_FAIL {last_pair}: {rec['coord_err']}")
                    if rec["ref"]:
                        counts["refused"] += 1
                    if rec["combi_missed"]:
                        counts["combi_missed"] += 1
                    worker_max_tf = max(worker_max_tf, float(rec["tf"]))
                    now = time.monotonic()
                    if done % 250 == 0 or (now - last_prog) >= 60.0:
                        _write_progress(progress_path, t0_wall, done, total, counts, last_pair)
                        last_prog = now
            else:
                with concurrent.futures.ProcessPoolExecutor(
                    max_workers=args.jobs,
                    initializer=_init_worker,
                    initargs=(base_row, obj, args.horizon_h, args.step_min, args.fix_combi),
                ) as ex:
                    for rec in ex.map(_eval_pair, todo, chunksize=16):
                        out_fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
                        out_fh.flush()
                        done += 1
                        last_pair = str(rec["pair"])
                        if not rec["ok"]:
                            counts["failed"] += 1
                            by_kind[str(rec["err_kind"])] += 1
                            if len(samples) < 30:
                                samples.append(f"FAIL {last_pair}: {rec['detail']}")
                        if not rec["coord_ok"]:
                            counts["coord_failed"] += 1
                            by_coord_err[str(rec["coord_err"])[:120]] += 1
                            if len(samples) < 30:
                                samples.append(f"COORD_FAIL {last_pair}: {rec['coord_err']}")
                        if rec["ref"]:
                            counts["refused"] += 1
                        if rec["combi_missed"]:
                            counts["combi_missed"] += 1
                        worker_max_tf = max(worker_max_tf, float(rec["tf"]))
                        now = time.monotonic()
                        if done % 250 == 0 or (now - last_prog) >= 60.0:
                            _write_progress(progress_path, t0_wall, done, total, counts, last_pair)
                            last_prog = now
        _write_progress(progress_path, t0_wall, done, total, counts, last_pair or "(done)")

    for s in samples:
        print(f"SAMPLE {s}")
    print(f"RESULT pairs_total={total} count")
    print(f"RESULT pairs_done={done} count")
    print(f"RESULT pairs_resumed={len(done_keys)} count")
    print(f"RESULT pairs_failed={counts['failed']} count")
    print(f"RESULT pairs_coord_failed={counts['coord_failed']} count")
    print(f"RESULT pairs_refused={counts['refused']} count")
    print(f"RESULT pairs_combi_missed={counts['combi_missed']} count")
    print(f"RESULT pairs_by_kind={dict(by_kind)} map")
    print(f"RESULT pairs_by_coord_err={dict(by_coord_err)} map")
    print(f"RESULT horizon_h={args.horizon_h:g} h")
    print(f"RESULT step_min={args.step_min} min")
    print(f"RESULT fix_combi={int(args.fix_combi)} bool")
    print(f"RESULT elapsed_s={time.monotonic() - t0_wall:.2f} s")
    _telemetry(t0_cpu, t0_thr, worker_max_tf)

    if tmp_dir is not None:
        try:
            out_path.unlink(missing_ok=True)
            progress_path.unlink(missing_ok=True)
            tmp_dir.rmdir()
        except OSError:
            pass
    return 0 if counts["failed"] == 0 and counts["coord_failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
