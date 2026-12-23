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
    "off": "idle",
}

# The product_reads.py pass tokens each canonical lifecycle state observes.
LIFECYCLE_TO_TOKENS: dict[str, tuple[str, ...]] = {
    st: tuple(tok for tok, mapped in LEGACY_STATE_MAP.items() if mapped == st) for st in LIFECYCLE_STATES
}

RELEASE_TRIGGERS: tuple[str, ...] = (
    "async_mode_change",
    "async_unload",
    "async_expire",
    "async_cycle",
)

# The one predicate the cycle asks whether the plan is stale; what other functions return on a
# stale plan is derived from it.
STALE_PREDICATE = "_plan_let_go"
LAZY_IMPORT = "_async_lazy"  # ``await _async_lazy(hass, "off_restore")`` is that module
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


_UNKNOWN = object()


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
    """A statically resolved ``off_restore`` consumer or release registration."""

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
    """One key one ``off_restore.async_arm`` call arms; ``key`` is None when no caller resolves it."""

    key: str | None
    raw_key: str
    module: str
    qualname: str
    line: int
    stale_gated: bool


@dataclasses.dataclass(frozen=True)
class SelfOwnedHold:
    """A class managing a persisted ``self.owned`` hold list directly."""

    module: str
    class_name: str
    acquire_qualname: str
    release_methods: tuple[str, ...]
    has_cycle_release: bool
    has_unload_release: bool


@dataclasses.dataclass(frozen=True)
class HoldFinding:
    """One unreleased-hold or lifecycle gap found by verification."""

    code: str
    module: str
    qualname: str
    state: str
    detail: str
    key: str | None = None

    def format(self) -> str:
        return f"UNRELEASED [{self.code}] {self.module}::{self.qualname} | {self.state}: {self.detail}"


@dataclasses.dataclass(frozen=True)
class HoldSpec:
    """The automated exits one hold has; ``verify_hold`` names the states a missing one strands."""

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


Fn = tuple[str, str]  # (module, qualname)
Target = tuple[str, str, str]  # ("module" | "function" | "class" | "instance", module, qualname)
_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _stored_names(*nodes: ast.AST) -> set[str]:
    return {n.id for root in nodes for n in ast.walk(root) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)}


