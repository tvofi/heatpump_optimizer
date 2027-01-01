#!/usr/bin/env python3
# Metric: First-killer mutation verdict per D3-s1 site using os.fork() isolation and in-memory single-line patching
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_s1_fork_runner.py --mode guard_pins --sites <sites.json> --index <idx.json> --out <results.jsonl>
# Expected: Every recorded killed_by site returns KILLED or is flagged STALE_PIN (SURVIVED) for full closure escalation
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --null-control (converts each mutant line to a comment-only edit; expected killed_count=0)
from __future__ import annotations

import argparse
import ast
import builtins
import importlib.abc
import importlib.machinery
import io
import json
import os
import resource
import shutil
import signal
import sys
import time
import traceback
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

sys.dont_write_bytecode = True

ROOT = Path.cwd().resolve()
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "custom_components"))

# Pre-import heavy read-only libs BEFORE any fork so children share pages via COW.
import numpy as np  # noqa: E402,F401
try:
    import scipy.optimize  # noqa: E402,F401
except Exception:
    pass


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


class _SingleLineLoader(importlib.abc.Loader):
    """Wraps a real SourceFileLoader to apply one verified line patch in memory."""

    def __init__(self, real_loader, target_path: str, line_no: int, old: str, new: str):
        self._real = real_loader
        self._target = target_path
        self._line_no = line_no
        self._old = old
        self._new = new

    def create_module(self, spec):
        return self._real.create_module(spec) if hasattr(self._real, "create_module") else None

    def exec_module(self, module):
        orig = Path(self._target).read_text(encoding="utf-8")
        lines = orig.splitlines(keepends=True)
        idx = self._line_no - 1
        if idx < 0 or idx >= len(lines):
            raise RuntimeError(f"patch line out of range: {self._target}:{self._line_no} (len={len(lines)})")
        cur = lines[idx]
        nl = "\n" if cur.endswith("\n") else ""
        body = cur[:-1] if nl else cur
        if body != self._old:
            raise RuntimeError(f"patch mismatch at {self._target}:{self._line_no}: got={body!r} exp={self._old!r}")
        lines[idx] = self._new + nl
        mutated = "".join(lines)
        code = compile(mutated, self._target, "exec")
        exec(code, module.__dict__)


class _PatchFinder(importlib.abc.MetaPathFinder):
    def __init__(self, target_realpath: str, line_no: int, old: str, new: str):
        self._target = os.path.realpath(target_realpath)
        self._line_no = line_no
        self._old = old
        self._new = new
        self.applied = False

    def find_spec(self, fullname, path, target=None):
        spec = importlib.machinery.PathFinder.find_spec(fullname, path, target)
        if spec is None or not spec.origin:
            return None
        try:
            origin = os.path.realpath(spec.origin)
        except OSError:
            return None
        if origin == self._target:
            self.applied = True
            spec.loader = _SingleLineLoader(spec.loader, origin, self._line_no, self._old, self._new)
            return spec
        return None


def _install_audit_read_flag(target_realpath: str) -> list[bool]:
    flag = [False]
    target = os.path.realpath(target_realpath)
    _ENTRY = ("_find_and_load", "_exec", "_load")

    def _importing() -> bool:
        try:
            f = sys._getframe(2)
        except ValueError:
            return True
        while f is not None:
            c = f.f_code
            if c.co_name in _ENTRY and c.co_filename.startswith("<frozen importlib"):
                return True
            f = f.f_back
        return False

    def _hook(event, args):
        if event == "open":
            p, mode = args[0], args[1]
            if isinstance(p, bytes):
                p = os.fsdecode(p)
            if isinstance(p, str) and (mode is None or "r" in str(mode)):
                try:
                    if os.path.realpath(p) == target and not _importing():
                        flag[0] = True
                except OSError:
                    pass

    sys.addaudithook(_hook)
    return flag


def _build_hit_map(index_data: dict) -> tuple[dict[tuple[str, int], list[dict]], set[tuple[str, int]]]:
    hit_map: dict[tuple[str, int], list[dict]] = {}
    for u in index_data["units"]:
        if not u.get("passed"):
            continue
        for rel, lines in u.get("hits", {}).items():
            for ln in lines:
                hit_map.setdefault((rel, int(ln)), []).append(u)
    for k in hit_map:
        hit_map[k].sort(key=lambda u: (float(u.get("elapsed_s", 0.0)), int(u.get("idx", 0))))
    hdr_hits: set[tuple[str, int]] = set()
    for rel, lines in index_data.get("header_hits", {}).items():
        for ln in lines:
            hdr_hits.add((rel, int(ln)))
    return hit_map, hdr_hits


def _transitive_needs(span_ids: list[str], needs_map: dict[str, list[str]]) -> list[str]:
    out = set(span_ids)
    stack = list(span_ids)
    while stack:
        cur = stack.pop()
        for n in needs_map.get(cur, ()):
            if n not in out:
                out.add(n)
                stack.append(n)
    return sorted(out)


def _find_results(ns: dict):
    from harness import Results  # noqa: PLC0415

    for v in ns.values():
        if isinstance(v, Results):
            return v
    return None


