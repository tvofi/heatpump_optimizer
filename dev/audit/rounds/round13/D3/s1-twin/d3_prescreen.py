#!/usr/bin/env python3
# Metric: Per-mutant kill/survival count across fast closure drivers (and optional env_drift --all) in isolated hardlink copies
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_prescreen.py --spec <json> --scripts tests/guard_pins.py,tests/features_cycle.py
# Expected: null-control killed=0; targeted unpinned mutant killed_count matches measured survivors (exact)
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --null-control (comment-only edit on target file must yield killed_count=0)
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd()
_CHECK_FAIL = re.compile(r"^\s*FAIL\s+(.+?)\s*$", re.M)
_FAILED = re.compile(r"(\d+)\s+of\s+(\d+)\s+(?:[A-Za-z ]+\s+)?FAILED")
_SUMMARY_FAILS = re.compile(
    r"^\s*(\d+) (?:(?:[A-Z][A-Z -]* )?CHECK\(S\) FAILED|FAILURES\b|ISSUES:"
    r"|UNCLAIMED DRIFT\(S\)|COMMITTED FIXTURE\(S\) ARE STALE|NEW DRIFT\(S\))",
    re.M,
)
_ISSUE_BULLETS = re.compile(r"PLAN VIEW ISSUES:\n((?:\s+-\s+.+\n?)+)")
_TRACEBACK = "Traceback (most recent call last):"

# Lines in stdout that denote tests/entities.py checking mutation_budgets.json
# staleness rather than production behavior.
_STALENESS_RE = re.compile(
    r"(mutation_budgets|survivor_triage|unpinned_sites|anchor|mark.?staleness|recorded_at)",
    re.I,
)


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


def failing_count(rc: int, stdout: str, stderr: str) -> tuple[int, list[str]]:
    if rc == 0:
        return 0, []
    fail_lines = _CHECK_FAIL.findall(stdout)
    n_of_m = _FAILED.findall(stdout)
    summaries = [int(n) for n in _SUMMARY_FAILS.findall(stdout)]
    bullets = [len(b.splitlines()) for b in _ISSUE_BULLETS.findall(stdout)]
    if n_of_m:
        n = int(n_of_m[-1][0])
    elif summaries:
        n = sum(summaries)
    elif bullets:
        n = sum(bullets)
    else:
        n = len(fail_lines)
    n += int(_TRACEBACK in stderr)
    return n, fail_lines[:15]


def make_hardlink_copy(src: Path, dst: Path) -> None:
    """Copy repo tree excluding .git and round13 scratch into dst using hardlinks."""
    skip_top = {".git", "__pycache__"}
    for root, dirs, files in os.walk(src):
        rel = Path(root).relative_to(src)
        parts = rel.parts
        if parts and parts[0] in skip_top:
            dirs[:] = []
            continue
        if len(parts) >= 3 and parts[:3] == ("dev", "audit", "rounds") and len(parts) >= 4 and parts[3] == "round13":
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        target_dir = dst / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        for fn in files:
            if fn.endswith(".pyc"):
                continue
            sp = Path(root) / fn
            dp = target_dir / fn
            if sp.is_symlink():
                os.symlink(os.readlink(sp), dp)
            elif parts and parts[0] == "custom_components":
                shutil.copy2(sp, dp)
            else:
                os.link(sp, dp)


def apply_single_line_patch(root: Path, rel_file: str, line_no: int, old: str, new: str) -> tuple[bytes, bytes]:
    p = root / rel_file
    orig_bytes = p.read_bytes()
    lines = orig_bytes.decode("utf-8").splitlines(keepends=True)
    idx = line_no - 1
    if idx < 0 or idx >= len(lines):
        raise ValueError(f"{rel_file}:{line_no} out of range (len={len(lines)})")
    cur = lines[idx]
    nl = "\n" if cur.endswith("\n") else ""
    cur_body = cur[:-1] if nl else cur
    if cur_body != old:
        raise ValueError(f"{rel_file}:{line_no} mismatch:\n  got: {cur_body!r}\n  exp: {old!r}")
    lines[idx] = new + nl
    new_bytes = "".join(lines).encode("utf-8")
    p.unlink(missing_ok=True)
    p.write_bytes(new_bytes)
    return orig_bytes, new_bytes