class Package:
    """The parsed package: names resolved to ``(module, qualname)``, and every reference between functions.

    A reference resolves through imports, module and local bindings, ``self``, annotated
    parameters, constructor calls and ``LAZY_IMPORT``. One it cannot follow is left out:
    two functions are never joined because their short names agree.
    """

    def __init__(self, repo: Path | str) -> None:
        repo_path = Path(repo)
        self.trees = {
            module_of_path(census.rel(repo_path, p)): (census.rel(repo_path, p), census.parse(p))
            for p in census.pkg_files(repo_path)
        }
        self.root = PKG.rsplit("/", 1)[-1]
        self.restore = f"{self.root}.off_restore"
        self.names: dict[str, dict[str, list[Any]]] = {}
        self.nodes: dict[Fn, ast.AST] = {}
        self.children: dict[Fn, list[ast.AST]] = collections.defaultdict(list)
        self._attr_exprs: dict[tuple[str, str, str], list[tuple[Fn, ast.AST]]] = collections.defaultdict(list)
        self._locals: dict[Fn, dict[str, list[Any]]] = {}
        self._resolved: dict[tuple[Fn, int], Target | None] = {}
        for mod, (_rel, tree) in self.trees.items():
            for node, qual in census.scoped(tree):
                self.children[(mod, qual)].append(node)
                if isinstance(node, (*_FUNCS, ast.ClassDef)):
                    self.nodes[(mod, node.name if qual == "<module>" else f"{qual}.{node.name}")] = node
            self.names[mod] = self._bindings((mod, "<module>"))
        for fn in list(self.nodes):
            cls = self.enclosing_class(fn)
            if cls:
                for node in self.children[fn]:
                    if isinstance(node, (ast.Assign, ast.AnnAssign)):
                        for tgt in node.targets if isinstance(node, ast.Assign) else [node.target]:
                            if isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id == "self" and node.value:
                                self._attr_exprs[(*cls, tgt.attr)].append((fn, node.value))
        self.flows = {stale: Flow(self, stale) for stale in (True, None)}
        self.edges: dict[Fn, list[tuple[Fn, ast.AST]]] = collections.defaultdict(list)
        self.callers: dict[Fn, list[tuple[Fn, ast.AST]]] = collections.defaultdict(list)
        self.calls: dict[Fn, list[tuple[Fn, ast.Call | None]]] = collections.defaultdict(list)
        for fn, nodes in list(self.children.items()):
            call_of = {id(n.func): n for n in nodes if isinstance(n, ast.Call)}
            for node in nodes:
                if not isinstance(node, (ast.Name, ast.Attribute)) or not isinstance(node.ctx, ast.Load):
                    continue
                got = self.function(self.resolve(fn, node))
                if got is not None:
                    self.edges[fn].append((got, node))
                    self.callers[got].append((fn, node))
                    self.calls[got].append((fn, call_of.get(id(node))))

    # -------------------------------------------------------- name resolution

    def _bindings(self, fn: Fn) -> dict[str, list[Any]]:
        """Name -> what binds it in ``fn``'s own scope; several different targets resolve to none."""
        mod, qual = fn
        out: dict[str, list[Any]] = collections.defaultdict(list)
        node = self.nodes.get(fn)
        if isinstance(node, _FUNCS):
            args = [*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs]
            for i, a in enumerate(args):
                cls = self.enclosing_class(fn)
                out[a.arg].append(("instance", *cls) if i == 0 and cls and a.arg == "self" else ("annotation", a.annotation))
        assigned: set[int] = set()
        for n in self.children[fn]:
            if isinstance(n, (*_FUNCS, ast.ClassDef)):
                kind = "class" if isinstance(n, ast.ClassDef) else "function"
                out[n.name].append((kind, mod, n.name if qual == "<module>" else f"{qual}.{n.name}"))
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    src = (n.module or "") if isinstance(n, ast.ImportFrom) else a.name
                    if isinstance(n, ast.ImportFrom) and n.level == 1:
                        src = f"{self.root}.{src}" if src else self.root
                    src = src.removeprefix(PKG_PREFIX.replace("/", "."))
                    if isinstance(n, ast.ImportFrom):
                        out[a.asname or a.name].append(("from", src, a.name))
                    elif a.asname or "." not in a.name:
                        out[a.asname or a.name].append(("module", src, ""))
            elif isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
                targets = n.targets if isinstance(n, ast.Assign) else [n.target]
                if len(targets) == 1 and isinstance(targets[0], ast.Name) and n.value is not None:
                    assigned.add(id(targets[0]))
                    out[targets[0].id].append(("expr", n.value))
        for n in self.children[fn]:
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store) and id(n) not in assigned:
                out[n.id].append(("unknown",))
        return dict(out)

    def enclosing_class(self, fn: Fn) -> Fn | None:
        parent = (fn[0], fn[1].rpartition(".")[0])
        return parent if isinstance(self.nodes.get(parent), ast.ClassDef) else None

    def lookup(self, mod: str, name: str, depth: int = 0) -> Target | None:
        """What ``name`` is at ``mod``'s module level, following imports."""
        if depth > 8:
            return None
        if mod == self.root and f"{mod}.{name}" in self.trees and name not in self.names[mod]:
            return ("module", f"{mod}.{name}", "")
        return self._one((mod, "<module>"), self.names.get(mod, {}).get(name, []), depth)

    def _one(self, fn: Fn, binds: list[Any], depth: int = 0) -> Target | None:
        got = set()
        for b in binds:
            if b[0] == "from":
                sub = f"{b[1]}.{b[2]}"
                got.add(("module", sub, "") if sub in self.trees else self.lookup(b[1], b[2], depth + 1) if b[1] in self.trees else None)
            elif b[0] == "module":
                got.add(b if b[1] in self.trees else None)
            elif b[0] == "expr":
                got.add(self.resolve(fn, b[1]))
            elif b[0] == "annotation":
                got.add(self._annotated(fn, b[1]))
            else:
                got.add(None if b[0] == "unknown" else b)
        return got.pop() if len(got) == 1 else None

    def _annotated(self, fn: Fn, ann: ast.AST | None) -> Target | None:
        if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
            try:
                ann = ast.parse(ann.value, mode="eval").body
            except SyntaxError:
                return None
        if isinstance(ann, ast.BinOp):
            sides = [s for s in (ann.left, ann.right) if not (isinstance(s, ast.Constant) and s.value is None)]
            ann = sides[0] if len(sides) == 1 else None
        got = self.resolve((fn[0], "<module>"), ann) if isinstance(ann, (ast.Name, ast.Attribute)) else None
        return ("instance", got[1], got[2]) if got and got[0] == "class" else None

    def _member(self, cls: Fn, name: str, depth: int = 0) -> Target | None:
        node = self.nodes.get((cls[0], f"{cls[1]}.{name}"))
        if node is not None:
            return ("class" if isinstance(node, ast.ClassDef) else "function", cls[0], f"{cls[1]}.{name}")
        got = {self.resolve(fn, e) for fn, e in self._attr_exprs.get((*cls, name), ()) if not (isinstance(e, ast.Constant) and e.value is None)}
        if got:
            return got.pop() if len(got) == 1 else None
        for base in getattr(self.nodes.get(cls), "bases", ()) if depth < 8 else ():
            b = self.resolve((cls[0], "<module>"), base)
            found = self._member((b[1], b[2]), name, depth + 1) if b and b[0] == "class" else None
            if found:
                return found
        return None

    def resolve(self, fn: Fn, expr: ast.AST | None) -> Target | None:
        key = (fn, id(expr))
        if key not in self._resolved:
            self._resolved[key] = None  # a name bound to itself resolves to nothing
            self._resolved[key] = self._resolve(fn, expr)
        return self._resolved[key]

    def _resolve(self, fn: Fn, expr: ast.AST | None) -> Target | None:
        mod, qual = fn
        if isinstance(expr, (ast.Await, ast.NamedExpr)):
            return self.resolve(fn, expr.value)
        if isinstance(expr, ast.Name):
            scope = qual
            while scope and scope != "<module>":
                if isinstance(self.nodes.get((mod, scope)), _FUNCS):
                    if (mod, scope) not in self._locals:
                        self._locals[(mod, scope)] = self._bindings((mod, scope))
                    binds = self._locals[(mod, scope)].get(expr.id)
                    if binds:
                        return self._one((mod, scope), binds)
                scope = scope.rpartition(".")[0]
            return self.lookup(mod, expr.id)
        if isinstance(expr, ast.Attribute):
            base = self.resolve(fn, expr.value)
            if base is None or base[0] == "function":
                return None
            return self.lookup(base[1], expr.attr) if base[0] == "module" else self._member((base[1], base[2]), expr.attr)
        if isinstance(expr, ast.Call):
            if census.fname(expr) == LAZY_IMPORT and len(expr.args) == 2 and isinstance(expr.args[1], ast.Constant):
                sub = f"{self.root}.{expr.args[1].value}"
                return ("module", sub, "") if sub in self.trees else None
            got = self.resolve(fn, expr.func)
            if got and got[0] == "class":
                return ("instance", got[1], got[2])
            if got and got[0] == "function":
                return self._annotated((got[1], got[2]), getattr(self.nodes.get((got[1], got[2])), "returns", None))
        return None

    def function(self, got: Target | None) -> Fn | None:
        """The function a reference to ``got`` can run (a class runs its ``__init__``)."""
        if got and got[0] == "class":
            got = self._member((got[1], got[2]), "__init__")
        return (got[1], got[2]) if got and got[0] == "function" else None

    # -------------------------------------------------------- argument values

    def _const(self, fn: Fn, expr: ast.AST | None) -> Any:
        """A constant ``expr`` evaluates to, or ``_UNKNOWN``."""
        for _ in range(8):
            if isinstance(expr, ast.Constant):
                return expr.value
            mod = fn[0]
            if isinstance(expr, ast.Attribute):
                base = self.resolve(fn, expr.value)
                if not base or base[0] != "module":
                    return _UNKNOWN
                mod, name = base[1], expr.attr
            elif isinstance(expr, ast.Name):
                name = expr.id
            else:
                return _UNKNOWN
            binds = self.names.get(mod, {}).get(name, [])
            if len(binds) != 1 or binds[0][0] not in ("expr", "from"):
                return _UNKNOWN
            if binds[0][0] == "expr":
                fn, expr = (mod, "<module>"), binds[0][1]
            else:
                fn, expr = (binds[0][1], "<module>"), ast.Name(id=binds[0][2], ctx=ast.Load())
        return _UNKNOWN

    def argument_values(self, fn: Fn, exprs: list[ast.AST | None], depth: int = 0) -> list[tuple[list[Any], list[tuple[Fn, ast.AST]]]]:
        """Each set of values ``exprs`` take in ``fn``, one per call supplying its parameters, with those calls."""
        node = self.nodes.get(fn)
        args = node.args if isinstance(node, _FUNCS) else None
        pos = [a.arg for a in (*args.posonlyargs, *args.args)] if args else []
        params = {*pos, *(a.arg for a in args.kwonlyargs)} if args else set()
        used = [e.id if isinstance(e, ast.Name) and e.id in params else None for e in exprs]
        if not any(used):
            return [([self._const(fn, e) for e in exprs], [])]
        out = []
        defaults = dict(zip(reversed(pos), reversed(args.defaults))) | {a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults) if d}
        offset = 1 if self.enclosing_class(fn) and pos[:1] == ["self"] else 0
        rebound = params & _stored_names(*node.body)
        for caller, call in self.calls[fn] if depth < 4 and not rebound else ():
            given: dict[str, ast.AST] = {}
            if call is not None and not any(isinstance(a, ast.Starred) for a in call.args) and all(k.arg for k in call.keywords):
                given = dict(zip(pos[offset:], call.args)) | {k.arg: k.value for k in call.keywords if k.arg}
            for vals, via in self.argument_values(caller, [given.get(u) if u else None for u in used], depth + 1):
                row = [
                    self._const(fn, e) if u is None else v if u in given else self._const(fn, defaults.get(u) if call is not None else None)
                    for e, u, v in zip(exprs, used, vals)
                ]
                out.append((row, [(caller, call.func if call is not None else None), *via]))
        return out or [([_UNKNOWN if u else self._const(fn, e) for e, u in zip(exprs, used)], [])]

    # -------------------------------------------------------- reachability

    def skipped(self, fn: Fn, node: ast.AST) -> bool:
        """True when ``fn`` runs ``node`` on a fresh plan and never on a stale one."""
        return id(node) in self.flows[True].skips(fn) and not self.dead(fn, node)

    def dead(self, fn: Fn, node: ast.AST) -> bool:
        return id(node) in self.flows[None].skips(fn)

    def reach(self, roots: Any, *, stale: bool = False) -> set[Fn]:
        """Functions reached from ``roots``; ``stale`` leaves out the calls a stale plan skips."""
        seen, queue = set(roots), collections.deque(roots)
        while queue:
            fn = queue.popleft()
            for callee, node in self.edges[fn]:
                if callee not in seen and not self.dead(fn, node) and not (stale and self.skipped(fn, node)):
                    seen.add(callee)
                    queue.append(callee)
        return seen

    def ancestors(self, fns: Any, stop: Any = ()) -> set[Fn]:
        seen, queue = set(fns), collections.deque(fns)
        while queue:
            fn = queue.popleft()
            if fn not in stop:
                for caller, _node in self.callers[fn]:
                    if caller not in seen:
                        seen.add(caller)
                        queue.append(caller)
        return seen

    def stale_stopped(self) -> set[Fn]:
        """Functions the cycle runs on a fresh plan and cannot reach on a stale one.

        The cycle is every function with a call a stale plan skips, and whatever leads to
        one. A writer a stale-guarded branch and an unguarded one both reach still runs.
        """
        guards = {fn for fn in self.edges if any(self.skipped(fn, n) for _c, n in self.edges[fn])}
        cycle = self.ancestors(guards)
        roots = {fn for fn in cycle if not self.callers[fn]}
        for fn in sorted(cycle):  # a call cycle nothing enters still runs
            if fn not in self.reach(roots):
                roots.add(fn)
        return self.reach(roots) - self.reach(roots, stale=True)