def _run_guard_pins_child(site: dict, index_data: dict, compiled_gp: dict, hit_map, hdr_hits, fallback_all: bool) -> dict:
    rel = site["file"]
    ln = int(site["line"])
    target_path = str((ROOT / rel).resolve())
    finder = _PatchFinder(target_path, ln, site["old"], site["new"])
    sys.meta_path.insert(0, finder)
    read_flag = _install_audit_read_flag(target_path)

    mod = types.ModuleType("guard_pins_mut")
    mod.__file__ = compiled_gp["path"]
    mod.__builtins__ = builtins
    sys.modules[mod.__name__] = mod
    ns = mod.__dict__
    try:
        with redirect_stdout(io.StringIO()):
            exec(compiled_gp["mod_code"], ns)
            exec(compiled_gp["init_code"], ns)
    except BaseException as exc:
        return {
            "verdict": "KILLED",
            "unit": "module_import",
            "detail": f"{type(exc).__name__}: {exc}"[:300],
            "patch_applied": finder.applied,
            "saw_text_read": read_flag[0],
        }

    if not finder.applied:
        return {
            "verdict": "ERROR",
            "unit": None,
            "detail": "patch_not_applied",
            "patch_applied": False,
            "saw_text_read": read_flag[0],
        }

    R = ns["R"]
    passing_units = [u for u in index_data["units"] if u.get("passed")]
    by_elapsed = sorted(passing_units, key=lambda u: (float(u.get("elapsed_s", 0.0)), int(u.get("idx", 0))))
    hits = hit_map.get((rel, ln), [])
    in_hdr = (rel, ln) in hdr_hits

    if hits and not in_hdr:
        ordered = list(hits)
        if fallback_all:
            seen = {u["id"] for u in ordered}
            ordered.extend(u for u in by_elapsed if u["id"] not in seen)
    else:
        ordered = list(by_elapsed) if fallback_all or in_hdr else list(hits)

    # First pass: run only the hitting units (or all if in_hdr/fallback_all).
    tried = 0
    for u in ordered:
        tried += 1
        code = compiled_gp["unit_codes"][u["idx"]]
        f0 = R.failures
        err = None
        try:
            with redirect_stdout(io.StringIO()):
                exec(code, ns)
        except BaseException as exc:
            err = f"{type(exc).__name__}: {exc}"[:300]
        df = R.failures - f0
        if err is not None or df > 0:
            return {
                "verdict": "KILLED",
                "unit": u["id"],
                "detail": err or f"failures_delta={df}",
                "tried": tried,
                "patch_applied": finder.applied,
                "saw_text_read": read_flag[0],
            }

    return {
        "verdict": "SURVIVED",
        "unit": None,
        "detail": f"tried={tried} of {len(passing_units)}",
        "tried": tried,
        "full_sweep": (tried == len(passing_units)),
        "patch_applied": finder.applied,
        "saw_text_read": read_flag[0],
    }


def _resolve_name(nm: str, u_idx: int, ns: dict, assign_codes: dict, depth: int = 0, seen: set[str] | None = None) -> bool:
    import re as _re  # noqa: PLC0415
    if nm in ns:
        return True
    if depth > 4:
        return False
    seen = set() if seen is None else seen
    if nm in seen:
        return False
    seen.add(nm)
    cands = [c for s_i, c in assign_codes.get(nm, ()) if s_i < u_idx]
    if not cands:
        return False
    code = cands[-1]
    for _ in range(6):
        try:
            with redirect_stdout(io.StringIO()):
                exec(code, ns)
            return nm in ns
        except NameError as exc:
            m = _re.search(r"name '([^']+)' is not defined", str(exc))
            if not m or not _resolve_name(m.group(1), u_idx, ns, assign_codes, depth + 1, seen):
                return False
        except Exception:
            return False
    return False


_ACTIVE_GPID: list[int | None] = [None]


