#!/usr/bin/env python3
"""Symbol-keyed actuator operation ledger and hold/release state-machine runner.

Replaces fragile line-numbered ``operation.tsv`` keys (``file:line``) with
refactor-stable ``(module, qualname, state)`` identities across the six
lifecycle states ``idle``, ``partial``, ``boost``, ``dhw_only``,
``post_upgrade``, and ``error_exit``.

Reuses ``tools/audit/enumerate.py`` for AST file traversal and read-only domain
filtering so both instruments share one universe definition. Line numbers are
retained only as informational metadata, never as part of cell identity.

Usage:
  python3 -I tools/audit/operation_runner.py scan [--repo DIR] [--json]
  python3 -I tools/audit/operation_runner.py run [--repo DIR] [--ledger FILE] [--report-only] [--json]
  python3 -I tools/audit/operation_runner.py migrate --legacy TSV [--repo DIR] [--out FILE] [--format json|tsv]
  python3 -I tools/audit/operation_runner.py write-seed [--repo DIR] [--legacy TSV] [--out FILE]
  python3 -I tools/audit/operation_runner.py verify --ledger FILE [--repo DIR]
  python3 -I tools/audit/operation_runner.py schema

Exit codes:
  0  clean pass (or report-only scan)
  1  unreleased-hold finding or lifecycle verification failure
  2  refusal (missing/malformed input, unknown symbol, duplicate key, file:line key)

Verification controls (null control, injected unreleased-hold perturbations,
refactor invariance, and legacy migration) are executed by ``self_test()``,
which is invoked through ``tools/audit/product_reads.py``'s CI-wired self-check.
"""
from __future__ import annotations

import argparse
import ast
import collections
import dataclasses
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enumerate as census  # noqa: E402

SCHEMA_VERSION = 1
PKG = census.PKG
PKG_PREFIX = PKG.split("/", 1)[0] + "/"

LIFECYCLE_STATES: tuple[str, ...] = (
    "idle",
    "partial",
    "boost",
    "dhw_only",
    "post_upgrade",
    "error_exit",
)

# Maps legacy enumerate.STATES tokens to the canonical 6 lifecycle states.
# Original legacy_state values are always preserved in record metadata.
LEGACY_STATE_MAP: dict[str, str] = {
    "idle": "idle",
    "min-cold-tank": "partial",
    "partial": "partial",
    "full": "partial",
    "dhw-only": "dhw_only",
    "both": "partial",
    "boost-partial": "boost",
    "disinfection": "dhw_only",
    "baseline": "idle",
    "restart": "post_upgrade",
    "upgrade": "post_upgrade",
    "unavailable": "error_exit",
    "observe": "idle",
    "off": "error_exit",
}

# Maps a canonical lifecycle state to the matching product_reads.py pass tokens.
LIFECYCLE_TO_TOKENS: dict[str, tuple[str, ...]] = {
    "idle": ("idle", "baseline", "observe"),
    "partial": ("partial", "min-cold-tank", "full", "both"),
    "boost": ("boost-partial",),
    "dhw_only": ("dhw-only", "disinfection"),
    "post_upgrade": ("restart", "upgrade"),
    "error_exit": ("unavailable", "off"),
}

RELEASE_TRIGGERS: tuple[str, ...] = (
    "async_mode_change",
    "async_unload",
    "async_expire",
    "async_cycle",
)

STALE_GUARDS: tuple[str, ...] = ("_space_let_go", "_plan_let_go")
SHARED_SINK_MODULES: tuple[tuple[str, str], ...] = (("heatpump_optimizer.inputs", "write_setpoint"),)
RECOVERY_WRITERS: tuple[tuple[str, str], ...] = (("heatpump_optimizer.pump_mode", "write_mode"),)

_LEGACY_ITEM_RE = re.compile(
    r"^(?P<kind>write|hold)\s+(?P<path>[^:\s]+):(?P<line>\d+)\s+(?P<qual>\S+)"
    r"(?:\s+domain=(?P<domain>\S+))?\s*\|\s*(?P<state>\S+)$"
)
_SYMBOL_ITEM_RE = re.compile(
    r"^(?P<kind>write|hold)\s+(?P<module>[A-Za-z0-9_.]+)::(?P<qual>[A-Za-z0-9_.<>]+)"
    r"(?:\s+domain=(?P<domain>\S+))?\s*\|\s*(?P<state>\S+)$"
)
_LINE_KEY_RE = re.compile(r":\d+$")


class Refuse(Exception):
    """Raised on invalid input, schema violations, or unresolvable symbols."""


@dataclasses.dataclass(frozen=True)
class CallSite:
    """One AST write or hold occurrence; ``line`` is informational only."""

    kind: str
    domain: str | None
    line: int
    call_index: int
    return_response: bool = False


@dataclasses.dataclass(frozen=True)
class SymbolSite:
    """A unique ``(module, qualname)`` symbol holding one or more call sites."""

    kind: str
    module: str
    qualname: str
    path: str
    domain: str | None
    call_sites: tuple[CallSite, ...]

    @property
    def symbol(self) -> str:
        return f"{self.module}::{self.qualname}"


@dataclasses.dataclass(frozen=True)
class HoldRegistration:
    """A statically discovered ``off_restore`` consumer or release registration."""

    key: str
    kind: str  # "consumer" | "release"
    module: str
    qualname: str
    stale: bool
    cooling: bool
    has_keeps: bool
    line: int


@dataclasses.dataclass(frozen=True)
class ArmSite:
    """A statically discovered ``off_restore.async_arm`` call site."""

    key: str | None
    raw_key: str
    module: str
    qualname: str
    line: int


@dataclasses.dataclass(frozen=True)
class SelfOwnedHold:
    """A class managing a persisted ``self.owned`` hold list directly."""

    module: str
    class_name: str
    acquire_qualname: str
    release_methods: tuple[str, ...]
    unload_release_methods: tuple[str, ...]
    has_release_caller: bool
    has_unload_caller: bool


@dataclasses.dataclass(frozen=True)
class HoldFinding:
    """One unreleased-hold or lifecycle gap found by verification."""

    code: str
    module: str
    qualname: str
    state: str
    detail: str

    def format(self) -> str:
        return f"UNRELEASED [{self.code}] {self.module}::{self.qualname} | {self.state}: {self.detail}"


@dataclasses.dataclass(frozen=True)
class HoldSpec:
    """Abstract lifecycle specification of a hold checked by the state machine."""

    key: str
    module: str
    qualname: str
    has_release: bool
    releases_on_mode_off: bool
    releases_on_unload: bool
    releases_on_remove: bool
    retries_on_error: bool
    recovers_post_upgrade: bool
    stale_gated: bool
    releases_on_stale: bool
    releases_on_boost_end: bool = True
    releases_on_dhw_end: bool = True