class Flow:
    """Which nodes of a function never run while ``STALE_PREDICATE`` returns ``stale`` (None: unknown)."""

    def __init__(self, pkg: Package, stale: bool | None) -> None:
        self.pkg, self.stale = pkg, stale
        self._done: dict[Fn, tuple[set[int], bool | None]] = {}

    def skips(self, fn: Fn) -> set[int]:
        return self._run(fn)[0]

    def _run(self, fn: Fn) -> tuple[set[int], bool | None]:
        if fn not in self._done:
            self._done[fn] = (set(), None)  # a recursive call's result is unknown
            node = self.pkg.nodes.get(fn)
            if isinstance(node, _FUNCS):
                walk = _FlowWalk(self, fn)
                nested = [n for n in ast.walk(node) if isinstance(n, (ast.Nonlocal, ast.Global))]
                walk.untracked = {name for n in nested for name in n.names}
                if not walk.block(node.body, {}):
                    walk.returns.add(False)
                self._done[fn] = (walk.skip, walk.returns.pop() if len(walk.returns) == 1 else None)
        return self._done[fn]

    def result(self, fn: Fn | None) -> bool | None:
        """The truth of what a call to ``fn`` returns, or None."""
        if fn is None:
            return None
        return self.stale if fn[1] == STALE_PREDICATE else self._run(fn)[1]


