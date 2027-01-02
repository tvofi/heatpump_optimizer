#!/usr/bin/env python3
"""Verify module-level CONST mutation sites via COW fork checkpointing and global rebinding.

Metric definition: count of module-level CONST mutation sites killed by their test script when the constant is rebound in its defining module and in any loaded custom_components/tests module that imported it by name via `from <mod> import <NAME>`, confirmed against an exact-span NULL control restoring the original binding.
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_fork_const.py --script tests/debug_collect.py --sites-json <const_sites.json> --out <out.jsonl>
Expected value: exact per-site killed/deferred counts plus thread_factor, load1, swapins. Any non-killed site remains deferred for isolated subprocess verification (never marked survived from a global-only rebind).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import argparse
import ast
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
sys.path.insert(0, str(ROOT / "dev/audit/rounds/round13/D3/s4-twin"))
import d3_s4_fork_verify as fv  # noqa: E402
import d3_s4_fork_custom as fc  # noqa: E402

_MONITOR_ID = 3


def _parse_const_site(site: dict) -> dict | None:
    try:
        old_mod = ast.parse(site["old"].strip())
        new_mod = ast.parse(site["new"].strip())
    except SyntaxError:
        return None
    if len(old_mod.body) != 1 or len(new_mod.body) != 1:
        return None
    o_stmt, n_stmt = old_mod.body[0], new_mod.body[0]
    if isinstance(o_stmt, ast.Assign) and len(o_stmt.targets) == 1 and isinstance(o_stmt.targets[0], ast.Name):
        name = o_stmt.targets[0].id
        old_expr = o_stmt.value
    elif isinstance(o_stmt, ast.AnnAssign) and isinstance(o_stmt.target, ast.Name) and o_stmt.value is not None:
        name = o_stmt.target.id
        old_expr = o_stmt.value
    else:
        return None
    if isinstance(n_stmt, ast.Assign) and len(n_stmt.targets) == 1 and isinstance(n_stmt.targets[0], ast.Name):
        new_expr = n_stmt.value
    elif isinstance(n_stmt, ast.AnnAssign) and isinstance(n_stmt.target, ast.Name) and n_stmt.value is not None:
        new_expr = n_stmt.value
    else:
        return None
    rel = site["file"]
    abs_path = str((ROOT / rel).resolve())
    mod_name = rel.removesuffix(".py").replace("/", ".")
    return {
        "site_id": site["site_id"],
        "file": rel,
        "abs_path": abs_path,
        "mod_name": mod_name,
        "name": name,
        "old_code": compile(ast.Expression(old_expr), abs_path, "eval"),
        "new_code": compile(ast.Expression(new_expr), abs_path, "eval"),
        "site": site,
    }


def _find_targets(
    spec: dict,
    ns: dict | None = None,
    script_src: str = "",
) -> tuple[types.ModuleType | None, list[tuple[dict, object]], object]:
    mod = sys.modules.get(spec["mod_name"])
    if mod is None:
        abs_p = spec["abs_path"]
        for m in list(sys.modules.values()):
            mf = getattr(m, "__file__", None)
            if mf and str(Path(mf).resolve()) == abs_p:
                mod = m
                break
    if mod is None or spec["name"] not in mod.__dict__:
        return None, [], None
    name = spec["name"]
    orig_val = mod.__dict__[name]
    targets: list[tuple[dict, object]] = [(mod.__dict__, orig_val)]
    mod_tail = spec["mod_name"].rsplit(".", 1)[-1]
    if ns is not None and name in ns and type(ns[name]) is type(orig_val) and ns[name] == orig_val:
        if name in script_src and (mod_tail in script_src or spec["mod_name"] in script_src):
            targets.append((ns, ns[name]))
    for m in list(sys.modules.values()):
        if m is mod or not isinstance(m, types.ModuleType):
            continue
        mf = getattr(m, "__file__", None)
        if not mf:
            continue
        if "custom_components" not in mf and "/tests/" not in mf and not mf.startswith("tests/"):
            continue
        if name not in m.__dict__:
            continue
        other_val = m.__dict__[name]
        if type(other_val) is not type(orig_val) or other_val != orig_val:
            continue
        try:
            src = Path(mf).read_text(encoding="utf-8")
        except OSError:
            continue
        if name in src and mod_tail in src:
            targets.append((m.__dict__, other_val))
    return mod, targets, orig_val


def _run_const_in_child(
    unit_codes: list[types.CodeType],
    start_idx: int,
    stop_idx: int | None,
    ns: dict,
    spec: dict,
    use_mut: bool,
    timeout_s: float,
    pre_failures: dict[int, tuple[int, str]],
    unit_lines: list[int],
    script_src: str = "",
) -> dict:
    old_stdout, old_stderr = sys.stdout, sys.stderr
    buf_out, buf_err = io.StringIO(), io.StringIO()
    sys.stdout, sys.stderr = buf_out, buf_err
    t0 = time.monotonic()
    mod, targets, orig_val = _find_targets(spec, ns=ns, script_src=script_src)
    if mod is None or not targets:
        sys.stdout, sys.stderr = old_stdout, old_stderr
        return {"status": "no_mod", "dt": 0.0, "fail_idx": start_idx, "rebound": 0}
    if use_mut:
        try:
            new_val = eval(spec["new_code"], mod.__dict__)
        except BaseException as exc:
            sys.stdout, sys.stderr = old_stdout, old_stderr
            return {"status": "eval_err", "detail": str(exc)[:120], "dt": 0.0, "fail_idx": start_idx, "rebound": 0}
        if type(new_val) is type(orig_val) and new_val == orig_val:
            sys.stdout, sys.stderr = old_stdout, old_stderr
            return {"status": "same_val", "dt": 0.0, "fail_idx": start_idx, "rebound": 0}
        for dct, _ov in targets:
            dct[spec["name"]] = new_val
    end = len(unit_codes) if stop_idx is None else min(len(unit_codes), stop_idx + 1)
    signal.signal(signal.SIGALRM, fv._alarm_handler)
    signal.setitimer(signal.ITIMER_REAL, max(timeout_s, 1.0))
    status = "pass"
    detail = ""
    cur_idx = start_idx
    try:
        for cur_idx in range(start_idx, end):
            out_pos = buf_out.tell()
            exec(unit_codes[cur_idx], ns)
            post_failures = fv._get_live_results_failures(ns)
            for rid, (post_f, title) in post_failures.items():
                if post_f > pre_failures.get(rid, (0, title))[0]:
                    status = "fail"
                    seg = buf_out.getvalue()[out_pos:]
                    first_fail = ""
                    for ln in seg.splitlines():
                        if re.match(r"^\s*FAIL\s+", ln):
                            first_fail = ln.strip()[:180]
                            break
                    detail = first_fail or f"Results({title}).failures increased"
                    break
            if status == "fail":
                break
    except fv._Timeout:
        status = "timeout"
        detail = f"timeout>{timeout_s:.1f}s@{cur_idx}"
    except SystemExit as exc:
        if exc.code not in (0, None):
            status = "fail"
            detail = f"SystemExit({exc.code})"
    except BaseException as exc:
        status = "fail"
        detail = "EXC:" + traceback.format_exception_only(type(exc), exc)[-1].strip()[:180]
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0.0)
        sys.stdout, sys.stderr = old_stdout, old_stderr
    dt = time.monotonic() - t0
    return {
        "status": status,
        "detail": detail,
        "dt": round(dt, 4),
        "fail_idx": cur_idx,
        "fail_line": unit_lines[cur_idx] if cur_idx < len(unit_lines) else -1,
        "rebound": len(targets),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", default="")
    ap.add_argument("--driver", default="", choices=("", *sorted(fc.DRIVERS)))
    ap.add_argument("--sites-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-forward-units", type=int, default=5)
    ap.add_argument("--max-unit-dt", type=float, default=5.0)
    ap.add_argument("--max-mut-timeout", type=float, default=2.5)
    ap.add_argument("--max-unit-cost", type=float, default=15.0)
    ap.add_argument("--skip-units", default="")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    script_rel = fc.DRIVERS[args.driver] if args.driver else args.script
    if not script_rel:
        raise SystemExit("Pass --script or --driver")
    t0_p, t0_t = time.process_time(), time.thread_time()
    t0_wall = time.monotonic()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done_ids: set[str] = set()
    if args.resume and out_path.is_file():
        for ln in out_path.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                try:
                    rec = json.loads(ln)
                    if rec.get("status") == "killed":
                        done_ids.add(rec["site_id"])
                except Exception:
                    pass

    raw_sites = json.loads(Path(args.sites_json).read_text(encoding="utf-8"))
    sites = [s for s in raw_sites if s.get("killed_by") == script_rel and s["site_id"] not in done_ids]
    specs: dict[str, dict] = {}
    by_abs: dict[str, list[dict]] = {}
    for s in sites:
        sp = _parse_const_site(s)
        if sp is not None:
            specs[s["site_id"]] = sp
            by_abs.setdefault(sp["abs_path"], []).append(sp)
    print(f"FORK_CONST start script={script_rel} total={len(sites)} parsed={len(specs)} mods={len(by_abs)}", flush=True)
    if not specs:
        print("RESULT killed=0 count")
        return 0

    script_abs = str((ROOT / script_rel).resolve())
    if args.driver:
        prelude_stmts, body_stmts = fc._build_driver_units(args.driver, script_abs)
    else:
        _mode, prelude_stmts, body_stmts, _ = fv._build_units(Path(script_abs), False, None)
    print(f"UNITS script={script_rel} prelude={len(prelude_stmts)} body={len(body_stmts)}", flush=True)

    tmp_root = tempfile.mkdtemp(prefix="d3s4_fconst_")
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
        print(f"FORK_CONST done script={script_rel} wall_s={wall_s:.2f} counts={counts}", flush=True)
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
    ns: dict = {
        "__file__": script_abs,
        "__name__": "__main__" if not args.driver else "_fork_const_mod",
        "__package__": None,
    }
    if prelude_stmts:
        mod_pre = ast.Module(body=prelude_stmts, type_ignores=[])
        ast.fix_missing_locations(mod_pre)
        exec(compile(mod_pre, script_abs, "exec"), ns)

    remaining = set(specs.keys())
    ever_hit: set[str] = set()
    timeout_hits: dict[str, int] = {}
    last_to_sec: dict[str, int] = {}
    DISABLE = sys.monitoring.DISABLE
    PY_START = sys.monitoring.events.PY_START
    hit_mods: set[str] = set()
    active_abs = set(by_abs.keys())

    def _on_start(code: types.CodeType, _off: int):
        fn = code.co_filename
        if fn in active_abs:
            hit_mods.add(fn)
        return DISABLE

    def append_record(rec: dict) -> None:
        fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            os.write(fd, (json.dumps(rec) + "\n").encode("utf-8"))
        finally:
            os.close(fd)

    skip_units = {int(x) for x in args.skip_units.split(",") if x.strip()}
    unit_codes = [fv._compile_unit(stmt, script_abs) for stmt in body_stmts]
    unit_lines = [getattr(stmt, "lineno", -1) for stmt in body_stmts]
    unit_static = [fv._is_trivially_static(stmt) for stmt in body_stmts]
    unit_is_sec = [
        ("R.section" in ast.unparse(stmt)) if isinstance(stmt, ast.Expr) else False
        for stmt in body_stmts
    ]
    cur_section = 0
    devnull_fd = os.open(os.devnull, os.O_WRONLY)
    t_last_log = time.monotonic()
    script_src = Path(script_abs).read_text(encoding="utf-8")

    for idx, (stmt, ucode, is_static) in enumerate(zip(body_stmts, unit_codes, unit_static)):
        if unit_is_sec[idx]:
            cur_section += 1
        if is_static or not remaining or idx in skip_units:
            old_o, old_e = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
            try:
                if idx not in skip_units:
                    exec(ucode, ns)
            except BaseException:
                pass
            finally:
                sys.stdout, sys.stderr = old_o, old_e
            continue

        pre_failures = fv._get_live_results_failures(ns)
        c2p_r, c2p_w = os.pipe()
        p2c_r, p2c_w = os.pipe()
        tpid = os.fork()
        if tpid == 0:
            os.close(c2p_r)
            os.close(p2c_w)
            hit_mods.clear()
            sys.monitoring.use_tool_id(_MONITOR_ID, "d3fc")
            sys.monitoring.register_callback(_MONITOR_ID, PY_START, _on_start)
            sys.monitoring.set_events(_MONITOR_ID, PY_START)
            sys.monitoring.restart_events()
            old_o, old_e = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
            t_u0 = time.monotonic()
            ok = True
            exited = False
            try:
                exec(ucode, ns)
            except SystemExit as exc:
                exited = True
                ok = exc.code in (0, None)
            except BaseException:
                ok = False
            finally:
                dt_u = time.monotonic() - t_u0
                sys.monitoring.set_events(_MONITOR_ID, 0)
                sys.monitoring.register_callback(_MONITOR_ID, PY_START, None)
                sys.monitoring.free_tool_id(_MONITOR_ID)
                sys.stdout, sys.stderr = old_o, old_e
            fv._send_msg(c2p_w, {"ok": ok, "exited": exited, "dt": dt_u, "mods": sorted(hit_mods)})
            os.close(c2p_w)
            cmd = fv._recv_msg(p2c_r)
            os.close(p2c_r)
            if not cmd or cmd.get("cmd") != "go":
                os.close(done_w)
                os._exit(0)
            remaining = set(cmd["remaining"])
            ever_hit = set(cmd["ever_hit"])
            timeout_hits = cmd["timeout_hits"]
            last_to_sec = cmd["last_to_sec"]
            t_last_log = float(cmd["t_last_log"])
            active_abs = {specs[sid]["abs_path"] for sid in remaining}
            if exited:
                break
            continue

        os.close(c2p_w)
        os.close(p2c_r)
        msg = fv._recv_msg(c2p_r)
        os.close(c2p_r)
        if msg is None or not msg["ok"]:
            fv._send_msg(p2c_w, {"cmd": "quit"})
            os.close(p2c_w)
            os.close(done_w)
            os._exit(1)

        dt_u = float(msg["dt"])
        cands = [
            sp for ap_s in msg["mods"] for sp in by_abs.get(ap_s, [])
            if sp["site_id"] in remaining
            and timeout_hits.get(sp["site_id"], 0) < 2
            and last_to_sec.get(sp["site_id"]) != cur_section
        ]
        if dt_u <= args.max_unit_dt and not (
            args.max_unit_cost > 0 and len(cands) * max(dt_u, 0.05) > args.max_unit_cost
        ):
            stop_idx = (idx + args.max_forward_units - 1) if args.max_forward_units > 0 else None
            mut_to = min(args.max_mut_timeout, max(1.2, 3.0 * dt_u)) if stop_idx is not None else args.max_mut_timeout
            for sp in cands:
                sid = sp["site_id"]
                ever_hit.add(sid)
                mr, mw = os.pipe()
                mpid = os.fork()
                if mpid == 0:
                    os.close(mr)
                    os.close(p2c_w)
                    os.close(done_w)
                    os.dup2(devnull_fd, 2)
                    res = _run_const_in_child(unit_codes, idx, stop_idx, ns, sp, True, mut_to, pre_failures, unit_lines, script_src=script_src)
                    fv._send_msg(mw, res)
                    os.close(mw)
                    os._exit(0)
                os.close(mw)
                mres = fv._recv_msg_timeout(mr, mpid, mut_to + 1.5)
                os.close(mr)
                os.waitpid(mpid, 0)
                if not mres:
                    continue
                if mres["status"] == "timeout":
                    timeout_hits[sid] = timeout_hits.get(sid, 0) + 1
                    last_to_sec[sid] = cur_section
                elif mres["status"] == "fail":
                    fail_idx = int(mres["fail_idx"])
                    null_to = max(25.0, 2.5 * max(dt_u, float(mres["dt"]), 1.0))
                    nr, nw = os.pipe()
                    npid = os.fork()
                    if npid == 0:
                        os.close(nr)
                        os.close(p2c_w)
                        os.close(done_w)
                        os.dup2(devnull_fd, 2)
                        nres = _run_const_in_child(unit_codes, idx, fail_idx, ns, sp, False, null_to, pre_failures, unit_lines, script_src=script_src)
                        fv._send_msg(nw, nres)
                        os.close(nw)
                        os._exit(0)
                    os.close(nw)
                    nres = fv._recv_msg_timeout(nr, npid, null_to + 5.0)
                    os.close(nr)
                    os.waitpid(npid, 0)
                    if nres and nres["status"] == "pass":
                        s = sp["site"]
                        append_record({
                            "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                            "kind": s["kind"], "script": script_rel, "status": "killed",
                            "detail": f"rebound={mres.get('rebound',0)} {mres['detail']}",
                            "method": "fork_const_rebind",
                            "unit_idx": idx, "unit_line": unit_lines[idx],
                            "fail_idx": fail_idx, "fail_line": mres.get("fail_line", -1),
                            "base_dt": round(dt_u, 4), "mut_dt": mres["dt"], "null_ok": True,
                        })
                        remaining.remove(sid)

        if time.monotonic() - t_last_log > 20.0:
            print(f"PROGRESS const script={script_rel} unit={idx+1}/{len(body_stmts)} decided={len(specs)-len(remaining)}/{len(specs)} remaining={len(remaining)}", flush=True)
            t_last_log = time.monotonic()
        fv._send_msg(p2c_w, {
            "cmd": "go",
            "remaining": sorted(remaining),
            "ever_hit": sorted(ever_hit),
            "timeout_hits": timeout_hits,
            "last_to_sec": last_to_sec,
            "t_last_log": t_last_log,
        })
        os.close(p2c_w)
        os.close(done_w)
        os._exit(0)

    os.close(devnull_fd)
    os.close(done_w)
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