def schema() -> dict[str, Any]:
    """Return the JSON Schema (draft 2020-12) for symbol-keyed operation ledgers."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Operation symbol-keyed ledger",
        "type": "object",
        "required": ["schema_version", "key_fields", "lifecycle_states", "records"],
        "additionalProperties": True,
        "properties": {
            "schema_version": {"const": SCHEMA_VERSION},
            "key_fields": {
                "const": ["module", "qualname", "state"],
            },
            "lifecycle_states": {
                "const": list(LIFECYCLE_STATES),
            },
            "source_comments": {
                "type": "array",
                "items": {"type": "string"},
            },
            "records": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": [
                        "module",
                        "qualname",
                        "state",
                        "kind",
                        "domain",
                        "classification",
                        "release_owner",
                        "release_paths",
                        "verdict",
                    ],
                    "properties": {
                        "module": {"type": "string", "minLength": 1, "pattern": r"^[A-Za-z0-9_.]+$"},
                        "qualname": {"type": "string", "minLength": 1, "pattern": r"^[A-Za-z0-9_.<>]+$"},
                        "state": {"enum": list(LIFECYCLE_STATES)},
                        "kind": {"enum": ["write", "hold"]},
                        "domain": {"type": ["string", "null"]},
                        "classification": {
                            "enum": [
                                "actuator",
                                "shared_sink",
                                "non_actuator",
                                "hold_latch",
                                "recovery_write",
                                "user_repair",
                                "self_owned_hold",
                            ]
                        },
                        "release_owner": {"type": "string", "minLength": 1},
                        "release_paths": {"type": "object"},
                        "verdict": {"enum": ["pass", "gap", "non_actuator", "not_run"]},
                        "path": {"type": "string"},
                        "call_sites": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["kind", "call_index"],
                                "properties": {
                                    "kind": {"enum": ["write", "hold"]},
                                    "domain": {"type": ["string", "null"]},
                                    "call_index": {"type": "integer", "minimum": 0},
                                    "line": {"type": "integer", "minimum": 1},
                                    "return_response": {"type": "boolean"},
                                },
                            },
                        },
                        "legacy_source": {"type": "object"},
                    },
                },
            },
        },
    }


def module_of_path(relpath: str) -> str:
    """Convert a package-relative path into its dotted Python module name."""
    norm = relpath.replace("\\", "/")
    if norm.startswith(PKG_PREFIX):
        norm = norm[len(PKG_PREFIX):]
    if norm.endswith(".py"):
        norm = norm[:-3]
    if norm.endswith("/__init__"):
        norm = norm[:-9]
    return norm.replace("/", ".")


def cell_key(module: str, qualname: str, state: str) -> tuple[str, str, str]:
    """Return the canonical refactor-stable identity tuple."""
    return (module, qualname, state)


def format_symbol_cell(
    kind: str, module: str, qualname: str, state: str, domain: str | None = None
) -> str:
    """Format a symbol-keyed TSV cell identifier (no line numbers)."""
    dom = f" domain={domain}" if kind == "write" else ""
    return f"{kind} {module}::{qualname}{dom} | {state}"


def parse_symbol_cell(text: str) -> dict[str, str | None] | None:
    """Parse a symbol-keyed TSV cell identifier, or return None if not symbol-keyed."""
    m = _SYMBOL_ITEM_RE.match(text.strip())
    if not m:
        return None
    return {
        "kind": m.group("kind"),
        "module": m.group("module"),
        "qualname": m.group("qual"),
        "domain": m.group("domain"),
        "state": m.group("state"),
    }


def parse_legacy_cell(text: str) -> dict[str, Any] | None:
    """Parse a legacy ``file:line`` TSV cell identifier, or return None."""
    m = _LEGACY_ITEM_RE.match(text.strip())
    if not m:
        return None
    relpath = m.group("path")
    return {
        "kind": m.group("kind"),
        "path": relpath,
        "module": module_of_path(relpath),
        "line": int(m.group("line")),
        "qualname": m.group("qual"),
        "domain": m.group("domain"),
        "state": m.group("state"),
    }


def _call_bool_kw(call: ast.Call, name: str, default: bool = False) -> bool:
    for kw in call.keywords:
        if kw.arg == name and isinstance(kw.value, ast.Constant):
            return bool(kw.value.value)
    return default


def _call_has_kw(call: ast.Call, name: str) -> bool:
    return any(kw.arg == name and not (isinstance(kw.value, ast.Constant) and kw.value.value is None) for kw in call.keywords)


def _str_const(node: ast.AST | None, local_consts: dict[str, str], mod_consts: dict[str, dict[str, str]]) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        return local_consts.get(node.id)
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return mod_consts.get(node.value.id, {}).get(node.attr)
    return None


def _short_mod_consts(trees: dict[str, tuple[str, ast.Module]]) -> dict[str, dict[str, str]]:
    """Collect module-level string constants indexed by short module name."""
    out: dict[str, dict[str, str]] = {}
    for mod, (_rel, tree) in trees.items():
        short = mod.rsplit(".", 1)[-1]
        vals: dict[str, str] = {}
        for node in tree.body:
            tgt = node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else getattr(node, "target", None)
            val = getattr(node, "value", None)
            if isinstance(tgt, ast.Name) and isinstance(val, ast.Constant) and isinstance(val.value, str):
                vals[tgt.id] = val.value
        out[short] = vals
        out[mod] = vals
    return out


def _load_trees(repo: Path) -> dict[str, tuple[str, ast.Module]]:
    trees: dict[str, tuple[str, ast.Module]] = {}
    for p in census.pkg_files(repo):
        relpath = census.rel(repo, p)
        trees[module_of_path(relpath)] = (relpath, census.parse(p))
    return trees


def _call_is_off_restore(func: ast.AST, name: str) -> bool:
    if isinstance(func, ast.Attribute) and func.attr == name:
        return isinstance(func.value, ast.Name) and func.value.id == "off_restore"
    return False


def _module_mentions_off_restore(tree: ast.Module) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and node.value == "off_restore":
            return True
        if isinstance(node, ast.Name) and node.id == "off_restore":
            return True
        if isinstance(node, ast.ImportFrom) and node.module and node.module.endswith("off_restore"):
            return True
        if isinstance(node, ast.Import) and any(a.name.endswith("off_restore") for a in node.names):
            return True
    return False


def discover_sites(repo: Path | str) -> list[SymbolSite]:
    """Discover all write and hold sites grouped by ``(kind, module, qualname)``."""
    repo_path = Path(repo)
    trees = _load_trees(repo_path)
    grouped: dict[tuple[str, str, str], tuple[str, list[CallSite]]] = {}
    for mod, (relpath, tree) in sorted(trees.items()):
        calls = {id(n.func): n for n in ast.walk(tree) if isinstance(n, ast.Call)}
        for n, qual in census.scoped(tree):
            if (
                isinstance(n, ast.Attribute)
                and n.attr == "async_call"
                and isinstance(n.value, ast.Attribute)
                and n.value.attr == "services"
            ):
                c = calls.get(id(n))
                arg = c and (c.args[0] if c.args else next((k.value for k in c.keywords if k.arg == "domain"), None))
                dom = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else "?"
                if dom in census.READ_ONLY_DOMAINS:
                    continue
                ret_resp = bool(c and _call_bool_kw(c, "return_response", False))
                key = ("write", mod, qual)
                _rel, lst = grouped.setdefault(key, (relpath, []))
                lst.append(CallSite("write", dom, n.lineno, len(lst), ret_resp))
            elif isinstance(n, ast.Call) and census.fname(n) == "log_held":
                key = ("hold", mod, qual)
                _rel, lst = grouped.setdefault(key, (relpath, []))
                lst.append(CallSite("hold", None, n.lineno, len(lst), False))
    sites: list[SymbolSite] = []
    for (kind, mod, qual), (relpath, clist) in sorted(grouped.items()):
        domains = sorted({cs.domain for cs in clist if cs.domain is not None})
        dom_summary = (domains[0] if len(domains) == 1 else "?") if kind == "write" else None
        sites.append(
            SymbolSite(
                kind=kind,
                module=mod,
                qualname=qual,
                path=relpath,
                domain=dom_summary,
                call_sites=tuple(clist),
            )
        )
    return sites


def symbol_cells(repo: Path | str) -> list[str]:
    """Return sorted symbol-keyed TSV cells for all discovered sites x lifecycle states."""
    sites = discover_sites(repo)
    return sorted(
        format_symbol_cell(s.kind, s.module, s.qualname, st, s.domain)
        for s in sites
        for st in LIFECYCLE_STATES
    )


def build_symbol_map(repo: Path | str) -> dict[str, str]:
    """Map ``relpath:lineno`` -> ``module::qualname`` for runtime tracers."""
    repo_path = Path(repo)
    trees = _load_trees(repo_path)
    out: dict[str, str] = {}
    for mod, (relpath, tree) in trees.items():
        for node, qual in census.scoped(tree):
            line = getattr(node, "lineno", None)
            if isinstance(line, int):
                out.setdefault(f"{relpath}:{line}", f"{mod}::{qual}")
    return out


def _resolve_helper_registrations(
    mod: str, tree: ast.Module, mod_consts: dict[str, dict[str, str]]
) -> list[HoldRegistration]:
    """Resolve one-level module helper wrappers around ``off_restore.register_*``."""
    regs: list[HoldRegistration] = []
    local = mod_consts.get(mod, {})
    helpers: dict[str, tuple[str, list[str], dict[str, ast.AST]]] = {}
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        arg_names = [a.arg for a in node.args.args]
        for sub in ast.walk(node):
            if not isinstance(sub, ast.Call):
                continue
            for kind, fn in (("consumer", "register_consumer"), ("release", "register_release")):
                if _call_is_off_restore(sub.func, fn) and sub.args and isinstance(sub.args[0], ast.Name):
                    param = sub.args[0].id
                    if param in arg_names:
                        kw_map = {k.arg: k.value for k in sub.keywords if k.arg}
                        helpers[node.name] = (kind, arg_names, {"__key_param__": ast.Name(id=param), **kw_map})
    for node, qual in census.scoped(tree):
        if not isinstance(node, ast.Call):
            continue
        callee = census.fname(node)
        if callee not in helpers:
            continue
        kind, arg_names, kw_map = helpers[callee]
        key_param = kw_map["__key_param__"].id  # type: ignore[attr-defined]
        key_idx = arg_names.index(key_param)
        raw_arg = node.args[key_idx] if len(node.args) > key_idx else next(
            (k.value for k in node.keywords if k.arg == key_param), None
        )
        key = _str_const(raw_arg, local, mod_consts)
        if key is None:
            continue
        call_kws = {k.arg: k.value for k in node.keywords if k.arg}

        def flag(name: str) -> bool:
            expr = kw_map.get(name)
            if isinstance(expr, ast.Constant):
                return bool(expr.value)
            if isinstance(expr, ast.Name) and expr.id in call_kws and isinstance(call_kws[expr.id], ast.Constant):
                return bool(call_kws[expr.id].value)
            if isinstance(expr, ast.Name) and expr.id in arg_names:
                idx = arg_names.index(expr.id)
                if idx < len(node.args) and isinstance(node.args[idx], ast.Constant):
                    return bool(node.args[idx].value)
            return False

        regs.append(
            HoldRegistration(
                key=key,
                kind=kind,
                module=mod,
                qualname=qual,
                stale=flag("stale"),
                cooling=flag("cooling"),
                has_keeps=bool(kw_map.get("keeps") and not (isinstance(kw_map["keeps"], ast.Constant) and kw_map["keeps"].value is None)),
                line=node.lineno,
            )
        )
    return regs


def _discover_self_owned(
    trees: dict[str, tuple[str, ast.Module]]
) -> list[SelfOwnedHold]:
    """Detect classes managing a persisted ``self.owned`` list and check callers."""
    all_calls: set[str] = set()
    shutdown_calls: set[str] = set()
    for _mod, (_rel, tree) in trees.items():
        for node, qual in census.scoped(tree):
            if isinstance(node, ast.Call):
                fn = census.fname(node)
                if fn:
                    all_calls.add(fn)
                    if "shutdown" in qual or "unload" in qual or "release" in qual:
                        shutdown_calls.add(fn)
    out: list[SelfOwnedHold] = []
    for mod, (_rel, tree) in sorted(trees.items()):
        for cls in tree.body:
            if not isinstance(cls, ast.ClassDef):
                continue
            acquire_q: str | None = None
            rel_methods: list[str] = []
            unload_methods: list[str] = []
            for m in cls.body:
                if not isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                for n in ast.walk(m):
                    if (
                        isinstance(n, ast.Call)
                        and isinstance(n.func, ast.Attribute)
                        and isinstance(n.func.value, ast.Attribute)
                        and isinstance(n.func.value.value, ast.Name)
                        and n.func.value.value.id == "self"
                        and n.func.value.attr == "owned"
                    ):
                        if n.func.attr == "append":
                            acquire_q = f"{cls.name}.{m.name}"
                        elif n.func.attr == "remove":
                            rel_methods.append(m.name)
                if "release_blind" in m.name or "unload" in m.name:
                    unload_methods.append(m.name)
            if acquire_q is not None:
                rel_t = tuple(sorted(set(rel_methods)))
                unl_t = tuple(sorted(set(unload_methods)))
                has_rel_caller = any(m in all_calls for m in rel_t)
                # Trace one-hop wrapper (e.g. LegionellaGuard.async_release_switch -> release_blind).
                wrappers = {
                    m.name
                    for _m2, (_r2, t2) in trees.items()
                    for n2 in ast.walk(t2)
                    if isinstance(n2, ast.ClassDef)
                    for m in n2.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and any(isinstance(c, ast.Call) and census.fname(c) in unl_t for c in ast.walk(m))
                }
                has_unl_caller = any(m in shutdown_calls for m in (set(unl_t) | wrappers))
                out.append(
                    SelfOwnedHold(
                        module=mod,
                        class_name=cls.name,
                        acquire_qualname=acquire_q,
                        release_methods=rel_t,
                        unload_release_methods=unl_t,
                        has_release_caller=has_rel_caller,
                        has_unload_caller=has_unl_caller,
                    )
                )
    return out


def _intra_call_graph(tree: ast.Module) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Return ``(callees_by_qual, callers_by_name)`` within one module."""
    callees: dict[str, set[str]] = collections.defaultdict(set)
    callers: dict[str, set[str]] = collections.defaultdict(set)
    for node, qual in census.scoped(tree):
        if isinstance(node, ast.Call):
            name = census.fname(node)
            if name:
                callees[qual].add(name)
                callers[name].add(qual)
        elif isinstance(node, (ast.Name, ast.Attribute)) and isinstance(node.ctx, ast.Load):
            sym = node.id if isinstance(node, ast.Name) else node.attr
            if sym and not sym.startswith("__"):
                callers[sym].add(qual)
    return callees, callers