class _FlowWalk:
    """One function's statements in order, with the truth of its local names."""

    def __init__(self, flow: Flow, fn: Fn) -> None:
        self.flow, self.fn = flow, fn
        self.skip: set[int] = set()
        self.returns: set[bool | None] = set()
        self.untracked: set[str] = set()

    def _mark(self, *nodes: ast.AST) -> None:
        self.skip.update(id(n) for root in nodes for n in ast.walk(root))

    def _set(self, env: dict[str, bool | None], names: set[str], value: bool | None = None) -> None:
        for name in names:
            env[name] = None if name in self.untracked else value

    def expr(self, node: ast.AST | None, env: dict[str, bool | None]) -> bool | None:
        """Walk ``node`` in evaluation order and return its truth, or None."""
        if node is None:
            return None
        if isinstance(node, ast.Constant):
            return bool(node.value)
        if isinstance(node, ast.Name):
            return env.get(node.id)
        if isinstance(node, ast.BoolOp):
            stop, seen = isinstance(node.op, ast.Or), []
            for i, value in enumerate(node.values):
                seen.append(self.expr(value, env))
                if seen[-1] is stop:
                    self._mark(*node.values[i + 1:])
                    return stop
            return None if None in seen else not stop
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            got = self.expr(node.operand, env)
            return None if got is None else not got
        if isinstance(node, ast.IfExp):
            test = self.expr(node.test, env)
            if test is not None:
                self._mark(node.orelse if test else node.body)
                return self.expr(node.body if test else node.orelse, env)
            a, b = self.expr(node.body, env), self.expr(node.orelse, env)
            return a if a is b else None
        if isinstance(node, ast.NamedExpr):
            got = self.expr(node.value, env)
            self._set(env, {node.target.id}, got)
            return got
        if isinstance(node, ast.Await):
            return self.expr(node.value, env)
        if isinstance(node, ast.Lambda):
            shadowed = {a.arg for a in ast.walk(node.args) if isinstance(a, ast.arg)}
            self.expr(node.body, {k: v for k, v in env.items() if k not in shadowed})
            return None
        for child in ast.iter_child_nodes(node):
            self.expr(child, env)
        if isinstance(node, ast.Call):
            got = self.flow.pkg.resolve(self.fn, node.func)
            return self.flow.result((got[1], got[2])) if got and got[0] == "function" else None
        return None

    def block(self, body: list[ast.stmt], env: dict[str, bool | None]) -> bool:
        """Walk ``body``; True when no path runs past it."""
        for i, stmt in enumerate(body):
            if self.stmt(stmt, env):
                self._mark(*body[i + 1:])
                return True
        return False

    def _branches(self, bodies: list[list[ast.stmt]], env: dict[str, bool | None]) -> bool:
        """Walk alternatives from one state; what follows sees only what those that fall through agree on."""
        envs = []
        for body in bodies:
            sub = dict(env)
            if not self.block(body, sub):
                envs.append(sub)
        env_names = {k for e in envs for k in e}
        env.update({k: envs[0].get(k) if len({e.get(k) for e in envs}) == 1 else None for k in env_names})
        return not envs

    def stmt(self, s: ast.stmt, env: dict[str, bool | None]) -> bool:
        if isinstance(s, ast.Return):
            self.returns.add(False if s.value is None else self.expr(s.value, env))
            return True
        if isinstance(s, (ast.Raise, ast.Break, ast.Continue)):
            for child in ast.iter_child_nodes(s):
                self.expr(child, env)
            return True
        if isinstance(s, ast.If):
            test = self.expr(s.test, env)
            if test is not None:
                self._mark(*(s.orelse if test else s.body))
                return self.block(s.body if test else s.orelse, env)
            return self._branches([s.body, s.orelse], env)
        if isinstance(s, (ast.For, ast.AsyncFor, ast.While)):
            self.expr(s.iter if not isinstance(s, ast.While) else None, env)
            self._set(env, _stored_names(s))
            if isinstance(s, ast.While) and self.expr(s.test, env) is False:
                self._mark(*s.body)
            else:
                self._branches([s.body, []], env)
            self._branches([s.orelse, []], env)
            return False
        if isinstance(s, (ast.Try, ast.TryStar)):
            entry = {**env, **dict.fromkeys(_stored_names(*s.body))}
            done = self.block([*s.body, *s.orelse], env)
            falls = [] if done else [env.copy()]
            for h in s.handlers:
                sub = dict(entry)
                if not self.block(h.body, sub):
                    falls.append(sub)
            env.update({k: falls[0].get(k) if len({e.get(k) for e in falls}) == 1 else None for k in {k for e in falls for k in e}})
            if s.finalbody:
                self._set(env, _stored_names(s))
            return self.block(s.finalbody, env) or not falls
        if isinstance(s, (ast.With, ast.AsyncWith)):
            for item in s.items:
                self.expr(item.context_expr, env)
            swallows = any("suppress" in ast.unparse(i.context_expr) for i in s.items)
            before = _stored_names(s) if swallows else set()
            done = self.block(s.body, env)
            self._set(env, before)
            return done and not swallows
        if isinstance(s, ast.Match):
            self.expr(s.subject, env)
            self._set(env, _stored_names(s))
            self._branches([*(c.body for c in s.cases), []], env)
            return False
        if isinstance(s, (*_FUNCS, ast.ClassDef)):
            return False  # its body is its own function
        value = self.expr(getattr(s, "value", None), env) if isinstance(s, (ast.Assign, ast.AnnAssign, ast.Expr)) else None
        if isinstance(s, (ast.Assign, ast.AnnAssign)):
            targets = s.targets if isinstance(s, ast.Assign) else [s.target]
            for t in targets:
                self._set(env, _stored_names(t), value if isinstance(t, ast.Name) else None)
        elif not isinstance(s, ast.Expr):
            for child in ast.iter_child_nodes(s):
                self.expr(child, env)
            self._set(env, _stored_names(s))
        return False