def run_script(work: Path, script: str, timeout: int, extra_args: list[str] | None = None) -> dict:
    py = sys.executable
    env = os.environ.copy()
    env["PYTHONPATH"] = "tests/hastub"
    for _var in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    ):
        env[_var] = "1"
    cmd = [py, script, *(extra_args or [])]
    if script.endswith(".mjs"):
        cmd = ["node", script, *(extra_args or [])]
    t0 = time.monotonic()
    timed_out = False
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(work),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
        )
        rc, out, err = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        rc = -9
        out = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
    elapsed = round(time.monotonic() - t0, 2)
    fc, fail_lines = failing_count(rc, out, err)
    tb_tail = ""
    if _TRACEBACK in err:
        idx = err.rfind(_TRACEBACK)
        tb_tail = err[idx:idx + 500].replace("\n", " | ")
    inherited_refusal = "INHERITED CLAIMS" in out or "INHERITED CLAIMS" in err
    staleness_only = bool(fail_lines) and all(_STALENESS_RE.search(fl) for fl in fail_lines) and not tb_tail
    return {
        "script": script,
        "rc": rc,
        "timed_out": timed_out,
        "elapsed_s": elapsed,
        "failing_count": fc,
        "fail_lines": fail_lines,
        "traceback": tb_tail,
        "inherited_claims_refusal": inherited_refusal,
        "staleness_only": staleness_only,
        "killed": (not timed_out) and rc != 0 and fc > 0 and (not inherited_refusal),
        "tail": (out.strip().splitlines()[-1] if out.strip() else (err.strip().splitlines()[-1] if err.strip() else "")),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", help="JSON file with list of mutant specs {id, file, line, kind, old, new}")
    ap.add_argument("--file", help="Single mutant relative path")
    ap.add_argument("--line", type=int, help="Single mutant 1-based line")
    ap.add_argument("--old", help="Exact line text without newline")
    ap.add_argument("--new", help="Replacement line text without newline")
    ap.add_argument("--id", default="M1")
    ap.add_argument("--scripts", required=True, help="Comma-separated test scripts")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--stop-on-kill", action="store_true")
    ap.add_argument("--null-control", action="store_true")
    ap.add_argument("--drift-base", default=None, help="Baseline SHA for in-place env_drift.py --all (with SHA-256 restore)")
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args()

    p0 = time.process_time()
    t0 = time.thread_time()

    scripts = [s.strip() for s in args.scripts.split(",") if s.strip()]
    if args.spec:
        mutants = json.loads(Path(args.spec).read_text())
    else:
        if not (args.file and args.line and args.old is not None and args.new is not None):
            ap.error("provide --spec or (--file, --line, --old, --new)")
        mutants = [{"id": args.id, "file": args.file, "line": args.line, "kind": "custom", "old": args.old, "new": args.new}]

    if args.null_control:
        # Convert each mutant to a comment-only edit on the target file (append harmless comment line)
        mutants = [{
            "id": f"{m['id']}-NULL",
            "file": m["file"],
            "line": m["line"],
            "kind": "NULL_COMMENT",
            "old": m["old"],
            "new": m["old"] + "  # null-control comment",
        } for m in mutants]

    results = []
    tmpdir = Path(tempfile.mkdtemp(prefix="d3-prescreen-"))
    try:
        base_work = tmpdir / "work"
        make_hardlink_copy(ROOT, base_work)
        for m in mutants:
            mid = m["id"]
            rel_file = m["file"]
            orig_bytes, new_bytes = apply_single_line_patch(base_work, rel_file, m["line"], m["old"], m["new"])
            # Also apply drift check on ROOT with strict SHA-256 restore if requested
            runs = []
            killed_by = []
            beh_killed_by = []
            try:
                for sp in scripts:
                    r = run_script(base_work, sp, args.timeout)
                    runs.append(r)
                    if r["killed"]:
                        killed_by.append(sp)
                        if not r["staleness_only"]:
                            beh_killed_by.append(sp)
                        if args.stop_on_kill and not r["staleness_only"]:
                            break
                if args.drift_base and not (args.stop_on_kill and beh_killed_by):
                    tgt = ROOT / rel_file
                    root_orig = tgt.read_bytes()
                    root_hash = hashlib.sha256(root_orig).hexdigest()
                    try:
                        tgt.unlink(missing_ok=True)
                        tgt.write_bytes(new_bytes)
                        dr = run_script(ROOT, "tests/env_drift.py", max(args.timeout, 420), ["--all", args.drift_base])
                        dr["script"] = f"tests/env_drift.py --all {args.drift_base[:12]}"
                        runs.append(dr)
                        if dr["killed"]:
                            killed_by.append(dr["script"])
                            beh_killed_by.append(dr["script"])
                    finally:
                        tgt.unlink(missing_ok=True)
                        tgt.write_bytes(root_orig)
                        if hashlib.sha256(tgt.read_bytes()).hexdigest() != root_hash:
                            raise RuntimeError(f"FATAL: failed to restore {tgt}")
            finally:
                # Restore hardlinked copy cleanly
                p = base_work / rel_file
                p.unlink(missing_ok=True)
                p.write_bytes(orig_bytes)

            rec = {
                "id": mid,
                "file": rel_file,
                "line": m["line"],
                "kind": m.get("kind", ""),
                "old": m["old"],
                "new": m["new"],
                "killed_by": killed_by,
                "beh_killed_by": beh_killed_by,
                "survived": len(beh_killed_by) == 0,
                "runs": runs,
            }
            results.append(rec)
            verdict = "SURVIVED" if rec["survived"] else f"KILLED({','.join(Path(x).name.split()[0] for x in beh_killed_by)})"
            print(f"[{mid}] {Path(rel_file).name}:{m['line']} {m.get('kind','')} -> {verdict}", flush=True)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    survived_n = sum(1 for r in results if r["survived"])
    killed_n = len(results) - survived_n
    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]

    print(f"RESULT mutants_total={len(results)} count")
    print(f"RESULT mutants_killed={killed_n} count")
    print(f"RESULT mutants_survived={survived_n} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(results, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
