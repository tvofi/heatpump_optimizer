#!/usr/bin/env python3
"""D3-s3 parallel literal-file subprocess mutant screener + cached env_drift capture checker.

Uses isolated git worktrees (one per worker) so production files in the reference
checkout are never modified. Supports:
- --mode killed_by: drive each target with a specified driver script (single-killer fast path)
- --mode closure: drive each target across a list of scripts (or its measured closure)
- --mode env_drift: compare env_drift.py capture_tree(--all) against a cached baseline capture

Metric: count of target mutants killed/survived/timeout/inconclusive (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_subproc_screen.py --repo <base-wt> --workers 4 --targets <targets.json> --script <driver.py> --out <results.jsonl>
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container, Python 3.14.7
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
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")

import argparse
import concurrent.futures
import json
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


def _apply_line_edit(path: Path, line_no: int, old: str, new: str) -> bytes:
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    idx = line_no - 1
    if idx < 0 or idx >= len(lines):
        raise ValueError(f"{path}:{line_no} out of range (len={len(lines)})")
    cur = lines[idx]
    eol = "\r\n" if cur.endswith("\r\n") else "\n" if cur.endswith("\n") else ""
    body = cur[: len(cur) - len(eol)] if eol else cur
    if body != old:
        raise ValueError(f"{path}:{line_no} mismatch: expected {old!r}, got {body!r}")
    lines[idx] = new + eol
    path.write_bytes("".join(lines).encode("utf-8"))
    return raw


def _first_fail_line(out: str, err: str) -> str:
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("FAIL "):
            return s[:220]
    for line in out.splitlines():
        if "FAILED" in line or "FAILURES" in line or "UNCLAIMED DRIFT" in line or "STALE" in line:
            return line.strip()[:220]
    if "Traceback (most recent call last):" in err:
        tail = [ln.strip() for ln in err.splitlines() if ln.strip()]
        return (tail[-1] if tail else "Traceback")[:220]
    return ""


def _run_one_script(
    wt: Path,
    script: str,
    timeout_s: int,
    *,
    env_override: dict[str, str] | None = None,
    baseline_capture: dict | None = None,
    env_drift_mod=None,
    may_drift: dict | None = None,
    baseline_sha: str = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894",
    mt_mod=None,
    zero_run=None,
) -> dict:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = "tests/hastub"
    if env_override:
        for _k, _v in env_override.items():
            if _v == "":
                env.pop(_k, None)
            else:
                env[_k] = _v
    # Use a private temp dir per invocation to avoid collisions across workers.
    td = tempfile.mkdtemp(prefix="hpo-sub-")
    env["TMPDIR"] = td
    t0 = time.monotonic()
    try:
        if script == "tests/env_drift.py" and baseline_capture is not None and env_drift_mod is not None:
            out_cap = Path(td) / "branch_cap.json"
            proc = subprocess.run(
                [sys.executable, "tests/env_drift.py", "--capture", str(wt), str(out_cap), "--all"],
                cwd=str(wt),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout_s if timeout_s > 0 else None,
            )
            dt = time.monotonic() - t0
            if proc.returncode != 0 or not out_cap.is_file():
                err_tail = (proc.stderr or proc.stdout or "")[-220:]
                return {
                    "script": script,
                    "rc": proc.returncode,
                    "failed": 1 if "Traceback" in proc.stderr else 0,
                    "killed": "Traceback" in proc.stderr,
                    "timed_out": False,
                    "seconds": round(dt, 2),
                    "fail_line": err_tail,
                    "method": "env_drift_capture",
                }
            branch_cap = json.loads(out_cap.read_text(encoding="utf-8"))
            import contextlib, io as _io
            _buf = _io.StringIO()
            with contextlib.redirect_stdout(_buf):
                drifted_n, _claimed, may_hits = env_drift_mod.judge_drift(
                    branch_cap, baseline_capture, {}, may_drift or {}, baseline_sha
                )
            did_kill = drifted_n > 0
            diff_lines = [ln.strip() for ln in _buf.getvalue().splitlines() if ln.strip().startswith(("DRIFT ", "DIFF ", "MISSING ", "FAIL "))]
            return {
                "script": script,
                "rc": 1 if did_kill else 0,
                "failed": drifted_n,
                "killed": did_kill,
                "timed_out": False,
                "seconds": round(dt, 2),
                "fail_line": (f"UNCLAIMED DRIFT({drifted_n}): {'; '.join(diff_lines[:3])}"[:220] if did_kill else f"may_drift_hits={len(may_hits)}"),
                "method": "env_drift_capture",
            }
        if script.endswith(".mjs"):
            cmd = ["node", script]
        else:
            cmd = [sys.executable, script]
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(wt),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout_s if timeout_s > 0 else None,
            )
        except subprocess.TimeoutExpired:
            return {
                "script": script,
                "rc": 124,
                "failed": 0,
                "killed": False,
                "timed_out": True,
                "seconds": round(time.monotonic() - t0, 2),
                "fail_line": f"timed out after {timeout_s}s",
                "method": "subprocess",
            }
        dt = time.monotonic() - t0
        sr = mt_mod.ScriptRun(
            rc=proc.returncode,
            failed=0,
            seconds=dt,
            stdout=proc.stdout,
            stderr=proc.stderr,
            timed_out=False,
        )
        fc = mt_mod.failing_count(sr)
        did_kill = mt_mod.killed(script, sr, zero_run)
        return {
            "script": script,
            "rc": proc.returncode,
            "failed": fc,
            "killed": did_kill,
            "timed_out": False,
            "seconds": round(dt, 2),
            "fail_line": _first_fail_line(proc.stdout, proc.stderr) if did_kill else "",
            "method": "subprocess",
        }
    finally:
        shutil.rmtree(td, ignore_errors=True)


def _ensure_worktrees(base_repo: Path, wt_prefix: Path, count: int, sha: str) -> list[Path]:
    wts = []
    for i in range(count):
        wt = Path(f"{wt_prefix}-{i}")
        if not wt.exists():
            subprocess.check_call(
                ["git", "worktree", "add", "--detach", str(wt), sha],
                cwd=str(base_repo),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        wts.append(wt)
    return wts


def _load_done(out_path: Path, script_tag: str) -> set[str]:
    done: set[str] = set()
    if not out_path.is_file():
        return done
    for line in out_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if rec.get("script") == script_tag and rec.get("verdict") in ("killed", "survived"):
            done.add(rec["key"])
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="reference baseline worktree")
    ap.add_argument("--wt-prefix", default="/tmp/hpo-wt-mw")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--targets", required=True)
    ap.add_argument("--script", required=True, help="driver script to run")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=300, help="per-run timeout seconds (0=none)")
    ap.add_argument("--only-const", action="store_true")
    ap.add_argument("--only-non-const", action="store_true")
    ap.add_argument("--baseline-capture", default=None, help="cached JSON from env_drift.py --capture --all")
    ap.add_argument("--baseline-sha", default="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894")
    ap.add_argument("--unset-typing-python", action="store_true")
    ap.add_argument("--keep-worktrees", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    all_targets = json.loads(Path(args.targets).read_text(encoding="utf-8"))
    done = _load_done(out_path, args.script)
    targets = []
    for t in all_targets:
        if t["key"] in done:
            continue
        if args.only_const and t["kind"] != "CONST":
            continue
        if args.only_non_const and t["kind"] == "CONST":
            continue
        targets.append(t)

    if not targets:
        print(f"RESULT script={args.script} targets=0 skipped_done={len(done)}")
        return 0

    sys.path.insert(0, str(repo / "tests"))
    import mutation_table as mt_mod

    zero_run = mt_mod.ScriptRun(rc=0, failed=0, seconds=0.0, stdout="", stderr="", timed_out=False)

    baseline_capture = None
    env_drift_mod = None
    may_drift = None
    if args.script == "tests/env_drift.py":
        if not args.baseline_capture:
            raise SystemExit("env_drift.py requires --baseline-capture")
        import env_drift as env_drift_mod  # type: ignore[no-redef]
        baseline_capture = json.loads(Path(args.baseline_capture).read_text(encoding="utf-8"))
        may_drift = env_drift_mod._may_drift(str(repo))

    n_workers = min(args.workers, len(targets))
    wts = _ensure_worktrees(repo, Path(args.wt_prefix), n_workers, args.baseline_sha)
    wt_q: queue.Queue[Path] = queue.Queue()
    for wt in wts:
        wt_q.put(wt)

    lock = threading.Lock()
    counts = {"killed": 0, "survived": 0, "timeout": 0, "error": 0}
    env_override = {}
    if args.unset_typing_python:
        # Remove HPO_TYPING_PYTHON by passing empty string (handled below).
        env_override["HPO_TYPING_PYTHON"] = ""

    def _work(t: dict) -> None:
        wt = wt_q.get()
        target_file = wt / t["file"]
        orig_bytes = None
        try:
            orig_bytes = _apply_line_edit(target_file, t["line"], t["old"], t["new"])
            # For typing_ruler, keep HPO_TYPING_PYTHON if not unset
            res = _run_one_script(
                wt,
                args.script,
                args.timeout,
                env_override=env_override,
                baseline_capture=baseline_capture,
                env_drift_mod=env_drift_mod,
                may_drift=may_drift,
                baseline_sha=args.baseline_sha,
                mt_mod=mt_mod,
                zero_run=zero_run,
            )
            if res["timed_out"]:
                verdict = "timeout"
            elif res["killed"]:
                verdict = "killed"
            elif res["rc"] < 0 and res["failed"] == 0:
                verdict = "error"
            else:
                verdict = "survived"
            rec = {
                "key": t["key"],
                "file": t["file"],
                "line": t["line"],
                "kind": t["kind"],
                "anchor": t["anchor"],
                "script": args.script,
                "verdict": verdict,
                "reason": f"rc={res['rc']} failed={res['failed']}",
                "fail_name": res["fail_line"],
                "detail": "",
                "elapsed_s": res["seconds"],
                "method": res["method"],
            }
        except Exception as exc:
            verdict = "error"
            rec = {
                "key": t["key"],
                "file": t["file"],
                "line": t["line"],
                "kind": t["kind"],
                "anchor": t["anchor"],
                "script": args.script,
                "verdict": "error",
                "reason": f"{type(exc).__name__}: {str(exc)[:180]}",
                "fail_name": "",
                "detail": "",
                "elapsed_s": 0.0,
                "method": "subprocess",
            }
        finally:
            if orig_bytes is not None:
                target_file.write_bytes(orig_bytes)
            wt_q.put(wt)
        with lock:
            counts[verdict] += 1
            with out_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
            done_n = sum(counts.values())
            if done_n % 10 == 0 or verdict != "killed" or done_n == len(targets):
                print(
                    f"SUBPROC [{done_n}/{len(targets)}] {verdict.upper():8s} "
                    f"{t['file']}:{t['line']} {t['kind']} ({args.script}) {rec['elapsed_s']}s {rec['fail_name'][:80]}",
                    flush=True,
                )

    t0 = time.monotonic()
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as pool:
            futs = [pool.submit(_work, t) for t in targets]
            for f in futs:
                f.result()
    finally:
        if not args.keep_worktrees:
            for wt in wts:
                subprocess.run(
                    ["git", "worktree", "remove", "--force", str(wt)],
                    cwd=str(repo),
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
    elapsed = time.monotonic() - t0
    print(
        f"RESULT script={args.script} targets={len(targets)} killed={counts['killed']} "
        f"survived={counts['survived']} timeout={counts['timeout']} error={counts['error']} elapsed_s={elapsed:.2f}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