def _cross_module_callers(trees: dict[str, tuple[str, ast.Module]]) -> dict[str, set[tuple[str, str]]]:
    """Map callee short name -> set of ``(caller_module, caller_qualname)``."""
    out: dict[str, set[tuple[str, str]]] = collections.defaultdict(set)
    for mod, (_rel, tree) in trees.items():
        for node, qual in census.scoped(tree):
            if isinstance(node, ast.Call):
                fn = census.fname(node)
                if fn:
                    out[fn].add((mod, qual))
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
                out[node.attr].add((mod, qual))
    return out


def _module_guards_stale(
    trees: dict[str, tuple[str, ast.Module]],
) -> tuple[set[tuple[str, str]], dict[str, set[str]]]:
    """Find ``(module, qualname)`` entries guarded by ``STALE_GUARDS`` and called targets."""
    guarded_fns: set[tuple[str, str]] = set()
    guarded_callees: dict[str, set[str]] = collections.defaultdict(set)

    def _record_func(func: ast.AST, short: str) -> bool:
        if isinstance(func, ast.IfExp):
            return _record_func(func.body, short) | _record_func(func.orelse, short)
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            target_mod = short if func.value.id == "self" else func.value.id
            if func.attr not in guarded_callees[target_mod]:
                guarded_callees[target_mod].add(func.attr)
                return True
            return False
        if isinstance(func, ast.Name) and func.id not in guarded_callees[short]:
            guarded_callees[short].add(func.id)
            return True
        if isinstance(func, ast.Attribute) and func.attr not in guarded_callees[short]:
            guarded_callees[short].add(func.attr)
            return True
        return False

    def _record_call(c: ast.Call, short: str) -> bool:
        return _record_func(c.func, short)

    for mod, (_rel, tree) in trees.items():
        short = mod.rsplit(".", 1)[-1]
        for node in ast.walk(tree):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            guard_lines = [
                c.lineno
                for c in ast.walk(node)
                if isinstance(c, ast.Call) and census.fname(c) in STALE_GUARDS
            ]
            if not guard_lines:
                continue
            first_guard = min(guard_lines)
            guarded_fns.add((mod, node.name))
            # Only calls at or after the first stale guard check in this function
            # are treated as skipped under a stale plan (pre-guard calls like
            # pump_arbiter.apply run unconditionally).
            for c in ast.walk(node):
                if isinstance(c, ast.Call) and c.lineno >= first_guard and census.fname(c) not in STALE_GUARDS:
                    _record_call(c, short)
    # Propagate through module-local helpers and cross-module calls (e.g.
    # coordinator.async_publish_current_action -> self.async_publish_ecl110_command
    # -> heat_curve.publish -> write_displace / write_persistent -> _write_persistent_target).
    for _ in range(6):
        added = False
        for mod, (_rel, tree) in trees.items():
            short = mod.rsplit(".", 1)[-1]
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if node.name in guarded_callees.get(short, set()):
                    if (mod, node.name) not in guarded_fns:
                        guarded_fns.add((mod, node.name))
                        added = True
                    for c in ast.walk(node):
                        if isinstance(c, ast.Call):
                            if _record_call(c, short):
                                added = True
        if not added:
            break
    return guarded_fns, guarded_callees


