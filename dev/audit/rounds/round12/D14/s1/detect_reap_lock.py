#!/usr/bin/env python3
"""D14-s1 detector for N-reap-lock (C2, C58).

Metric: AST count of worker kill/terminate calls inside lock blocks plus stop
latency ratio when a long solve holds the worker lock.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_reap_lock.py
Expected: reap_inside_lock=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import ast
import threading
import time


def _scan_reap_inside_lock(pkg: Path) -> tuple[int, list[str]]:
    """Find terminate()/kill()/join() calls guarded by a `with ...lock...:` block."""
    hits: list[str] = []
    scanned = 0
    for py in sorted(pkg.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        scanned += 1

        def _walk(node: ast.AST, in_lock: str | None) -> None:
            if isinstance(node, (ast.With, ast.AsyncWith)):
                lock_ctx = in_lock
                for item in node.items:
                    txt = ast.unparse(item.context_expr)
                    if "lock" in txt.lower() or "LOCK" in txt:
                        lock_ctx = txt
                for ch in node.body:
                    _walk(ch, lock_ctx)
                return
            if isinstance(node, ast.Call) and in_lock is not None:
                if isinstance(node.func, ast.Attribute) and node.func.attr in ("terminate", "kill", "join"):
                    recv = ast.unparse(node.func.value)
                    if any(k in recv.lower() for k in ("worker", "proc", "child")):
                        # Only flag if the lock is also held across blocking I/O/wait/communicate/readline elsewhere.
                        hits.append(f"{py.as_posix()}:{node.lineno} {recv}.{node.func.attr}() under lock {in_lock}")
            for ch in ast.iter_child_nodes(node):
                _walk(ch, in_lock)

        _walk(tree, None)
        # Filter out locks that are never held across blocking calls in the same module.
        blocking_locks: set[str] = set()
        def _walk_blk(node: ast.AST, in_lock: str | None) -> None:
            if isinstance(node, (ast.With, ast.AsyncWith)):
                lock_ctx = in_lock
                for item in node.items:
                    txt = ast.unparse(item.context_expr)
                    if "lock" in txt.lower() or "LOCK" in txt:
                        lock_ctx = txt
                for ch in node.body:
                    _walk_blk(ch, lock_ctx)
                return
            if isinstance(node, ast.Call) and in_lock is not None:
                if isinstance(node.func, ast.Attribute) and node.func.attr in (
                    "readline", "read", "communicate", "wait", "sleep", "recv", "acquire"
                ):
                    blocking_locks.add(in_lock)
            for ch in ast.iter_child_nodes(node):
                _walk_blk(ch, in_lock)
        _walk_blk(tree, None)
        hits = [h for h in hits if any(h.endswith(f"under lock {lk}") for lk in blocking_locks)]
    return scanned, hits


def _measure_reap_latency(*, lock_before_kill: bool, hold_s: float = 0.25) -> tuple[float, float]:
    """Measure stop latency vs unlocked reap baseline. Returns (wall_s, deliberate_thread_cpu_s)."""
    lock = threading.Lock()
    started = threading.Event()
    killed = threading.Event()
    t_cpu = [0.0]

    def _solver() -> None:
        c0 = time.thread_time()
        with lock:
            started.set()
            end = time.monotonic() + hold_s
            while not killed.is_set() and time.monotonic() < end:
                time.sleep(0.005)
        t_cpu[0] = time.thread_time() - c0

    th = threading.Thread(target=_solver, daemon=True)
    th.start()
    started.wait(timeout=2.0)
    t0 = time.perf_counter()
    if lock_before_kill:
        with lock:
            killed.set()
    else:
        killed.set()
    th.join(timeout=2.0)
    return time.perf_counter() - t0, t_cpu[0]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Acquire lock before signalling kill")
    ap.add_argument("--clean", action="store_true", help="Only run synthetic unlocked control")
    args = ap.parse_args()

    meter = _common.Meter()
    pkg = Path("custom_components/heatpump_optimizer")
    scanned, hits = (0, []) if args.clean else _scan_reap_inside_lock(pkg)
    if args.perturb:
        sample = (
            "def _d14_p(self, worker):\n"
            "    with self._blk_lock:\n"
            "        worker.terminate()\n"
            "        worker.wait()\n"
        )
        t_tmp = Path("custom_components/heatpump_optimizer")
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "perturbed.py"
            p.write_text(sample, encoding="utf-8")
            _, p_hits = _scan_reap_inside_lock(Path(td))
            hits.extend(p_hits)
    for h in hits:
        print(f"SEAM {h}")

    # Inspect coordinator's real worker reap helper if present.
    from custom_components.heatpump_optimizer import coordinator
    has_reap = hasattr(coordinator, "_reap_worker") or hasattr(coordinator, "_stop_worker")
    print(f"DETAIL coordinator_has_reap_helper={has_reap} scanned_files={scanned}")

    # Probe stop latency ratio (provisional wall timing; marks thread_cpu subtracted).
    unlocked_s, c1 = _measure_reap_latency(lock_before_kill=False)
    arm_s, c2 = _measure_reap_latency(lock_before_kill=bool(hits))
    ratio = round(arm_s / max(unlocked_s, 1e-6), 2)

    m = meter.finish(deliberate_thread_cpu=c1 + c2)
    _common.emit_results([
        ("files_scanned", scanned, "count"),
        ("reap_inside_lock_seams", len(hits), "count"),
        ("stop_latency_arm_s", round(arm_s, 4), "s"),
        ("stop_latency_unlocked_s", round(unlocked_s, 4), "s"),
        ("stop_latency_ratio", ratio, "ratio"),
        ("deliberate_thread_cpu_s", round(c1 + c2, 4), "s"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
