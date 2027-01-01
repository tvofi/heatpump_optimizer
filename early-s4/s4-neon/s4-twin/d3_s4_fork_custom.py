#!/usr/bin/env python3
"""Run D3-s4 COW fork-checkpoint verification on main()/sections()/async-main() test scripts.

Metric definition: count of target D3-s4 mutation sites killed by setup_check.py, config_flow_steps.py, manual_plan.py, or finite_boundary.py (code-object swap inside a COW-forked child, confirmed by a NULL code-swap control over the exact same unit span).
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_fork_custom.py --driver setup_check --sites-json <sites.json> --out <out.jsonl>
Expected value: exact per-site killed/survived/deferred counts plus thread_factor, load1, swapins.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import argparse
import ast
import asyncio
import importlib.util
import io
import json
import os
import re
import shutil
import signal
import sys
import tempfile
import time
import traceback
import types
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
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d3_s4_fork_verify as fv  # noqa: E402

DRIVERS = {
    "setup_check": "tests/setup_check.py",
    "config_flow_steps": "tests/config_flow_steps.py",
    "manual_plan": "tests/manual_plan.py",
    "finite_boundary": "tests/finite_boundary.py",
    "guard_pins": "tests/guard_pins.py",
    "block_duty": "tests/block_duty.py",
    "assistant": "tests/assistant.py",
}


def _rewrite_returns(stmts: list[ast.stmt]) -> list[ast.stmt]:
    out = []
    for stmt in stmts:
        if isinstance(stmt, ast.Return):
            if stmt.value is not None:
                call = ast.Expr(value=ast.Call(
                    func=ast.Name(id="_d3fv_exit", ctx=ast.Load()),
                    args=[stmt.value],
                    keywords=[],
                ))
                ast.copy_location(call, stmt)
                ast.fix_missing_locations(call)
                out.append(call)
            continue
        out.append(stmt)
    return out


def _rewrite_top_await(stmt: ast.stmt) -> ast.stmt:
    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Await):
        call = ast.Expr(value=ast.Call(
            func=ast.Attribute(
                value=ast.Name(id="_d3fv_loop", ctx=ast.Load()),
                attr="run_until_complete",
                ctx=ast.Load(),
            ),
            args=[stmt.value.value],
            keywords=[],
        ))
        ast.copy_location(call, stmt)
        ast.fix_missing_locations(call)
        return call
    return stmt


def _build_driver_units(driver: str, script_abs: str) -> tuple[list[ast.stmt], list[ast.stmt]]:
    src = Path(script_abs).read_text(encoding="utf-8")
    tree = ast.parse(src, script_abs)

    if driver == "setup_check":
        # Load all top-level defs; expand main()'s sections list into individual statements
        prelude = [n for n in tree.body if not (isinstance(n, ast.If) and "__name__" in ast.unparse(n.test))]
        main_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        # Extract sections = [...]
        sec_assign = next(s for s in main_node.body if isinstance(s, ast.Assign) and isinstance(s.targets[0], ast.Name) and s.targets[0].id == "sections")
        elts = sec_assign.value.elts
        body: list[ast.stmt] = [ast.parse("full = False").body[0]]
        for e in elts:
            call_node = ast.Expr(value=ast.Call(func=e, args=[], keywords=[]))
            ast.copy_location(call_node, e)
            ast.fix_missing_locations(call_node)
            body.append(call_node)
        body.append(ast.parse('_d3fv_exit(R.close("SETUP CHECK CHECKS"))').body[0])
        return prelude, body

    if driver == "config_flow_steps":
        # Strip trailing `_brc_cf_pins()` and `sys.exit(asyncio.run(main()))`
        prelude = tree.body[:-2]
        main_node = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "main")
        body = [ast.parse("_brc_cf_pins()").body[0]]
        for stmt in main_node.body:
            if isinstance(stmt, ast.If) and "--self-check" in ast.unparse(stmt.test):
                continue
            body.append(_rewrite_top_await(stmt))
        body = _rewrite_returns(body)
        return prelude, body

    if driver == "manual_plan":
        prelude = [n for n in tree.body if not (isinstance(n, ast.If) and "__name__" in ast.unparse(n.test))]
        run_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_run")
        body = [ast.parse("_dt_stub.freeze(_TEST_CLOCK)").body[0]]
        body.extend(_rewrite_returns(run_node.body))
        return prelude, body

    if driver == "finite_boundary":
        prelude = [n for n in tree.body if not (isinstance(n, ast.If) and "__name__" in ast.unparse(n.test))]
        fn_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_main")
        return prelude, _rewrite_returns(fn_node.body)

    # guard_pins, block_duty, assistant
    prelude = [n for n in tree.body if not (isinstance(n, ast.If) and "__name__" in ast.unparse(n.test))]
    fn_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    return prelude, _rewrite_returns(fn_node.body)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--driver", choices=sorted(DRIVERS.keys()), required=True)
    ap.add_argument("--sites-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-mut-timeout", type=float, default=60.0)
    ap.add_argument("--only-killed-by-match", action="store_true", default=True)
    ap.add_argument("--all-sites", action="store_true", help="Do not filter to killed_by == driver")
    ap.add_argument("--extra-filter-json", default="", help="Optional JSON list of site_ids to keep")
    ap.add_argument("--resume", action="store_true", help="Skip sites already finalized in --out")
    ap.add_argument("--start-unit", type=int, default=0, help="Skip tracing/mutating units before this index")
    ap.add_argument("--skip-units", default="", help="Comma-separated unit indices to skip")
    ap.add_argument("--max-forward-units", type=int, default=0, help="If >0, check at most N units forward per hit in pass 1")
    ap.add_argument("--max-unit-cost", type=float, default=0.0, help="If >0, skip mutating a broad unit when len(cands)*max(dt_u,0.05) exceeds this seconds budget")
    args = ap.parse_args()

    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    script_rel = DRIVERS[args.driver]
    t0_p, t0_t = time.process_time(), time.thread_time()
    t0_wall = time.monotonic()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done_ids: set[str] = set()
    if args.resume and out_path.is_file():
        for ln in out_path.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            try:
                rec = json.loads(ln)
                if rec.get("status") in ("killed", "survived", "bytecode_identical", "syntax_error", "needs_subprocess"):
                    done_ids.add(rec["site_id"])
            except Exception:
                pass

    sites_raw = json.loads(Path(args.sites_json).read_text(encoding="utf-8"))
    if args.extra_filter_json:
        want = set(json.loads(Path(args.extra_filter_json).read_text(encoding="utf-8")))
        sites = [s for s in sites_raw if s["site_id"] in want]
    elif args.all_sites:
        sites = list(sites_raw)
    else:
        sites = [s for s in sites_raw if s.get("killed_by") == script_rel]
    if args.resume:
        sites = [s for s in sites if s["site_id"] not in done_ids]

    src_cache: dict = {}
    patches: dict[str, dict] = {}
    by_line: dict[tuple[str, int], list[dict]] = {}
    immediate_records: list[dict] = []

    for s in sites:
        p = fv.prepare_patch(s, src_cache)
        key = s["site_id"]
        if p["mode"] == "bytecode_identical":
            immediate_records.append({
                "site_id": key, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": script_rel, "status": "bytecode_identical",
                "detail": p["why"], "method": "compile_eq",
            })
        elif p["mode"] == "syntax_error":
            immediate_records.append({
                "site_id": key, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": script_rel, "status": "syntax_error",
                "detail": p["why"], "method": "compile_err",
            })
        elif p["mode"] != "code_swap":
            immediate_records.append({
                "site_id": key, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": script_rel, "status": "needs_subprocess",
                "detail": p["why"], "method": "ast_classify",
            })
        else:
            patches[key] = p
            by_line.setdefault((s["file"], int(s["line"])), []).append(s)

    target_abs_to_rel = {}
    target_lines_by_abs: dict[str, set[int]] = {}
    for (rel, ln) in by_line:
        ap_str = str((ROOT / rel).resolve())
        target_abs_to_rel[ap_str] = rel
        target_lines_by_abs.setdefault(ap_str, set()).add(ln)

    with out_path.open("a" if args.resume else "w", encoding="utf-8") as f:
        for r in immediate_records:
            f.write(json.dumps(r) + "\n")

    print(
        f"FORK_CUSTOM start driver={args.driver} script={script_rel} total_sites={len(sites)} "
        f"code_swap={len(patches)} immediate={len(immediate_records)} unique_lines={len(by_line)}",
        flush=True,
    )
    if not patches:
        print("RESULT killed=0 count")
        print("RESULT survived=0 count")
        return 0

    script_abs = str((ROOT / script_rel).resolve())
    prelude_stmts, body_stmts = _build_driver_units(args.driver, script_abs)
    print(f"UNITS driver={args.driver} prelude={len(prelude_stmts)} body={len(body_stmts)}", flush=True)

    tmp_root = tempfile.mkdtemp(prefix=f"d3s4_fc_{args.driver}_")
    os.environ["TMPDIR"] = tmp_root
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for p_add in (str(ROOT / "tests/hastub"), str(ROOT / "custom_components"), str(ROOT / "tests")):
        if p_add not in sys.path:
            sys.path.insert(0, p_add)

    done_r, done_w = os.pipe()
    fv._set_subreaper()

    root_pid = os.fork()
    if root_pid != 0:
        os.close(done_w)
        try:
            while os.read(done_r, 4096):
                pass
        except KeyboardInterrupt:
            os.kill(0, signal.SIGTERM)
        finally:
            os.close(done_r)
            while True:
                try:
                    os.waitpid(-1, 0)
                except ChildProcessError:
                    break
            shutil.rmtree(tmp_root, ignore_errors=True)
        counts: dict[str, int] = {}
        for ln in out_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                st = json.loads(ln).get("status", "?")
                counts[st] = counts.get(st, 0) + 1
        wall_s = time.monotonic() - t0_wall
        print(f"FORK_CUSTOM done driver={args.driver} wall_s={wall_s:.2f} counts={counts}", flush=True)
        print(f"RESULT killed={counts.get('killed', 0)} count")
        print(f"RESULT survived={counts.get('survived', 0)} count")
        print(f"RESULT wall_s={wall_s:.2f} s")
        load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
        dp = max(time.process_time() - t0_p, 1e-9)
        dt = max(time.thread_time() - t0_t, 1e-9)
        print(f"RESULT thread_factor={dp / dt:.4f} ratio")
        print(f"RESULT load1={load1:.2f} load")
        print(f"RESULT swapins={fv._swapins()} count")
        return 0

    os.close(done_r)
    os.chdir(ROOT)

    def _d3fv_exit(code=0):
        raise SystemExit(code)

    loop = asyncio.new_event_loop() if args.driver == "config_flow_steps" else None
    if loop is not None:
        asyncio.set_event_loop(loop)

    ns: dict = {
        "__file__": script_abs,
        "__name__": "_fork_custom_mod",
        "__package__": None,
        "_d3fv_exit": _d3fv_exit,
    }
    if loop is not None:
        ns["_d3fv_loop"] = loop

    # Run prelude cleanly
    old_o, old_e = sys.stdout, sys.stderr
    buf_o, buf_e = io.StringIO(), io.StringIO()
    sys.stdout, sys.stderr = buf_o, buf_e
    try:
        mod = ast.Module(body=prelude_stmts, type_ignores=[])
        ast.fix_missing_locations(mod)
        exec(compile(mod, script_abs, "exec"), ns)
    except BaseException as exc:
        sys.stdout, sys.stderr = old_o, old_e
        fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        os.write(fd, (json.dumps({"status": "prelude_fail", "driver": args.driver, "detail": repr(exc)[:300]}) + "\n").encode())
        os.close(fd)
        os.close(done_w)
        os._exit(1)
    finally:
        sys.stdout, sys.stderr = old_o, old_e

    remaining: set[str] = set(patches.keys())
    ever_hit: set[str] = set()
    no_live_hits: dict[str, int] = {}
    null_fail_hits: dict[str, int] = {}
    timeout_hits: dict[str, int] = {}
    site_by_id = {s["site_id"]: s for s in sites if s["site_id"] in patches}

    def append_record(rec: dict) -> None:
        line = (json.dumps(rec) + "\n").encode("utf-8")
        fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            os.write(fd, line)
        finally:
            os.close(fd)

    DISABLE = sys.monitoring.DISABLE
    LINE_EVENT = sys.monitoring.events.LINE
    current_hits: set[tuple[str, int]] = set()
    active_rel_lines: dict[str, set[int]] = {k: set(v) for k, v in target_lines_by_abs.items()}

    def _on_line(code: types.CodeType, lineno: int):
        fn = code.co_filename
        lns = active_rel_lines.get(fn)
        if lns is None or lineno not in lns:
            return DISABLE
        current_hits.add((target_abs_to_rel[fn], lineno))
        return DISABLE

    skip_units = {int(x) for x in args.skip_units.split(",") if x.strip()}
    unit_codes = [fv._compile_unit(stmt, script_abs) for stmt in body_stmts]
    unit_lines = [getattr(stmt, "lineno", -1) for stmt in body_stmts]
    unit_static = [fv._is_trivially_static(stmt) for stmt in body_stmts]
    last_to_sec: dict[str, int] = {}
    base_failed = False
    devnull_fd = os.open(os.devnull, os.O_WRONLY)
    t_last_log = time.monotonic()

    for idx, (stmt, ucode, is_static) in enumerate(zip(body_stmts, unit_codes, unit_static)):
        cur_section = idx
        if is_static or not remaining or idx < args.start_unit or idx in skip_units:
            try:
                old_o, old_e = sys.stdout, sys.stderr
                sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
                try:
                    if idx not in skip_units:
                        exec(ucode, ns)
                finally:
                    sys.stdout, sys.stderr = old_o, old_e
            except SystemExit as exc:
                if exc.code not in (0, None):
                    append_record({"status": "baseline_fail", "unit_idx": idx, "detail": f"SystemExit({exc.code})", "script": script_rel})
                    base_failed = True
                break
            except BaseException as exc:
                append_record({"status": "baseline_fail", "unit_idx": idx, "detail": f"{type(exc).__name__}: {exc}", "script": script_rel})
                base_failed = True
                break
            continue

        pre_failures = fv._get_live_results_failures(ns)
        sys.stdout.flush()
        sys.stderr.flush()
        c2p_r, c2p_w = os.pipe()
        p2c_r, p2c_w = os.pipe()

        tpid = os.fork()
        if tpid == 0:
            os.close(c2p_r)
            os.close(p2c_w)
            current_hits.clear()
            sys.monitoring.use_tool_id(fv._MONITOR_ID, "d3fc")
            sys.monitoring.register_callback(fv._MONITOR_ID, LINE_EVENT, _on_line)
            sys.monitoring.set_events(fv._MONITOR_ID, LINE_EVENT)
            sys.monitoring.restart_events()
            old_o, old_e = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
            t_u0 = time.monotonic()
            ok = True
            exited = False
            detail = ""
            try:
                exec(ucode, ns)
            except SystemExit as exc:
                exited = True
                if exc.code not in (0, None):
                    ok = False
                    detail = f"SystemExit({exc.code})"
            except BaseException as exc:
                ok = False
                detail = traceback.format_exception_only(type(exc), exc)[-1].strip()[:200]
            finally:
                dt_u = time.monotonic() - t_u0
                sys.monitoring.set_events(fv._MONITOR_ID, 0)
                sys.monitoring.register_callback(fv._MONITOR_ID, LINE_EVENT, None)
                sys.monitoring.free_tool_id(fv._MONITOR_ID)
                sys.stdout, sys.stderr = old_o, old_e

            if ok:
                post_failures = fv._get_live_results_failures(ns)
                for rid, (post_f, title) in post_failures.items():
                    if post_f > pre_failures.get(rid, (0, title))[0]:
                        ok = False
                        detail = f"Results({title}).failures increased"
                        break

            fv._send_msg(c2p_w, {"ok": ok, "exited": exited, "dt": dt_u, "hits": [[r, ln] for (r, ln) in current_hits], "detail": detail})
            os.close(c2p_w)
            cmd = fv._recv_msg(p2c_r)
            os.close(p2c_r)
            if not cmd or cmd.get("cmd") != "go":
                os.close(done_w)
                os._exit(0)
            remaining = set(cmd["remaining"])
            ever_hit = set(cmd["ever_hit"])
            no_live_hits = cmd["no_live_hits"]
            null_fail_hits = cmd["null_fail_hits"]
            timeout_hits = cmd["timeout_hits"]
            last_to_sec = cmd.get("last_to_sec", {})
            t_last_log = float(cmd.get("t_last_log", t_last_log))
            needed_abs: dict[str, set[int]] = {}
            for sid in remaining:
                s = site_by_id[sid]
                needed_abs.setdefault(str((ROOT / s["file"]).resolve()), set()).add(int(s["line"]))
            active_rel_lines = needed_abs
            if exited:
                break
            continue

        os.close(c2p_w)
        os.close(p2c_r)
        msg = fv._recv_msg(c2p_r)
        os.close(c2p_r)
        if msg is None or not msg["ok"]:
            append_record({"status": "baseline_fail", "unit_idx": idx, "detail": msg["detail"] if msg else "tracer_eof", "script": script_rel})
            fv._send_msg(p2c_w, {"cmd": "quit"})
            os.close(p2c_w)
            os.close(done_w)
            os._exit(1)

        dt_u = float(msg["dt"])
        hit_pairs = {(r, int(ln)) for (r, ln) in msg["hits"]}
        cands = [
            s for pair in sorted(hit_pairs) for s in by_line.get(pair, [])
            if s["site_id"] in remaining
            and timeout_hits.get(s["site_id"], 0) < 2
            and last_to_sec.get(s["site_id"]) != cur_section
        ]
        if args.max_unit_cost > 0.0 and len(cands) * max(dt_u, 0.05) > args.max_unit_cost:
            for s in cands:
                ever_hit.add(s["site_id"])
            cands = []

        for ci, s in enumerate(cands):
            sid = s["site_id"]
            ever_hit.add(sid)
            patch = patches[sid]
            stop_idx = (idx + args.max_forward_units - 1) if args.max_forward_units > 0 else None
            mut_to = min(args.max_mut_timeout, max(1.2, 3.0 * dt_u)) if stop_idx is not None else args.max_mut_timeout
            mr, mw = os.pipe()
            mpid = os.fork()
            if mpid == 0:
                os.close(mr)
                os.close(p2c_w)
                os.close(done_w)
                os.dup2(devnull_fd, 2)
                res = fv._run_from_unit_in_child(unit_codes, idx, stop_idx, ns, patch, True, mut_to, pre_failures, unit_lines, True)
                fv._send_msg(mw, res)
                os.close(mw)
                os._exit(0)
            os.close(mw)
            mres = fv._recv_msg_timeout(mr, mpid, mut_to + 1.5)
            os.close(mr)
            os.waitpid(mpid, 0)
            if time.monotonic() - t_last_log > 20.0:
                decided_n = len(patches) - len(remaining)
                print(f"PROGRESS driver={args.driver} unit={idx+1}/{len(body_stmts)} L{unit_lines[idx]} cand={ci+1}/{len(cands)} dt_u={dt_u:.2f} decided={decided_n}/{len(patches)} remaining={len(remaining)}", flush=True)
                t_last_log = time.monotonic()
            if mres is None:
                continue
            st = mres["status"]
            if st == "no_live_fn":
                no_live_hits[sid] = no_live_hits.get(sid, 0) + 1
            elif st == "timeout":
                timeout_hits[sid] = timeout_hits.get(sid, 0) + 1
                last_to_sec[sid] = cur_section
            elif st == "pass":
                if stop_idx is not None or sid in timeout_hits or args.start_unit > 0 or skip_units:
                    continue
                append_record({
                    "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                    "kind": s["kind"], "script": script_rel, "status": "survived",
                    "detail": f"forward_pass_to_end_from_L{unit_lines[idx]}", "method": "fork_code_swap",
                    "unit_idx": idx, "unit_line": unit_lines[idx], "base_dt": round(dt_u, 4), "mut_dt": mres["dt"],
                })
                remaining.remove(sid)
            elif st == "fail":
                fail_idx = int(mres["fail_idx"])
                null_to = max(25.0, 2.5 * max(dt_u, float(mres["dt"]), 1.0))
                nr, nw = os.pipe()
                npid = os.fork()
                if npid == 0:
                    os.close(nr)
                    os.close(p2c_w)
                    os.close(done_w)
                    os.dup2(devnull_fd, 2)
                    nres = fv._run_from_unit_in_child(unit_codes, idx, fail_idx, ns, patch, False, null_to, pre_failures, unit_lines, True)
                    fv._send_msg(nw, nres)
                    os.close(nw)
                    os._exit(0)
                os.close(nw)
                nres = fv._recv_msg_timeout(nr, npid, null_to + 5.0)
                os.close(nr)
                os.waitpid(npid, 0)
                if nres and nres["status"] == "pass":
                    append_record({
                        "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                        "kind": s["kind"], "script": script_rel, "status": "killed",
                        "detail": mres["detail"], "method": "fork_code_swap",
                        "unit_idx": idx, "unit_line": unit_lines[idx],
                        "fail_idx": fail_idx, "fail_line": mres.get("fail_line", -1),
                        "base_dt": round(dt_u, 4), "mut_dt": mres["dt"], "null_ok": True,
                    })
                    remaining.remove(sid)
                else:
                    null_fail_hits[sid] = null_fail_hits.get(sid, 0) + 1
                    append_record({
                        "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                        "kind": s["kind"], "script": script_rel, "status": "null_failed",
                        "detail": f"null={nres['status'] if nres else 'eof'}:{nres['detail'] if nres else ''} mut={mres['detail']}",
                        "method": "fork_code_swap", "unit_idx": idx, "fail_idx": fail_idx,
                    })
                    remaining.remove(sid)

        if time.monotonic() - t_last_log > 20.0:
            decided_n = len(patches) - len(remaining)
            print(f"PROGRESS driver={args.driver} unit={idx+1}/{len(body_stmts)} L{unit_lines[idx]} decided={decided_n}/{len(patches)} remaining={len(remaining)}", flush=True)
            t_last_log = time.monotonic()

        fv._send_msg(p2c_w, {
            "cmd": "go",
            "remaining": sorted(remaining),
            "ever_hit": sorted(ever_hit),
            "no_live_hits": no_live_hits,
            "null_fail_hits": null_fail_hits,
            "timeout_hits": timeout_hits,
            "last_to_sec": last_to_sec,
            "t_last_log": t_last_log,
        })
        os.close(p2c_w)
        os.close(done_w)
        os._exit(0)

    if not base_failed:
        for sid in sorted(remaining):
            s = site_by_id[sid]
            if sid in timeout_hits:
                status = "timeout_forward"
                detail = f"timeout_hits={timeout_hits[sid]}"
            elif sid in no_live_hits:
                status = "no_live_fn"
                detail = f"no_live_hits={no_live_hits[sid]}"
            else:
                status = "not_hit"
                detail = "line_never_executed"
            append_record({
                "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": script_rel, "status": status,
                "detail": detail, "method": "fork_code_swap",
            })
    os.close(done_w)
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
