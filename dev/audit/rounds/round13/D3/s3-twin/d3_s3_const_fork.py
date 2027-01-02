#!/usr/bin/env python3
"""D3-s3 fork-at-first-read mutant-schema screener for CONST sites.

Leaves production files untouched on disk. For each target module-level CONST
(`VAR = old_lit` -> `VAR = new_lit`), intercepts runtime `Load` references to
`VAR` inside functions (both in the defining module and in any in-package module
that imports `VAR` by name, including `from .mod import VAR as ALIAS`), and
also rebinds `VAR` in `sys.modules` inside the forked child.

Any CONST site that is untriggered, affects import-time derived constants or
default arguments, times out, or misses its window must be confirmed via
literal-file subprocess execution.

Metric: count of CONST target mutants killed/unkilled/untriggered per driver script (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_const_fork.py --repo <base-wt> --script tests/guard_pins.py --targets <targets.json> --out <results.jsonl>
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


def _parse_const_site(t: dict) -> tuple[str, str, object, object] | None:
    """Return (mod_stem, var_name, old_val, new_val) or None if unparsable."""
    try:
        old_mod = ast.parse(t["old"].strip())
        new_mod = ast.parse(t["new"].strip())
        if len(old_mod.body) != 1 or len(new_mod.body) != 1:
            return None
        os_, ns_ = old_mod.body[0], new_mod.body[0]
        if not (isinstance(os_, ast.Assign) and isinstance(ns_, ast.Assign)):
            return None
        if len(os_.targets) != 1 or not isinstance(os_.targets[0], ast.Name):
            return None
        var_name = os_.targets[0].id
        old_val = ast.literal_eval(os_.value)
        new_val = ast.literal_eval(ns_.value)
        if not isinstance(old_val, (int, float, bool, str, bytes, type(None))):
            return None
        if not isinstance(new_val, (int, float, bool, str, bytes, type(None))):
            return None
        stem = Path(t["file"]).stem
        return stem, var_name, old_val, new_val
    except Exception:
        return None


def _close_inherited_pipes(keep_fd: int) -> None:
    try:
        for name in os.listdir("/proc/self/fd"):
            fd = int(name)
            if fd <= 2 or fd == keep_fd:
                continue
            try:
                tgt = os.readlink(f"/proc/self/fd/{fd}")
            except OSError:
                continue
            if tgt.startswith("pipe:"):
                try:
                    os.close(fd)
                except OSError:
                    pass
    except OSError:
        pass


class _ConstState:
    def __init__(
        self,
        *,
        res_fd: int,
        script: str,
        targets: list[dict],
        meta: list[tuple[str, str, object, object]],
        max_children: int,
        child_timeout: int,
        max_checks: int,
        rearm_every: int,
        max_forks: int,
    ) -> None:
        self.res_fd = res_fd
        self.script = script
        self.targets = targets
        self.meta = meta  # (def_stem, var_name, old_val, new_val)
        n = len(targets)
        self.n = n
        self.armed = [True] * n
        self.triggered = [False] * n
        self.fork_counts = [0] * n
        self.killed_map = mmap.mmap(-1, max(1, n), access=mmap.ACCESS_WRITE)
        self.active = -1
        self.max_children = max_children
        self.child_timeout = child_timeout
        self.max_checks = max_checks
        self.rearm_every = rearm_every
        self.max_forks = max_forks
        self.import_depth = 0
        self.ready = False
        self.active_pids: dict[int, tuple[int, float]] = {}
        self.child_tmp: str | None = None
        self.child_start = 0.0
        self.child_checks = 0
        self.child_out: io.StringIO | None = None
        self.child_err: io.StringIO | None = None
        self.child_recorded = False
        self.parent_checks = 0
        self.parent_sections = 0
        self.current_section = ""
        self.arm_names: dict[int, set[str]] = {}
        self.arm_strict = False
        self.skip_section_substr: tuple[str, ...] = ()
        self.stop_after_sections = 0
        self.child_sections = 0
        self.parent_fail_names: list[str] = []
        self.total_forks = 0
        self.last_progress = time.monotonic()
        self.start_t = time.monotonic()
        self.orig_sys_exit = sys.exit
        self.progress_path: Path | None = None
        # Track (mod_name, alias_name) -> mid for sys.modules rebind inside child
        self.rebind_map: list[list[tuple[str, str]]] = [[] for _ in range(n)]

    def write_rec(self, rec: dict) -> None:
        line = (json.dumps(rec, separators=(",", ":")) + "\n").encode("utf-8")
        if len(line) > 3900:
            for k in ("fail_name", "detail"):
                if k in rec and isinstance(rec[k], str) and len(rec[k]) > 300:
                    rec[k] = rec[k][:300]
            line = (json.dumps(rec, separators=(",", ":")) + "\n").encode("utf-8")
        os.write(self.res_fd, line)

    def killed_total(self) -> int:
        return bytes(self.killed_map[: self.n]).count(1)

    def maybe_progress(self, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self.last_progress < 20.0:
            return
        self.last_progress = now
        msg = (
            f"CONST_PROGRESS script={self.script} t={now - self.start_t:.1f}s "
            f"checks={self.parent_checks} sec={self.parent_sections} "
            f"trig={sum(self.triggered)}/{self.n} killed={self.killed_total()}/{self.n} "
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

    def reap_finished(self) -> None:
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
        for pid in list(self.active_pids):
            try:
                got, _ = os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                self.active_pids.pop(pid, None)
                continue
            if got == pid:
                self.active_pids.pop(pid, None)

    def _rebind_in_child(self, mid: int) -> None:
        def_stem, var_name, old_val, new_val = self.meta[mid]
        for mname, mod in list(sys.modules.items()):
            if mod is None:
                continue
            if not (mname == "heatpump_optimizer" or mname.startswith(("heatpump_optimizer.", "custom_components.heatpump_optimizer."))):
                continue
            if mname.endswith("." + def_stem) and hasattr(mod, var_name):
                try:
                    setattr(mod, var_name, new_val)
                except Exception:
                    pass
        for mname, alias in self.rebind_map[mid]:
            mod = sys.modules.get(mname)
            if mod is not None and hasattr(mod, alias):
                try:
                    cur = getattr(mod, alias)
                    if type(cur) is type(old_val) and cur == old_val:
                        setattr(mod, alias, new_val)
                except Exception:
                    pass

    def maybe_fork(self, mid: int) -> bool:
        if self.active >= 0:
            return self.active == mid
        if not self.armed[mid]:
            return False
        if self.killed_map[mid] == 1:
            self.armed[mid] = False
            return False
        if not self.ready or self.import_depth > 0:
            return False
        if threading.current_thread() is not threading.main_thread():
            return False
        self.armed[mid] = False
        self.triggered[mid] = True
        self.fork_counts[mid] += 1
        self.total_forks += 1
        self.reap_finished()
        while len(self.active_pids) >= self.max_children:
            self.reap_finished()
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
            _close_inherited_pipes(self.res_fd)
            _reset_worker_state_in_child()
            self.child_start = time.monotonic()
            self.child_checks = 0
            self.child_sections = 0
            self.child_recorded = False
            self.child_tmp = tempfile.mkdtemp(prefix=f"hpo-cf-{mid}-")
            tempfile.tempdir = self.child_tmp
            os.environ["TMPDIR"] = self.child_tmp
            self.child_out = io.StringIO()
            self.child_err = io.StringIO()
            sys.stdout = self.child_out
            sys.stderr = self.child_err
            self._rebind_in_child(mid)
            if self.child_timeout > 0:
                def _on_alarm(_sig, _frame):
                    self._exit_child_silent()
                signal.signal(signal.SIGALRM, _on_alarm)
                signal.alarm(self.child_timeout)
            return True
        if _parent_loop is not None:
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
                    break
                time.sleep(0.005)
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
            "method": "const_fork_window",
        }
        try:
            self.write_rec(rec)
        finally:
            _cleanup_child_worker()
            if self.child_tmp:
                shutil.rmtree(self.child_tmp, ignore_errors=True)
            os._exit(0)


class _ConstTransformer(ast.NodeTransformer):
    """Wrap Load references to target CONST names inside functions."""

    def __init__(self, name_to_info: dict[str, tuple[int, object]], in_func: bool = False) -> None:
        self.name_to_info = name_to_info  # local_name -> (mid, new_val)
        self.in_func = in_func
        self.shadowed: set[str] = set()

    def _visit_func(self, node):
        # Collect locals assigned or passed as args in this function so we don't shadow a local variable.
        local_assigned: set[str] = set()
        for a in (
            list(node.args.posonlyargs)
            + list(node.args.args)
            + list(node.args.kwonlyargs)
            + ([node.args.vararg] if node.args.vararg else [])
            + ([node.args.kwarg] if node.args.kwarg else [])
        ):
            local_assigned.add(a.arg)
        for sub in ast.walk(node):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                local_assigned.add(sub.id)
        # Skip instrumenting default expressions/annotations (evaluated at import time).
        old_in = self.in_func
        old_sh = self.shadowed
        self.in_func = True
        self.shadowed = old_sh | local_assigned
        new_body = [self.visit(stmt) for stmt in node.body]
        node.body = new_body
        self.in_func = old_in
        self.shadowed = old_sh
        return node

    def visit_FunctionDef(self, node):
        return self._visit_func(node)

    def visit_AsyncFunctionDef(self, node):
        return self._visit_func(node)

    def visit_Name(self, node: ast.Name):
        if self.in_func and isinstance(node.ctx, ast.Load):
            info = self.name_to_info.get(node.id)
            if info is not None and node.id not in self.shadowed:
                mid, new_val = info
                call = ast.Call(
                    func=ast.Name(id="_HPO_CCHECK", ctx=ast.Load()),
                    args=[ast.Constant(value=mid)],
                    keywords=[],
                )
                return ast.copy_location(
                    ast.IfExp(test=call, body=ast.Constant(value=new_val), orelse=node),
                    node,
                )
        return node


class _ConstLoader(importlib.abc.SourceLoader):
    def __init__(self, fullname: str, path: str, code_obj, state: _ConstState) -> None:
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


class _ConstFinder(importlib.abc.MetaPathFinder):
    def __init__(self, repo: Path, by_def: dict[tuple[str, str], tuple[int, object]], state: _ConstState) -> None:
        self.repo = repo
        self.by_def = by_def  # (def_stem, var_name) -> (mid, new_val)
        self.state = state
        self._cache: dict[str, object] = {}

    def find_spec(self, fullname: str, path, target=None):
        if fullname.startswith("custom_components.heatpump_optimizer."):
            mod_rel = fullname.replace(".", "/") + ".py"
        elif fullname.startswith("heatpump_optimizer."):
            mod_rel = "custom_components/" + fullname.replace(".", "/") + ".py"
        else:
            return None
        full_path = self.repo / mod_rel
        if not full_path.is_file():
            return None
        if mod_rel not in self._cache:
            src = full_path.read_text(encoding="utf-8")
            tree = ast.parse(src, str(full_path))
            stem = full_path.stem
            name_to_info: dict[str, tuple[int, object]] = {}
            for (d_stem, vname), info in self.by_def.items():
                if d_stem == stem:
                    name_to_info[vname] = info
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module:
                    imp_stem = node.module.split(".")[-1]
                    for al in node.names:
                        info = self.by_def.get((imp_stem, al.name))
                        if info is not None:
                            local = al.asname or al.name
                            name_to_info[local] = info
                            self.state.rebind_map[info[0]].append((fullname, local))
            if name_to_info:
                tr = _ConstTransformer(name_to_info)
                tree = tr.visit(tree)
                ast.fix_missing_locations(tree)
            self._cache[mod_rel] = compile(tree, str(full_path), "exec")
        loader = _ConstLoader(fullname, str(full_path), self._cache[mod_rel], self.state)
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
    ap.add_argument("--child-timeout", type=int, default=6)
    ap.add_argument("--max-children", type=int, default=3)
    ap.add_argument("--max-checks", type=int, default=40)
    ap.add_argument("--rearm-every", type=int, default=0)
    ap.add_argument("--max-forks", type=int, default=4)
    ap.add_argument("--arm-map", default=None)
    ap.add_argument("--arm-strict", action="store_true")
    ap.add_argument("--skip-section-substr", action="append", default=[])
    ap.add_argument("--stop-after-sections", type=int, default=0)
    ap.add_argument("--progress", default=None)
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    script_rel = args.script
    script_path = repo / script_rel
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    raw_targets = json.loads(Path(args.targets).read_text(encoding="utf-8"))
    done = _load_done(out_path, script_rel)
    targets = []
    meta = []
    by_def: dict[tuple[str, str], tuple[int, object]] = {}
    for t in raw_targets:
        if t["kind"] != "CONST" or t["key"] in done:
            continue
        parsed = _parse_const_site(t)
        if parsed is None:
            continue
        mid = len(targets)
        targets.append(t)
        meta.append(parsed)
        by_def[(parsed[0], parsed[1])] = (mid, parsed[3])

    if not targets:
        print(f"RESULT script={script_rel} const_targets=0 skipped_done={len(done)}", flush=True)
        return 0

    os.chdir(repo)
    for p in (str(repo), str(repo / "tests" / "hastub"), str(repo / "tests")):
        if p not in sys.path:
            sys.path.insert(0, p)

    import mutation_table as m

    res_fd = os.open(str(out_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    state = _ConstState(
        res_fd=res_fd,
        script=script_rel,
        targets=targets,
        meta=meta,
        max_children=args.max_children,
        child_timeout=args.child_timeout,
        max_checks=args.max_checks,
        rearm_every=args.rearm_every,
        max_forks=args.max_forks,
    )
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

    builtins._HPO_CCHECK = state.maybe_fork  # type: ignore[attr-defined]

    for _mk in list(sys.modules):
        if _mk == "heatpump_optimizer" or _mk.startswith(("heatpump_optimizer.", "custom_components.heatpump_optimizer")):
            del sys.modules[_mk]
    sys.meta_path.insert(0, _ConstFinder(repo, by_def, state))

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
        return ok

    def _hooked_close(self, label: str) -> int:
        if state.active >= 0:
            if self.failures:
                state.finish_child("killed", "close_fail", f"{self.failures} of {self.checks} {label} FAILED", "")
            state._exit_child_silent()
        return orig_close(self, label)

    harness.Results.section = _hooked_section
    harness.Results.check = _hooked_check
    harness.Results.close = _hooked_close

    def _hooked_exit(code=0):
        if state.active >= 0:
            if code in (0, None):
                state._exit_child_silent()
            else:
                out_s = state.child_out.getvalue() if state.child_out else ""
                err_s = state.child_err.getvalue() if state.child_err else ""
                rc_num = code if isinstance(code, int) else 1
                sr = m.ScriptRun(rc=rc_num, failed=0, seconds=0.0, stdout=out_s, stderr=err_s, timed_out=False)
                if m.failing_count(sr) > 0:
                    state.finish_child("killed", "sys_exit_fail", f"rc={rc_num}", out_s[-200:])
                state._exit_child_silent()
        state.orig_sys_exit(code)

    sys.exit = _hooked_exit

    orig_argv = sys.argv[:]
    sys.argv = [str(script_path)]
    state.ready = True
    parent_rc = 0
    t0 = time.monotonic()
    print(f"CONST_FORK START script={script_rel} targets={len(targets)} max_children={args.max_children} child_timeout={args.child_timeout}", flush=True)
    try:
        runpy.run_path(str(script_path), run_name="__main__")
    except SystemExit as exc:
        if state.active >= 0:
            _hooked_exit(exc.code)
        parent_rc = 0 if exc.code in (0, None) else (exc.code if isinstance(exc.code, int) else 1)
    except BaseException as exc:
        if state.active >= 0:
            state.finish_child("killed", "exception", f"{type(exc).__name__}: {str(exc)[:180]}", traceback.format_exc()[-240:])
        parent_rc = 1
        traceback.print_exc()
    finally:
        if state.active >= 0:
            state._exit_child_silent()
        sys.argv = orig_argv
        sys.exit = state.orig_sys_exit
        harness.Results.section = orig_section
        harness.Results.check = orig_check
        harness.Results.close = orig_close

    while state.active_pids:
        state.reap_finished()
        if state.active_pids:
            time.sleep(0.02)

    kbytes = state.killed_map[: state.n]
    for mid, t in enumerate(state.targets):
        if kbytes[mid] == 1:
            continue
        if state.triggered[mid]:
            verdict = "needs_full_run"
            reason = f"forks={state.fork_counts[mid]} max_checks={state.max_checks}"
        elif mid in state.arm_names or state.arm_strict:
            verdict = "needs_full_run"
            reason = "arm_map_not_triggered"
        else:
            verdict = "untriggered"
            reason = "not_read_in_function"
        state.write_rec({
            "key": t["key"],
            "file": t["file"],
            "line": t["line"],
            "kind": t["kind"],
            "anchor": t["anchor"],
            "script": state.script,
            "verdict": verdict,
            "reason": reason,
            "fail_name": "",
            "detail": "",
            "elapsed_s": 0.0,
            "forks_used": state.fork_counts[mid],
            "method": "const_fork_window",
        })

    killed_n = state.killed_total()
    os.close(res_fd)
    elapsed = time.monotonic() - t0
    state.maybe_progress(force=True)
    state.killed_map.close()
    print(
        f"RESULT script={script_rel} parent_rc={parent_rc} parent_fails={len(state.parent_fail_names)} "
        f"const_targets={len(targets)} killed={killed_n} unkilled={len(targets) - killed_n} "
        f"total_forks={state.total_forks} elapsed_s={elapsed:.2f}",
        flush=True,
    )
    return 0 if (parent_rc == 0 and not state.parent_fail_names) else 2


if __name__ == "__main__":
    raise SystemExit(main())
