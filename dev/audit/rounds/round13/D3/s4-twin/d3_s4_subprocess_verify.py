#!/usr/bin/env python3
"""Verify D3-s4 mutation sites in isolated copied/worktree checkouts against closure scripts and env_drift.py --all.

Metric definition: count of target D3-s4 mutation sites killed by their recorded killed_by script, closure script, or env_drift.py --all (using mutation_table.py's exact failing_count/killed rule against an unmutated baseline) versus surviving all tested scripts.
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_subprocess_verify.py --sites-json <sites.json> --out <out.jsonl> --mode killed-by --scripts tests/typing_ruler.py
Expected value: exact per-site killed/survived/error counts plus thread_factor, load1, swapins.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

ROOT = Path.cwd().resolve()
sys.path.insert(0, str(ROOT / "tests"))
import mutation_table as mt  # noqa: E402

_WRITE_LOCK = threading.Lock()
_ENV_BASE = {
    **os.environ,
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "NUMEXPR_NUM_THREADS": "1",
    "VECLIB_MAXIMUM_THREADS": "1",
    "PYTHONPATH": "tests/hastub",
    "PYTHONDONTWRITEBYTECODE": "1",
}


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text().splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def _append_jsonl(path: Path, rec: dict) -> None:
    line = json.dumps(rec) + "\n"
    with _WRITE_LOCK:
        with path.open("a", encoding="utf-8") as f:
            f.write(line)
            f.flush()


def _drop_pyc(file_path: Path) -> None:
    pc = file_path.parent / "__pycache__"
    if pc.is_dir():
        for pyc in pc.glob(file_path.stem + ".*.pyc"):
            pyc.unlink(missing_ok=True)


def _apply_site(copy_dir: Path, site: dict) -> tuple[Path, str]:
    target = copy_dir / site["file"]
    orig = target.read_text(encoding="utf-8")
    lines = orig.splitlines(keepends=True)
    ln = int(site["line"])
    if ln < 1 or ln > len(lines):
        raise RuntimeError(f"line_oob:{ln}")
    old_line = lines[ln - 1].rstrip("\r\n")
    eol = lines[ln - 1][len(old_line):] or "\n"
    if old_line != site["old"]:
        raise RuntimeError(f"old_mismatch:{ln}")
    lines[ln - 1] = site["new"] + eol
    target.write_text("".join(lines), encoding="utf-8")
    _drop_pyc(target)
    return target, orig


def _restore_site(target: Path, orig: str) -> None:
    target.write_text(orig, encoding="utf-8")
    _drop_pyc(target)


def _run_one_script(script: str, cwd: Path, timeout_s: int, tmp_dir: Path) -> mt.ScriptRun:
    env = dict(_ENV_BASE)
    env["TMPDIR"] = str(tmp_dir)
    started = time.monotonic()
    try:
        proc = subprocess.run(
            [sys.executable, script],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return mt.ScriptRun(-1, 0, time.monotonic() - started, "", f"{script}: timeout>{timeout_s}s", True)
    run = mt.ScriptRun(proc.returncode, 0, time.monotonic() - started, proc.stdout, proc.stderr)
    return run._replace(failed=mt.failing_count(run))


def _run_drift_against_baseline(copy_dir: Path, baseline_json: Path, may_drift: dict, tmp_dir: Path, timeout_s: int) -> tuple[str, str, float]:
    out_path = tmp_dir / f"drift_{os.getpid()}_{threading.get_ident()}.json"
    env = dict(_ENV_BASE)
    env["TMPDIR"] = str(tmp_dir)
    env["PYTHONPATH"] = str(copy_dir / "tests" / "hastub")
    t0 = time.monotonic()
    try:
        proc = subprocess.run(
            [sys.executable, str(copy_dir / "tests" / "env_drift.py"), "--capture", str(copy_dir), str(out_path), "--all"],
            cwd=copy_dir,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            env=env,
        )
    except subprocess.TimeoutExpired:
        out_path.unlink(missing_ok=True)
        return "timeout", f"env_drift timeout>{timeout_s}s", time.monotonic() - t0
    dt = time.monotonic() - t0
    if proc.returncode != 0 or not out_path.is_file():
        tail = (proc.stdout + "\n" + proc.stderr).strip().splitlines()[-1:] or [""]
        out_path.unlink(missing_ok=True)
        return "killed", f"env_drift_rc={proc.returncode}:{tail[0][:160]}", dt
    try:
        sys.path.insert(0, str(ROOT / "tests"))
        import env_drift as ed  # noqa: PLC0415
        branch = json.loads(out_path.read_text(encoding="utf-8"))
        baseline = json.loads(baseline_json.read_text(encoding="utf-8"))
        drifted, _claimed, _may = ed.judge_drift(branch, baseline, {}, may_drift, "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894")
        if drifted:
            return "killed", f"env_drift_drifted={drifted}", dt
        return "survived", "env_drift_drifted=0", dt
    finally:
        out_path.unlink(missing_ok=True)


def _make_copy(dest: Path, use_worktree: bool) -> None:
    if use_worktree:
        mt.clone_tree(dest)
    else:
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))


def _drop_copy(dest: Path, use_worktree: bool) -> None:
    if use_worktree:
        mt.drop_tree(dest)
    else:
        shutil.rmtree(dest, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sites-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=("killed-by", "closure", "drift-only"), required=True)
    ap.add_argument("--scripts", nargs="*", default=[], help="Filter killed-by mode to these scripts")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--use-worktree", action="store_true")
    ap.add_argument("--drift-baseline", default="", help="Path to cached baseline capture JSON")
    ap.add_argument("--skip-scripts", nargs="*", default=["tests/stress.py", "tests/edge.py", "tests/backtest.py", "tests/optimality.py"])
    ap.add_argument("--already-ran-json", default="", help="Optional JSON mapping site_id -> list of scripts already tried")
    args = ap.parse_args()

    t0_p, t0_t = time.process_time(), time.thread_time()
    t0_wall = time.monotonic()

    sites_raw = json.loads(Path(args.sites_json).read_text(encoding="utf-8"))
    if args.mode == "killed-by":
        want = set(args.scripts)
        sites = [s for s in sites_raw if (not want or s.get("killed_by") in want)]
    else:
        sites = list(sites_raw)

    already_ran: dict[str, set[str]] = {}
    if args.already_ran_json and Path(args.already_ran_json).is_file():
        raw_ar = json.loads(Path(args.already_ran_json).read_text(encoding="utf-8"))
        already_ran = {k: set(v) for k, v in raw_ar.items()}

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Resume support: skip site_ids already in out_path
    done_ids: set[str] = set()
    if out_path.is_file():
        for ln in out_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                try:
                    done_ids.add(json.loads(ln)["site_id"])
                except Exception:
                    pass
    todo = [s for s in sites if s["site_id"] not in done_ids]
    print(f"SUBPROC start mode={args.mode} total={len(sites)} done={len(done_ids)} todo={len(todo)} workers={args.workers}", flush=True)
    if not todo:
        print("RESULT killed=0 count")
        print("RESULT survived=0 count")
        return 0

    tmp_root = Path(tempfile.mkdtemp(prefix="d3s4_sp_", dir="/tmp"))
    worker_dirs = [tmp_root / f"w{i}" for i in range(args.workers)]
    worker_tmps = [tmp_root / f"t{i}" for i in range(args.workers)]
    for wt in worker_tmps:
        wt.mkdir(parents=True, exist_ok=True)

    may_drift = {}
    baseline_json = Path(args.drift_baseline) if args.drift_baseline else None
    if baseline_json is not None and baseline_json.is_file():
        sys.path.insert(0, str(ROOT / "tests"))
        import env_drift as ed  # noqa: PLC0415
        may_drift = ed._may_drift(str(ROOT))

    # Build worker pool copies
    for wd in worker_dirs:
        _make_copy(wd, args.use_worktree)

    # Measure unmutated baseline once per script (on w0)
    baselines: dict[str, mt.ScriptRun] = {}
    base_lock = threading.Lock()
    skip_set = set(args.skip_scripts)
    recorded_s = mt.recorded_seconds()

    def get_baseline(script: str, cwd: Path, wtmp: Path) -> mt.ScriptRun:
        with base_lock:
            if script in baselines:
                return baselines[script]
            to = max(args.timeout, int(3 * recorded_s.get(script, 60.0)))
            b = _run_one_script(script, cwd, min(to, 1800), wtmp)
            baselines[script] = b
            print(f"BASELINE {script} rc={b.rc} fails={b.failed} dt={b.seconds:.2f}s", flush=True)
            return b

    import queue
    q: queue.Queue[dict] = queue.Queue()
    for s in todo:
        q.put(s)

    def worker(wid: int) -> None:
        cwd = worker_dirs[wid]
        wtmp = worker_tmps[wid]
        while True:
            try:
                site = q.get_nowait()
            except queue.Empty:
                return
            sid = site["site_id"]
            if args.mode == "killed-by":
                scripts = [site["killed_by"]] if site.get("killed_by") else []
            elif args.mode == "drift-only":
                scripts = []
            else:
                ar = already_ran.get(sid, set())
                scripts = [sc for sc in site.get("closure", []) if sc not in skip_set and sc not in ar and sc not in ("tests/env_drift.py", "tests/golden.py")]
                # Sort cheapest first
                scripts.sort(key=lambda sc: recorded_s.get(sc, 120.0))

            # Measure unmutated baselines BEFORE applying any mutation to cwd
            for sc in scripts:
                get_baseline(sc, cwd, wtmp)

            try:
                target, orig = _apply_site(cwd, site)
            except Exception as exc:
                _append_jsonl(out_path, {
                    "site_id": sid, "anchor": site["anchor"], "file": site["file"], "line": site["line"],
                    "kind": site["kind"], "status": "error", "detail": str(exc)[:180], "method": f"subprocess_{args.mode}",
                })
                continue

            ran_results = []
            status = "survived"
            killed_by = ""
            detail = ""
            try:
                for sc in scripts:
                    base = baselines[sc]
                    if base.rc != 0 and base.timed_out:
                        status = "baseline_timeout"
                        detail = f"{sc}:baseline_timeout>{base.seconds:.1f}s"
                        ran_results.append({"script": sc, "rc": -1, "fails": 0, "dt": round(base.seconds, 2), "note": "baseline_timeout"})
                        continue
                    to = max(args.timeout, int(3 * max(base.seconds, recorded_s.get(sc, 30.0))))
                    run = _run_one_script(sc, cwd, min(to, 1800), wtmp)
                    fc = mt.failed_checks(run) if run.rc != 0 else []
                    ran_results.append({"script": sc, "rc": run.rc, "fails": run.failed, "dt": round(run.seconds, 2), "timed_out": run.timed_out})
                    if run.timed_out:
                        status = "timeout"
                        detail = f"{sc}:timeout>{to}s"
                    elif mt.killed(sc, run, base):
                        status = "killed"
                        killed_by = sc
                        detail = (fc[0] if fc else f"rc={run.rc} fails={run.failed}")[:180]
                        break

                if status != "killed" and args.mode in ("closure", "drift-only") and baseline_json is not None and baseline_json.is_file():
                    ar = already_ran.get(sid, set())
                    if "tests/env_drift.py" not in ar:
                        dst, ddet, ddt = _run_drift_against_baseline(cwd, baseline_json, may_drift, wtmp, max(args.timeout, 900))
                        ran_results.append({"script": "tests/env_drift.py --all", "status": dst, "detail": ddet, "dt": round(ddt, 2)})
                        if dst == "killed":
                            status = "killed"
                            killed_by = "tests/env_drift.py --all"
                            detail = ddet
                        elif dst == "timeout":
                            status = "timeout"
                            detail = ddet
            finally:
                _restore_site(target, orig)

            _append_jsonl(out_path, {
                "site_id": sid, "anchor": site["anchor"], "file": site["file"], "line": site["line"],
                "kind": site["kind"], "script": killed_by or (scripts[0] if scripts else "env_drift.py"),
                "status": status, "killed_by": killed_by, "detail": detail,
                "ran": ran_results, "method": f"subprocess_{args.mode}",
            })

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = [ex.submit(worker, i) for i in range(args.workers)]
            for f in futs:
                f.result()
    finally:
        for wd in worker_dirs:
            _drop_copy(wd, args.use_worktree)
        shutil.rmtree(tmp_root, ignore_errors=True)

    counts: dict[str, int] = {}
    for ln in out_path.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            st = json.loads(ln).get("status", "?")
            counts[st] = counts.get(st, 0) + 1
    wall_s = time.monotonic() - t0_wall
    print(f"SUBPROC done mode={args.mode} wall_s={wall_s:.2f} counts={counts}", flush=True)
    print(f"RESULT killed={counts.get('killed', 0)} count")
    print(f"RESULT survived={counts.get('survived', 0)} count")
    print(f"RESULT timeout={counts.get('timeout', 0)} count")
    print(f"RESULT wall_s={wall_s:.2f} s")
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    dp = max(time.process_time() - t0_p, 1e-9)
    dt = max(time.thread_time() - t0_t, 1e-9)
    print(f"RESULT thread_factor={dp / dt:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