def discover_sites(repo: Path | str | Package) -> list[SymbolSite]:
    """Discover all write and hold sites grouped by ``(kind, module, qualname)``."""
    pkg = repo if isinstance(repo, Package) else None
    trees = pkg.trees if pkg else {
        module_of_path(census.rel(Path(repo), p)): (census.rel(Path(repo), p), census.parse(p)) for p in census.pkg_files(Path(repo))
    }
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
    """Map ``relpath:lineno`` -> ``module::qualname`` for runtime tracers, the innermost scope on the line."""
    out: dict[str, tuple[int, str]] = {}
    for p in census.pkg_files(Path(repo)):
        relpath = census.rel(Path(repo), p)
        for node, qual in census.scoped(census.parse(p)):
            line = getattr(node, "lineno", None)
            depth = 0 if qual == "<module>" else 1 + qual.count(".")
            if isinstance(line, int) and depth > out.get(f"{relpath}:{line}", (-1, ""))[0]:
                out[f"{relpath}:{line}"] = (depth, f"{module_of_path(relpath)}::{qual}")
    return {site: symbol for site, (_depth, symbol) in out.items()}


def _restore_calls(pkg: Package, name: str) -> list[tuple[Fn, ast.Call]]:
    """Live calls, outside ``off_restore`` itself, that resolve to its function ``name``."""
    return [
        (fn, call) for fn, call in pkg.calls[(pkg.restore, name)]
        if call is not None and fn[0] != pkg.restore and not pkg.dead(fn, call.func)
    ]