def discover_holds(repo: Path | str) -> dict[str, Any]:
    """Discover hold registrations, arm sites, release triggers, and self-owned holds."""
    repo_path = Path(repo)
    trees = _load_trees(repo_path)
    mod_consts = _short_mod_consts(trees)
    registrations: list[HoldRegistration] = []
    arms: list[ArmSite] = []
    triggers: dict[str, list[str]] = collections.defaultdict(list)
    for mod, (_rel, tree) in sorted(trees.items()):
        local = mod_consts.get(mod, {})
        mentions_restore = _module_mentions_off_restore(tree)
        is_owner = mod.endswith(".off_restore") or mod == "off_restore"
        for node, qual in census.scoped(tree):
            if not isinstance(node, ast.Call):
                continue
            for kind, fn in (("consumer", "register_consumer"), ("release", "register_release")):
                if _call_is_off_restore(node.func, fn) and node.args:
                    key = _str_const(node.args[0], local, mod_consts)
                    if key is not None:
                        registrations.append(
                            HoldRegistration(
                                key=key,
                                kind=kind,
                                module=mod,
                                qualname=qual,
                                stale=_call_bool_kw(node, "stale", False),
                                cooling=_call_bool_kw(node, "cooling", False),
                                has_keeps=_call_has_kw(node, "keeps"),
                                line=node.lineno,
                            )
                        )
            if _call_is_off_restore(node.func, "async_arm") and len(node.args) >= 4:
                key = _str_const(node.args[3], local, mod_consts)
                arms.append(
                    ArmSite(
                        key=key,
                        raw_key=ast.unparse(node.args[3]),
                        module=mod,
                        qualname=qual,
                        line=node.lineno,
                    )
                )
            if mentions_restore and not is_owner:
                fn = census.fname(node)
                if fn in RELEASE_TRIGGERS:
                    triggers[fn].append(f"{mod}::{qual}")
        # Also detect lazy-bound references such as ``restore = (await _async_lazy(hass, "off_restore")).async_unload``.
        if mentions_restore and not is_owner:
            for node, qual in census.scoped(tree):
                if isinstance(node, ast.Attribute) and node.attr in RELEASE_TRIGGERS:
                    ref = f"{mod}::{qual}"
                    if ref not in triggers[node.attr]:
                        triggers[node.attr].append(ref)
        registrations.extend(_resolve_helper_registrations(mod, tree, mod_consts))
    # Deduplicate helper-resolved registrations by (key, module).
    dedup_regs: dict[tuple[str, str], HoldRegistration] = {}
    for r in registrations:
        dedup_regs.setdefault((r.key, r.module), r)
    self_owned = _discover_self_owned(trees)
    return {
        "registrations": sorted(dedup_regs.values(), key=lambda r: (r.key, r.module, r.qualname)),
        "arms": sorted(arms, key=lambda a: (a.module, a.qualname, a.raw_key)),
        "triggers": {k: sorted(set(v)) for k, v in sorted(triggers.items())},
        "self_owned": self_owned,
    }