def _run_sections_child(
    site: dict | None,
    index_data: dict,
    compiled_sec: dict,
    hit_map,
    hdr_hits,
    subset_override: list[str] | None = None,
    run_all: bool = False,
    opt_cfg: dict | None = None,
) -> dict:
    finder = None
    read_flag = [False]
    if site is not None:
        rel = site["file"]
        ln = int(site["line"])
        target_path = str((ROOT / rel).resolve())
        finder = _PatchFinder(target_path, ln, site["old"], site["new"])
        sys.meta_path.insert(0, finder)
        read_flag = _install_audit_read_flag(target_path)

    module = types.ModuleType("__main__")
    module.__file__ = compiled_sec["path"]
    module.__builtins__ = builtins
    sys.modules["__main__"] = module
    sys.argv[0] = compiled_sec["path"]
    ns = module.__dict__

    try:
        with redirect_stdout(io.StringIO()):
            exec(compiled_sec["header_code"], ns)
    except BaseException as exc:
        return {
            "verdict": "KILLED",
            "unit": "header",
            "detail": f"{type(exc).__name__}: {exc}"[:300],
            "patch_applied": finder.applied if finder else True,
            "saw_text_read": read_flag[0],
        }

    if finder is not None and not finder.applied:
        return {
            "verdict": "ERROR",
            "unit": None,
            "detail": "patch_not_applied",
            "patch_applied": False,
            "saw_text_read": read_flag[0],
        }

    R = _find_results(ns)
    all_units = index_data["units"]
    needs_map = compiled_sec["needs_map"]
    span_idx = compiled_sec["span_idx"]

    if subset_override is not None:
        # Baseline verification of one span under pure_defs mode (when subset_override has len 1 and prefix "::defs::")
        if len(subset_override) == 1 and subset_override[0].startswith("::defs::"):
            sid = subset_override[0][len("::defs::"):]
            u_idx = span_idx[sid]
            def_codes = compiled_sec["def_codes"]
            assign_codes = compiled_sec["assign_codes"]
            with redirect_stdout(io.StringIO()):
                for j in range(u_idx):
                    for dc in def_codes[j]:
                        try:
                            exec(dc, ns)
                        except Exception:
                            pass
            err = None
            import re as _re  # noqa: PLC0415
            for _attempt in range(8):
                f0 = R.failures if R is not None else 0
                err = None
                try:
                    with redirect_stdout(io.StringIO()):
                        exec(compiled_sec["span_codes"][u_idx], ns)
                    break
                except NameError as exc:
                    m = _re.search(r"name '([^']+)' is not defined", str(exc))
                    resolved = False
                    if m:
                        nm = m.group(1)
                        resolved = _resolve_name(nm, u_idx, ns, assign_codes)
                    if not resolved:
                        err = f"NameError: {exc}"[:300]
                        break
                except BaseException as exc:
                    err = f"{type(exc).__name__}: {exc}"[:300]
                    break
            df = (R.failures - f0) if R is not None else 0
            if err is not None or df > 0:
                return {"verdict": "KILLED", "unit": sid, "detail": err or f"failures_delta={df}", "full_sweep": False}
            return {"verdict": "SURVIVED", "unit": None, "detail": "defs_baseline_ok", "full_sweep": False}
        plans = [set(subset_override)]
        full_sweep = (len(plans[0]) == len(all_units))
    elif run_all or site is None:
        plans = [{u["id"] for u in all_units}]
        full_sweep = True
    else:
        rel, ln = site["file"], int(site["line"])
        hits = hit_map.get((rel, ln), [])
        in_hdr = (rel, ln) in hdr_hits
        if hits:
            import re as _re  # noqa: PLC0415
            # Ultra-fast pure-defs phase: run hitting spans in ascending elapsed_s order (fastest first!).
            # Prefer fast spans (<=30s) up to 15 hits; if none <=30s, try up to the 3 fastest hits.
            def_codes = compiled_sec["def_codes"]
            assign_codes = compiled_sec["assign_codes"]
            oc = opt_cfg or {}
            skip_set = set(oc.get("skip_spans") or ())
            max_span_s = float(oc.get("max_span_s", 30.0))
            max_hits = int(oc.get("max_hits", 8))
            skip_hits = int(oc.get("skip_hits", 0))
            max_cum_s = float(oc.get("max_cum_s", 30.0))
            avail = [u for u in hits if u["id"] not in skip_set]
            if skip_hits:
                avail = avail[skip_hits:]
            if not avail:
                return {
                    "verdict": "SURVIVED",
                    "unit": None,
                    "detail": f"all_hits_skipped({len(hits)}, in_hdr={in_hdr})",
                    "tried": 0,
                    "full_sweep": False,
                    "patch_applied": finder.applied if finder else True,
                    "saw_text_read": read_flag[0],
                }
            fast_only = [u for u in avail if float(u.get("elapsed_s", 0.0)) <= max_span_s]
            chosen_hits = []
            cum_s = 0.0
            for u in (fast_only[:max_hits] if fast_only else avail[:min(2, max_hits)]):
                es = float(u.get("elapsed_s", 0.0))
                if chosen_hits and cum_s + es > max_cum_s:
                    break
                chosen_hits.append(u)
                cum_s += es
            def _run_one_defs_span(u_dict: dict) -> dict:
                sid_l = u_dict["id"]
                u_i = span_idx[sid_l]
                with redirect_stdout(io.StringIO()):
                    for j in range(u_i):
                        for dc in def_codes[j]:
                            try:
                                exec(dc, ns)
                            except Exception:
                                pass
                err_l = None
                err_type_l = None
                df_l = 0
                for _attempt in range(8):
                    f0_l = R.failures if R is not None else 0
                    err_l = None
                    err_type_l = None
                    try:
                        with redirect_stdout(io.StringIO()):
                            exec(compiled_sec["span_codes"][u_i], ns)
                        df_l = (R.failures - f0_l) if R is not None else 0
                        break
                    except NameError as exc:
                        m_l = _re.search(r"name '([^']+)' is not defined", str(exc))
                        resolved_l = _resolve_name(m_l.group(1), u_i, ns, assign_codes) if m_l else False
                        if not resolved_l:
                            err_type_l = "NameError"
                            err_l = f"NameError: {exc}"[:300]
                            break
                    except SystemExit as exc:
                        rc_l = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
                        if rc_l != 0:
                            err_type_l = "SystemExit"
                            err_l = f"SystemExit({rc_l})"
                        df_l = (R.failures - f0_l) if R is not None else 0
                        break
                    except BaseException as exc:
                        err_type_l = type(exc).__name__
                        err_l = f"{err_type_l}: {exc}"[:300]
                        df_l = (R.failures - f0_l) if R is not None else 0
                        break
                return {
                    "err_type": err_type_l,
                    "err": err_l,
                    "df": df_l,
                    "saw_text_read": read_flag[0],
                }

            tried = 0
            skipped = 0
            for u in chosen_hits:
                sid = u["id"]
                tried += 1
                gr, gw = os.pipe()
                gpid = os.fork()
                if gpid == 0:
                    os.close(gr)
                    try:
                        out_g = _run_one_defs_span(u)
                    except BaseException as exc:
                        out_g = {"err_type": type(exc).__name__, "err": f"{type(exc).__name__}: {exc}"[:300], "df": 0, "saw_text_read": read_flag[0]}
                    try:
                        blob = json.dumps(out_g).encode("utf-8")
                        os.write(gw, blob)
                    finally:
                        os.close(gw)
                        os._exit(0)
                os.close(gw)
                _ACTIVE_GPID[0] = gpid
                chunks_g = []
                try:
                    while True:
                        b_g = os.read(gr, 65536)
                        if not b_g:
                            break
                        chunks_g.append(b_g)
                finally:
                    os.close(gr)
                try:
                    os.waitpid(gpid, 0)
                except ChildProcessError:
                    pass
                finally:
                    _ACTIVE_GPID[0] = None
                raw_g = b"".join(chunks_g).decode("utf-8", "replace").strip()
                if not raw_g:
                    skipped += 1
                    continue
                res_g = json.loads(raw_g)
                if res_g.get("saw_text_read"):
                    read_flag[0] = True
                err_type = res_g.get("err_type")
                err = res_g.get("err")
                df = int(res_g.get("df") or 0)
                if err_type in ("NameError", "UnboundLocalError"):
                    skipped += 1
                    continue
                if err is not None or df > 0:
                    return {
                        "verdict": "KILLED",
                        "unit": sid,
                        "err_type": err_type,
                        "detail": err or f"failures_delta={df}",
                        "tried": tried,
                        "full_sweep": False,
                        "subset": [f"::defs::{sid}"],
                        "patch_applied": finder.applied if finder else True,
                        "saw_text_read": read_flag[0],
                    }
            return {
                "verdict": "SURVIVED",
                "unit": None,
                "detail": f"defs_tried={tried} skipped={skipped} of {len(hits)} hits (in_hdr={in_hdr})",
                "tried": tried,
                "full_sweep": False,
                "patch_applied": finder.applied if finder else True,
                "saw_text_read": read_flag[0],
            }
        plans = [{u["id"] for u in all_units}]
        full_sweep = True

    ran_ids: set[str] = set()
    tried = 0
    for p_idx, chosen_ids in enumerate(plans):
        is_full_plan = (len(chosen_ids) == len(all_units))
        ordered = [u for u in all_units if u["id"] in chosen_ids]
        for u in ordered:
            tried += 1
            sid = u["id"]
            ran_ids.add(sid)
            f0 = R.failures if R is not None else 0
            err = None
            err_type = None
            try:
                with redirect_stdout(io.StringIO()):
                    exec(compiled_sec["span_codes"][span_idx[sid]], ns)
            except SystemExit as exc:
                rc = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
                if rc != 0:
                    err_type = "SystemExit"
                    err = f"SystemExit({rc})"
            except BaseException as exc:
                err_type = type(exc).__name__
                err = f"{err_type}: {exc}"[:300]
            df = (R.failures - f0) if R is not None else 0
            if err is not None or df > 0:
                return {
                    "verdict": "KILLED",
                    "unit": sid,
                    "err_type": err_type,
                    "detail": err or f"failures_delta={df}",
                    "tried": tried,
                    "full_sweep": is_full_plan,
                    "subset": sorted(chosen_ids) if not is_full_plan else None,
                    "patch_applied": finder.applied if finder else True,
                    "saw_text_read": read_flag[0],
                }

    return {
        "verdict": "SURVIVED",
        "unit": None,
        "detail": f"tried={tried} of {len(all_units)}",
        "tried": tried,
        "full_sweep": full_sweep,
        "patch_applied": finder.applied if finder else True,
        "saw_text_read": read_flag[0],
    }