def _argument(call: ast.Call, index: int, name: str) -> ast.AST | None:
    if len(call.args) > index:
        return call.args[index]
    return next((k.value for k in call.keywords if k.arg == name), None)


def _discover_registrations(pkg: Package) -> list[HoldRegistration]:
    regs: dict[tuple[str, str], HoldRegistration] = {}
    for kind, name in (("consumer", "register_consumer"), ("release", "register_release")):
        for fn, call in _restore_calls(pkg, name):
            kw = {k.arg: k.value for k in call.keywords if k.arg}
            for (key, stale, cooling), via in pkg.argument_values(fn, [_argument(call, 0, "key"), kw.get("stale"), kw.get("cooling")]):
                if isinstance(key, str):
                    (mod, qual), node = via[0] if via else (fn, call)
                    keeps = kw.get("keeps")
                    regs.setdefault((key, mod), HoldRegistration(
                        key=key, kind=kind, module=mod, qualname=qual, stale=stale is True, cooling=cooling is True,
                        has_keeps=keeps is not None and not (isinstance(keeps, ast.Constant) and keeps.value is None),
                        line=node.lineno if node is not None else call.lineno,
                    ))
    return sorted(regs.values(), key=lambda r: (r.key, r.module, r.qualname))


def _discover_arms(pkg: Package, stopped: set[Fn]) -> list[ArmSite]:
    """Every key each ``async_arm`` call arms. A parameter's keys are the ones its callers pass."""
    arms = set()
    for fn, call in _restore_calls(pkg, "async_arm"):
        expr = _argument(call, 3, "key")
        for (key,), via in pkg.argument_values(fn, [expr]):
            gated = any(f in stopped or (n is not None and pkg.skipped(f, n)) for f, n in [(fn, call.func), *via])
            arms.add(ArmSite(
                key=key if isinstance(key, str) else None, raw_key=ast.unparse(expr) if expr is not None else "",
                module=fn[0], qualname=fn[1], line=call.lineno, stale_gated=gated,
            ))
    return sorted(arms, key=lambda a: (a.module, a.qualname, a.raw_key, a.key or "", a.line, a.stale_gated))


def _discover_self_owned(pkg: Package) -> list[SelfOwnedHold]:
    """Classes keeping a persisted ``self.owned`` list, with the live callers of their releases.

    A method that acquires is no release: its ``remove`` rolls its own failed claim back.
    """
    unload_roots = _unload_roots(pkg)
    on_unload = pkg.reach(unload_roots)

    def touches(fn: Fn, *attrs: str) -> bool:
        return any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in attrs
            and ast.unparse(n.func.value) == "self.owned" and not pkg.dead(fn, n)
            for n in pkg.children[fn]
        )

    def reassigns(fn: Fn) -> bool:
        return any(isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "self.owned" and not pkg.dead(fn, n) for n in pkg.children[fn])

    out = []
    for cls, node in sorted(pkg.nodes.items()):
        if not isinstance(node, ast.ClassDef):
            continue
        methods = [(cls[0], f"{cls[1]}.{m.name}") for m in node.body if isinstance(m, _FUNCS)]
        acquires = [m for m in methods if touches(m, "append")]
        releases = [m for m in methods if m not in acquires and not m[1].endswith(".__init__") and (touches(m, "remove") or reassigns(m))]
        cycle = unload = False
        for m in releases:
            for caller, ref in pkg.callers[m]:
                if caller in methods or pkg.dead(caller, ref):
                    continue
                unload |= caller in on_unload
                roots = {f for f in pkg.ancestors([caller], stop=unload_roots) if not pkg.callers[f] or f in unload_roots}
                cycle |= bool(roots - unload_roots)
        out += [SelfOwnedHold(cls[0], cls[1], a[1], tuple(m[1].rpartition(".")[2] for m in releases), cycle, unload) for a in acquires]
    return out


