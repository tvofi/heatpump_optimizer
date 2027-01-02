#!/usr/bin/env python3
"""D3-s3 fork-at-first-touch (and windowed re-arm) AST mutant-schema screener.

Leaves production files untouched on disk. Compiles scoped modules with an AST
mutant schema (matching tests/mutation_table.py exact single-line edits) and
forks copy-on-write child processes when an armed mutant executes, failing fast
on the first top-level Results.check failure or uncaught exception.

Two modes:
- Windowed Pass 1 (--max-checks K --rearm-every R --max-forks F --child-timeout T):
  Each child checks up to K Results.check calls (or T seconds) after the fork
  point; a miss exits cleanly and the parent re-arms unkilled mutants at each
  R.section or every R checks (up to F forks per mutant). A shared MAP_SHARED
  bitmap stops re-arming as soon as any child kills a mutant.
- Full Pass 2 (--max-checks 0 --max-forks 1 --child-timeout 0 or large T):
  Runs unkilled remainder from first touch through R.close() with no check cap.

Any site that is CONST, import-time, schema-unmatched, untriggered, timed out,
or surviving must be confirmed via literal-file subprocess execution.

Metric: count of target mutants killed/survived/timeout/untriggered per driver script (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_fork_screen.py --repo <baseline-wt> --script tests/guard_pins.py --targets <targets.json> --out <results.jsonl>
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
import ast
import builtins
import copy
import importlib.abc
import importlib.machinery
import io
import json
import mmap
import runpy
import shutil
import signal
import sys
import tempfile
import threading
import time
import traceback
from pathlib import Path


_DETACHED_PARENT_WORKERS: list[object] = []


def _reset_worker_state_in_child() -> None:
    for cname in ("heatpump_optimizer.coordinator", "custom_components.heatpump_optimizer.coordinator"):
        cmod = sys.modules.get(cname)
        if cmod is None:
            continue
        if hasattr(cmod, "_PROCESS_LOCK"):
            cmod._PROCESS_LOCK = threading.Lock()
        if hasattr(cmod, "_JOB_LOCK"):
            cmod._JOB_LOCK = threading.Lock()
        old_w = getattr(cmod, "_PROCESS_WORKER", None)
        if old_w is not None:
            _DETACHED_PARENT_WORKERS.append(old_w)
            cmod._PROCESS_WORKER = None
        if hasattr(cmod, "_JOB_IN_WORKER"):
            cmod._JOB_IN_WORKER = None


def _cleanup_child_worker() -> None:
    seen: set[int] = set()
    for cname in ("heatpump_optimizer.coordinator", "custom_components.heatpump_optimizer.coordinator"):
        cmod = sys.modules.get(cname)
        if cmod is None:
            continue
        worker = getattr(cmod, "_PROCESS_WORKER", None)
        if worker is not None and id(worker) not in seen:
            seen.add(id(worker))
            try:
                worker.kill()
            except Exception:
                pass
            try:
                worker.wait(timeout=1.0)
            except Exception:
                pass
            cmod._PROCESS_WORKER = None
        if hasattr(cmod, "_JOB_IN_WORKER"):
            cmod._JOB_IN_WORKER = None


class _RuntimeState:
    def __init__(
        self,
        *,
        res_fd: int,
        script: str,
        targets: list[dict],
        max_children: int,
        child_timeout: int,
        max_checks: int,
        rearm_every: int,
        max_forks: int,
        quiet_parent: bool = True,
        skip_import_fork: bool = True,
    ) -> None:
        self.res_fd = res_fd
        self.script = script
        self.targets = targets
        n = len(targets)
        self.n = n
        self.armed: list[bool] = [True] * n
        self.triggered: list[bool] = [False] * n
        self.fork_counts: list[int] = [0] * n
        # Shared anonymous mmap across fork(): 1 once killed by any child.
        self.killed_map = mmap.mmap(-1, max(1, n), access=mmap.ACCESS_WRITE)
        self.active: int = -1  # -1 = parent (unmutated)
        self.max_children = max_children
        self.child_timeout = child_timeout
        self.max_checks = max_checks
        self.rearm_every = rearm_every
        self.max_forks = max_forks
        self.quiet_parent = quiet_parent
        self.skip_import_fork = skip_import_fork
        self.import_depth = 0
        self.ready = False
        self.active_pids: dict[int, tuple[int, float]] = {}
        self.child_tmp: str | None = None
        self.child_start = 0.0
        self.child_checks = 0
        self.child_out: io.StringIO | None = None
        self.child_err: io.StringIO | None = None
        self.child_recorded = False
        self.deferred_import: set[int] = set()
        self.parent_checks = 0
        self.parent_sections = 0
        self.current_section = ""
        self.arm_names: dict[int, set[str]] = {}
        self.arm_strict = False
        self.skip_section_substr: tuple[str, ...] = ()
        self.stop_after_sections = 0
        self.child_sections = 0
        self.parent_fail_names: list[str] = []
        self.mt_mod = None
        self.reaped_count = 0
        self.total_forks = 0
        self.last_progress = time.monotonic()
        self.start_t = time.monotonic()
        self.orig_sys_exit = sys.exit
        self.progress_path: Path | None = None

    def write_rec(self, rec: dict) -> None:
        line = (json.dumps(rec, separators=(",", ":")) + "\n").encode("utf-8")
        if len(line) > 3900:
            for k in ("fail_name", "detail"):
                if k in rec and isinstance(rec[k], str) and len(rec[k]) > 300:
                    rec[k] = rec[k][:300]
            line = (json.dumps(rec, separators=(",", ":")) + "\n").encode("utf-8")
        os.write(self.res_fd, line)

    def killed_total(self) -> int:
        # Count bytes == 1 in killed_map[:n]
        return bytes(self.killed_map[: self.n]).count(1)

    def maybe_progress(self, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self.last_progress < 20.0:
            return
        self.last_progress = now
        kt = self.killed_total()
        trig = sum(self.triggered)
        msg = (
            f"PROGRESS script={self.script} t={now - self.start_t:.1f}s "
            f"checks={self.parent_checks} sec={self.parent_sections} "
            f"trig={trig}/{self.n} killed={kt}/{self.n} "
            f"forks={self.total_forks} active={len(self.active_pids)}"
        )
        print(msg, flush=True)
        if self.progress_path:
            try:
                self.progress_path.write_text(msg + "\n", encoding="utf-8")
            except OSError:
                pass

    def _section_skipped(self) -> bool:
        return bool(self.skip_section_substr) and any(s in self.current_section for s in self.skip_section_substr)

    def rearm_unsolved(self, on_section: bool = False) -> None:
        if self.active >= 0:
            return
        if self._section_skipped():
            for mid in range(self.n):
                self.armed[mid] = False
            return
        if not on_section and self.max_forks <= 1:
            return
        running = {mid for mid, _ in self.active_pids.values()}
        kbytes = self.killed_map[: self.n]
        for mid in range(self.n):
            if kbytes[mid] != 0 or self.fork_counts[mid] >= self.max_forks or mid in running:
                self.armed[mid] = False
                continue
            allowed = self.arm_names.get(mid)
            if allowed is not None:
                self.armed[mid] = self.current_section in allowed
            elif self.arm_strict:
                self.armed[mid] = False
            elif self.max_forks > 1:
                self.armed[mid] = True

    def reap_finished(self, block_one: bool = False) -> None:
        now = time.monotonic()
        if self.child_timeout > 0:
            for pid, (mid, t0) in list(self.active_pids.items()):
                if now - t0 > self.child_timeout + 15:
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    try:
                        os.waitpid(pid, 0)
                    except ChildProcessError:
                        pass
                    self.active_pids.pop(pid, None)
                    self.reaped_count += 1
                    if self.max_checks == 0 and self.max_forks == 1 and self.killed_map[mid] == 0:
                        t = self.targets[mid]
                        self.write_rec({
                            "key": t["key"],
                            "file": t["file"],
                            "line": t["line"],
                            "kind": t["kind"],
                            "anchor": t["anchor"],
                            "script": self.script,
                            "verdict": "timeout",
                            "reason": "hard_sigkill",
                            "elapsed_s": round(time.monotonic() - t0, 3),
                            "method": "fork_schema",
                        })

        for pid in list(self.active_pids):
            try:
                got, _status = os.waitpid(pid, os.WNOHANG if not block_one else 0)
            except ChildProcessError:
                self.active_pids.pop(pid, None)
                self.reaped_count += 1
                continue
            if got == pid:
                self.active_pids.pop(pid, None)
                self.reaped_count += 1
                if block_one:
                    break

    def maybe_fork(self, mid: int) -> bool:
        if self.active >= 0:
            return self.active == mid
        if not self.armed[mid]:
            return False
        if self.killed_map[mid] == 1:
            self.armed[mid] = False
            return False
        if not self.ready or (self.skip_import_fork and self.import_depth > 0):
            self.deferred_import.add(mid)
            return False
        if threading.current_thread() is not threading.main_thread():
            return False
        self.armed[mid] = False
        self.triggered[mid] = True
        self.fork_counts[mid] += 1
        self.total_forks += 1
        self.reap_finished(block_one=False)
        while len(self.active_pids) >= self.max_children:
            self.reap_finished(block_one=False)
            if len(self.active_pids) >= self.max_children:
                time.sleep(0.005)
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        except Exception:
            pass
        import asyncio as _aio
        _parent_loop = _aio._get_running_loop()
        _parent_task = _aio.current_task(_parent_loop) if _parent_loop is not None else None
        pid = os.fork()
        if pid == 0:
            if _parent_loop is not None:
                _aio._set_running_loop(_parent_loop)
                if _parent_task is not None:
                    try:
                        if _aio.current_task(_parent_loop) is None:
                            _aio.tasks._enter_task(_parent_loop, _parent_task)
                    except Exception:
                        pass
            self.active = mid
            self.active_pids.clear()
            # Never touch inherited pipe fds belonging to parent's process_worker or Popen.
            try:
                for _name in os.listdir("/proc/self/fd"):
                    _fd = int(_name)
                    if _fd <= 2 or _fd == self.res_fd:
                        continue
                    try:
                        _tgt = os.readlink(f"/proc/self/fd/{_fd}")
                    except OSError:
                        continue
                    if _tgt.startswith("pipe:"):
                        try:
                            os.close(_fd)
                        except OSError:
                            pass
            except OSError:
                pass
            _reset_worker_state_in_child()
            self.child_start = time.monotonic()
            self.child_checks = 0
            self.child_sections = 0
            self.child_recorded = False
            self.child_tmp = tempfile.mkdtemp(prefix=f"hpo-fc-{mid}-")
            tempfile.tempdir = self.child_tmp
            os.environ["TMPDIR"] = self.child_tmp
            self.child_out = io.StringIO()
            self.child_err = io.StringIO()
            sys.stdout = self.child_out
            sys.stderr = self.child_err
            if self.child_timeout > 0:
                def _on_alarm(_sig, _frame):
                    if self.max_checks == 0 and self.max_forks == 1:
                        self.finish_child("timeout", "sigalrm", "", "")
                    else:
                        self._exit_child_silent()
                signal.signal(signal.SIGALRM, _on_alarm)
                signal.alarm(self.child_timeout)
            return True
        else:
            if _parent_loop is not None:
                # Parent is inside an event loop: wait synchronously so parent and
                # child never race on shared selector/socketpair FDs.
                _t0 = time.monotonic()
                _hard = (self.child_timeout + 15) if self.child_timeout > 0 else 0
                while True:
                    try:
                        _got, _ = os.waitpid(pid, os.WNOHANG if _hard > 0 else 0)
                    except ChildProcessError:
                        break
                    if _got == pid:
                        break
                    if _hard > 0 and time.monotonic() - _t0 > _hard:
                        try:
                            os.kill(pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        try:
                            os.waitpid(pid, 0)
                        except ChildProcessError:
                            pass
                        if self.max_checks == 0 and self.max_forks == 1 and self.killed_map[mid] == 0:
                            t = self.targets[mid]
                            self.write_rec({
                                "key": t["key"],
                                "file": t["file"],
                                "line": t["line"],
                                "kind": t["kind"],
                                "anchor": t["anchor"],
                                "script": self.script,
                                "verdict": "timeout",
                                "reason": "hard_sigkill",
                                "elapsed_s": round(time.monotonic() - _t0, 3),
                                "method": "fork_schema",
                            })
                        break
                    time.sleep(0.005)
                self.reaped_count += 1
            else:
                self.active_pids[pid] = (mid, time.monotonic())
            self.maybe_progress(force=False)
            return False

    def _exit_child_silent(self) -> None:
        if self.child_recorded:
            os._exit(0)
        self.child_recorded = True
        try:
            signal.alarm(0)
        except Exception:
            pass
        _cleanup_child_worker()
        if self.child_tmp:
            shutil.rmtree(self.child_tmp, ignore_errors=True)
        os._exit(0)

    def finish_child(self, verdict: str, reason: str, fail_name: str, detail: str) -> None:
        if self.child_recorded:
            os._exit(0)
        self.child_recorded = True
        try:
            signal.alarm(0)
        except Exception:
            pass
        if verdict == "killed":
            self.killed_map[self.active] = 1
        t = self.targets[self.active]
        rec = {
            "key": t["key"],
            "file": t["file"],
            "line": t["line"],
            "kind": t["kind"],
            "anchor": t["anchor"],
            "script": self.script,
            "verdict": verdict,
            "reason": reason,
            "fail_name": (fail_name or "")[:240],
            "detail": (detail or "")[:240],
            "elapsed_s": round(time.monotonic() - self.child_start, 4),
            "forks_used": self.fork_counts[self.active],
            "method": "fork_window" if self.max_checks > 0 else "fork_schema",
        }
        try:
            self.write_rec(rec)
        finally:
            _cleanup_child_worker()
            if self.child_tmp:
                shutil.rmtree(self.child_tmp, ignore_errors=True)
            os._exit(0)


def _node_matches_clamp(node: ast.Call, line: str, m) -> str | None:
    if not (m._one_line(node, [line] * node.lineno) and len(node.args) >= 2 and m._clamp_call(node.func)):
        return None
    seg = m._cut(line, node.col_offset, node.end_col_offset)
    a0 = node.args[0]
    arg0 = m._cut(line, a0.col_offset, a0.end_col_offset) if a0.lineno == node.lineno and a0.end_lineno == node.lineno else None
    if seg and arg0 and seg in line and line.count(seg) == 1:
        return line.replace(seg, f"({arg0})")
    return None


def _compare_bound_entries(node: ast.Compare, line: str, m) -> list[tuple[int, type, str]]:
    flip_cls = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
    out = []
    left = node.left
    for op_idx, (op, right) in enumerate(zip(node.ops, node.comparators)):
        pair = m._BOUND_FLIP.get(type(op))
        if pair is not None:
            gap = m._cut(line, left.end_col_offset, right.col_offset)
            old_tok, new_tok = pair
            if gap.count(old_tok) == 1:
                new_gap = gap.replace(old_tok, new_tok, 1)
                new_line = (
                    m._cut(line, end=left.end_col_offset)
                    + new_gap
                    + m._cut(line, start=right.col_offset)
                )
                out.append((op_idx, flip_cls[type(op)], new_line))
        left = right
    return out


class _SchemaTransformer(ast.NodeTransformer):
    def __init__(self, lines: list[str], by_line_new: dict[tuple[int, str, str], int], m) -> None:
        self.lines = lines
        self.by_key = by_line_new
        self.m = m
        self.matched: set[int] = set()
        self.has_any = False

    def _mcheck(self, mid: int, ref: ast.AST) -> ast.Call:
        call = ast.Call(
            func=ast.Name(id="_HPO_MCHECK", ctx=ast.Load()),
            args=[ast.Constant(value=mid)],
            keywords=[],
        )
        return ast.copy_location(call, ref)

    def _take(self, ln: int, kind: str, new_line: str) -> int | None:
        mid = self.by_key.get((ln, kind, new_line))
        if mid is not None and mid not in self.matched:
            self.matched.add(mid)
            self.has_any = True
            return mid
        return None

    def _line_ok(self, ln: int | None) -> tuple[bool, str]:
        if ln is None or ln < 1 or ln > len(self.lines):
            return False, ""
        line = self.lines[ln - 1]
        s = line.strip()
        if not s or s.startswith("#"):
            return False, ""
        return True, line

    def visit_Call(self, node: ast.Call) -> ast.AST:
        ok, line = self._line_ok(getattr(node, "lineno", None))
        mid = None
        orig_arg0 = None
        if ok and getattr(node, "end_lineno", None) == node.lineno and len(node.args) >= 2 and self.m._clamp_call(node.func):
            new_line = _node_matches_clamp(node, line, self.m)
            if new_line is not None:
                mid = self._take(node.lineno, "CLAMP_DROP", new_line)
                if mid is not None:
                    orig_arg0 = copy.deepcopy(node.args[0])
        self.generic_visit(node)
        if mid is not None and orig_arg0 is not None:
            return ast.copy_location(
                ast.IfExp(test=self._mcheck(mid, node), body=orig_arg0, orelse=node),
                node,
            )
        return node

    def visit_BoolOp(self, node: ast.BoolOp) -> ast.AST:
        ok, line = self._line_ok(getattr(node, "lineno", None))
        mid = None
        orig_or = None
        if (
            ok
            and isinstance(node.op, ast.And)
            and getattr(node, "end_lineno", None) == node.lineno
            and " and " in line
            and line.count(" and ") == 1
        ):
            new_line = line.replace(" and ", " or ")
            mid = self._take(node.lineno, "BOOLOP", new_line)
            if mid is not None:
                orig_or = copy.deepcopy(node)
                orig_or.op = ast.Or()
        self.generic_visit(node)
        if mid is not None and orig_or is not None:
            return ast.copy_location(
                ast.IfExp(test=self._mcheck(mid, node), body=orig_or, orelse=node),
                node,
            )
        return node

    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        ok, line = self._line_ok(getattr(node, "lineno", None))
        matches: list[tuple[int, int, type]] = []
        orig_cmp = None
        if ok and getattr(node, "end_lineno", None) == node.lineno:
            entries = _compare_bound_entries(node, line, self.m)
            for op_idx, new_cls, new_line in entries:
                mid = self._take(node.lineno, "CMP_BOUND", new_line)
                if mid is not None:
                    matches.append((mid, op_idx, new_cls))
            if matches:
                orig_cmp = copy.deepcopy(node)
        self.generic_visit(node)
        if matches and orig_cmp is not None:
            expr: ast.expr = node
            for mid, op_idx, new_cls in reversed(matches):
                mut_cmp = copy.deepcopy(orig_cmp)
                mut_cmp.ops[op_idx] = new_cls()
                expr = ast.copy_location(
                    ast.IfExp(test=self._mcheck(mid, node), body=mut_cmp, orelse=expr),
                    node,
                )
            return expr
        return node

    def visit_If(self, node: ast.If) -> ast.AST:
        ok, line = self._line_ok(getattr(node, "lineno", None))
        mid = None
        if ok:
            kw = line.strip().split(" ", 1)[0]
            if (
                kw in ("if", "elif")
                and node.test.lineno == node.lineno
                and getattr(node.test, "end_lineno", None) == node.lineno
            ):
                new_line = (
                    self.m._indent(line)
                    + kw
                    + " False"
                    + self.m._cut(line, start=node.test.end_col_offset)
                )
                mid = self._take(node.lineno, "GUARD_OFF", new_line)
        self.generic_visit(node)
        if mid is not None:
            node.test = ast.copy_location(
                ast.IfExp(
                    test=self._mcheck(mid, node.test),
                    body=ast.copy_location(ast.Constant(value=False), node.test),
                    orelse=node.test,
                ),
                node.test,
            )
        return node

    def visit_Return(self, node: ast.Return) -> ast.AST:
        ok, line = self._line_ok(getattr(node, "lineno", None))
        mid = None
        if (
            ok
            and getattr(node, "end_lineno", None) == node.lineno
            and node.value is not None
        ):
            new_line = self.m._indent(line) + "pass"
            mid = self._take(node.lineno, "RETURN_DEL", new_line)
        self.generic_visit(node)
        if mid is not None:
            return ast.copy_location(
                ast.If(
                    test=ast.copy_location(
                        ast.UnaryOp(op=ast.Not(), operand=self._mcheck(mid, node)),
                        node,
                    ),
                    body=[node],
                    orelse=[],
                ),
                node,
            )
        return node

    def visit_Raise(self, node: ast.Raise) -> ast.AST:
        ok, line = self._line_ok(getattr(node, "lineno", None))
        mid = None
        if ok and getattr(node, "end_lineno", None) == node.lineno:
            new_line = self.m._indent(line) + "pass"
            mid = self._take(node.lineno, "RAISE_DEL", new_line)
        self.generic_visit(node)
        if mid is not None:
            return ast.copy_location(
                ast.If(
                    test=ast.copy_location(
                        ast.UnaryOp(op=ast.Not(), operand=self._mcheck(mid, node)),
                        node,
                    ),
                    body=[node],
                    orelse=[],
                ),
                node,
            )
        return node


class _MutantLoader(importlib.abc.SourceLoader):
    def __init__(self, fullname: str, path: str, code_obj, state: _RuntimeState) -> None:
        self.fullname = fullname
        self.path = path
        self._code = code_obj
        self._state = state

    def get_filename(self, fullname: str) -> str:
        return self.path

    def get_data(self, path: str) -> bytes:
        return Path(path).read_bytes()

    def get_code(self, fullname: str):
        return self._code

    def exec_module(self, module) -> None:
        module.__file__ = self.path
        self._state.import_depth += 1
        try:
            super().exec_module(module)
        finally:
            self._state.import_depth -= 1


class _MutantFinder(importlib.abc.MetaPathFinder):
    def __init__(
        self,
        repo: Path,
        by_file: dict[str, list[tuple[int, dict]]],
        m,
        state: _RuntimeState,
    ) -> None:
        self.repo = repo
        self.by_file = by_file
        self.m = m
        self.state = state
        self.compiled: dict[str, tuple[set[int], set[int]]] = {}
        self._code_cache: dict[str, object] = {}
        self.unmatched: list[int] = []

    def find_spec(self, fullname: str, path, target=None):
        if fullname.startswith("custom_components.heatpump_optimizer."):
            mod_rel = fullname.replace(".", "/") + ".py"
        elif fullname.startswith("heatpump_optimizer."):
            mod_rel = "custom_components/" + fullname.replace(".", "/") + ".py"
        else:
            return None
        if mod_rel not in self.by_file:
            return None
        full_path = self.repo / mod_rel
        if not full_path.is_file():
            return None
        if mod_rel not in self.compiled:
            items = self.by_file[mod_rel]
            src = full_path.read_text(encoding="utf-8")
            lines = src.splitlines()
            tree = ast.parse(src, str(full_path))
            by_key = {(t["line"], t["kind"], t["new"]): mid for mid, t in items}
            tr = _SchemaTransformer(lines, by_key, self.m)
            new_tree = tr.visit(tree)
            ast.fix_missing_locations(new_tree)
            code = compile(new_tree, str(full_path), "exec")
            all_ids = {mid for mid, _ in items}
            missed = sorted(all_ids - tr.matched)
            self.unmatched.extend(missed)
            self.compiled[mod_rel] = (tr.matched, set(missed))
            self._code_cache[mod_rel] = code
        code = self._code_cache[mod_rel]
        loader = _MutantLoader(fullname, str(full_path), code, self.state)
        spec = importlib.machinery.ModuleSpec(fullname, loader, origin=str(full_path))
        spec.has_location = True
        return spec


def _load_done(out_path: Path, script: str) -> set[str]:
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
        if rec.get("script") == script and rec.get("verdict") in ("killed", "survived"):
            done.add(rec["key"])
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--targets", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--child-timeout", type=int, default=5)
    ap.add_argument("--max-children", type=int, default=2)
    ap.add_argument("--max-checks", type=int, default=25, help="0 = run child to close()")
    ap.add_argument("--rearm-every", type=int, default=25, help="re-arm unkilled every N parent checks (0 = section only)")
    ap.add_argument("--max-forks", type=int, default=12, help="max forks per mutant in windowed mode")
    ap.add_argument("--arm-map", default=None, help="JSON mapping key -> [R.section names] to arm only inside matching sections")
    ap.add_argument("--arm-strict", action="store_true", help="leave targets absent/empty in --arm-map disarmed")
    ap.add_argument("--skip-section-substr", action="append", default=[], help="disarm all targets inside sections containing substring")
    ap.add_argument("--stop-after-sections", type=int, default=0, help="exit silent in child after N R.section transitions (0 = disabled)")
    ap.add_argument("--progress", default=None)
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    script_rel = args.script
    script_path = repo / script_rel
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    all_targets = json.loads(Path(args.targets).read_text(encoding="utf-8"))
    done = _load_done(out_path, script_rel)
    targets = [t for t in all_targets if t["key"] not in done and t["kind"] != "CONST"]
    if not targets:
        print(f"RESULT script={script_rel} targets=0 skipped_done={len(done)}", flush=True)
        return 0

    os.chdir(repo)
    for p in (str(repo), str(repo / "tests" / "hastub"), str(repo / "tests")):
        if p not in sys.path:
            sys.path.insert(0, p)

    import mutation_table as m

    res_fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    state = _RuntimeState(
        res_fd=res_fd,
        script=script_rel,
        targets=targets,
        max_children=args.max_children,
        child_timeout=args.child_timeout,
        max_checks=args.max_checks,
        rearm_every=args.rearm_every,
        max_forks=args.max_forks,
    )
    state.mt_mod = m
    if args.progress:
        state.progress_path = Path(args.progress)
    state.arm_strict = bool(args.arm_strict)
    state.skip_section_substr = tuple(args.skip_section_substr or ())
    state.stop_after_sections = int(args.stop_after_sections)
    if args.arm_map:
        raw_am = json.loads(Path(args.arm_map).read_text(encoding="utf-8"))
        for mid, t in enumerate(targets):
            secs = raw_am.get(t["key"])
            if secs:
                state.arm_names[mid] = set(secs)
                state.armed[mid] = False
            elif state.arm_strict:
                state.armed[mid] = False

    builtins._HPO_MCHECK = state.maybe_fork  # type: ignore[attr-defined]

    by_file: dict[str, list[tuple[int, dict]]] = {}
    for mid, t in enumerate(targets):
        by_file.setdefault(t["file"], []).append((mid, t))

    finder = _MutantFinder(repo, by_file, m, state)
    # Remove any pre-imported heatpump_optimizer modules so finder intercepts every module.
    for _mk in list(sys.modules):
        if _mk == "heatpump_optimizer" or _mk.startswith(("heatpump_optimizer.", "custom_components.heatpump_optimizer")):
            del sys.modules[_mk]
    sys.meta_path.insert(0, finder)

    import harness

    orig_check = harness.Results.check
    orig_section = harness.Results.section
    orig_close = harness.Results.close

    def _hooked_section(self, name: str) -> None:
        if state.active >= 0:
            state.child_sections += 1
            if state.stop_after_sections > 0 and state.child_sections >= state.stop_after_sections:
                state._exit_child_silent()
            if state.max_checks > 0 and state.child_checks >= state.max_checks:
                state._exit_child_silent()
            return
        state.parent_sections += 1
        state.current_section = str(name)
        state.rearm_unsolved(on_section=True)
        state.maybe_progress(force=False)
        if not state.quiet_parent:
            orig_section(self, name)

    def _hooked_check(self, name: str, condition: bool, detail: str = "") -> bool:
        self.checks += 1
        ok = bool(condition)
        if not ok:
            self.failures += 1
            if state.active >= 0:
                state.finish_child("killed", "check_fail", str(name), str(detail))
            else:
                state.parent_fail_names.append(str(name))
                orig_check(self, name, condition, detail)
                self.checks -= 1
                self.failures -= 1
        else:
            if state.active >= 0:
                state.child_checks += 1
                if state.max_checks > 0 and state.child_checks >= state.max_checks:
                    state._exit_child_silent()
            else:
                state.parent_checks += 1
                if state.rearm_every > 0 and state.parent_checks % state.rearm_every == 0:
                    state.rearm_unsolved()
                state.maybe_progress(force=False)
                if not state.quiet_parent:
                    orig_check(self, name, condition, detail)
                    self.checks -= 1
        return ok

    def _hooked_close(self, label: str) -> int:
        if state.active >= 0:
            if self.failures:
                state.finish_child("killed", "close_fail", f"{self.failures} of {self.checks} {label} FAILED", "")
            else:
                if state.max_checks == 0 and state.max_forks == 1:
                    state.finish_child("survived", "close_ok", "", "")
                else:
                    state._exit_child_silent()
        return orig_close(self, label)

    harness.Results.section = _hooked_section
    harness.Results.check = _hooked_check
    harness.Results.close = _hooked_close

    def _hooked_exit(code=0):
        if state.active >= 0:
            if code in (0, None):
                if state.max_checks == 0 and state.max_forks == 1:
                    state.finish_child("survived", "sys_exit_0", "", "")
                else:
                    state._exit_child_silent()
            else:
                out_s = state.child_out.getvalue() if state.child_out else ""
                err_s = state.child_err.getvalue() if state.child_err else ""
                rc_num = code if isinstance(code, int) else 1
                sr = m.ScriptRun(rc=rc_num, failed=0, seconds=0.0, stdout=out_s, stderr=err_s, timed_out=False)
                fc = m.failing_count(sr)
                if fc > 0:
                    state.finish_child("killed", "sys_exit_fail", f"rc={rc_num} failed={fc}", out_s[-200:])
                else:
                    state.finish_child("inconclusive", "sys_exit_no_fail_form", f"rc={rc_num}", (str(code) + " " + err_s)[-200:])
        state.orig_sys_exit(code)

    sys.exit = _hooked_exit

    orig_argv = sys.argv[:]
    sys.argv = [str(script_path)]
    state.ready = True
    parent_rc = 0
    t0 = time.monotonic()
    print(
        f"FORK_SCHEMA START script={script_rel} targets={len(targets)} files={len(by_file)} "
        f"max_children={args.max_children} child_timeout={args.child_timeout} "
        f"max_checks={args.max_checks} rearm_every={args.rearm_every} max_forks={args.max_forks}",
        flush=True,
    )
    try:
        runpy.run_path(str(script_path), run_name="__main__")
    except SystemExit as exc:
        if state.active >= 0:
            _hooked_exit(exc.code)
        parent_rc = 0 if exc.code in (0, None) else (exc.code if isinstance(exc.code, int) else 1)
    except BaseException as exc:
        if state.active >= 0:
            tb = traceback.format_exc()
            state.finish_child(
                "killed",
                "exception",
                f"{type(exc).__name__}: {str(exc)[:180]}",
                tb[-240:],
            )
        parent_rc = 1
        traceback.print_exc()
    finally:
        sys.argv = orig_argv
        sys.exit = state.orig_sys_exit
        if state.active < 0:
            harness.Results.section = orig_section
            harness.Results.check = orig_check
            harness.Results.close = orig_close

    while state.active_pids:
        state.reap_finished(block_one=False)
        if state.active_pids:
            time.sleep(0.02)

    killed_bytes = bytes(state.killed_map[: state.n])
    unmatched_set = set(finder.unmatched)
    killed_n = sum(killed_bytes)
    untriggered_n = deferred_n = unmatched_n = unkilled_n = 0
    for mid, t in enumerate(targets):
        if killed_bytes[mid] == 1:
            continue
        if mid in unmatched_set:
            unmatched_n += 1
            state.write_rec({
                "key": t["key"],
                "file": t["file"],
                "line": t["line"],
                "kind": t["kind"],
                "anchor": t["anchor"],
                "script": script_rel,
                "verdict": "schema_unmatched",
                "reason": "ast_node_not_matched",
                "method": "fork_window" if args.max_checks > 0 else "fork_schema",
            })
        elif mid in state.deferred_import:
            deferred_n += 1
            state.write_rec({
                "key": t["key"],
                "file": t["file"],
                "line": t["line"],
                "kind": t["kind"],
                "anchor": t["anchor"],
                "script": script_rel,
                "verdict": "deferred_import",
                "reason": "hit_during_import",
                "method": "fork_window" if args.max_checks > 0 else "fork_schema",
            })
        elif not state.triggered[mid]:
            if mid in state.arm_names or state.arm_strict:
                unkilled_n += 1
                state.write_rec({
                    "key": t["key"],
                    "file": t["file"],
                    "line": t["line"],
                    "kind": t["kind"],
                    "anchor": t["anchor"],
                    "script": script_rel,
                    "verdict": "needs_full_run",
                    "reason": "arm_map_not_triggered",
                    "method": "fork_window",
                })
            else:
                untriggered_n += 1
                state.write_rec({
                    "key": t["key"],
                    "file": t["file"],
                    "line": t["line"],
                    "kind": t["kind"],
                    "anchor": t["anchor"],
                    "script": script_rel,
                    "verdict": "untriggered",
                    "reason": "not_reached_by_script",
                    "method": "fork_window" if args.max_checks > 0 else "fork_schema",
                })
        else:
            unkilled_n += 1
            if args.max_checks > 0 or args.max_forks > 1:
                state.write_rec({
                    "key": t["key"],
                    "file": t["file"],
                    "line": t["line"],
                    "kind": t["kind"],
                    "anchor": t["anchor"],
                    "script": script_rel,
                    "verdict": "needs_full_run",
                    "reason": f"window_miss_after_{state.fork_counts[mid]}_forks",
                    "method": "fork_window",
                })

    os.close(res_fd)
    elapsed = time.monotonic() - t0
    state.maybe_progress(force=True)
    state.killed_map.close()
    print(
        f"RESULT script={script_rel} parent_rc={parent_rc} parent_fails={len(state.parent_fail_names)} "
        f"targets={len(targets)} killed={killed_n} unkilled={unkilled_n} "
        f"untriggered={untriggered_n} deferred_import={deferred_n} unmatched={unmatched_n} "
        f"total_forks={state.total_forks} elapsed_s={elapsed:.2f}",
        flush=True,
    )
    if parent_rc != 0 or state.parent_fail_names:
        print(f"PARENT_FAILED fails={state.parent_fail_names[:10]}", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