def _run_golden_child(site: dict, index_data: dict, payloads: dict, hit_map, hdr_hits, fallback_all: bool, opt_cfg: dict | None = None) -> dict:
    rel = site["file"]
    ln = int(site["line"])
    target_path = str((ROOT / rel).resolve())
    finder = _PatchFinder(target_path, ln, site["old"], site["new"])
    sys.meta_path.insert(0, finder)
    read_flag = _install_audit_read_flag(target_path)

    try:
        with redirect_stdout(io.StringIO()):
            import golden  # noqa: PLC0415
            import env_drift  # noqa: PLC0415
    except BaseException as exc:
        return {
            "verdict": "KILLED",
            "unit": "golden_import",
            "detail": f"{type(exc).__name__}: {exc}"[:300],
            "patch_applied": finder.applied,
            "saw_text_read": read_flag[0],
        }

    scen_specs = dict(golden.SCENARIOS)
    coord_specs = dict(golden.coordinator_scenarios())
    passing_units = [u for u in index_data["units"] if u.get("passed")]
    by_elapsed = sorted(passing_units, key=lambda u: (float(u.get("elapsed_s", 0.0)), int(u.get("idx", 0))))
    hits = hit_map.get((rel, ln), [])
    in_hdr = (rel, ln) in hdr_hits
    if hits and not in_hdr:
        ordered = list(hits)
        if fallback_all:
            seen = {u["id"] for u in ordered}
            ordered.extend(u for u in by_elapsed if u["id"] not in seen)
        elif opt_cfg:
            sk = int(opt_cfg.get("skip_hits", 0))
            ms = float(opt_cfg.get("max_span_s", 1e9))
            mh = int(opt_cfg.get("max_hits", 999))
            if sk:
                ordered = ordered[sk:]
            fast = [u for u in ordered if float(u.get("elapsed_s", 0.0)) <= ms]
            ordered = (fast[:mh] if fast else ordered[:min(2, mh)])
    else:
        ordered = list(by_elapsed) if fallback_all or in_hdr else list(hits)

    tried = 0
    for u in ordered:
        tried += 1
        name = u["id"]
        kind = u["kind"]
        err = None
        got = None
        try:
            with redirect_stdout(io.StringIO()):
                if kind == "scenario":
                    got = golden.capture(name, scen_specs[name])
                elif kind == "coordinator":
                    got = golden.capture_coordinator(coord_specs[name])
                else:
                    got = golden.capture_config_flow()
        except BaseException as exc:
            err = f"{type(exc).__name__}: {exc}"[:300]
        if err is not None:
            return {
                "verdict": "KILLED",
                "unit": name,
                "detail": err,
                "tried": tried,
                "patch_applied": finder.applied,
                "saw_text_read": read_flag[0],
            }
        # Normalize through JSON round-trip to match env_drift capture_tree comparison.
        got_norm = json.loads(json.dumps(got, sort_keys=True))
        exp_norm = payloads[name]
        if got_norm != exp_norm:
            diffs: list[str] = []
            env_drift._diff_leaves(exp_norm, got_norm, name, diffs)
            judged = env_drift.may_drift_judged_diffs(name, diffs) if name in env_drift.MAY_DRIFT_ALLOWED else diffs
            if judged:
                return {
                    "verdict": "KILLED",
                    "unit": name,
                    "detail": f"drift_leaves={len(judged)} sample={judged[0][:180]}",
                    "tried": tried,
                    "patch_applied": finder.applied,
                    "saw_text_read": read_flag[0],
                }

    if not finder.applied:
        return {
            "verdict": "ERROR",
            "unit": None,
            "detail": "patch_not_applied",
            "tried": tried,
            "patch_applied": False,
            "saw_text_read": read_flag[0],
        }

    return {
        "verdict": "SURVIVED",
        "unit": None,
        "detail": f"tried={tried} of {len(passing_units)}",
        "tried": tried,
        "full_sweep": (tried == len(passing_units)),
        "patch_applied": finder.applied,
        "saw_text_read": read_flag[0],
    }


