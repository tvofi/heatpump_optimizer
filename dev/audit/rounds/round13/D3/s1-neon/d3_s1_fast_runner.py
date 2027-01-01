#!/usr/bin/env python3
"""Fast section-grouped COW fork verification runner for D3-s1 mutation sites.

Metric definition: count of target D3-s1 mutation sites killed by their test script (code-object swap inside a COW-forked child at the first covering unit with Results.check fast-fail, confirmed against a NULL code-swap control over the exact same unit span) versus surviving all units.
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-neon/d3_s1_fast_runner.py --script tests/features.py --sites-json <sites.json> --out <out.jsonl> --group-by-section --only-killed-by-match --resume
Expected value: exact per-site killed/survived/deferred counts plus wall_s, thread_factor, load1, swapins (NULL control passes every killed span).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import argparse
import ast
import ctypes
import io
import json
import os
import re
import select
import shutil
import signal
import struct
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
PR_SET_CHILD_SUBREAPER = 36
_MONITOR_ID = 2
_FAST_SKIP_NODES = (
    ast.FunctionDef,
    ast.AsyncFunctionDef,
    ast.ClassDef,
    ast.Import,
    ast.ImportFrom,
)


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text().splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def _set_subreaper() -> None:
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        libc.prctl(PR_SET_CHILD_SUBREAPER, 1, 0, 0, 0)
    except Exception:
        pass


def _code_struct_eq(a: types.CodeType, b: types.CodeType) -> bool:
    if (
        a.co_code != b.co_code
        or a.co_names != b.co_names
        or a.co_varnames != b.co_varnames
        or a.co_freevars != b.co_freevars
        or a.co_cellvars != b.co_cellvars
        or a.co_flags != b.co_flags
        or a.co_argcount != b.co_argcount
        or a.co_posonlyargcount != b.co_posonlyargcount
        or a.co_kwonlyargcount != b.co_kwonlyargcount
        or len(a.co_consts) != len(b.co_consts)
    ):
        return False
    for x, y in zip(a.co_consts, b.co_consts):
        if isinstance(x, types.CodeType) and isinstance(y, types.CodeType):
            if not _code_struct_eq(x, y):
                return False
        elif type(x) is not type(y) or x != y:
            return False
    return True


def _find_enclosing_fn(tree: ast.AST, line: int) -> list[tuple[str, str, int, int]] | None:
    def _dec_ln(n: ast.AST) -> int:
        decs = getattr(n, "decorator_list", None) or []
        return min([n.lineno] + [d.lineno for d in decs])

    def walk_body(stmts: list[ast.stmt], cls_chain: list[tuple[str, str, int, int]]):
        for n in stmts:
            if isinstance(n, ast.ClassDef):
                if n.body and n.body[0].lineno <= line <= (n.end_lineno or n.lineno):
                    return walk_body(n.body, cls_chain + [("class", n.name, n.lineno, _dec_ln(n))])
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if n.body and n.body[0].lineno <= line <= (n.end_lineno or n.lineno):
                    return cls_chain + [("fn", n.name, n.lineno, _dec_ln(n))]
            elif isinstance(n, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
                for attr in ("body", "orelse", "finalbody"):
                    sub = getattr(n, attr, None)
                    if sub:
                        res = walk_body(sub, cls_chain)
                        if res is not None:
                            return res
                for h in getattr(n, "handlers", []):
                    res = walk_body(h.body, cls_chain)
                    if res is not None:
                        return res
        return None

    return walk_body(tree.body, [])


def _find_code_obj(mod_co: types.CodeType, path: list[tuple[str, str, int, int]]) -> types.CodeType | None:
    cur = mod_co
    for _kind, name, lineno, dec_ln in path:
        found = None
        for c in cur.co_consts:
            if isinstance(c, types.CodeType) and c.co_name == name and c.co_firstlineno in (lineno, dec_ln):
                found = c
                break
        if found is None:
            for c in cur.co_consts:
                if isinstance(c, types.CodeType) and c.co_name == name and dec_ln - 1 <= c.co_firstlineno <= lineno + 1:
                    found = c
                    break
        if found is None:
            return None
        cur = found
    return cur


def prepare_patch(site: dict, src_cache: dict[str, tuple[str, ast.AST, types.CodeType]]) -> dict:
    rel = site["file"]
    if rel not in src_cache:
        abs_path = str(ROOT / rel)
        src = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, abs_path)
        mod_co = compile(src, abs_path, "exec")
        src_cache[rel] = (src, tree, mod_co)
    orig_src, tree, orig_mod_co = src_cache[rel]
    lines = orig_src.splitlines(keepends=True)
    ln = int(site["line"])
    if ln < 1 or ln > len(lines):
        return {"mode": "subprocess", "why": "line_oob"}
    old_line = lines[ln - 1].rstrip("\r\n")
    eol = lines[ln - 1][len(old_line):] or "\n"
    if old_line != site["old"]:
        return {"mode": "subprocess", "why": "old_mismatch"}
    mut_lines = list(lines)
    mut_lines[ln - 1] = site["new"] + eol
    mut_src = "".join(mut_lines)
    abs_path = str(ROOT / rel)
    try:
        mut_mod_co = compile(mut_src, abs_path, "exec")
    except SyntaxError as exc:
        return {"mode": "syntax_error", "why": str(exc)[:120]}

    fn_path = _find_enclosing_fn(tree, ln)
    if not fn_path:
        return {"mode": "subprocess", "why": "not_in_fn_body"}
    orig_co = _find_code_obj(orig_mod_co, fn_path)
    mut_co = _find_code_obj(mut_mod_co, fn_path)
    if orig_co is None or mut_co is None:
        return {"mode": "subprocess", "why": "code_obj_not_found"}
    if _code_struct_eq(orig_co, mut_co):
        return {"mode": "bytecode_identical", "why": "orig_co==mut_co"}
    if (
        orig_co.co_freevars != mut_co.co_freevars
        or orig_co.co_argcount != mut_co.co_argcount
        or orig_co.co_posonlyargcount != mut_co.co_posonlyargcount
        or orig_co.co_kwonlyargcount != mut_co.co_kwonlyargcount
        or (orig_co.co_flags & (0x20 | 0x80 | 0x100 | 0x200)) != (mut_co.co_flags & (0x20 | 0x80 | 0x100 | 0x200))
    ):
        return {"mode": "subprocess", "why": "code_sig_differs"}
    return {
        "mode": "code_swap",
        "module": "heatpump_optimizer." + Path(rel).stem,
        "path": fn_path,
        "orig_co": orig_co,
        "mut_co": mut_co,
    }


def _resolve_live_fn(patch: dict) -> types.FunctionType | None:
    mod = sys.modules.get(patch["module"])
    if mod is None:
        return None
    obj = mod
    path = patch["path"]
    for i, (_kind, name, _lineno, _dec_ln) in enumerate(path):
        d = getattr(obj, "__dict__", {})
        if name in d:
            obj = d[name]
        elif hasattr(obj, name):
            obj = getattr(obj, name)
        else:
            return None
        if i == len(path) - 1:
            break
    seen = set()
    want_ln = patch["orig_co"].co_firstlineno
    for _ in range(12):
        if id(obj) in seen:
            break
        seen.add(id(obj))
        if isinstance(obj, types.FunctionType):
            if obj.__code__.co_firstlineno == want_ln:
                return obj
            if hasattr(obj, "__wrapped__"):
                obj = obj.__wrapped__
                continue
            return None
        if isinstance(obj, (staticmethod, classmethod)):
            obj = obj.__func__
        elif isinstance(obj, property):
            for sub in (obj.fget, obj.fset, obj.fdel):
                if isinstance(sub, types.FunctionType) and sub.__code__.co_firstlineno == want_ln:
                    return sub
            return None
        elif hasattr(obj, "func") and isinstance(getattr(obj, "func"), types.FunctionType):
            obj = getattr(obj, "__wrapped__", obj.func)
        elif hasattr(obj, "__wrapped__"):
            obj = obj.__wrapped__
        else:
            return None
    return None


def _send_msg(fd: int, obj: dict) -> None:
    data = json.dumps(obj).encode("utf-8")
    header = struct.pack(">I", len(data))
    mv = memoryview(header + data)
    sent = 0
    while sent < len(mv):
        sent += os.write(fd, mv[sent:])


def _recv_exact(fd: int, n: int) -> bytes | None:
    chunks = []
    got = 0
    while got < n:
        b = os.read(fd, n - got)
        if not b:
            return None
        chunks.append(b)
        got += len(b)
    return b"".join(chunks)


def _recv_msg(fd: int) -> dict | None:
    hdr = _recv_exact(fd, 4)
    if hdr is None:
        return None
    (n,) = struct.unpack(">I", hdr)
    data = _recv_exact(fd, n)
    if data is None:
        return None
    return json.loads(data.decode("utf-8"))


def _recv_msg_timeout(fd: int, pid: int, timeout_s: float) -> dict | None:
    deadline = time.monotonic() + timeout_s
    buf = bytearray()
    need = 4
    got_hdr = False
    while len(buf) < need:
        rem = deadline - time.monotonic()
        if rem <= 0:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            return {"status": "timeout", "detail": f"hard_kill>{timeout_s:.1f}s", "dt": round(timeout_s, 4), "fail_idx": -1}
        r, _, _ = select.select([fd], [], [], rem)
        if not r:
            continue
        chunk = os.read(fd, need - len(buf))
        if not chunk:
            return None
        buf.extend(chunk)
        if not got_hdr and len(buf) == 4:
            (n,) = struct.unpack(">I", bytes(buf))
            buf.clear()
            need = n
            got_hdr = True
    return json.loads(bytes(buf).decode("utf-8"))


def _is_r_section(stmt: ast.stmt) -> bool:
    return (
        isinstance(stmt, ast.Expr)
        and isinstance(stmt.value, ast.Call)
        and isinstance(stmt.value.func, ast.Attribute)
        and stmt.value.func.attr == "section"
        and isinstance(stmt.value.func.value, ast.Name)
        and stmt.value.func.value.id == "R"
    )


def _build_units(
    script_path: Path, expand_main: bool, group_by_section: bool
) -> tuple[str, list[ast.stmt], list[list[ast.stmt]]]:
    """Return (mode, prelude_stmts, unit_stmt_lists)."""
    src = script_path.read_text(encoding="utf-8")
    tree = ast.parse(src, str(script_path))
    if expand_main:
        main_node = None
        for n in tree.body:
            if isinstance(n, ast.FunctionDef) and n.name == "main":
                main_node = n
                break
        if main_node is None:
            raise RuntimeError(f"No def main() in {script_path}")
        if_main_idx = len(tree.body)
        for i, n in enumerate(tree.body):
            if isinstance(n, ast.If) and "__name__" in ast.unparse(n.test):
                if_main_idx = i
                break
        units: list[list[ast.stmt]] = []
        for stmt in main_node.body:
            if isinstance(stmt, ast.Return):
                if stmt.value is not None:
                    call = ast.Expr(value=ast.Call(
                        func=ast.Name(id="_d3fv_exit", ctx=ast.Load()),
                        args=[stmt.value],
                        keywords=[],
                    ))
                    ast.copy_location(call, stmt)
                    ast.fix_missing_locations(call)
                    units.append([call])
                continue
            units.append([stmt])
        return "main", tree.body[:if_main_idx], units

    if group_by_section:
        units = []
        cur: list[ast.stmt] = []
        for stmt in tree.body:
            if _is_r_section(stmt):
                if cur:
                    units.append(cur)
                cur = [stmt]
            else:
                cur.append(stmt)
        if cur:
            units.append(cur)
        return "sections", [], units

    return "toplevel", [], [[stmt] for stmt in tree.body]


def _is_trivially_static(stmts: list[ast.stmt]) -> bool:
    for stmt in stmts:
        if isinstance(stmt, _FAST_SKIP_NODES):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        return False
    return True


def _get_live_results_failures(ns: dict) -> dict[int, tuple[int, str]]:
    out = {}
    for v in ns.values():
        if hasattr(v, "failures") and hasattr(v, "checks") and hasattr(v, "title"):
            if isinstance(v.failures, int) and isinstance(v.checks, int):
                out[id(v)] = (v.failures, str(v.title))
    return out


class _Timeout(BaseException):
    pass


class _FastFail(BaseException):
    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


def _alarm_handler(signum, frame):
    raise _Timeout("unit timeout")


def _run_from_unit_in_child(
    unit_codes: list[types.CodeType],
    start_idx: int,
    stop_idx: int | None,
    ns: dict,
    patch: dict | None,
    use_mut: bool,
    timeout_s: float,
    pre_failures: dict[int, tuple[int, str]],
    unit_lines: list[int],
    fast_stop_on_fail: bool = True,
) -> dict:
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    buf_out = io.StringIO()
    buf_err = io.StringIO()
    sys.stdout = buf_out
    sys.stderr = buf_err
    t0 = time.monotonic()
    patched = False
    if patch is not None:
        fn = _resolve_live_fn(patch)
        if fn is None:
            sys.stdout, sys.stderr = old_stdout, old_stderr
            return {"status": "no_live_fn", "dt": 0.0, "fail_idx": start_idx}
        fn.__code__ = patch["mut_co"] if use_mut else patch["orig_co"]
        patched = True

    # Wrap Results.check in this forked child so the first FAIL aborts instantly
    orig_checks: list[tuple[type, object]] = []
    if fast_stop_on_fail:
        seen_cls: set[type] = set()
        candidates = list(ns.values())
        hmod = sys.modules.get("harness")
        if hmod is not None and hasattr(hmod, "Results"):
            candidates.append(hmod.Results)
        for v in candidates:
            cls = v if isinstance(v, type) else type(v)
            if cls in seen_cls:
                continue
            if (isinstance(v, type) and hasattr(v, "check") and v.__name__ == "Results") or (
                not isinstance(v, type)
                and hasattr(v, "failures")
                and hasattr(v, "checks")
                and hasattr(v, "title")
                and callable(getattr(cls, "check", None))
            ):
                seen_cls.add(cls)
                orig_fn = cls.check

                def _make_wrapper(_orig):
                    def _wrapped(self, name, condition, detail=""):
                        res = _orig(self, name, condition, detail)
                        if not res:
                            suffix = f"  [{detail}]" if detail else ""
                            raise _FastFail(f"FAIL {name}{suffix}"[:180])
                        return res
                    return _wrapped

                cls.check = _make_wrapper(orig_fn)
                orig_checks.append((cls, orig_fn))

    end = len(unit_codes) if stop_idx is None else min(len(unit_codes), stop_idx + 1)
    signal.signal(signal.SIGALRM, _alarm_handler)
    signal.setitimer(signal.ITIMER_REAL, max(timeout_s, 1.0))
    status = "pass"
    detail = ""
    cur_idx = start_idx
    try:
        for cur_idx in range(start_idx, end):
            out_pos = buf_out.tell()
            exec(unit_codes[cur_idx], ns)
            if fast_stop_on_fail:
                post_failures = _get_live_results_failures(ns)
                for rid, (post_f, title) in post_failures.items():
                    if post_f > pre_failures.get(rid, (0, title))[0]:
                        status = "fail"
                        seg = buf_out.getvalue()[out_pos:]
                        first_fail = ""
                        for ln in seg.splitlines():
                            if re.match(r"^\s*FAIL\s+", ln):
                                first_fail = ln.strip()[:180]
                                break
                        detail = first_fail or f"Results({title}).failures {pre_failures.get(rid, (0, title))[0]}->{post_f}"
                        break
                if status == "fail":
                    break
    except _FastFail as exc:
        status = "fail"
        detail = exc.detail
    except _Timeout:
        status = "timeout"
        detail = f"timeout>{timeout_s:.1f}s@{cur_idx}"
    except SystemExit as exc:
        code = exc.code
        if code not in (0, None):
            status = "fail"
            seg = buf_out.getvalue()
            first_fail = ""
            for ln in seg.splitlines():
                if re.match(r"^\s*FAIL\s+", ln):
                    first_fail = ln.strip()[:180]
                    break
            detail = first_fail or f"SystemExit({code})"
    except BaseException as exc:
        status = "fail"
        tb_last = traceback.format_exception_only(type(exc), exc)[-1].strip()
        detail = f"EXC:{tb_last[:180]}"
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0.0)
        for cls, orig_fn in orig_checks:
            cls.check = orig_fn
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    dt = time.monotonic() - t0
    if status == "pass":
        post_failures = _get_live_results_failures(ns)
        for rid, (post_f, title) in post_failures.items():
            pre_f = pre_failures.get(rid, (0, title))[0]
            if post_f > pre_f:
                status = "fail"
                first_fail = ""
                for ln in buf_out.getvalue().splitlines():
                    if re.match(r"^\s*FAIL\s+", ln):
                        first_fail = ln.strip()[:180]
                        break
                detail = first_fail or f"Results({title}).failures {pre_f}->{post_f}"
                break
        if status == "pass" and buf_out.getvalue():
            for ln in buf_out.getvalue().splitlines():
                if re.match(r"^\s*FAIL\s+", ln):
                    status = "fail"
                    detail = f"STDOUT_FAIL:{ln.strip()[:180]}"
                    break
    return {
        "status": status,
        "detail": detail,
        "dt": round(dt, 4),
        "patched": patched,
        "fail_idx": cur_idx,
        "fail_line": unit_lines[cur_idx] if cur_idx < len(unit_lines) else -1,
    }


def _compile_unit(stmts: list[ast.stmt], filename: str) -> types.CodeType:
    mod = ast.Module(body=stmts, type_ignores=[])
    ast.fix_missing_locations(mod)
    return compile(mod, filename, "exec")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--sites-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--expand-main", action="store_true")
    ap.add_argument("--group-by-section", action="store_true")
    ap.add_argument("--max-unit-dt", type=float, default=15.0)
    ap.add_argument("--max-mut-timeout", type=float, default=20.0)
    ap.add_argument("--only-killed-by-match", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--start-unit", type=int, default=0)
    ap.add_argument("--max-forward-units", type=int, default=0)
    ap.add_argument("--max-unit-cost", type=float, default=0.0)
    ap.add_argument("--deadline-s", type=float, default=0.0, help="Stop launching new units after this many wall seconds")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--exclude-ids-json", default="", help="Optional JSON list of already-decided normalized site_ids")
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
    if args.only_killed_by_match:
        sites = [s for s in sites_raw if s.get("killed_by") == args.script]
    else:
        sites = list(sites_raw)
    if done_ids:
        sites = [s for s in sites if s["site_id"] not in done_ids]
    if args.limit > 0:
        sites = sites[:args.limit]

    src_cache: dict[str, tuple[str, ast.AST, types.CodeType]] = {}
    patches: dict[str, dict] = {}
    by_line: dict[tuple[str, int], list[dict]] = {}
    immediate_records: list[dict] = []

    for s in sites:
        p = prepare_patch(s, src_cache)
        key = s["site_id"]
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
        f"FAST_FORK start script={args.script} total_sites={len(sites)} "
        f"code_swap={len(patches)} immediate={len(immediate_records)} "
        f"unique_lines={len(by_line)}",
        flush=True,
    )
    if not patches:
        print("RESULT killed=0 count")
        print("RESULT survived=0 count")
        return 0

    script_abs = str((ROOT / args.script).resolve())
    mode, prelude_stmts, unit_stmt_lists = _build_units(Path(script_abs), args.expand_main, args.group_by_section)
    print(f"UNITS mode={mode} prelude={len(prelude_stmts)} units={len(unit_stmt_lists)}", flush=True)

    tmp_root = tempfile.mkdtemp(prefix="d3s1_fv_")
    os.environ["TMPDIR"] = tmp_root
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for p_add in (str(ROOT / "tests/hastub"), str(ROOT / "custom_components"), str(ROOT / "tests")):
        if p_add not in sys.path:
            sys.path.insert(0, p_add)

    done_r, done_w = os.pipe()
    _set_subreaper()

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
        print(f"FAST_FORK done script={args.script} wall_s={wall_s:.2f} counts={counts}", flush=True)
        print(f"RESULT killed={counts.get('killed', 0)} count")
        print(f"RESULT survived={counts.get('survived', 0)} count")
        print(f"RESULT deferred={sum(counts.get(k, 0) for k in ('needs_subprocess', 'slow_only', 'no_live_fn', 'null_failed', 'timeout_only', 'window_pass', 'deadline_unreached', 'not_hit'))} count")
        print(f"RESULT wall_s={wall_s:.2f} s")
        load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
        dp = max(time.process_time() - t0_p, 1e-9)
        dt = max(time.thread_time() - t0_t, 1e-9)
        print(f"RESULT thread_factor={dp / dt:.4f} ratio")
        print(f"RESULT load1={load1:.2f} load")
        print(f"RESULT swapins={_swapins()} count")
        return 0

    # --- Worker chain (P_0) ---
    os.close(done_r)
    os.chdir(ROOT)

    def _d3fv_exit(code=0):
        raise SystemExit(code)

    # Register a real ModuleType in sys.modules so Python 3.14 dataclasses (PEP 649/563) resolve cls.__module__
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

    remaining: set[str] = set(patches.keys())
    ever_hit: set[str] = set()
    first_hit_unit: dict[str, int] = {}
    window_passed: set[str] = set()
    slow_hits: dict[str, int] = {}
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

    unit_codes = [_compile_unit(stmts, script_abs) for stmts in unit_stmt_lists]
    unit_lines = [stmts[0].lineno for stmts in unit_stmt_lists]
    unit_static = [_is_trivially_static(stmts) for stmts in unit_stmt_lists]
    base_failed = False
    deadline_hit = False
    devnull_fd = os.open(os.devnull, os.O_WRONLY)
    t_last_log = time.monotonic()

    for idx, (stmts, ucode, is_static) in enumerate(zip(unit_stmt_lists, unit_codes, unit_static)):
        if args.deadline_s > 0.0 and (time.monotonic() - t0_wall) >= args.deadline_s:
            deadline_hit = True
            print(f"DEADLINE reached at unit={idx+1}/{len(unit_stmt_lists)} L{unit_lines[idx]} remaining={len(remaining)}", flush=True)
            break
        if is_static or not remaining or idx < args.start_unit:
            try:
                old_o, old_e = sys.stdout, sys.stderr
                sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
                try:
                    exec(ucode, ns)
                finally:
                    sys.stdout, sys.stderr = old_o, old_e
            except SystemExit as exc:
                if exc.code not in (0, None):
                    append_record({"status": "baseline_fail", "unit_idx": idx, "detail": f"SystemExit({exc.code})", "script": args.script})
                    base_failed = True
                break
            except BaseException as exc:
                append_record({"status": "baseline_fail", "unit_idx": idx, "detail": f"{type(exc).__name__}: {exc}", "script": args.script})
                base_failed = True
                break
            continue

        pre_failures = _get_live_results_failures(ns)
        sys.stdout.flush()
        sys.stderr.flush()

        c2p_r, c2p_w = os.pipe()
        p2c_r, p2c_w = os.pipe()

        tracer_pid = os.fork()
        if tracer_pid == 0:
            os.close(c2p_r)
            os.close(p2c_w)
            current_hits.clear()
            sys.monitoring.use_tool_id(_MONITOR_ID, "d3s1fv")
            sys.monitoring.register_callback(_MONITOR_ID, PY_START, _on_py_start)
            sys.monitoring.register_callback(_MONITOR_ID, LINE_EVENT, _on_line)
            sys.monitoring.set_events(_MONITOR_ID, PY_START)
            sys.monitoring.restart_events()
            old_o, old_e = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = io.StringIO(), io.StringIO()
            t_u0 = time.monotonic()
            ok = True
            exited = False
            exit_code = 0
            detail = ""
            try:
                exec(ucode, ns)
            except SystemExit as exc:
                exited = True
                exit_code = 0 if exc.code in (0, None) else 1
                if exit_code != 0:
                    ok = False
                    detail = f"SystemExit({exc.code})"
            except BaseException as exc:
                ok = False
                detail = traceback.format_exception_only(type(exc), exc)[-1].strip()[:200]
            finally:
                dt_u = time.monotonic() - t_u0
                sys.monitoring.set_events(_MONITOR_ID, 0)
                sys.monitoring.register_callback(_MONITOR_ID, PY_START, None)
                sys.monitoring.register_callback(_MONITOR_ID, LINE_EVENT, None)
                sys.monitoring.free_tool_id(_MONITOR_ID)
                sys.stdout, sys.stderr = old_o, old_e

            if ok:
                post_failures = _get_live_results_failures(ns)
                for rid, (post_f, title) in post_failures.items():
                    if post_f > pre_failures.get(rid, (0, title))[0]:
                        ok = False
                        detail = f"Results({title}).failures increased"
                        break

            hits_list = [[r, ln] for (r, ln) in current_hits]
            _send_msg(c2p_w, {"ok": ok, "exited": exited, "exit_code": exit_code, "dt": dt_u, "hits": hits_list, "detail": detail})
            os.close(c2p_w)

            cmd = _recv_msg(p2c_r)
            os.close(p2c_r)
            if not cmd or cmd.get("cmd") != "go":
                os.close(done_w)
                os._exit(0)
            remaining = set(cmd["remaining"])
            ever_hit = set(cmd["ever_hit"])
            first_hit_unit = cmd["first_hit_unit"]
            window_passed = set(cmd["window_passed"])
            slow_hits = cmd["slow_hits"]
            no_live_hits = cmd["no_live_hits"]
            null_fail_hits = cmd["null_fail_hits"]
            timeout_hits = cmd["timeout_hits"]
            t_last_log = float(cmd.get("t_last_log", t_last_log))
            needed_abs: dict[str, set[int]] = {}
            for sid in remaining:
                if sid in first_hit_unit:
                    continue  # Soundness: never re-trace/re-start after first hit
                s = site_by_id[sid]
                ap_s = str((ROOT / s["file"]).resolve())
                needed_abs.setdefault(ap_s, set()).add(int(s["line"]))
            active_rel_lines = needed_abs
            if exited:
                break
            continue

        os.close(c2p_w)
        os.close(p2c_r)
        msg = _recv_msg(c2p_r)
        os.close(c2p_r)
        if msg is None:
            append_record({"status": "baseline_fail", "unit_idx": idx, "detail": "tracer_eof", "script": args.script})
            os.close(p2c_w)
            os.close(done_w)
            os._exit(1)
        if not msg["ok"]:
            append_record({"status": "baseline_fail", "unit_idx": idx, "detail": msg["detail"], "script": args.script})
            _send_msg(p2c_w, {"cmd": "quit"})
            os.close(p2c_w)
            base_failed = True
            os.close(done_w)
            os._exit(1)

        dt_u = float(msg["dt"])
        hit_pairs = {(r, int(ln)) for (r, ln) in msg["hits"]}
        cands: list[dict] = []
        for pair in sorted(hit_pairs):
            for s in by_line.get(pair, []):
                sid = s["site_id"]
                if sid in remaining and sid not in first_hit_unit:
                    first_hit_unit[sid] = idx
                    ever_hit.add(sid)
                    cands.append(s)

        if args.max_unit_cost > 0.0 and len(cands) * max(dt_u, 0.05) > args.max_unit_cost:
            for s in cands:
                slow_hits[s["site_id"]] = slow_hits.get(s["site_id"], 0) + 1
            cands = []

        for ci, s in enumerate(cands):
            if args.deadline_s > 0.0 and (time.monotonic() - t0_wall) >= args.deadline_s:
                deadline_hit = True
                break
            sid = s["site_id"]
            patch = patches[sid]
            if dt_u > args.max_unit_dt:
                slow_hits[sid] = slow_hits.get(sid, 0) + 1
                continue
            stop_idx = (idx + args.max_forward_units - 1) if args.max_forward_units > 0 else None
            mut_to = min(args.max_mut_timeout, max(3.0, 4.0 * dt_u)) if stop_idx is not None else args.max_mut_timeout
            mr, mw = os.pipe()
            mpid = os.fork()
            if mpid == 0:
                os.close(mr)
                os.close(p2c_w)
                os.close(done_w)
                os.dup2(devnull_fd, 2)
                res = _run_from_unit_in_child(
                    unit_codes, idx, stop_idx, ns, patch, True, mut_to, pre_failures, unit_lines, True
                )
                _send_msg(mw, res)
                os.close(mw)
                os._exit(0)
            os.close(mw)
            mres = _recv_msg_timeout(mr, mpid, mut_to + 2.0)
            os.close(mr)
            os.waitpid(mpid, 0)
            if time.monotonic() - t_last_log > 15.0:
                decided_n = len(patches) - len(remaining)
                print(
                    f"PROGRESS script={args.script} unit={idx+1}/{len(unit_stmt_lists)} "
                    f"L{unit_lines[idx]} cand={ci+1}/{len(cands)} dt_u={dt_u:.2f} "
                    f"decided={decided_n}/{len(patches)} remaining={len(remaining)} wall={time.monotonic()-t0_wall:.0f}s",
                    flush=True,
                )
                t_last_log = time.monotonic()
            if mres is None:
                continue
            st = mres["status"]
            if st == "no_live_fn":
                no_live_hits[sid] = no_live_hits.get(sid, 0) + 1
            elif st == "timeout":
                timeout_hits[sid] = timeout_hits.get(sid, 0) + 1
            elif st == "pass":
                if stop_idx is not None or args.start_unit > 0:
                    window_passed.add(sid)
                    continue
                append_record({
                    "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                    "kind": s["kind"], "script": args.script, "status": "survived",
                    "detail": f"forward_pass_to_end_from_L{unit_lines[idx]}", "method": "fork_code_swap",
                    "unit_idx": idx, "unit_line": unit_lines[idx],
                    "base_dt": round(dt_u, 4), "mut_dt": mres["dt"],
                })
                remaining.remove(sid)
            elif st == "fail":
                fail_idx = int(mres["fail_idx"])
                null_to = max(25.0, 3.0 * max(dt_u, float(mres["dt"]), 1.0))
                nr, nw = os.pipe()
                npid = os.fork()
                if npid == 0:
                    os.close(nr)
                    os.close(p2c_w)
                    os.close(done_w)
                    os.dup2(devnull_fd, 2)
                    nres = _run_from_unit_in_child(
                        unit_codes, idx, fail_idx, ns, patch, False, null_to, pre_failures, unit_lines, True
                    )
                    _send_msg(nw, nres)
                    os.close(nw)
                    os._exit(0)
                os.close(nw)
                nres = _recv_msg_timeout(nr, npid, null_to + 5.0)
                os.close(nr)
                os.waitpid(npid, 0)
                if nres and nres["status"] == "pass":
                    append_record({
                        "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                        "kind": s["kind"], "script": args.script, "status": "killed",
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
                        "kind": s["kind"], "script": args.script, "status": "null_failed",
                        "detail": f"null={nres['status'] if nres else 'eof'}:{nres['detail'] if nres else ''} mut={mres['detail']}",
                        "method": "fork_code_swap", "unit_idx": idx, "fail_idx": fail_idx,
                    })
                    remaining.remove(sid)

        if time.monotonic() - t_last_log > 15.0:
            decided_n = len(patches) - len(remaining)
            print(
                f"PROGRESS script={args.script} unit={idx+1}/{len(unit_stmt_lists)} "
                f"L{unit_lines[idx]} sec_dt={dt_u:.2f} decided={decided_n}/{len(patches)} remaining={len(remaining)} wall={time.monotonic()-t0_wall:.0f}s",
                flush=True,
            )
            t_last_log = time.monotonic()

        if deadline_hit:
            _send_msg(p2c_w, {"cmd": "quit"})
            os.close(p2c_w)
            break

        _send_msg(p2c_w, {
            "cmd": "go",
            "remaining": sorted(remaining),
            "ever_hit": sorted(ever_hit),
            "first_hit_unit": first_hit_unit,
            "window_passed": sorted(window_passed),
            "slow_hits": slow_hits,
            "no_live_hits": no_live_hits,
            "null_fail_hits": null_fail_hits,
            "timeout_hits": timeout_hits,
            "t_last_log": t_last_log,
        })
        os.close(p2c_w)
        os.close(done_w)
        os._exit(0)

    if not base_failed:
        for sid in sorted(remaining):
            s = site_by_id[sid]
            extra = {}
            if sid in first_hit_unit:
                extra["unit_idx"] = first_hit_unit[sid]
                extra["unit_line"] = unit_lines[first_hit_unit[sid]]
            if sid in null_fail_hits:
                status = "null_failed"
                detail = f"null_fails={null_fail_hits[sid]}"
            elif sid in no_live_hits and sid not in slow_hits and sid not in timeout_hits:
                status = "no_live_fn"
                detail = f"no_live_hits={no_live_hits[sid]}"
            elif sid in slow_hits:
                status = "slow_only"
                detail = f"slow_hits={slow_hits[sid]} timeout_hits={timeout_hits.get(sid,0)}"
            elif sid in timeout_hits:
                status = "timeout_only"
                detail = f"timeout_hits={timeout_hits[sid]}"
            elif sid in window_passed:
                status = "window_pass"
                detail = f"passed_first_{args.max_forward_units}_units_from_u{first_hit_unit.get(sid, -1)}"
            elif deadline_hit and sid not in ever_hit:
                status = "deadline_unreached"
                detail = f"deadline_s={args.deadline_s}"
            elif sid not in ever_hit:
                status = "not_hit"
                detail = "line_never_executed"
            else:
                status = "deferred"
                detail = "unclassified"
            append_record({
                "site_id": sid, "anchor": s["anchor"], "file": s["file"], "line": s["line"],
                "kind": s["kind"], "script": args.script, "status": status,
                "detail": detail, "method": "fork_code_swap",
                **extra,
            })
    os.close(devnull_fd)
    os.close(done_w)
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())
