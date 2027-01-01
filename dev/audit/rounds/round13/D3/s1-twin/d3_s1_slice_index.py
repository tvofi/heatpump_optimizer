#!/usr/bin/env python3
# Metric: Per-unit D3-s1 line-execution index (and optional golden payload snapshot) via sys.monitoring
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_s1_slice_index.py --mode guard_pins --out <index.json>
# Expected: guard_pins produces 98 units with zero baseline failures; perturbation drops 1 unit when --limit-units 1 is passed
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --limit-units 1 (truncates indexed units to 1; units_indexed falls from full count to 1)
from __future__ import annotations

import argparse
import ast
import builtins
import io
import json
import os
import resource
import sys
import time
import types
from contextlib import redirect_stdout
from pathlib import Path

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

ROOT = Path.cwd().resolve()
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "custom_components"))

S1_FILES = frozenset((
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/coordinator.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/dhw_planner.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/sysid.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
))

_PKG_PREFIX = "custom_components/heatpump_optimizer/"
_TOOL_ID = 4


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


class LineTracer:
    """Lightweight sys.monitoring LINE tracer scoped to the 12 D3-s1 files."""

    def __init__(self) -> None:
        self.hits: dict[str, set[int]] = {}
        self.code_rel: dict[str, str | None] = {}
        self.mon = sys.monitoring
        self._installed = False

    def _rel(self, filename: str) -> str | None:
        cached = self.code_rel.get(filename)
        if cached is not None or filename in self.code_rel:
            return cached
        idx = filename.rfind(_PKG_PREFIX)
        rel = filename[idx:] if idx >= 0 and filename.endswith(".py") else None
        if rel not in S1_FILES:
            rel = None
        self.code_rel[filename] = rel
        return rel

    def _on_line(self, code, line: int):
        rel = self._rel(code.co_filename)
        if rel is not None:
            s = self.hits.get(rel)
            if s is None:
                self.hits[rel] = {line}
            else:
                s.add(line)
        return self.mon.DISABLE

    def start(self) -> None:
        self.mon.use_tool_id(_TOOL_ID, "d3-s1-index")
        self.mon.register_callback(_TOOL_ID, self.mon.events.LINE, self._on_line)
        self.mon.set_events(_TOOL_ID, self.mon.events.LINE)
        self._installed = True

    def reset(self) -> None:
        self.hits = {}
        if self._installed:
            self.mon.restart_events()

    def snapshot(self) -> dict[str, list[int]]:
        return {k: sorted(v) for k, v in sorted(self.hits.items())}

    def stop(self) -> None:
        if self._installed:
            self.mon.set_events(_TOOL_ID, 0)
            self.mon.register_callback(_TOOL_ID, self.mon.events.LINE, None)
            self.mon.free_tool_id(_TOOL_ID)
            self._installed = False


def _find_results(ns: dict):
    from harness import Results  # noqa: PLC0415

    for v in ns.values():
        if isinstance(v, Results):
            return v
    return None