def verify_state_machine(spec: HoldSpec) -> list[HoldFinding]:
    """Run BFS reachability over the 6 lifecycle states for one hold specification.

    Every reachable ``held:<state>`` node must reach ``released`` purely via
    automated transitions (no person action: no manual option change, restart,
    or service call).
    """
    if not spec.has_release:
        return [
            HoldFinding(
                code="unregistered_hold",
                module=spec.module,
                qualname=spec.qualname,
                state=st,
                detail=f"hold {spec.key!r} has no registered release or consumer handler",
            )
            for st in LIFECYCLE_STATES
        ]

    # Build the explicit finite-state transition table for this hold.
    graph: dict[str, set[str]] = collections.defaultdict(set)
    graph["unheld"].add("held:idle")
    graph["unheld"].add("held:partial")
    graph["unheld"].add("held:boost")
    graph["unheld"].add("held:dhw_only")
    graph["unheld"].add("held:post_upgrade")

    for st in ("idle", "partial", "boost", "dhw_only", "post_upgrade"):
        node = f"held:{st}"
        if spec.releases_on_mode_off:
            graph[node].add("released")
        if spec.releases_on_unload and spec.releases_on_remove:
            graph[node].add("released")
        if st == "boost" and spec.releases_on_boost_end:
            graph[node].add("released")
        if st == "dhw_only" and spec.releases_on_dhw_end:
            graph[node].add("released")
        if st == "post_upgrade" and not spec.recovers_post_upgrade:
            graph[node] = set()
        if spec.stale_gated and not spec.releases_on_stale:
            # Stale plan stops active actuation; if the hold lacks stale release,
            # add an explicit stranded state that has no automated exit.
            graph[node].add("stranded:stale")
        # A single restore failure enters error_exit.
        graph[node].add("held:error_exit")

    if spec.retries_on_error:
        graph["held:error_exit"].add("released")

    findings: list[HoldFinding] = []
    # Check each lifecycle state independently so one working exit cannot mask a broken state.
    for st in LIFECYCLE_STATES:
        if st == "error_exit":
            if not spec.retries_on_error:
                findings.append(
                    HoldFinding(
                        code="error_exit_no_retry",
                        module=spec.module,
                        qualname=spec.qualname,
                        state=st,
                        detail=f"hold {spec.key!r} has no automated retry transition after restore failure",
                    )
                )
            continue
        if st == "post_upgrade":
            if not spec.recovers_post_upgrade:
                findings.append(
                    HoldFinding(
                        code="post_upgrade_unreleased",
                        module=spec.module,
                        qualname=spec.qualname,
                        state=st,
                        detail=f"hold {spec.key!r} cannot release persisted pre-upgrade armed state automatically",
                    )
                )
            continue
        if not spec.releases_on_mode_off:
            findings.append(
                HoldFinding(
                    code="missing_mode_off_release",
                    module=spec.module,
                    qualname=spec.qualname,
                    state=st,
                    detail=f"hold {spec.key!r} lacks automated mode_off release trigger",
                )
            )
            continue
        if not (spec.releases_on_unload and spec.releases_on_remove):
            findings.append(
                HoldFinding(
                    code="missing_unload_release",
                    module=spec.module,
                    qualname=spec.qualname,
                    state=st,
                    detail=f"hold {spec.key!r} lacks automated unload/remove release trigger",
                )
            )
            continue
        if spec.stale_gated and not spec.releases_on_stale:
            findings.append(
                HoldFinding(
                    code="stale_unreleased_hold",
                    module=spec.module,
                    qualname=spec.qualname,
                    state=st,
                    detail=f"hold {spec.key!r} stops writing on stale plan with stale=False (no stale release)",
                )
            )
            continue
        # BFS reachability sanity check from held:<st> to "released".
        seen = {f"held:{st}"}
        queue = collections.deque([f"held:{st}"])
        reached = False
        while queue:
            cur = queue.popleft()
            if cur == "released":
                reached = True
                break
            for nxt in graph.get(cur, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
        if not reached:
            findings.append(
                HoldFinding(
                    code="unreachable_release",
                    module=spec.module,
                    qualname=spec.qualname,
                    state=st,
                    detail=f"hold {spec.key!r} cannot reach released state from {st}",
                )
            )
    return findings


def _classify_write_site(
    site: SymbolSite,
    trees: dict[str, tuple[str, ast.Module]],
    arms_by_mod: dict[str, list[ArmSite]],
    reg_by_key: dict[str, HoldRegistration],
    self_owned: list[SelfOwnedHold],
    cross_callers: dict[str, set[tuple[str, str]]],
) -> tuple[str, str, list[HoldRegistration]]:
    """Classify a write site and return ``(classification, release_owner, regs)``."""
    pair = (site.module, site.qualname)
    if pair in SHARED_SINK_MODULES:
        return "shared_sink", "callers:off_restore", []
    if pair in RECOVERY_WRITERS:
        return "recovery_write", "none:recovery_write", []
    if site.call_sites and all(cs.return_response for cs in site.call_sites):
        return "non_actuator", "none:non_actuator", []
    if site.module.endswith(".repairs") and "RepairFlow" in site.qualname:
        return "user_repair", "none:user_repair", []

    # Check if this site hands async_call to a self-owned hold class (e.g. DisinfectionSwitch).
    _rel, tree = trees[site.module]
    for node, qual in census.scoped(tree):
        if qual == site.qualname and isinstance(node, ast.Call):
            fn = census.fname(node)
            matched = [s for s in self_owned if s.class_name == fn]
            if matched:
                so = matched[0]
                return "self_owned_hold", f"self_owned:{so.module}.{so.class_name}", []

    # Check intra-module and 1-hop cross-module callers for off_restore.async_arm.
    short_name = site.qualname.split(".")[-1]
    callees, callers = _intra_call_graph(tree)
    arms_in_mod = arms_by_mod.get(site.module, [])
    arm_by_qual: dict[str, list[ArmSite]] = collections.defaultdict(list)
    for a in arms_in_mod:
        arm_by_qual[a.qualname].append(a)

    matched_arms: list[ArmSite] = []
    # Direct arm inside the write function or a helper it calls.
    for target in {site.qualname} | callees.get(site.qualname, set()):
        matched_arms.extend(arm_by_qual.get(target, []))
    # Or inside a caller in the same module (e.g. circulation.command -> _send, heat_curve.publish -> publish_ecl110_topics).
    if not matched_arms:
        for caller in callers.get(short_name, set()):
            matched_arms.extend(arm_by_qual.get(caller, []))
            for sub in callees.get(caller, set()):
                matched_arms.extend(arm_by_qual.get(sub, []))
    # Or via a direct caller in another module (e.g. coordinator -> write_mode).
    if not matched_arms:
        for cmod, cqual in cross_callers.get(short_name, set()):
            for a in arms_by_mod.get(cmod, []):
                if a.qualname == cqual:
                    matched_arms.append(a)

    regs: list[HoldRegistration] = []
    seen_keys: set[str] = set()
    for a in matched_arms:
        if a.key is not None and a.key in reg_by_key and a.key not in seen_keys:
            regs.append(reg_by_key[a.key])
            seen_keys.add(a.key)
        elif a.key is None:
            # Dynamic key (e.g. circulation.command's ``pump``): bind module's registrations.
            for r in reg_by_key.values():
                if r.module == a.module and r.key not in seen_keys:
                    regs.append(r)
                    seen_keys.add(r.key)

    if matched_arms:
        owner = ",".join(sorted({f"off_restore:{k}" for k in seen_keys})) if seen_keys else f"off_restore:unregistered({matched_arms[0].raw_key})"
        return "actuator", owner, regs
    return "actuator", "none:unowned", []


def audit_repo(repo: Path | str) -> dict[str, Any]:
    """Run full AST discovery and state-machine hold/release verification on ``repo``."""
    repo_path = Path(repo)
    trees = _load_trees(repo_path)
    sites = discover_sites(repo_path)
    holds = discover_holds(repo_path)
    regs: list[HoldRegistration] = holds["registrations"]
    arms: list[ArmSite] = holds["arms"]
    triggers: dict[str, list[str]] = holds["triggers"]
    self_owned: list[SelfOwnedHold] = holds["self_owned"]

    reg_by_key = {r.key: r for r in regs}
    arms_by_mod: dict[str, list[ArmSite]] = collections.defaultdict(list)
    for a in arms:
        arms_by_mod[a.module].append(a)
    cross_callers = _cross_module_callers(trees)
    _guarded_fns, guarded_callees = _module_guards_stale(trees)

    has_mode_off = bool(triggers.get("async_mode_change") or triggers.get("async_restore"))
    has_unload = bool(triggers.get("async_unload"))
    has_remove = bool(triggers.get("async_expire") or triggers.get("async_forget"))
    has_cycle = bool(triggers.get("async_cycle"))

    findings: list[HoldFinding] = []
    specs_checked: list[HoldSpec] = []

    # 1. Verify every arm site references a registered hold and passes the state machine.
    for arm in arms:
        if arm.key is None:
            # Dynamic key parameter: require at least one registration in the same module.
            mod_regs = [r for r in regs if r.module == arm.module]
            if not mod_regs:
                findings.append(
                    HoldFinding(
                        code="unregistered_hold",
                        module=arm.module,
                        qualname=arm.qualname,
                        state="partial",
                        detail=f"dynamic async_arm key {arm.raw_key!r} has no registrations in {arm.module}",
                    )
                )
            continue
        reg = reg_by_key.get(arm.key)
        short_mod = arm.module.rsplit(".", 1)[-1]
        # Writer is stale-gated when a stale-guarded caller invokes this function or its module's entry.
        arm_short = arm.qualname.split(".")[-1]
        stale_gated = (
            arm_short in guarded_callees.get(short_mod, set())
            or (short_mod == "coordinator" and arm_short in guarded_callees.get("coordinator", set()))
        )
        # pump_arbiter._arbitrate handles stale plans directly through desired(coord, inp, None, now)
        # rather than off_restore.async_cycle, unless the writer is stopped by _space_let_go/_plan_let_go.
        spec = HoldSpec(
            key=arm.key,
            module=arm.module,
            qualname=arm.qualname,
            has_release=reg is not None,
            releases_on_mode_off=has_mode_off,
            releases_on_unload=has_unload,
            releases_on_remove=has_remove,
            retries_on_error=has_cycle,
            recovers_post_upgrade=has_unload and has_cycle,
            stale_gated=stale_gated,
            releases_on_stale=bool(reg and reg.stale),
        )
        specs_checked.append(spec)
        findings.extend(verify_state_machine(spec))

    # 2. Verify every self-owned hold class has reachable release and unload-release callers.
    for so in self_owned:
        spec = HoldSpec(
            key=f"{so.module}.{so.class_name}.owned",
            module=so.module,
            qualname=so.acquire_qualname,
            has_release=bool(so.release_methods) and so.has_release_caller,
            releases_on_mode_off=so.has_release_caller,
            releases_on_unload=so.has_unload_caller,
            releases_on_remove=so.has_unload_caller,
            retries_on_error=so.has_release_caller,
            recovers_post_upgrade=so.has_unload_caller and so.has_release_caller,
            stale_gated=False,
            releases_on_stale=True,
        )
        specs_checked.append(spec)
        findings.extend(verify_state_machine(spec))

    # 3. Classify every write and hold site and flag unowned actuator writes.
    records: list[dict[str, Any]] = []
    for site in sites:
        if site.kind == "hold":
            classification, owner, site_regs = "hold_latch", "log_latch:log_held", []
        else:
            classification, owner, site_regs = _classify_write_site(
                site, trees, arms_by_mod, reg_by_key, self_owned, cross_callers
            )
            if owner == "none:unowned":
                for st in LIFECYCLE_STATES:
                    findings.append(
                        HoldFinding(
                            code="unowned_write",
                            module=site.module,
                            qualname=site.qualname,
                            state=st,
                            detail="actuator write site has no off_restore.async_arm or self-owned hold",
                        )
                    )
        site_findings_by_state: dict[str, list[HoldFinding]] = collections.defaultdict(list)
        reg_keys = {r.key for r in site_regs}
        for f in findings:
            if (f.module == site.module and f.qualname == site.qualname) or (
                classification == "actuator" and any(f.detail.startswith(f"hold {k!r}") for k in reg_keys)
            ):
                site_findings_by_state[f.state].append(f)
        for st in LIFECYCLE_STATES:
            st_findings = site_findings_by_state.get(st, [])
            if classification == "non_actuator":
                verdict = "non_actuator"
            elif st_findings:
                verdict = "gap"
            elif classification == "hold_latch":
                verdict = "not_run"
            else:
                verdict = "pass"
            release_paths = {
                "mode_off": "covered" if (has_mode_off or classification in ("non_actuator", "hold_latch", "user_repair", "recovery_write")) else "gap",
                "unload": "covered" if (has_unload or classification in ("non_actuator", "hold_latch", "user_repair", "recovery_write")) else "gap",
                "remove": "covered" if (has_remove or classification in ("non_actuator", "hold_latch", "user_repair", "recovery_write")) else "gap",
                "error_exit": "covered" if (has_cycle or classification in ("non_actuator", "hold_latch", "user_repair", "recovery_write")) else "gap",
                "post_upgrade": "covered" if ((has_unload and has_cycle) or classification in ("non_actuator", "hold_latch", "user_repair", "recovery_write")) else "gap",
            }
            if classification == "self_owned_hold":
                so = next(s for s in self_owned if owner.endswith(f"{s.module}.{s.class_name}"))
                release_paths = {
                    "mode_off": "covered" if so.has_release_caller else "gap",
                    "unload": "covered" if so.has_unload_caller else "gap",
                    "remove": "covered" if so.has_unload_caller else "gap",
                    "error_exit": "covered" if so.has_release_caller else "gap",
                    "post_upgrade": "covered" if (so.has_unload_caller and so.has_release_caller) else "gap",
                }
            elif site_regs:
                release_paths["stale_plan"] = (
                    "covered" if all(r.stale for r in site_regs) else "not_stale_flagged"
                )
            records.append(
                {
                    "module": site.module,
                    "qualname": site.qualname,
                    "state": st,
                    "kind": site.kind,
                    "domain": site.domain,
                    "classification": classification,
                    "release_owner": owner,
                    "release_paths": release_paths,
                    "verdict": verdict,
                    "path": site.path,
                    "call_sites": [
                        {
                            "kind": cs.kind,
                            "domain": cs.domain,
                            "call_index": cs.call_index,
                            "line": cs.line,
                            "return_response": cs.return_response,
                        }
                        for cs in site.call_sites
                    ],
                }
            )

    # Deduplicate findings deterministically.
    uniq_findings = sorted(
        set(findings), key=lambda f: (f.code, f.module, f.qualname, f.state, f.detail)
    )
    return {
        "sites": sites,
        "holds": holds,
        "specs": specs_checked,
        "records": records,
        "findings": uniq_findings,
    }


def migrate_legacy_tsv(tsv_path: Path | str, repo: Path | str) -> dict[str, Any]:
    """Migrate a legacy ``file:line`` ``operation.tsv`` ledger to symbol-keyed JSON.

    Resolves each row by ``(kind, module, qualname)``, ignoring the stale line
    number while preserving original line numbers, legacy state tokens, cited
    ``script::check`` strings, and header comments as metadata.
    """
    repo_path = Path(repo)
    sites = discover_sites(repo_path)
    by_sym: dict[tuple[str, str, str], SymbolSite] = {(s.kind, s.module, s.qualname): s for s in sites}
    audit = audit_repo(repo_path)
    rec_by_key = {(r["module"], r["qualname"], r["state"]): r for r in audit["records"]}

    comments: list[str] = []
    merged: dict[tuple[str, str, str], dict[str, Any]] = {}
    row_count = 0
    for lineno, raw in enumerate(Path(tsv_path).read_text().splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            comments.append(line)
            continue
        parts = [x.strip() for x in raw.split("\t")]
        if len(parts) != 2 or "::" not in parts[1]:
            raise Refuse(f"{tsv_path}:{lineno}: expected `<item>\\t<script>::<check>`")
        parsed = parse_legacy_cell(parts[0])
        if parsed is None:
            raise Refuse(f"{tsv_path}:{lineno}: not a legacy file:line operation row: {parts[0]!r}")
        sym_key = (parsed["kind"], parsed["module"], parsed["qualname"])
        site = by_sym.get(sym_key)
        if site is None:
            raise Refuse(
                f"{tsv_path}:{lineno}: symbol {parsed['module']}::{parsed['qualname']} ({parsed['kind']}) "
                "does not exist in repository"
            )
        mapped_state = LEGACY_STATE_MAP.get(parsed["state"])
        if mapped_state is None:
            raise Refuse(f"{tsv_path}:{lineno}: unknown legacy state {parsed['state']!r}")
        row_count += 1
        ck = cell_key(site.module, site.qualname, mapped_state)
        if ck not in merged:
            base = dict(rec_by_key[ck])
            base["legacy_source"] = {
                "file": str(tsv_path),
                "legacy_lines": [],
                "legacy_states": [],
                "legacy_items": [],
                "checks": [],
            }
            merged[ck] = base
        ls = merged[ck]["legacy_source"]
        if parsed["line"] not in ls["legacy_lines"]:
            ls["legacy_lines"].append(parsed["line"])
        if parsed["state"] not in ls["legacy_states"]:
            ls["legacy_states"].append(parsed["state"])
        if parts[0] not in ls["legacy_items"]:
            ls["legacy_items"].append(parts[0])
        if parts[1] not in ls["checks"]:
            ls["checks"].append(parts[1])

    if row_count == 0:
        raise Refuse(f"{tsv_path}: no legacy ledger rows found")
    return {
        "schema_version": SCHEMA_VERSION,
        "key_fields": ["module", "qualname", "state"],
        "lifecycle_states": list(LIFECYCLE_STATES),
        "source_comments": comments,
        "migrated_legacy_rows": row_count,
        "records": [merged[k] for k in sorted(merged)],
    }


def build_seed_ledger(repo: Path | str, legacy_tsv: Path | str | None = None) -> dict[str, Any]:
    """Build the full symbol-keyed seed ledger covering all discovered sites x 6 states."""
    audit = audit_repo(repo)
    records = {cell_key(r["module"], r["qualname"], r["state"]): r for r in audit["records"]}
    comments = [
        "# Symbol-keyed operation ledger generated by tools/audit/operation_runner.py.",
        "# Cell identity is (module, qualname, state); line numbers are informational only.",
    ]
    migrated_rows = 0
    if legacy_tsv is not None and Path(legacy_tsv).is_file():
        mig = migrate_legacy_tsv(legacy_tsv, repo)
        comments.extend(mig.get("source_comments", []))
        migrated_rows = mig["migrated_legacy_rows"]
        for rec in mig["records"]:
            ck = cell_key(rec["module"], rec["qualname"], rec["state"])
            if ck in records:
                records[ck]["legacy_source"] = rec["legacy_source"]
    return {
        "schema_version": SCHEMA_VERSION,
        "key_fields": ["module", "qualname", "state"],
        "lifecycle_states": list(LIFECYCLE_STATES),
        "source_comments": comments,
        "migrated_legacy_rows": migrated_rows,
        "records": [records[k] for k in sorted(records)],
    }


def validate_symbol_ledger(ledger: dict[str, Any], repo: Path | str) -> list[SymbolSite]:
    """Validate schema compliance, key uniqueness, and symbol resolution against ``repo``."""
    if not isinstance(ledger, dict):
        raise Refuse("ledger root must be a JSON object")
    if ledger.get("schema_version") != SCHEMA_VERSION:
        raise Refuse(f"unsupported schema_version: {ledger.get('schema_version')!r}")
    if ledger.get("key_fields") != ["module", "qualname", "state"]:
        raise Refuse(f"key_fields must be ['module', 'qualname', 'state'], got {ledger.get('key_fields')!r}")
    if ledger.get("lifecycle_states") != list(LIFECYCLE_STATES):
        raise Refuse(f"lifecycle_states must equal {list(LIFECYCLE_STATES)!r}")
    records = ledger.get("records")
    if not isinstance(records, list) or not records:
        raise Refuse("ledger records must be a non-empty list")
    sites = discover_sites(repo)
    by_sym = {(s.kind, s.module, s.qualname): s for s in sites}
    seen: set[tuple[str, str, str]] = set()
    for i, rec in enumerate(records):
        if not isinstance(rec, dict):
            raise Refuse(f"record {i}: expected object")
        for req in ("module", "qualname", "state", "kind", "classification", "release_owner", "release_paths", "verdict"):
            if req not in rec:
                raise Refuse(f"record {i}: missing required field {req!r}")
        mod, qual, st, kind = rec["module"], rec["qualname"], rec["state"], rec["kind"]
        if not isinstance(mod, str) or _LINE_KEY_RE.search(mod) or ":" in mod:
            raise Refuse(f"record {i}: module must be a symbol name without line numbers: {mod!r}")
        if not isinstance(qual, str) or _LINE_KEY_RE.search(qual) or ":" in qual:
            raise Refuse(f"record {i}: qualname must not contain line numbers: {qual!r}")
        if st not in LIFECYCLE_STATES:
            raise Refuse(f"record {i}: invalid lifecycle state {st!r}")
        ck = cell_key(mod, qual, st)
        if ck in seen:
            raise Refuse(f"record {i}: duplicate cell key {ck!r}")
        seen.add(ck)
        if (kind, mod, qual) not in by_sym:
            raise Refuse(f"record {i}: symbol ({kind}, {mod}, {qual}) not found in repository")
    return sites


# ---------------------------------------------------------------- controls & self-test

def _plant_clean_repo(root: Path) -> None:
    """Create a minimal clean package whose holds pair every acquire with release paths."""
    pkg = root / PKG
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "__init__.py").write_text(
        "from . import off_restore\n"
        "async def async_unload_entry(hass, entry):\n"
        "    await off_restore.async_unload(hass, entry, {}, final=False)\n"
        "async def async_remove_entry(hass, entry):\n"
        "    await off_restore.async_expire(hass, entry)\n"
    )
    (pkg / "const.py").write_text("PUMP_DUTY_MODES = ('off', 'observe', 'control')\n")
    (pkg / "log_latch.py").write_text("def log_held(key):\n    return key\n")
    (pkg / "off_restore.py").write_text(
        "def register_consumer(key, factory, write=None, *, stale=False, cooling=False):\n"
        "    pass\n"
        "def register_release(key, release, *, keeps=None):\n"
        "    pass\n"
        "async def async_arm(hass, entry, config, key):\n"
        "    return True\n"
        "async def async_mode_change(hass, entry, config, old, new):\n"
        "    return 0\n"
        "async def async_unload(hass, entry, config, *, final):\n"
        "    pass\n"
        "async def async_expire(hass, entry):\n"
        "    pass\n"
        "async def async_cycle(hass, entry, config, off, stale):\n"
        "    return 0\n"
    )
    (pkg / "actuator.py").write_text(
        "from . import off_restore\n"
        "from .log_latch import log_held\n"
        "ACTUATOR = 'demo_actuator'\n"
        "def _restorer(cfg):\n"
        "    return None\n"
        "off_restore.register_consumer(ACTUATOR, _restorer, stale=True, cooling=True)\n"
        "async def write_demo(hass, entry, cfg):\n"
        "    log_held('demo_hold')\n"
        "    if await off_restore.async_arm(hass, entry, cfg, ACTUATOR):\n"
        "        await hass.services.async_call('switch', 'turn_on', {'entity_id': 'switch.x'})\n"
    )
    (pkg / "coordinator.py").write_text(
        "from . import off_restore, actuator\n"
        "def _plan_let_go(coord):\n"
        "    return False\n"
        "def _space_let_go(coord):\n"
        "    return _plan_let_go(coord)\n"
        "class Coord:\n"
        "    async def async_set_mode(self, mode):\n"
        "        await off_restore.async_mode_change(None, None, {}, 'auto', mode)\n"
        "    async def _apply_action(self):\n"
        "        await off_restore.async_cycle(None, None, {}, False, True)\n"
        "        if _space_let_go(self):\n"
        "            return\n"
        "        await actuator.write_demo(None, None, {})\n"
    )


def self_test() -> tuple[int, list[str]]:
    """Run null controls, synthetic unreleased-hold perturbations, and migration tests."""
    arms = 0
    fails: list[str] = []

    def arm(name: str, got: Any, want: Any) -> None:
        nonlocal arms
        arms += 1
        if got != want:
            fails.append(f"operation_runner: {name}: got {got!r}, want {want!r}")

    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        clean = base / "clean"
        _plant_clean_repo(clean)

        # 1. Null control: properly paired acquire/release passes across all 6 states.
        res = audit_repo(clean)
        arm("null: clean paired repo has zero findings", res["findings"], [])
        arm("null: all 6 lifecycle states generated per symbol",
            len(res["records"]), len(res["sites"]) * len(LIFECYCLE_STATES))
        arm("null: every actuator record passes",
            sorted({r["verdict"] for r in res["records"] if r["classification"] == "actuator"}),
            ["pass"])

        # 2. Direct state-machine null control and perturbations.
        good_spec = HoldSpec("k", "m", "q", True, True, True, True, True, True, True, True)
        arm("null: paired HoldSpec passes all 6 lifecycle states", verify_state_machine(good_spec), [])
        bad_err = HoldSpec("k", "m", "q", True, True, True, True, False, True, True, True)
        arm("perturb: HoldSpec without error_exit retry flags error_exit",
            [(f.code, f.state) for f in verify_state_machine(bad_err)],
            [("error_exit_no_retry", "error_exit")])
        bad_upg = HoldSpec("k", "m", "q", True, True, True, True, True, False, True, True)
        arm("perturb: HoldSpec without post_upgrade recovery flags post_upgrade",
            [(f.code, f.state) for f in verify_state_machine(bad_upg)],
            [("post_upgrade_unreleased", "post_upgrade")])

        # 3. Perturbation: synthetic unregistered hold in temp copy.
        p1 = base / "p_unreg"
        shutil.copytree(clean, p1)
        act = p1 / PKG / "actuator.py"
        act.write_text(
            act.read_text()
            + "\nasync def orphan_hold(hass, entry, cfg):\n"
            "    await off_restore.async_arm(hass, entry, cfg, 'unregistered_key')\n"
        )
        f1 = audit_repo(p1)["findings"]
        arm("perturb: synthetic unregistered hold fails and names symbol",
            any(f.code == "unregistered_hold" and f.qualname == "orphan_hold" for f in f1), True)

        # 4. Perturbation: remove async_cycle retry trigger (error_exit unreleased).
        p2 = base / "p_no_cycle"
        shutil.copytree(clean, p2)
        coord = p2 / PKG / "coordinator.py"
        coord.write_text(
            coord.read_text().replace(
                "        await off_restore.async_cycle(None, None, {}, False, True)\n",
                "        pass\n",
            )
        )
        f2 = audit_repo(p2)["findings"]
        arm("perturb: missing async_cycle flags error_exit_no_retry",
            any(f.code == "error_exit_no_retry" and f.state == "error_exit" for f in f2), True)

        # 5. Perturbation: remove async_unload trigger.
        p3 = base / "p_no_unload"
        shutil.copytree(clean, p3)
        init_p = p3 / PKG / "__init__.py"
        init_p.write_text(init_p.read_text().replace("await off_restore.async_unload(hass, entry, {}, final=False)\n", "pass\n"))
        f3 = audit_repo(p3)["findings"]
        arm("perturb: missing async_unload flags missing_unload_release",
            any(f.code == "missing_unload_release" for f in f3), True)

        # 6. Perturbation: flip stale=True to stale=False on stale-gated actuator
        # (also exercised through a self.<method>() wrapper, matching coordinator.py).
        p4 = base / "p_stale_false"
        shutil.copytree(clean, p4)
        act4 = p4 / PKG / "actuator.py"
        act4.write_text(act4.read_text().replace("stale=True", "stale=False"))
        f4 = audit_repo(p4)["findings"]
        arm("perturb: stale=False under _space_let_go flags stale_unreleased_hold",
            any(f.code == "stale_unreleased_hold" for f in f4), True)
        p4b = base / "p_stale_self_hop"
        shutil.copytree(p4, p4b)
        coord4b = p4b / PKG / "coordinator.py"
        coord4b.write_text(
            coord4b.read_text().replace(
                "        await actuator.write_demo(None, None, {})\n",
                "        await self._call_demo()\n"
                "    async def _call_demo(self):\n"
                "        await actuator.write_demo(None, None, {})\n",
            )
        )
        f4b = audit_repo(p4b)["findings"]
        arm("perturb: stale=False behind self.<method>() hop flags stale_unreleased_hold",
            any(f.code == "stale_unreleased_hold" for f in f4b), True)

        # 7. Perturbation: unowned actuator write with no async_arm.
        p5 = base / "p_unowned"
        shutil.copytree(clean, p5)
        act5 = p5 / PKG / "actuator.py"
        act5.write_text(
            act5.read_text()
            + "\nasync def bare_write(hass):\n"
            "    await hass.services.async_call('switch', 'turn_off', {'entity_id': 'switch.y'})\n"
        )
        f5 = audit_repo(p5)["findings"]
        arm("perturb: bare unowned write flags unowned_write",
            any(f.code == "unowned_write" and f.qualname == "bare_write" for f in f5), True)

        # 8. Perturbation: self-owned hold class without release_blind caller.
        p6 = base / "p_self_owned"
        shutil.copytree(clean, p6)
        (p6 / PKG / "latch_switch.py").write_text(
            "class LatchSwitch:\n"
            "    def __init__(self):\n"
            "        self.owned = []\n"
            "    def turn_on(self, eid):\n"
            "        self.owned.append(eid)\n"
        )
        f6 = audit_repo(p6)["findings"]
        arm("perturb: self-owned hold without release flags unregistered_hold",
            any(f.code == "unregistered_hold" and f.qualname == "LatchSwitch.turn_on" for f in f6), True)

        # 9. Refactor invariance: shift every line by +50 and verify identical symbol keys.
        shifted = base / "shifted"
        shutil.copytree(clean, shifted)
        act_s = shifted / PKG / "actuator.py"
        act_s.write_text("# padding\n" * 50 + act_s.read_text())
        clean_seed = build_seed_ledger(clean)
        shifted_seed = build_seed_ledger(shifted)
        clean_keys = [(r["module"], r["qualname"], r["state"]) for r in clean_seed["records"]]
        shifted_keys = [(r["module"], r["qualname"], r["state"]) for r in shifted_seed["records"]]
        arm("refactor: shifting lines by +50 keeps symbol keys identical", shifted_keys, clean_keys)
        arm("refactor: symbol ledger validates cleanly after line shift",
            len(validate_symbol_ledger(clean_seed, shifted)), len(res["sites"]))

        # 10. Migration compat shim: legacy file:line ledger with stale line numbers migrates cleanly.
        legacy = base / "legacy.tsv"
        legacy.write_text(
            "# Legacy seed comment\n"
            f"write {PKG}/actuator.py:999 write_demo domain=switch | idle\ttests/demo.py::c1\n"
            f"hold {PKG}/actuator.py:888 write_demo | baseline\ttests/demo.py::c2\n"
        )
        migrated = migrate_legacy_tsv(legacy, shifted)
        arm("migrate: stale line numbers resolve to current symbol",
            [(r["module"], r["qualname"], r["state"]) for r in migrated["records"]],
            [("heatpump_optimizer.actuator", "write_demo", "idle")])
        arm("migrate: preserves legacy checks, lines, states, and comments",
            (
                migrated["records"][0]["legacy_source"]["checks"],
                migrated["records"][0]["legacy_source"]["legacy_lines"],
                migrated["records"][0]["legacy_source"]["legacy_states"],
                migrated["source_comments"],
            ),
            (["tests/demo.py::c1", "tests/demo.py::c2"], [999, 888], ["idle", "baseline"], ["# Legacy seed comment"]))

        # 11. Refusals: unknown symbol, duplicate key, invalid state, and file:line key.
        bad_legacy = base / "bad.tsv"
        bad_legacy.write_text(f"write {PKG}/actuator.py:1 no_such_fn domain=switch | idle\ttests/x.py::y\n")
        try:
            migrate_legacy_tsv(bad_legacy, clean)
            arm("refuse: unknown symbol in legacy migration raises Refuse", False, True)
        except Refuse:
            arm("refuse: unknown symbol in legacy migration raises Refuse", True, True)

        dup_ledger = {
            **clean_seed,
            "records": [clean_seed["records"][0], clean_seed["records"][0]],
        }
        try:
            validate_symbol_ledger(dup_ledger, clean)
            arm("refuse: duplicate (module, qualname, state) raises Refuse", False, True)
        except Refuse:
            arm("refuse: duplicate (module, qualname, state) raises Refuse", True, True)

        line_ledger = {
            **clean_seed,
            "records": [{**clean_seed["records"][0], "module": "actuator.py:10"}],
        }
        try:
            validate_symbol_ledger(line_ledger, clean)
            arm("refuse: file:line in module raises Refuse", False, True)
        except Refuse:
            arm("refuse: file:line in module raises Refuse", True, True)

        bad_state_ledger = {
            **clean_seed,
            "records": [{**clean_seed["records"][0], "state": "running"}],
        }
        try:
            validate_symbol_ledger(bad_state_ledger, clean)
            arm("refuse: unknown lifecycle state raises Refuse", False, True)
        except Refuse:
            arm("refuse: unknown lifecycle state raises Refuse", True, True)

    # 12. Live repository smoke controls (real round-11 legacy ledger migrates cleanly).
    root = Path(__file__).resolve().parents[2]
    r11 = root / "dev/audit/rounds/round11/product-reads/operation.tsv"
    if r11.is_file():
        mig_live = migrate_legacy_tsv(r11, root)
        arm("live: round-11 operation.tsv migrates all 12 rows without line-shift failure",
            mig_live["migrated_legacy_rows"], 12)
        arm("live: round-11 operation.tsv preserves all 5 distinct check citations",
            len({c for r in mig_live["records"] for c in r["legacy_source"]["checks"]}), 5)
    r12 = root / "dev/audit/rounds/round12/product-reads/operation-symbols.json"
    if r12.is_file():
        loaded = json.loads(r12.read_text())
        arm("live: round-12 symbol seed ledger validates cleanly",
            len(validate_symbol_ledger(loaded, root)) > 0, True)

    return arms, fails


def _print_findings(audit: dict[str, Any], as_json: bool) -> None:
    findings: list[HoldFinding] = audit["findings"]
    if as_json:
        print(
            json.dumps(
                {
                    "sites": len(audit["sites"]),
                    "call_sites": sum(len(s.call_sites) for s in audit["sites"]),
                    "lifecycle_states": list(LIFECYCLE_STATES),
                    "records": len(audit["records"]),
                    "gaps": len(findings),
                    "findings": [dataclasses.asdict(f) for f in findings],
                },
                indent=2,
            )
        )
        return
    for f in findings:
        print(f.format())
    print(
        f"RESULT runner=operation sites={len(audit['sites'])} "
        f"call_sites={sum(len(s.call_sites) for s in audit['sites'])} "
        f"cells={len(audit['records'])} gaps={len(findings)}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan")
    p_scan.add_argument("--repo", default=".")
    p_scan.add_argument("--json", action="store_true")

    p_run = sub.add_parser("run")
    p_run.add_argument("--repo", default=".")
    p_run.add_argument("--ledger")
    p_run.add_argument("--report-only", action="store_true")
    p_run.add_argument("--json", action="store_true")

    p_mig = sub.add_parser("migrate")
    p_mig.add_argument("--legacy", required=True)
    p_mig.add_argument("--repo", default=".")
    p_mig.add_argument("--out")
    p_mig.add_argument("--format", choices=("json", "tsv"), default="json")

    p_seed = sub.add_parser("write-seed")
    p_seed.add_argument("--repo", default=".")
    p_seed.add_argument("--legacy")
    p_seed.add_argument("--out", required=True)

    p_ver = sub.add_parser("verify")
    p_ver.add_argument("--ledger", required=True)
    p_ver.add_argument("--repo", default=".")

    sub.add_parser("schema")

    args = ap.parse_args(argv)
    try:
        if args.cmd == "schema":
            print(json.dumps(schema(), indent=2))
            return 0
        if args.cmd == "scan":
            audit = audit_repo(args.repo)
            if args.json:
                print(
                    json.dumps(
                        {
                            "sites": [
                                {
                                    "kind": s.kind,
                                    "module": s.module,
                                    "qualname": s.qualname,
                                    "domain": s.domain,
                                    "path": s.path,
                                    "call_sites": [dataclasses.asdict(c) for c in s.call_sites],
                                }
                                for s in audit["sites"]
                            ],
                            "holds": [dataclasses.asdict(r) for r in audit["holds"]["registrations"]],
                            "triggers": audit["holds"]["triggers"],
                            "self_owned": [dataclasses.asdict(so) for so in audit["holds"]["self_owned"]],
                        },
                        indent=2,
                    )
                )
            else:
                for s in audit["sites"]:
                    dom = f" domain={s.domain}" if s.kind == "write" else ""
                    print(f"{s.kind} {s.module}::{s.qualname}{dom}\tcalls={len(s.call_sites)}")
                print(
                    f"SCAN sites={len(audit['sites'])} "
                    f"call_sites={sum(len(s.call_sites) for s in audit['sites'])} "
                    f"holds={len(audit['holds']['registrations'])} "
                    f"self_owned={len(audit['holds']['self_owned'])}"
                )
            return 0
        if args.cmd == "run":
            if args.ledger:
                validate_symbol_ledger(json.loads(Path(args.ledger).read_text()), args.repo)
            audit = audit_repo(args.repo)
            _print_findings(audit, args.json)
            if args.report_only:
                return 0
            return 1 if audit["findings"] else 0
        if args.cmd == "migrate":
            mig = migrate_legacy_tsv(args.legacy, args.repo)
            if args.format == "tsv":
                lines = [
                    "# Migrated symbol-keyed TSV (cell identity: module::qualname | state).",
                    *mig.get("source_comments", []),
                ]
                for rec in mig["records"]:
                    cell = format_symbol_cell(
                        rec["kind"], rec["module"], rec["qualname"], rec["state"], rec["domain"]
                    )
                    for chk in rec["legacy_source"]["checks"]:
                        lines.append(f"{cell}\t{chk}")
                text = "\n".join(lines) + "\n"
            else:
                text = json.dumps(mig, indent=2) + "\n"
            if args.out:
                out_p = Path(args.out)
                out_p.parent.mkdir(parents=True, exist_ok=True)
                out_p.write_text(text)
            else:
                print(text, end="")
            return 0
        if args.cmd == "write-seed":
            seed = build_seed_ledger(args.repo, args.legacy)
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(seed, indent=2) + "\n")
            print(
                f"WROTE {out_p} records={len(seed['records'])} "
                f"migrated_legacy_rows={seed['migrated_legacy_rows']}"
            )
            return 0
        if args.cmd == "verify":
            sites = validate_symbol_ledger(json.loads(Path(args.ledger).read_text()), args.repo)
            print(f"VERIFIED {args.ledger} sites={len(sites)}")
            return 0
    except (Refuse, census.Refuse, OSError, SyntaxError, json.JSONDecodeError) as err:
        print(f"REFUSE: {err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