def _fork_exec(fn, timeout_s: int) -> dict:
    r_fd, w_fd = os.pipe()
    t0 = time.monotonic()
    pid = os.fork()
    if pid == 0:
        os.close(r_fd)
        try:
            def _on_alarm(_signum, _frame):
                msg = json.dumps({"verdict": "TIMEOUT", "unit": None, "detail": f"child timeout {timeout_s}s"}).encode("utf-8")
                try:
                    os.write(w_fd, msg)
                except OSError:
                    pass
                try:
                    os.close(w_fd)
                except OSError:
                    pass
                os._exit(0)
            signal.signal(signal.SIGALRM, _on_alarm)
            signal.alarm(timeout_s)
            res = fn()
            signal.alarm(0)
        except BaseException as exc:
            res = {"verdict": "ERROR", "unit": None, "detail": f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-300:]}"}
        try:
            data = json.dumps(res).encode("utf-8")
            view = memoryview(data)
            sent = 0
            while sent < len(view):
                sent += os.write(w_fd, view[sent:])
        finally:
            os.close(w_fd)
            os._exit(0)
    os.close(w_fd)
    chunks = []
    try:
        while True:
            buf = os.read(r_fd, 65536)
            if not buf:
                break
            chunks.append(buf)
    finally:
        os.close(r_fd)
    _, status = os.waitpid(pid, 0)
    elapsed = round(time.monotonic() - t0, 3)
    raw = b"".join(chunks).decode("utf-8", "replace").strip()
    if not raw:
        return {"verdict": "ERROR", "unit": None, "detail": f"empty pipe status={status}", "elapsed_s": elapsed}
    res = json.loads(raw)
    res["elapsed_s"] = elapsed
    return res