def index_guard_pins(tracer: LineTracer, limit_units: int | None) -> dict:
    script = "tests/guard_pins.py"
    path = str(ROOT / script)
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src, filename=path)

    # Execute module defs without `if __name__ == "__main__":`
    mod_body = [n for n in tree.body if not (isinstance(n, ast.If) and "main" in ast.unparse(n.test))]
    main_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    mod = types.ModuleType("guard_pins_idx")
    mod.__file__ = path
    mod.__builtins__ = builtins
    sys.modules[mod.__name__] = mod
    ns = mod.__dict__
    tracer.reset()
    with redirect_stdout(io.StringIO()):
        exec(compile(ast.Module(body=mod_body, type_ignores=[]), path, "exec"), ns)
    header_hits = tracer.snapshot()

    # Statement 0 is `R = Results(...)`, last statement is `return R.close(...)`
    init_stmt = main_fn.body[0]
    body_stmts = main_fn.body[1:-1]
    if limit_units is not None:
        body_stmts = body_stmts[:limit_units]

    from harness import Results  # noqa: PLC0415
    with redirect_stdout(io.StringIO()):
        exec(compile(ast.Module(body=[init_stmt], type_ignores=[]), path, "exec"), ns)
    R: Results = ns["R"]

    units = []
    for i, st in enumerate(body_stmts):
        uid = f"gp_{i:03d}_L{st.lineno}"
        label = ast.unparse(st).splitlines()[0][:100]
        f0, c0 = R.failures, R.checks
        t0 = time.monotonic()
        tracer.reset()
        err = None
        try:
            with redirect_stdout(io.StringIO()):
                exec(compile(ast.Module(body=[st], type_ignores=[]), path, "exec"), ns)
        except BaseException as exc:
            err = f"{type(exc).__name__}: {exc}"
        elapsed = round(time.monotonic() - t0, 4)
        df = R.failures - f0
        dc = R.checks - c0
        units.append({
            "id": uid,
            "idx": i,
            "lineno": st.lineno,
            "label": label,
            "elapsed_s": elapsed,
            "checks": dc,
            "failures": df,
            "passed": (err is None and df == 0),
            "error": err,
            "hits": tracer.snapshot(),
        })
        print(f"  [{i+1}/{len(body_stmts)}] {uid} {elapsed:.2f}s chk={dc} fail={df} err={err is not None}", flush=True)

    return {
        "mode": "guard_pins",
        "script": script,
        "header_hits": header_hits,
        "units": units,
    }


def index_sections(script: str, tracer: LineTracer, limit_units: int | None) -> dict:
    import case_select as cs  # noqa: PLC0415

    path = str(ROOT / script)
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src, filename=path)
    header, _, spans, _ = cs.split(src, tree)
    flags = cs._flags(header)
    aliases = cs._aliases(tree)
    st_needs = cs.static_needs(spans, header, aliases)

    # Load dynamic needs from case_closures.json if available for this script.
    dyn_needs: dict[str, list[str]] = {}
    cc_path = ROOT / "tests" / "case_closures.json"
    if cc_path.is_file():
        cc = json.loads(cc_path.read_text(encoding="utf-8"))
        ent = (cc.get("scripts") or {}).get(script)
        if ent and isinstance(ent.get("spans"), list):
            for sp in ent["spans"]:
                if isinstance(sp, dict) and "id" in sp and "needs" in sp:
                    dyn_needs[sp["id"]] = list(sp["needs"])
        elif ent and isinstance(ent.get("spans"), dict):
            for sid, sp in ent["spans"].items():
                if isinstance(sp, dict) and "needs" in sp:
                    dyn_needs[sid] = list(sp["needs"])
        elif ent and isinstance(ent.get("needs"), dict):
            dyn_needs = {k: list(v) for k, v in ent["needs"].items()}

    module = types.ModuleType("__main__")
    module.__file__ = path
    module.__builtins__ = builtins
    saved_main, saved_argv = sys.modules.get("__main__"), sys.argv[:]
    sys.modules["__main__"] = module
    sys.argv[0] = path
    ns = module.__dict__

    try:
        tracer.reset()
        t0 = time.monotonic()
        with redirect_stdout(io.StringIO()):
            exec(compile(ast.Module(body=header, type_ignores=[]), path, "exec", flags=flags, dont_inherit=True), ns)
        header_s = round(time.monotonic() - t0, 4)
        header_hits = tracer.snapshot()
        R = _find_results(ns)

        run_spans = spans[:limit_units] if limit_units is not None else spans
        units = []
        for i, sp in enumerate(run_spans):
            f0 = R.failures if R is not None else 0
            c0 = R.checks if R is not None else 0
            t0 = time.monotonic()
            tracer.reset()
            err = None
            try:
                with redirect_stdout(io.StringIO()):
                    exec(compile(ast.Module(body=sp.stmts, type_ignores=[]), path, "exec", flags=flags, dont_inherit=True), ns)
            except BaseException as exc:
                err = f"{type(exc).__name__}: {exc}"
            elapsed = round(time.monotonic() - t0, 4)
            df = (R.failures - f0) if R is not None else 0
            dc = (R.checks - c0) if R is not None else 0
            # Merge static_needs and dynamic needs if present
            needs_set = set(st_needs.get(sp.id, ()))
            if sp.id in dyn_needs:
                needs_set.update(dyn_needs[sp.id])
            units.append({
                "id": sp.id,
                "idx": i,
                "lineno": sp.stmts[0].lineno if sp.stmts else 0,
                "label": getattr(sp, "title", sp.id),
                "elapsed_s": elapsed,
                "checks": dc,
                "failures": df,
                "passed": (err is None and df == 0),
                "error": err,
                "needs": sorted(needs_set),
                "static_needs": sorted(st_needs.get(sp.id, ())),
                "dynamic_needs": sorted(dyn_needs.get(sp.id, ())),
                "hits": tracer.snapshot(),
            })
            if (i + 1) % 20 == 0 or i + 1 == len(run_spans) or err is not None or df > 0:
                print(f"  [{i+1}/{len(run_spans)}] {sp.id} {elapsed:.2f}s chk={dc} fail={df} err={err is not None}", flush=True)
        return {
            "mode": "sections",
            "script": script,
            "header_s": header_s,
            "header_hits": header_hits,
            "units": units,
        }
    finally:
        sys.modules["__main__"] = saved_main
        sys.argv[:] = saved_argv