def _unload_roots(pkg: Package) -> set[Fn]:
    """What Home Assistant calls when the entry unloads: the entry point, and the coordinator's own hook."""
    return {fn for fn in pkg.nodes if fn == (pkg.root, "async_unload_entry") or fn[1].endswith(".async_shutdown")}


def discover_holds(repo: Path | str | Package) -> dict[str, Any]:
    """Discover hold registrations, arm sites, release triggers, and self-owned holds."""
    pkg = repo if isinstance(repo, Package) else Package(repo)
    stopped = pkg.stale_stopped()
    rooted = {
        "async_unload": pkg.reach([(pkg.root, "async_unload_entry")]),
        "async_expire": pkg.reach([(pkg.root, "async_remove_entry")]),
    }
    triggers = {
        name: sorted({f"{fn[0]}::{fn[1]}" for fn, _call in _restore_calls(pkg, name) if name not in rooted or fn in rooted[name]})
        for name in RELEASE_TRIGGERS
    }
    return {
        "registrations": _discover_registrations(pkg),
        "arms": _discover_arms(pkg, stopped),
        "triggers": triggers,
        "cycles_when_stale": any(
            fn not in stopped and not pkg.skipped(fn, call.func) for fn, call in _restore_calls(pkg, "async_cycle")
        ),
        "self_owned": _discover_self_owned(pkg),
    }


def verify_hold(spec: HoldSpec) -> list[HoldFinding]:
    """Name each lifecycle state ``spec`` can be held in without an automated exit."""
    running = tuple(st for st in LIFECYCLE_STATES if st not in ("post_upgrade", "error_exit"))
    if not spec.has_release:
        missing = [("unregistered_hold", LIFECYCLE_STATES, "has no registered release or consumer handler")]
    else:
        missing = [
            (code, states, detail) for held, code, states, detail in (
                (spec.releases_on_mode_off, "missing_mode_off_release", running, "lacks automated mode_off release trigger"),
                (spec.releases_on_unload and spec.releases_on_remove, "missing_unload_release", running,
                 "lacks automated unload/remove release trigger"),
                (spec.releases_on_stale or not spec.stale_gated, "stale_unreleased_hold", running,
                 "stops writing on stale plan and no stale release hands it back"),
                (spec.recovers_post_upgrade, "post_upgrade_unreleased", ("post_upgrade",),
                 "cannot release persisted pre-upgrade armed state automatically"),
                (spec.retries_on_error, "error_exit_no_retry", ("error_exit",),
                 "has no automated retry transition after restore failure"),
            ) if not held
        ]
    return [
        HoldFinding(code, spec.module, spec.qualname, st, f"hold {spec.key!r} {detail}", spec.key)
        for code, states, detail in missing for st in states
    ]


def _classify_write_site(
    site: SymbolSite, pkg: Package, arms: list[ArmSite], self_owned: list[SelfOwnedHold]
) -> tuple[str, str, set[str]]:
    """Classify a write site and return ``(classification, release_owner, hold keys)``."""
    fn = (site.module, site.qualname)
    if fn in SHARED_SINK_MODULES:
        return "shared_sink", "callers:off_restore", set()
    if fn in RECOVERY_WRITERS:
        return "recovery_write", "none:recovery_write", set()
    if site.call_sites and all(cs.return_response for cs in site.call_sites):
        return "non_actuator", "none:non_actuator", set()
    if site.module.endswith(".repairs") and "RepairFlow" in site.qualname:
        return "user_repair", "none:user_repair", set()
    built = {pkg.resolve(fn, n) for n in pkg.children[fn] if isinstance(n, ast.Call)}
    for so in self_owned:
        if ("instance", so.module, so.class_name) in built:
            return "self_owned_hold", f"self_owned:{so.module}.{so.class_name}", {f"{so.module}.{so.class_name}.owned"}

    def local(start: Fn) -> set[Fn]:
        """``start`` and what it reaches without leaving its module."""
        seen, queue = {start}, [start]
        while queue:
            for callee, _node in pkg.edges[queue.pop()]:
                if callee[0] == start[0] and callee not in seen:
                    seen.add(callee)
                    queue.append(callee)
        return seen

    # The arm guards the write from inside it, or from a direct caller.
    matched = [a for a in arms if (a.module, a.qualname) in local(fn)]
    if not matched:
        near = {f for caller, _node in pkg.callers[fn] for f in (local(caller) if caller[0] == fn[0] else {caller})}
        matched = [a for a in arms if (a.module, a.qualname) in near]
    if not matched:
        return "actuator", "none:unowned", set()
    keys = {a.key for a in matched if a.key is not None}
    owner = ",".join(sorted(f"off_restore:{k}" for k in keys)) or f"off_restore:unresolved({matched[0].raw_key})"
    return "actuator", owner, keys


