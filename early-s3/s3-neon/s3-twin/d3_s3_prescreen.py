#!/usr/bin/env python3
"""D3-s3 resumable mutant pre-screener using measured closures and env_drift.py --all.

Metric: count of targeted mutants killed vs surviving across their measured fast closure plus env_drift.py --all (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_prescreen.py --spec custom_components/heatpump_optimizer/approach.py:207:CLAMP_DROP --scripts tests/features_plan.py --skip-drift
Expected: prints per-mutant JSONL verdict and RESULT totals (exact count per run).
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
import json
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SKIP_IN_PRESCREEN = frozenset({"tests/stress.py", "tests/edge.py", "tests/backtest.py"})
BASELINE_DEFAULT = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return -1.0


def _recorded_seconds(root: Path, script: str) -> float:
    rp = root / "tests/closures_recorded/tests" / f"{Path(script).name}.json"
    if rp.is_file():
        try:
            return float(json.loads(rp.read_text()).get("seconds", 999.0))
        except (ValueError, OSError):
            return 999.0
    return 999.0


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


def _run_driver(root: Path, script: str, baseline_sha: str, timeout_s: int) -> tuple[int, str, float, bool]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = "tests/hastub"
    if script == "tests/env_drift.py":
        cmd = [sys.executable, script, "--all", baseline_sha]
    elif script.endswith(".mjs"):
        cmd = ["node", script]
    else:
        cmd = [sys.executable, script]
    t0 = time.monotonic()
    timed_out = False
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(root),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout_s,
        )
        rc = proc.returncode
        out = proc.stdout
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        rc = 124
        out = (exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""))
    return rc, out, time.monotonic() - t0, timed_out


def _select_mutants(root: Path, m, specs: list[str], group: str | None) -> list[dict]:
    inv = m.inventory()
    if group == "debt":
        out = subprocess.check_output(
            [sys.executable, str(root / "tools/audit/check_scopes.py"), "--repo", str(root), "--ref", BASELINE_DEFAULT, "--seat", "D3-s3"],
            text=True,
        )
        m234 = {
            ln.split("\t")[2]
            for ln in out.splitlines()
            if ln.startswith("M2+M3+M4\t")
        }
        b = m.load_budgets()
        tr = b.get("survivor_triage", {})
        chosen = []
        for s in inv:
            if s["file"] not in m234:
                continue
            rec = tr.get(s["anchor"])
            if m.disposition_matches(rec, s) and rec.get("verdict") == "gap" and rec.get("owner") == "debt:D3-s3":
                chosen.append(s)
        return chosen
    chosen = []
    for sp in specs:
        parts = sp.split(":")
        rel, ln, kind = parts[0], int(parts[1]), parts[2]
        occ = int(parts[3]) if len(parts) >= 4 else 0
        matches = [s for s in inv if s["file"] == rel and s["line"] == ln and s["kind"] == kind]
        if occ >= len(matches):
            raise ValueError(f"spec {sp!r}: found {len(matches)} match(es)")
        chosen.append(matches[occ])
    return chosen


def _load_done(out_path: Path) -> set[str]:
    done = set()
    if out_path.is_file():
        for line in out_path.read_text().splitlines():
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
                if rec.get("verdict") in ("killed", "survived"):
                    done.add(rec["key"])
            except ValueError:
                pass
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", action="append", default=[], help="file:line:kind[:occ]")
    ap.add_argument("--group", choices=["debt"], default=None)
    ap.add_argument("--scripts", nargs="*", default=None, help="override closure script list")
    ap.add_argument("--max-scripts", type=int, default=0, help="cap scripts per mutant (0 = all)")
    ap.add_argument("--timeout", type=int, default=420, help="per-driver timeout seconds")
    ap.add_argument("--baseline-sha", default=BASELINE_DEFAULT)
    ap.add_argument("--skip-drift", action="store_true")
    ap.add_argument("--out", default=None, help="JSONL output path under $TMPDIR")
    ap.add_argument("--exclude-scripts", nargs="*", default=[])
    args = ap.parse_args()

    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    root = Path.cwd()
    sys.path.insert(0, str(root / "tests"))
    import mutation_table as m

    targets = _select_mutants(root, m, args.spec, args.group)
    closures = m.load_closures()
    exclude = set(SKIP_IN_PRESCREEN) | set(args.exclude_scripts)

    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="hpo-prescreen-")) / "results.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = _load_done(out_path)

    killed_n = survived_n = inconclusive_n = skipped_n = 0
    zero_run = m.ScriptRun(rc=0, failed=0, seconds=0.0, stdout="", stderr="", timed_out=False)

    # Restore mutated file if interrupted by SIGINT/SIGTERM.
    restore_state: list[tuple[Path, bytes]] = []

    def _restore_now(*_a):
        while restore_state:
            p, orig = restore_state.pop()
            p.write_bytes(orig)

    def _on_signal(sig, _frame):
        _restore_now()
        raise SystemExit(128 + sig)

    prev_int = signal.signal(signal.SIGINT, _on_signal)
    prev_term = signal.signal(signal.SIGTERM, _on_signal)

    try:
        for s in targets:
            key = f"{s['file']}:{s['line']}:{s['kind']}:{s['anchor']}"
            if key in done:
                skipped_n += 1
                continue
            rel = s["file"]
            if args.scripts is not None:
                drv = [d for d in args.scripts if d not in exclude]
            else:
                drv = [d for d, fs in closures.items() if rel in fs and d not in exclude and d != "tests/env_drift.py"]
                drv.sort(key=lambda d: (_recorded_seconds(root, d), d))
                if not args.skip_drift and any(d == "tests/env_drift.py" for d, fs in closures.items() if rel in fs):
                    drv.append("tests/env_drift.py")
            if args.max_scripts > 0:
                drv = drv[: args.max_scripts]

            target_path = root / rel
            orig_bytes = _apply_line_edit(target_path, s["line"], s["old"], s["new"])
            restore_state.append((target_path, orig_bytes))
            verdict = "survived"
            killer = None
            ran = []
            try:
                for sc in drv:
                    rc, out, secs, timed_out = _run_driver(root, sc, args.baseline_sha, args.timeout)
                    sr = m.ScriptRun(rc=rc, failed=0, seconds=secs, stdout=out, stderr="", timed_out=timed_out)
                    fc = m.failing_count(sr)
                    did_kill = (not timed_out) and m.killed(sc, sr, zero_run)
                    ran.append({"script": sc, "rc": rc, "failed": fc, "seconds": round(secs, 2), "timed_out": timed_out, "killed": did_kill})
                    if did_kill:
                        verdict = "killed"
                        killer = sc
                        break
                    if timed_out:
                        verdict = "inconclusive"
            finally:
                _restore_now()

            if verdict == "killed":
                killed_n += 1
            elif verdict == "survived":
                survived_n += 1
            else:
                inconclusive_n += 1

            rec = {
                "key": key,
                "file": rel,
                "line": s["line"],
                "kind": s["kind"],
                "anchor": s["anchor"],
                "old": s["old"],
                "new": s["new"],
                "verdict": verdict,
                "killer": killer,
                "ran": ran,
                "load1": _load1(),
            }
            with out_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
            print(f"PRESCREEN {verdict.upper():12s} {rel}:{s['line']} {s['kind']} killer={killer} scripts={len(ran)}", flush=True)
    finally:
        _restore_now()
        signal.signal(signal.SIGINT, prev_int)
        signal.signal(signal.SIGTERM, prev_term)

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT targets={len(targets)} count")
    print(f"RESULT skipped={skipped_n} count")
    print(f"RESULT killed={killed_n} count")
    print(f"RESULT survived={survived_n} count")
    print(f"RESULT inconclusive={inconclusive_n} count")
    print(f"RESULT out_path={out_path} path")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