def index_golden(tracer: LineTracer, limit_units: int | None, payloads_out: str | None) -> dict:
    tracer.reset()
    with redirect_stdout(io.StringIO()):
        import golden  # noqa: PLC0415
    header_hits = tracer.snapshot()

    items: list[tuple[str, str, object]] = []
    for name, spec in golden.SCENARIOS.items():
        items.append((name, "scenario", spec))
    for name, cfg in golden.coordinator_scenarios().items():
        items.append((name, "coordinator", cfg))
    items.append(("config_flow", "config_flow", None))
    if limit_units is not None:
        items = items[:limit_units]

    units = []
    payloads = {}
    for i, (name, kind, arg) in enumerate(items):
        t0 = time.monotonic()
        tracer.reset()
        err = None
        payload = None
        try:
            with redirect_stdout(io.StringIO()):
                if kind == "scenario":
                    payload = golden.capture(name, arg)
                elif kind == "coordinator":
                    payload = golden.capture_coordinator(arg)
                else:
                    payload = golden.capture_config_flow()
        except BaseException as exc:
            err = f"{type(exc).__name__}: {exc}"
        elapsed = round(time.monotonic() - t0, 4)
        if payload is not None:
            payloads[name] = payload
        units.append({
            "id": name,
            "idx": i,
            "kind": kind,
            "elapsed_s": elapsed,
            "passed": err is None,
            "error": err,
            "hits": tracer.snapshot(),
        })
        print(f"  [{i+1}/{len(items)}] {name} ({kind}) {elapsed:.2f}s err={err is not None}", flush=True)

    if payloads_out:
        Path(payloads_out).write_text(json.dumps(payloads, sort_keys=True))

    return {
        "mode": "golden",
        "script": "tests/env_drift.py",
        "header_hits": header_hits,
        "units": units,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("guard_pins", "sections", "golden"), required=True)
    ap.add_argument("--script", default=None, help="Driver script for --mode sections")
    ap.add_argument("--out", required=True)
    ap.add_argument("--payloads-out", default=None)
    ap.add_argument("--limit-units", type=int, default=None)
    args = ap.parse_args()

    p0 = time.process_time()
    t0 = time.thread_time()
    tracer = LineTracer()
    tracer.start()
    try:
        if args.mode == "guard_pins":
            data = index_guard_pins(tracer, args.limit_units)
        elif args.mode == "sections":
            if not args.script:
                ap.error("--script required for --mode sections")
            data = index_sections(args.script, tracer, args.limit_units)
        else:
            data = index_golden(tracer, args.limit_units, args.payloads_out)
    finally:
        tracer.stop()

    Path(args.out).write_text(json.dumps(data))
    units = data["units"]
    n_fail = sum(1 for u in units if not u["passed"])
    total_s = sum(u["elapsed_s"] for u in units)
    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]

    print(f"RESULT units_indexed={len(units)} count")
    print(f"RESULT units_failed={n_fail} count")
    print(f"RESULT sum_unit_s={total_s:.2f} s")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