def audit_repo(repo: Path | str) -> dict[str, Any]:
    """Run AST discovery and hold/release verification on ``repo``."""
    pkg = Package(repo)
    sites = discover_sites(pkg)
    holds = discover_holds(pkg)
    reg_by_key = {r.key: r for r in holds["registrations"]}
    has = {name: bool(refs) for name, refs in holds["triggers"].items()}

    findings: list[HoldFinding] = []
    specs: list[HoldSpec] = []
    for arm in holds["arms"]:
        if arm.key is None:
            findings += [
                HoldFinding("unresolved_arm_key", arm.module, arm.qualname, st, f"no caller resolves async_arm key {arm.raw_key!r}")
                for st in LIFECYCLE_STATES
            ]
            continue
        reg = reg_by_key.get(arm.key)
        specs.append(HoldSpec(
            key=arm.key, module=arm.module, qualname=arm.qualname, has_release=reg is not None,
            releases_on_mode_off=has["async_mode_change"], releases_on_unload=has["async_unload"],
            releases_on_remove=has["async_expire"], retries_on_error=has["async_cycle"],
            recovers_post_upgrade=has["async_unload"] and has["async_cycle"],
            stale_gated=arm.stale_gated, releases_on_stale=bool(reg and reg.stale and holds["cycles_when_stale"]),
        ))
    for so in holds["self_owned"]:
        cycle, unload = so.has_cycle_release, so.has_unload_release
        specs.append(HoldSpec(
            key=f"{so.module}.{so.class_name}.owned", module=so.module, qualname=so.acquire_qualname,
            has_release=bool(so.release_methods), releases_on_mode_off=cycle, releases_on_unload=unload,
            releases_on_remove=unload, retries_on_error=cycle, recovers_post_upgrade=unload and cycle,
            stale_gated=False, releases_on_stale=True,
        ))
    for spec in specs:
        findings += verify_hold(spec)

    records: list[dict[str, Any]] = []
    for site in sites:
        if site.kind == "hold":
            classification, owner, keys = "hold_latch", "log_latch:log_held", set()
        else:
            classification, owner, keys = _classify_write_site(site, pkg, holds["arms"], holds["self_owned"])
        if owner == "none:unowned":
            findings += [
                HoldFinding("unowned_write", site.module, site.qualname, st, "actuator write site has no off_restore.async_arm or self-owned hold")
                for st in LIFECYCLE_STATES
            ]
        site_specs = [s for s in specs if s.key in keys]
        unheld = classification in ("non_actuator", "hold_latch", "user_repair", "recovery_write")

        def path(exit_name: str) -> str:
            held = all(getattr(s, exit_name) for s in site_specs) if site_specs else classification == "shared_sink"
            return "covered" if unheld or held else "gap"

        release_paths = {
            "mode_off": path("releases_on_mode_off"),
            "unload": path("releases_on_unload"),
            "remove": path("releases_on_remove"),
            "error_exit": path("retries_on_error"),
            "post_upgrade": path("recovers_post_upgrade"),
        }
        if classification == "actuator" and site_specs:
            release_paths["stale_plan"] = "covered" if all(s.releases_on_stale for s in site_specs) else "not_stale_flagged"
        for st in LIFECYCLE_STATES:
            gap = any(
                f.state == st and (f.key in keys if f.key is not None else (f.module, f.qualname) == (site.module, site.qualname))
                for f in findings
            )
            verdict = "non_actuator" if classification == "non_actuator" else "gap" if gap else "not_run" if classification == "hold_latch" else "pass"
            records.append({
                "module": site.module,
                "qualname": site.qualname,
                "state": st,
                "kind": site.kind,
                "domain": site.domain,
                "classification": classification,
                "release_owner": owner,
                "release_paths": dict(release_paths),
                "verdict": verdict,
                "path": site.path,
                "call_sites": [
                    {"kind": cs.kind, "domain": cs.domain, "call_index": cs.call_index, "line": cs.line, "return_response": cs.return_response}
                    for cs in site.call_sites
                ],
            })
    return {
        "sites": sites,
        "holds": holds,
        "specs": specs,
        "records": records,
        "findings": sorted(set(findings), key=lambda f: (f.code, f.module, f.qualname, f.state, f.detail)),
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