def _prepare_guard_pins() -> dict:
    path = str(ROOT / "tests" / "guard_pins.py")
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src, filename=path)
    mod_body = [n for n in tree.body if not (isinstance(n, ast.If) and "main" in ast.unparse(n.test))]
    main_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    mod_code = compile(ast.Module(body=mod_body, type_ignores=[]), path, "exec")
    init_code = compile(ast.Module(body=[main_fn.body[0]], type_ignores=[]), path, "exec")
    unit_codes = [compile(ast.Module(body=[st], type_ignores=[]), path, "exec") for st in main_fn.body[1:-1]]
    return {"path": path, "mod_code": mod_code, "init_code": init_code, "unit_codes": unit_codes}


def _prepare_sections(script: str, index_data: dict) -> dict:
    import case_select as cs  # noqa: PLC0415

    path = str(ROOT / script)
    src = Path(path).read_text(encoding="utf-8")
    tree = ast.parse(src, filename=path)
    header, _, spans, _ = cs.split(src, tree)
    flags = cs._flags(header)
    header_code = compile(ast.Module(body=header, type_ignores=[]), path, "exec", flags=flags, dont_inherit=True)
    span_codes = [compile(ast.Module(body=sp.stmts, type_ignores=[]), path, "exec", flags=flags, dont_inherit=True) for sp in spans]
    span_idx = {sp.id: i for i, sp in enumerate(spans)}
    # Prefer dynamic needs from index or tests/case_closures.json; else static_needs.
    cc_needs: dict[str, list[str]] = {}
    cc_path = ROOT / "tests" / "case_closures.json"
    if cc_path.is_file():
        cc = json.loads(cc_path.read_text(encoding="utf-8"))
        ent = (cc.get("scripts") or {}).get(script)
        if ent and isinstance(ent.get("spans"), dict):
            for sid, sp in ent["spans"].items():
                if isinstance(sp, dict) and "needs" in sp:
                    cc_needs[sid] = list(sp["needs"])
    needs_map: dict[str, list[str]] = {}
    for u in index_data["units"]:
        uid = u["id"]
        dyn = u.get("dynamic_needs")
        st = u.get("static_needs") or []
        if uid in cc_needs:
            needs_map[uid] = cc_needs[uid]
        elif dyn:
            needs_map[uid] = dyn
        else:
            needs_map[uid] = st
    def _is_pure_def(n: ast.stmt) -> bool:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
            return True
        if isinstance(n, ast.Assign):
            return not any(isinstance(x, ast.Call) for x in ast.walk(n.value))
        if isinstance(n, ast.AnnAssign) and n.value is not None:
            return not any(isinstance(x, ast.Call) for x in ast.walk(n.value))
        return False

    def_codes = [
        tuple(
            compile(ast.Module(body=[n], type_ignores=[]), path, "exec", flags=flags, dont_inherit=True)
            for n in sp.stmts if _is_pure_def(n)
        )
        for sp in spans
    ]
    _HEAVY = ("optimize", "solve", "asyncio.", "capture", "simulate", "async_refresh", "run_solve")
    assign_codes: dict[str, list[tuple[int, object]]] = {}
    for s_i, sp in enumerate(spans):
        for n in sp.stmts:
            if isinstance(n, ast.Assign):
                targets = [t.id for t in n.targets if isinstance(t, ast.Name)]
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                targets = [n.target.id]
            else:
                continue
            if not targets or (isinstance(n, ast.AnnAssign) and n.value is None):
                continue
            rhs = ast.unparse(n.value)
            if any(tok in rhs for tok in _HEAVY):
                continue
            code = compile(ast.Module(body=[n], type_ignores=[]), path, "exec", flags=flags, dont_inherit=True)
            for nm in targets:
                assign_codes.setdefault(nm, []).append((s_i, code))

    return {
        "path": path,
        "header_code": header_code,
        "span_codes": span_codes,
        "def_codes": def_codes,
        "assign_codes": assign_codes,
        "span_idx": span_idx,
        "needs_map": needs_map,
    }


def _load_done(out_path: Path) -> set[int]:
    done: set[int] = set()
    if not out_path.is_file():
        return done
    for line in out_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            if "idx" in rec:
                done.add(int(rec["idx"]))
        except json.JSONDecodeError:
            continue
    return done


def _run_script_child(site: dict, script_rel: str) -> dict:
    rel = site["file"]
    ln = int(site["line"])
    target_path = str((ROOT / rel).resolve())
    finder = _PatchFinder(target_path, ln, site["old"], site["new"])
    sys.meta_path.insert(0, finder)
    read_flag = _install_audit_read_flag(target_path)

    script_path = str((ROOT / script_rel).resolve())
    sys.path.insert(0, os.path.dirname(script_path))
    sys.argv = [script_path]
    module = types.ModuleType("__main__")
    module.__file__ = script_path
    module.__builtins__ = builtins
    sys.modules["__main__"] = module
    buf = io.StringIO()
    err_buf = io.StringIO()
    rc = 0
    err_txt = ""
    from contextlib import redirect_stderr  # noqa: PLC0415
    try:
        src = Path(script_path).read_text(encoding="utf-8")
        code = compile(src, script_path, "exec")
        with redirect_stdout(buf), redirect_stderr(err_buf):
            exec(code, module.__dict__)
    except SystemExit as exc:
        rc = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 1)
    except BaseException as exc:
        rc = 1
        err_txt = f"{type(exc).__name__}: {exc}"[:300]
    if not finder.applied:
        return {
            "verdict": "ERROR",
            "unit": None,
            "detail": "patch_not_applied",
            "patch_applied": False,
            "saw_text_read": read_flag[0],
        }
    out_tail = (buf.getvalue().strip().splitlines() or [""])[-1][:180]
    err_tail = err_txt or ((err_buf.getvalue().strip().splitlines() or [""])[-1][:180] if rc != 0 else "")
    return {
        "verdict": "KILLED" if rc != 0 else "SURVIVED",
        "unit": script_rel if rc != 0 else None,
        "detail": err_tail or out_tail,
        "rc": rc,
        "patch_applied": finder.applied,
        "saw_text_read": read_flag[0],
    }


