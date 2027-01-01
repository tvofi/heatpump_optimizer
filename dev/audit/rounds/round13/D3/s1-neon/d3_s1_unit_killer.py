#!/usr/bin/env python3
"""Section/unit-level COW fork mutation verifier for D3-s1 (prioritizing high-yield kills).

Metric definition: count of target D3-s1 mutation sites killed by their recorded killed_by test script (code-object swap inside a COW-forked child on a covering unit with Results.check fast-fail, confirmed by an exact-span NULL control), flagging late_unit_hit whenever a site was executed in an earlier unit before failing.
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-neon/d3_s1_unit_killer.py --script tests/guard_pins.py --sites-json <sites.json> --out <out.jsonl> --expand-main --only-killed-by-match --resume
Expected value: exact per-site killed/deferred counts plus wall_s, thread_factor, load1, swapins; NULL control passes every killed unit span.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import os
import shutil
import signal
import sys
import tempfile
import time
import traceback
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import d3_s1_fast_runner as fv  # noqa: E402

ROOT = Path.cwd().resolve()
_MONITOR_ID = 2


def _make_guard_pins_r(ns: dict, script_abs: str) -> None:
    if "R" not in ns and "Results" in ns:
        ns["R"] = ns["Results"]("Guard pins (#805 non-coordinator)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--sites-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--expand-main", action="store_true")
    ap.add_argument("--group-by-section", action="store_true")
    ap.add_argument("--only-killed-by-match", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--exclude-ids-json", default="")
    ap.add_argument("--start-unit", type=int, default=0)
    ap.add_argument("--end-unit", type=int, default=0, help="Exclusive upper unit index (0 = all)")
    ap.add_argument("--skip-exec-before-start", action="store_true", help="Do not execute units < start-unit (for independent pin units; creates R if needed)")
    ap.add_argument("--max-unit-dt", type=float, default=15.0)
    ap.add_argument("--max-mut-timeout", type=float, default=20.0)
    ap.add_argument("--max-tries-per-site", type=int, default=4, help="Max unit evaluations per non-killed site in this pass")
    ap.add_argument("--max-unit-cands", type=int, default=80, help="Cap candidates tried per unit in pass 1 (0 = unlimited)")
    ap.add_argument("--deadline-s", type=float, default=420.0)
    ap.add_argument("--state-out", default="", help="Optional JSON summary of next_unit and per-site stats")
    ap.add_argument("--allow-unit-fail", action="store_true", help="Skip baseline-failing unit instead of aborting (for skip-exec-before-start)")
    ap.add_argument("--no-trace-units", default="", help="Comma-separated unit indices to skip")
    ap.add_argument("--max-unit-cost", type=float, default=0.0, help="Cap per-unit mutation time budget (len(cands)*max(dt_u,0.1)) in seconds; 0=unlimited")
    ap.add_argument("--patch-cache", default="", help="Optional marshal cache built by build_fast_patch_cache.py")
    ap.add_argument("--always-exec-unit0", action="store_true", help="With --skip-exec-before-start, still execute unit 0 (imports/helpers) for section-grouped scripts")
    ap.add_argument("--exec-defs-before-start", action="store_true", help="With --skip-exec-before-start, exec defs/classes/imports/simple-const assigns from skipped sections (no R.check calls)")
    ap.add_argument("--skip-slow-after-s", type=float, default=0.0, help="Stop running unit if tracer exceeds this (records skipped)")
    args = ap.parse_args()

    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    t0_p, t0_t = time.process_time(), time.thread_time()
    t0_wall = time.monotonic()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done_ids: set[str] = set()
    if args.exclude_ids_json:
        for sid in json.loads(Path(args.exclude_ids_json).read_text(encoding="utf-8")):
            done_ids.add(sid)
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
    sites = [s for s in sites_raw if (not args.only_killed_by_match or s.get("killed_by") == args.script)]
    if done_ids:
        sites = [s for s in sites if s["site_id"] not in done_ids]

    patch_cache: dict | None = None
    if args.patch_cache:
        import marshal
        patch_cache = marshal.loads(Path(args.patch_cache).read_bytes())

    src_cache: dict = {}
    patches: dict[str, dict] = {}
    by_line: dict[tuple[str, int], list[dict]] = {}
    immediate_records: list[dict] = []
    for s in sites:
        key = s["site_id"]
        p = patch_cache[key] if (patch_cache is not None and key in patch_cache) else fv.prepare_patch(s, src_cache)
        if p["mode"] == "bytecode_identical":
            immediate_records.append({
                "site_id": key, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": args.script, "status": "bytecode_identical",
                "detail": p["why"], "method": "compile_eq",
            })
        elif p["mode"] == "syntax_error":
            immediate_records.append({
                "site_id": key, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": args.script, "status": "syntax_error",
                "detail": p["why"], "method": "compile_err",
            })
        elif p["mode"] != "code_swap":
            immediate_records.append({
                "site_id": key, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": args.script, "status": "needs_subprocess",
                "detail": p["why"], "method": "ast_classify",
            })
        else:
            patches[key] = p
            by_line.setdefault((s["file"], int(s["line"])), []).append(s)

    target_abs_to_rel: dict[str, str] = {}
    target_lines_by_abs: dict[str, set[int]] = {}
    for (rel, ln) in by_line:
        ap_str = str((ROOT / rel).resolve())
        target_abs_to_rel[ap_str] = rel
        target_lines_by_abs.setdefault(ap_str, set()).add(ln)

    with out_path.open("a" if args.resume else "w", encoding="utf-8") as f:
        for r in immediate_records:
            f.write(json.dumps(r) + "\n")

    print(
        f"UNIT_KILLER start script={args.script} total_sites={len(sites)} "
        f"code_swap={len(patches)} immediate={len(immediate_records)} unique_lines={len(by_line)}",
        flush=True,
    )
    if not patches:
        print("RESULT killed=0 count")
        print("RESULT survived=0 count")
        return 0

    script_abs = str((ROOT / args.script).resolve())
    mode, prelude_stmts, unit_stmt_lists = fv._build_units(Path(script_abs), args.expand_main, args.group_by_section)
    end_unit = args.end_unit if args.end_unit > 0 else len(unit_stmt_lists)
    print(f"UNITS mode={mode} prelude={len(prelude_stmts)} units={len(unit_stmt_lists)} range=[{args.start_unit},{end_unit})", flush=True)

    tmp_root = tempfile.mkdtemp(prefix="d3s1_uk_")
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
            if not ln.strip():
                continue
            st = json.loads(ln).get("status", "?")
            counts[st] = counts.get(st, 0) + 1
        wall_s = time.monotonic() - t0_wall
        print(f"UNIT_KILLER done script={args.script} wall_s={wall_s:.2f} counts={counts}", flush=True)
        print(f"RESULT killed={counts.get('killed', 0)} count")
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

    mod_name = "__main__" if mode in ("toplevel", "sections") else "_fork_verify_mod"
    host_mod = types.ModuleType(mod_name)
    host_mod.__file__ = script_abs
    host_mod.__package__ = None
    ns = host_mod.__dict__
    ns["_d3fv_exit"] = _d3fv_exit
    sys.modules[mod_name] = host_mod

    if mode == "main":
        mod_ast = ast.Module(body=prelude_stmts, type_ignores=[])
        ast.fix_missing_locations(mod_ast)
        exec(compile(mod_ast, script_abs, "exec"), ns)
        if args.skip_exec_before_start and args.start_unit > 0:
            _make_guard_pins_r(ns, script_abs)

    remaining: set[str] = set(patches.keys())
    tries: dict[str, int] = {}
    first_hit_unit: dict[str, int] = {}
    skip_units = {int(x) for x in args.no_trace_units.split(",") if x.strip()}
    site_by_id = {s["site_id"]: s for s in sites if s["site_id"] in patches}

    def append_record(rec: dict) -> None:
        line = (json.dumps(rec) + "\n").encode("utf-8")
        fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            os.write(fd, line)
        finally:
            os.close(fd)

    DISABLE = sys.monitoring.DISABLE
    PY_START = sys.monitoring.events.PY_START
    LINE_EVENT = sys.monitoring.events.LINE
    current_hits: set[tuple[str, int]] = set()
    active_rel_lines: dict[str, set[int]] = {ap_s: set(lns) for ap_s, lns in target_lines_by_abs.items()}

    def _code_has_target_line(code: types.CodeType, lns: set[int]) -> bool:
        for _, _, ln in code.co_lines():
            if ln is not None and ln in lns:
                return True
        return False

    def _on_py_start(code: types.CodeType, _instr_offset: int):
        fn = code.co_filename
        lns = active_rel_lines.get(fn)
        if lns is None or not _code_has_target_line(code, lns):
            return DISABLE
        sys.monitoring.set_local_events(_MONITOR_ID, code, LINE_EVENT)
        return DISABLE

    def _on_line(code: types.CodeType, lineno: int):
        fn = code.co_filename
        lns = active_rel_lines.get(fn)
        if lns is None or lineno not in lns:
            return DISABLE
        current_hits.add((target_abs_to_rel[fn], lineno))
        return DISABLE

    unit_codes = [fv._compile_unit(stmts, script_abs) for stmts in unit_stmt_lists]
    unit_lines = [stmts[0].lineno for stmts in unit_stmt_lists]
    unit_static = [fv._is_trivially_static(stmts) for stmts in unit_stmt_lists]
    devnull_fd = os.open(os.devnull, os.O_WRONLY)
    t_last_log = time.monotonic()
    last_completed_unit = args.start_unit - 1

    def _exec_safe_defs(_stmts: list[ast.stmt]) -> None:
        old_o, old_e = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
        try:
            for _st in _stmts:
                if isinstance(_st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
                    try:
                        exec(fv._compile_unit([_st], script_abs), ns)
                    except BaseException:
                        pass
                elif isinstance(_st, ast.Assign) and len(_st.targets) == 1 and isinstance(_st.targets[0], ast.Name):
                    _nm = _st.targets[0].id
                    if _nm in ("NOW", "CONFIG") or (
                        isinstance(_st.value, (ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Set))
                        and not any(isinstance(_sub, ast.Call) for _sub in ast.walk(_st.value))
                    ):
                        try:
                            exec(fv._compile_unit([_st], script_abs), ns)
                        except BaseException:
                            pass
        finally:
            sys.stdout, sys.stderr = old_o, old_e

    for idx in range(0, end_unit):
        stmts = unit_stmt_lists[idx]
        ucode = unit_codes[idx]
        is_static = unit_static[idx]
        if idx < args.start_unit and args.skip_exec_before_start and not (idx == 0 and args.always_exec_unit0):
            if args.exec_defs_before_start:
                _exec_safe_defs(stmts)
            continue
        if args.deadline_s > 0.0 and (time.monotonic() - t0_wall) >= args.deadline_s:
            print(f"DEADLINE reached before unit={idx+1}/{len(unit_stmt_lists)} L{unit_lines[idx]} decided={len(patches)-len(remaining)}/{len(patches)}", flush=True)
            break
        if is_static or not remaining or idx < args.start_unit or idx in skip_units:
            if idx in skip_units:
                if args.exec_defs_before_start:
                    _exec_safe_defs(stmts)
                last_completed_unit = idx
                continue
            try:
                old_o, old_e = sys.stdout, sys.stderr
                sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
                try:
                    exec(ucode, ns)
                finally:
                    sys.stdout, sys.stderr = old_o, old_e
            except SystemExit as exc:
                if exc.code not in (0, None) and not args.allow_unit_fail:
                    append_record({"status": "baseline_fail", "unit_idx": idx, "detail": f"SystemExit({exc.code})", "script": args.script})
                    break
            except BaseException as exc:
                if not args.allow_unit_fail:
                    append_record({"status": "baseline_fail", "unit_idx": idx, "detail": f"{type(exc).__name__}: {exc}", "script": args.script})
                    break
            last_completed_unit = idx
            continue

        pre_failures = fv._get_live_results_failures(ns)
        sys.stdout.flush()
        sys.stderr.flush()

        c2p_r, c2p_w = os.pipe()
        p2c_r, p2c_w = os.pipe()
        tracer_pid = os.fork()
        if tracer_pid == 0:
            os.close(c2p_r)
            os.close(p2c_w)
            current_hits.clear()
            sys.monitoring.use_tool_id(_MONITOR_ID, "d3s1uk")
            sys.monitoring.register_callback(_MONITOR_ID, PY_START, _on_py_start)
            sys.monitoring.register_callback(_MONITOR_ID, LINE_EVENT, _on_line)
            sys.monitoring.set_events(_MONITOR_ID, PY_START)
            sys.monitoring.restart_events()
            old_o, old_e = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
            t_u0 = time.monotonic()
            ok = True
            exited = False
            detail = ""
            if args.skip_slow_after_s > 0.0:
                signal.signal(signal.SIGALRM, fv._alarm_handler)
                signal.setitimer(signal.ITIMER_REAL, args.skip_slow_after_s)
            try:
                exec(ucode, ns)
            except SystemExit as exc:
                exited = True
                if exc.code not in (0, None):
                    ok = False
                    detail = f"SystemExit({exc.code})"
            except fv._Timeout:
                ok = False
                detail = f"tracer_timeout>{args.skip_slow_after_s:.1f}s"
            except BaseException as exc:
                ok = False
                detail = traceback.format_exception_only(type(exc), exc)[-1].strip()[:200]
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0.0)
                dt_u = time.monotonic() - t_u0
                sys.monitoring.set_events(_MONITOR_ID, 0)
                sys.monitoring.register_callback(_MONITOR_ID, PY_START, None)
                sys.monitoring.register_callback(_MONITOR_ID, LINE_EVENT, None)
                sys.monitoring.free_tool_id(_MONITOR_ID)
                sys.stdout, sys.stderr = old_o, old_e

            if ok:
                post_failures = fv._get_live_results_failures(ns)
                for rid, (post_f, title) in post_failures.items():
                    if post_f > pre_failures.get(rid, (0, title))[0]:
                        ok = False
                        detail = f"Results({title}).failures increased"
                        break

            hits_list = [[r, ln] for (r, ln) in current_hits]
            fv._send_msg(c2p_w, {"ok": ok, "exited": exited, "dt": dt_u, "hits": hits_list, "detail": detail})
            os.close(c2p_w)

            cmd = fv._recv_msg(p2c_r)
            os.close(p2c_r)
            if not cmd or cmd.get("cmd") != "go":
                os.close(done_w)
                os._exit(0)
            remaining = set(cmd["remaining"])
            tries = cmd["tries"]
            first_hit_unit = cmd["first_hit_unit"]
            last_completed_unit = int(cmd.get("last_completed_unit", idx))
            t_last_log = float(cmd.get("t_last_log", t_last_log))
            needed_abs: dict[str, set[int]] = {}
            for sid in remaining:
                if args.max_tries_per_site > 0 and tries.get(sid, 0) >= args.max_tries_per_site:
                    continue
                s = site_by_id[sid]
                ap_s = str((ROOT / s["file"]).resolve())
                needed_abs.setdefault(ap_s, set()).add(int(s["line"]))
            active_rel_lines = needed_abs
            if exited:
                break
            continue

        os.close(c2p_w)
        os.close(p2c_r)
        msg = fv._recv_msg(c2p_r)
        os.close(c2p_r)
        if msg is None or not msg["ok"]:
            det = "tracer_eof" if msg is None else msg["detail"]
            if args.allow_unit_fail and msg is not None:
                print(f"SKIP_UNIT idx={idx} L{unit_lines[idx]} base_fail={det[:120]}", flush=True)
                fv._send_msg(p2c_w, {"cmd": "quit"})
                os.close(p2c_w)
                os.waitpid(tracer_pid, 0)
                if args.exec_defs_before_start:
                    _exec_safe_defs(stmts)
                last_completed_unit = idx
                continue
            append_record({"status": "baseline_fail", "unit_idx": idx, "detail": det, "script": args.script})
            if msg is not None:
                fv._send_msg(p2c_w, {"cmd": "quit"})
            os.close(p2c_w)
            break

        dt_u = float(msg["dt"])
        hit_pairs = {(r, int(ln)) for (r, ln) in msg["hits"]}
        cands: list[dict] = []
        for pair in sorted(hit_pairs):
            for s in by_line.get(pair, []):
                sid = s["site_id"]
                if sid not in remaining:
                    continue
                first_hit_unit.setdefault(sid, idx)
                if args.max_tries_per_site > 0 and tries.get(sid, 0) >= args.max_tries_per_site:
                    continue
                cands.append(s)

        # Prioritize sites with fewer tries so fresh sites always get tried first
        cands.sort(key=lambda s: (tries.get(s["site_id"], 0), s["site_id"]))
        if args.max_unit_cands > 0 and len(cands) > args.max_unit_cands:
            cands = cands[:args.max_unit_cands]

        killed_here = 0
        deadline_hit = False
        unit_cost_hit = False
        t_unit_mut0 = time.monotonic()
        if dt_u <= args.max_unit_dt:
            mut_to = min(args.max_mut_timeout, max(4.0, 4.0 * dt_u))
            for ci, s in enumerate(cands):
                if args.deadline_s > 0.0 and (time.monotonic() - t0_wall) >= args.deadline_s:
                    deadline_hit = True
                    break
                if args.max_unit_cost > 0.0 and (time.monotonic() - t_unit_mut0) >= args.max_unit_cost:
                    unit_cost_hit = True
                    break
                sid = s["site_id"]
                patch = patches[sid]
                tries[sid] = tries.get(sid, 0) + 1
                mr, mw = os.pipe()
                mpid = os.fork()
                if mpid == 0:
                    os.close(mr)
                    os.close(p2c_w)
                    os.close(done_w)
                    os.dup2(devnull_fd, 2)
                    res = fv._run_from_unit_in_child(
                        unit_codes, idx, idx, ns, patch, True, mut_to, pre_failures, unit_lines, True
                    )
                    fv._send_msg(mw, res)
                    os.close(mw)
                    os._exit(0)
                os.close(mw)
                mres = fv._recv_msg_timeout(mr, mpid, mut_to + 2.0)
                os.close(mr)
                os.waitpid(mpid, 0)
                if time.monotonic() - t_last_log > 15.0:
                    print(
                        f"PROGRESS script={args.script} u={idx+1}/{len(unit_stmt_lists)} "
                        f"L{unit_lines[idx]} c={ci+1}/{len(cands)} dt_u={dt_u:.2f} "
                        f"killed={len(patches)-len(remaining)}/{len(patches)} rem={len(remaining)} wall={time.monotonic()-t0_wall:.0f}s",
                        flush=True,
                    )
                    t_last_log = time.monotonic()
                if mres is None or mres["status"] != "fail":
                    continue
                # Verify with NULL control on the exact same unit span [idx, idx]
                null_to = max(45.0, 4.0 * max(dt_u, float(mres["dt"]), 1.0))
                nr, nw = os.pipe()
                npid = os.fork()
                if npid == 0:
                    os.close(nr)
                    os.close(p2c_w)
                    os.close(done_w)
                    os.dup2(devnull_fd, 2)
                    nres = fv._run_from_unit_in_child(
                        unit_codes, idx, idx, ns, patch, False, null_to, pre_failures, unit_lines, True
                    )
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
                        "kind": s["kind"], "script": args.script, "status": "killed",
                        "detail": mres["detail"], "method": "fork_code_swap_unit",
                        "unit_idx": idx, "unit_line": unit_lines[idx],
                        "first_hit_unit": first_hit_unit.get(sid, idx),
                        "late_unit_hit": first_hit_unit.get(sid, idx) < idx,
                        "skip_exec_before": bool(args.skip_exec_before_start and args.start_unit > 0),
                        "base_dt": round(dt_u, 4), "mut_dt": mres["dt"], "null_ok": True,
                    })
                    remaining.remove(sid)
                    killed_here += 1

        last_completed_unit = idx
        if time.monotonic() - t_last_log > 15.0 or killed_here > 0:
            print(
                f"UNIT_DONE script={args.script} u={idx+1}/{len(unit_stmt_lists)} L{unit_lines[idx]} "
                f"dt_u={dt_u:.2f} cands={len(cands)} k_here={killed_here} "
                f"killed={len(patches)-len(remaining)}/{len(patches)} rem={len(remaining)} wall={time.monotonic()-t0_wall:.0f}s",
                flush=True,
            )
            t_last_log = time.monotonic()

        if deadline_hit:
            fv._send_msg(p2c_w, {"cmd": "quit"})
            os.close(p2c_w)
            print(f"DEADLINE mid-unit={idx+1}/{len(unit_stmt_lists)} L{unit_lines[idx]} killed={len(patches)-len(remaining)}/{len(patches)}", flush=True)
            break

        fv._send_msg(p2c_w, {
            "cmd": "go",
            "remaining": sorted(remaining),
            "tries": tries,
            "first_hit_unit": first_hit_unit,
            "last_completed_unit": last_completed_unit,
            "t_last_log": t_last_log,
        })
        os.close(p2c_w)
        os.close(done_w)
        os._exit(0)

    if args.state_out:
        Path(args.state_out).write_text(json.dumps({
            "script": args.script,
            "last_completed_unit": last_completed_unit,
            "next_unit": last_completed_unit + 1,
            "total_units": len(unit_stmt_lists),
            "killed_this_run": len(patches) - len(remaining),
            "remaining_this_run": len(remaining),
            "wall_s": round(time.monotonic() - t0_wall, 2),
        }, indent=2) + "\n")
    os.close(devnull_fd)
    os.close(done_w)
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