def _run_parallel_main() -> int:
    # Lock-safe multi-PID fork scheduler (no Python threads active during fork).
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("guard_pins", "sections", "golden", "script"), required=True)
    ap.add_argument("--script", default=None)
    ap.add_argument("--sites", required=True)
    ap.add_argument("--index", default=None)
    ap.add_argument("--payloads", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--child-timeout", type=int, default=90)
    ap.add_argument("--fallback-all", action="store_true")
    ap.add_argument("--null-control", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--skip-hits", type=int, default=0)
    ap.add_argument("--max-hits", type=int, default=8)
    ap.add_argument("--max-span-s", type=float, default=30.0)
    ap.add_argument("--max-cum-s", type=float, default=30.0)
    ap.add_argument("--skip-spans", default=None, help="JSON file with list of span IDs to skip")
    args = ap.parse_args()

    skip_spans = json.loads(Path(args.skip_spans).read_text(encoding="utf-8")) if args.skip_spans else []
    opt_cfg = {
        "skip_hits": args.skip_hits,
        "max_hits": args.max_hits,
        "max_span_s": args.max_span_s,
        "max_cum_s": args.max_cum_s,
        "skip_spans": skip_spans,
    }

    assert not any(k == "heatpump_optimizer" or k.startswith("heatpump_optimizer.") for k in sys.modules)
    p0 = time.process_time()
    t0 = time.thread_time()

    sites = json.loads(Path(args.sites).read_text(encoding="utf-8"))
    if args.null_control:
        sites = [{**s, "new": s["old"] + "  # null-control comment", "kind": "NULL_COMMENT"} for s in sites]

    if args.mode == "script":
        if not args.script:
            ap.error("--script required for --mode script")
        index_data = None
        hit_map, hdr_hits = {}, set()
        driver = args.script
        compiled_gp = None
        compiled_sec = None
        payloads = None
    else:
        if not args.index:
            ap.error("--index required")
        index_data = json.loads(Path(args.index).read_text(encoding="utf-8"))
        hit_map, hdr_hits = _build_hit_map(index_data)
        driver = index_data["script"]
        compiled_gp = _prepare_guard_pins() if args.mode == "guard_pins" else None
        compiled_sec = _prepare_sections(args.script or driver, index_data) if args.mode == "sections" else None
        payloads = json.loads(Path(args.payloads).read_text(encoding="utf-8")) if args.mode == "golden" else None

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = _load_done(out_path)
    pending = [s for s in sites if int(s["idx"]) not in done]
    if args.limit is not None:
        pending = pending[:args.limit]

    print(f"[{driver}] total={len(sites)} done={len(done)} pending={len(pending)} jobs={args.jobs}", flush=True)

    verified_subsets: dict[tuple[str, ...], bool] = {}
    bad_spans: set[str] = set(opt_cfg.get("skip_spans") or ())

    def _spawn(site: dict, *, run_all: bool = False, timeout_s: int | None = None, retries: int = 0):
        opt_cfg["skip_spans"] = sorted(bad_spans)
        r_fd, w_fd = os.pipe()
        t_start = time.monotonic()
        t_lim = timeout_s if timeout_s is not None else args.child_timeout
        pid = os.fork()
        if pid == 0:
            os.close(r_fd)
            try:
                def _on_alarm(_s, _f):
                    if _ACTIVE_GPID[0]:
                        try: os.kill(_ACTIVE_GPID[0], signal.SIGKILL)
                        except OSError: pass
                    msg = json.dumps({"verdict": "TIMEOUT", "unit": None, "detail": f"child timeout {t_lim}s"}).encode("utf-8")
                    try:
                        os.write(w_fd, msg)
                    except OSError:
                        pass
                    try:
                        os.close(w_fd)
                    except OSError:
                        pass
                    os._exit(0)
                signal.signal(signal.SIGALRM, _on_alarm)
                signal.alarm(t_lim)
                if args.mode == "guard_pins":
                    res = _run_guard_pins_child(site, index_data, compiled_gp, hit_map, hdr_hits, args.fallback_all or run_all)
                elif args.mode == "sections":
                    res = _run_sections_child(site, index_data, compiled_sec, hit_map, hdr_hits, run_all=run_all, opt_cfg=opt_cfg)
                elif args.mode == "golden":
                    res = _run_golden_child(site, index_data, payloads, hit_map, hdr_hits, args.fallback_all or run_all, opt_cfg=opt_cfg)
                else:
                    res = _run_script_child(site, args.script)
                signal.alarm(0)
            except BaseException as exc:
                res = {"verdict": "ERROR", "unit": None, "detail": f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-300:]}"}
            try:
                data = json.dumps(res).encode("utf-8")
                view = memoryview(data)
                sent = 0
                while sent < len(view):
                    sent += os.write(w_fd, view[sent:])
            finally:
                os.close(w_fd)
                os._exit(0)
        os.close(w_fd)
        return {"pid": pid, "r_fd": r_fd, "site": site, "t_start": t_start, "buf": bytearray(), "run_all": run_all, "retries": retries}

    import select
    active: list[dict] = []
    q_idx = 0
    done_cnt = 0
    counts = {"KILLED": 0, "SURVIVED": 0, "ERROR": 0, "TIMEOUT": 0}
    max_jobs = max(1, args.jobs)

    with out_path.open("a", encoding="utf-8") as fh:
        while q_idx < len(pending) or active:
            while len(active) < max_jobs and q_idx < len(pending):
                active.append(_spawn(pending[q_idx]))
                q_idx += 1
            rlist = [a["r_fd"] for a in active]
            ready, _, _ = select.select(rlist, [], [], 5.0)
            finished = []
            for a in active:
                if a["r_fd"] in ready:
                    chunk = os.read(a["r_fd"], 65536)
                    if chunk:
                        a["buf"].extend(chunk)
                    else:
                        finished.append(a)
            for a in finished:
                active.remove(a)
                os.close(a["r_fd"])
                _, status = os.waitpid(a["pid"], 0)
                elapsed = round(time.monotonic() - a["t_start"], 3)
                raw = a["buf"].decode("utf-8", "replace").strip()
                if not raw:
                    res = {"verdict": "ERROR", "unit": None, "detail": f"empty pipe status={status}"}
                else:
                    res = json.loads(raw)
                res["elapsed_s"] = elapsed
                site = a["site"]

                # Soundness checks for sections subset mode
                if args.mode == "sections" and not a["run_all"]:
                    if res.get("verdict") == "KILLED" and not res.get("full_sweep") and res.get("subset"):
                        if res.get("err_type") in ("NameError", "UnboundLocalError"):
                            if args.fallback_all:
                                active.append(_spawn(site, run_all=True, timeout_s=max(args.child_timeout, 600)))
                                continue
                            res = {**res, "verdict": "SURVIVED", "unit": None, "detail": f"defs_nameerr:{res.get('detail','')[:120]}"}
                        else:
                            key = tuple(res["subset"])
                            if key not in verified_subsets:
                                b = _fork_exec(lambda k=key: _run_sections_child(None, index_data, compiled_sec, hit_map, hdr_hits, subset_override=list(k)), args.child_timeout)
                                verified_subsets[key] = (b.get("verdict") == "SURVIVED")
                            if not verified_subsets[key]:
                                bad_u = res.get("unit")
                                if bad_u:
                                    bad_spans.add(bad_u)
                                    print(f"  [auto-skip] baseline fail on {bad_u[:70]!r} (total banned={len(bad_spans)})", flush=True)
                                if args.fallback_all:
                                    active.append(_spawn(site, run_all=True, timeout_s=max(args.child_timeout, 600), retries=a.get("retries", 0) + 1))
                                    continue
                                if bad_u and a.get("retries", 0) < 15:
                                    active.append(_spawn(site, retries=a.get("retries", 0) + 1))
                                    continue
                                res = {**res, "verdict": "SURVIVED", "unit": None, "detail": f"defs_baseline_fail:{bad_u}"}
                    elif res.get("verdict") == "SURVIVED" and not res.get("full_sweep") and args.fallback_all:
                        active.append(_spawn(site, run_all=True, timeout_s=max(args.child_timeout, 600)))
                        continue

                rec = {
                    "idx": site["idx"],
                    "anchor": site["anchor"],
                    "file": site["file"],
                    "line": site["line"],
                    "kind": site["kind"],
                    "driver": driver,
                    **{k: v for k, v in res.items() if k != "subset"},
                }
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                done_cnt += 1
                counts[rec["verdict"]] = counts.get(rec["verdict"], 0) + 1
                if done_cnt % 25 == 0 or rec["verdict"] != "KILLED" or done_cnt == len(pending):
                    print(
                        f"  [{done_cnt}/{len(pending)}] #{rec['idx']} {Path(rec['file']).name}:{rec['line']} "
                        f"{rec['kind']} -> {rec['verdict']} ({rec.get('unit')}) {rec.get('elapsed_s', 0):.2f}s",
                        flush=True,
                    )

    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]
    print(f"RESULT total={len(pending)} count")
    print(f"RESULT killed={counts['KILLED']} count")
    print(f"RESULT survived={counts['SURVIVED']} count")
    print(f"RESULT errors={counts['ERROR']} count")
    print(f"RESULT timeouts={counts['TIMEOUT']} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(_run_parallel_main())
