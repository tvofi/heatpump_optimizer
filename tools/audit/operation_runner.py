#!/usr/bin/env python3
"""Symbol-keyed actuator operation ledger and hold/release runner.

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

``run`` joins functions by resolved ``(module, qualname)`` references (``Package``),
never by short name. A hold is stale-gated when a stale plan skips every way the
cycle reaches its writer (``Flow``, ``Package.stale_stopped``). A release call counts
for what its arguments let it release (``Package.supplied``): one no constant or guard
decides counts as set. A reference through
an untyped object is not followed: a release seen only that way reads as missing,
and an arm seen only that way as not stale-gated.

``self_test()`` holds the controls; ``tools/audit/product_reads.py``'s CI-wired
self-check runs it.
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
    "async_let_go",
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
    return_response: bool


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
                "minItems": 1,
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
                        "release_paths": {
                            "type": "object",
                            "required": ["mode_off", "unload", "remove", "error_exit", "post_upgrade"],
                            "additionalProperties": False,
                            "properties": {
                                **{
                                    name: {"enum": ["covered", "gap"]}
                                    for name in ("mode_off", "unload", "remove", "error_exit", "post_upgrade")
                                },
                                "stale_plan": {"enum": ["covered", "not_stale_flagged"]},
                            },
                        },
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


Fn = tuple[str, str]  # (module, qualname)
Target = tuple[str, str, str]  # ("module" | "function" | "class" | "instance", module, qualname)
_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def _stored_names(*nodes: ast.AST) -> set[str]:
    """Every name ``nodes`` bind: a store, a capture, an import, a def."""
    out: set[str | None] = set()
    for n in (n for root in nodes for n in ast.walk(root)):
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            out.add(n.id)
        elif isinstance(n, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar, *_FUNCS, ast.ClassDef)):
            out.add(n.name)
        elif isinstance(n, ast.MatchMapping):
            out.add(n.rest)
        elif isinstance(n, ast.alias):
            out.add(n.asname or n.name)
    return out - {None}


def _rebound(tree: ast.AST) -> set[str]:
    """Names a function inside ``tree`` declares ``global`` or ``nonlocal``, so no one assignment settles them."""
    return {name for n in ast.walk(tree) if isinstance(n, (ast.Nonlocal, ast.Global)) for name in n.names}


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
        self.rebound: dict[str, set[str]] = {}
        self._handed_out: dict[Fn, set[str]] = {}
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
            self.rebound[mod] = _rebound(tree)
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

    def _scope(self, fn: Fn) -> dict[str, list[Any]]:
        if fn not in self._locals:
            self._locals[fn] = self._bindings(fn)
        return self._locals[fn]

    def untracked(self, fn: Fn) -> set[str]:
        """Names of function ``fn`` that a ``global`` or ``nonlocal`` in it lets another function rebind."""
        if fn not in self._handed_out:
            self._handed_out[fn] = _rebound(self.nodes[fn])
        return self._handed_out[fn]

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
                    binds = self._scope((mod, scope)).get(expr.id)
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
            if len(binds) != 1 or binds[0][0] not in ("expr", "from") or name in self.rebound[mod]:
                return _UNKNOWN
            if binds[0][0] == "expr":
                fn, expr = (mod, "<module>"), binds[0][1]
            else:
                fn, expr = (binds[0][1], "<module>"), ast.Name(id=binds[0][2], ctx=ast.Load())
        return _UNKNOWN

    def constant(self, fn: Fn, expr: ast.AST | None, depth: int = 0) -> Any:
        """``_const`` as ``fn`` reads it: a local name's one assignment stands before the module's binding."""
        if isinstance(expr, ast.Name):
            scope = fn[1]
            while scope:
                node = self.nodes.get((fn[0], scope))
                if isinstance(node, _FUNCS) and expr.id in self.untracked((fn[0], scope)):
                    return _UNKNOWN
                binds = self._scope((fn[0], scope)).get(expr.id) if isinstance(node, _FUNCS) else None
                if binds:
                    one = depth < 8 and len(binds) == 1 and binds[0][0] == "expr"
                    return self.constant((fn[0], scope), binds[0][1], depth + 1) if one else _UNKNOWN
                scope = scope.rpartition(".")[0]
        return self._const(fn, expr)

    def supplied(self, fn: Fn, stale: bool | None, depth: int = 0) -> list[tuple[Fn, dict[str, bool | None]]]:
        """Each live call of ``fn``: its caller, and the truth of every argument it leaves ``fn``'s parameters.

        ``stale`` is what ``STALE_PREDICATE`` returns; a call that never runs then is left out. A
        caller's own parameters take what its callers supply. An argument no constant or guard
        decides is None, and so is every one of a call that unpacks its arguments.
        """
        args = self.nodes[fn].args
        pos = [a.arg for a in (*args.posonlyargs, *args.args)]
        if self.enclosing_class(fn) and pos[:1] == ["self"]:
            pos = pos[1:]
        defaults = dict(zip(reversed(pos), reversed(args.defaults))) | {a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults) if d}
        outer = (fn[0], fn[1].rpartition(".")[0] or "<module>")  # a default is read where the function is defined
        fixed = {name: self.truth(outer, d) for name, d in defaults.items()}
        out: list[tuple[Fn, dict[str, bool | None]]] = []
        for caller, call in self.calls[fn]:
            readable = call is not None and not any(isinstance(a, ast.Starred) for a in call.args) and all(k.arg for k in call.keywords)
            given = dict(zip(pos, call.args)) | {k.arg: k.value for k in call.keywords} if readable else {}
            inner = isinstance(self.nodes.get(caller), _FUNCS)
            envs = [env for _fn, env in self.supplied(caller, stale, depth + 1)] if inner and self.calls[caller] and depth < 4 else [{}]
            for env in envs:
                walk = self.flows[stale].walk(caller, env) if inner else None
                if walk and call is not None and id(call.func) in walk.skip:
                    continue
                truths = {name: walk.truth.get(id(e)) if walk else self.truth(caller, e) for name, e in given.items()}
                out.append((caller, {**fixed, **truths} if readable else {}))
        return out

    def truth(self, fn: Fn, expr: ast.AST) -> bool | None:
        got = self.constant(fn, expr)
        return None if got is _UNKNOWN else bool(got)

    def argument_values(self, fn: Fn, exprs: list[ast.AST | None], depth: int = 0) -> list[tuple[list[Any], list[tuple[Fn, ast.AST]]]]:
        """Each set of values ``exprs`` take in ``fn``, one per call supplying its parameters, with those calls."""
        node = self.nodes.get(fn)
        args = node.args if isinstance(node, _FUNCS) else None
        pos = [a.arg for a in (*args.posonlyargs, *args.args)] if args else []
        params = {*pos, *(a.arg for a in args.kwonlyargs)} if args else set()
        used = [e.id if isinstance(e, ast.Name) and e.id in params else None for e in exprs]
        if not any(used):
            return [([self.constant(fn, e) for e in exprs], [])]
        out = []
        defaults = dict(zip(reversed(pos), reversed(args.defaults))) | {a.arg: d for a, d in zip(args.kwonlyargs, args.kw_defaults) if d}
        offset = 1 if self.enclosing_class(fn) and pos[:1] == ["self"] else 0
        rebound = params & _stored_names(*node.body)
        for caller, call in self.calls[fn] if depth < 4 and not rebound else ():
            # A reference handed on uncalled, or a call unpacking its arguments, supplies nothing readable.
            plain = call is not None and not any(isinstance(a, ast.Starred) for a in call.args) and all(k.arg for k in call.keywords)
            given = dict(zip(pos[offset:], call.args)) | {k.arg: k.value for k in call.keywords} if plain else {}
            for vals, via in self.argument_values(caller, [given.get(u) if u else None for u in used], depth + 1):
                row = [
                    self.constant(fn, e) if u is None else v if u in given else self._const(fn, defaults.get(u) if plain else None)
                    for e, u, v in zip(exprs, used, vals)
                ]
                out.append((row, [(caller, call.func if call is not None else None), *via]))
        return out or [([_UNKNOWN if u else self.constant(fn, e) for e, u in zip(exprs, used)], [])]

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
                walk = self.walk(fn, {})
                self._done[fn] = (walk.skip, walk.returns.pop() if len(walk.returns) == 1 else None)
        return self._done[fn]

    def walk(self, fn: Fn, env: dict[str, bool | None]) -> _FlowWalk:
        """``fn`` walked with its parameters' truths in ``env``."""
        node = self.pkg.nodes[fn]
        walk = _FlowWalk(self, fn)
        walk.untracked = self.pkg.untracked(fn)
        if not walk.block(node.body, {k: v for k, v in env.items() if k not in walk.untracked}):
            walk.returns.add(False)
        return walk

    def result(self, fn: Fn) -> bool | None:
        """The truth of what a call to ``fn`` returns, or None."""
        return self.stale if fn[1] == STALE_PREDICATE else self._run(fn)[1]


class _FlowWalk:
    """One function's statements in order, with the truth of its local names."""

    def __init__(self, flow: Flow, fn: Fn) -> None:
        self.flow, self.fn = flow, fn
        self.skip: set[int] = set()
        self.truth: dict[int, bool | None] = {}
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
        got = self.truth[id(node)] = self._expr(node, env)
        return got

    def _expr(self, node: ast.AST, env: dict[str, bool | None]) -> bool | None:
        if isinstance(node, ast.Constant):
            return bool(node.value)
        if isinstance(node, ast.Name):
            return env[node.id] if node.id in env else self.flow.pkg.truth(self.fn, node)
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
            self.expr(node.body, {**env, **dict.fromkeys(a.arg for a in ast.walk(node.args) if isinstance(a, ast.arg))})
            return None
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            env = {**env, **dict.fromkeys(_stored_names(*(g.target for g in node.generators)))}
        for child in ast.iter_child_nodes(node):
            self.expr(child, env)
        if isinstance(node, ast.Attribute):
            return self.flow.pkg.truth(self.fn, node)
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
                sub = {**entry, h.name: None} if h.name else dict(entry)
                if not self.block(h.body, sub):
                    falls.append(sub)
            env.update({k: falls[0].get(k) if len({e.get(k) for e in falls}) == 1 else None for k in {k for e in falls for k in e}})
            if s.finalbody:
                self._set(env, _stored_names(s))
            return self.block(s.finalbody, env) or not falls
        if isinstance(s, (ast.With, ast.AsyncWith)):
            for item in s.items:
                self.expr(item.context_expr, env)
                self._set(env, _stored_names(item))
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
        calls, door = {id(n.func): n for n in ast.walk(tree) if isinstance(n, ast.Call)}, census.door_names(tree)
        for n, qual in census.scoped(tree):
            if census.sender(n, door) is not None:
                c = calls.get(id(n))
                arg = c and census.domain_node(c, door)
                dom = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else "?"
                if dom in census.READ_ONLY_DOMAINS:
                    continue
                ret_resp = any(k.arg == "return_response" and isinstance(k.value, ast.Constant) and k.value.value is True for k in (c.keywords if c else ()))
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


def _module_dict(pkg: Package, mod: str, name: str) -> dict[str, ast.AST]:
    """The literal entries of ``mod``'s module-level dict ``name``, followed through one import."""
    for kind, *where in pkg.names.get(mod, {}).get(name, ()):
        if kind == "from" and (found := _module_dict(pkg, where[0] if "." in where[0] else f"{pkg.root}.{where[0]}", where[1])):
            return found
    for node in pkg.children[(mod, "<module>")]:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        if isinstance(getattr(node, "value", None), ast.Dict) and any(isinstance(t, ast.Name) and t.id == name for t in targets):
            return {k.value: v for k, v in zip(node.value.keys, node.value.values) if isinstance(k, ast.Constant)}
    return {}


def _keys_of(pkg: Package, fn: Fn, expr: ast.AST | None) -> list[str]:
    """Every key ``TABLE[slot]`` may name, for a module-level literal dict ``TABLE``."""
    if not isinstance(expr, ast.Subscript) or not isinstance(expr.value, ast.Name):
        return []
    return [v.value for v in _module_dict(pkg, fn[0], expr.value.id).values() if isinstance(v, ast.Constant) and isinstance(v.value, str)]


def _exits(pkg: Package) -> dict[str, set[str]]:
    """Key -> the names of the exits its row of ``off_restore.HOLDS`` lists beside Off, unload and removal."""
    return {key: {a.id for a in row.args if isinstance(a, ast.Name)}
            for key, row in _module_dict(pkg, pkg.restore, "HOLDS").items() if isinstance(row, ast.Call)}


def _discover_registrations(pkg: Package) -> list[HoldRegistration]:
    table = _exits(pkg)
    regs: dict[tuple[str, str], HoldRegistration] = {}
    for kind, name in (("consumer", "register_consumer"), ("release", "register_release")):
        for fn, call in _restore_calls(pkg, name):
            kw = {k.arg: k.value for k in call.keywords if k.arg}
            rows = pkg.argument_values(fn, [_argument(call, 0, "key"), kw.get("stale"), kw.get("cooling")])
            rows += [([key, None, None], []) for key in _keys_of(pkg, fn, _argument(call, 0, "key"))]
            for (key, stale, cooling), via in rows:
                if isinstance(key, str):
                    (mod, qual), node = via[0] if via else (fn, call)
                    keeps = kw.get("keeps")
                    regs.setdefault((key, mod), HoldRegistration(
                        key=key, kind=kind, module=mod, qualname=qual, stale=stale is True or "STALE" in table.get(key, ()), cooling=cooling is True or "COOLING" in table.get(key, ()),
                        has_keeps="GRACE" in table.get(key, ()) or keeps is not None and not (isinstance(keeps, ast.Constant) and keeps.value is None),
                        line=node.lineno if node is not None else call.lineno,
                    ))
    return sorted(regs.values(), key=lambda r: (r.key, r.module, r.qualname))


def _discover_arms(pkg: Package, stopped: set[Fn]) -> list[ArmSite]:
    """Every key each ``async_arm`` call arms. A parameter's keys are the ones its callers pass."""
    arms = set()
    for fn, call in _restore_calls(pkg, "async_arm"):
        expr = _argument(call, 3, "key")
        for (key,), via in [([key], []) for key in _keys_of(pkg, fn, expr)] or pkg.argument_values(fn, [expr]):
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


def _cycles(pkg: Package, stale: bool | None) -> list[tuple[Fn, dict[str, bool | None]]]:
    """Each live ``async_cycle`` call and the truth of its arguments.

    What a call restores is what they say: ``off`` every key, ``stale`` the ``stale=True`` ones. With
    both constantly False it restores ``cooling=True`` keys at most, which is no exit ``HoldSpec`` counts.
    """
    fn = (pkg.restore, "async_cycle")
    return [(caller, given) for caller, given in pkg.supplied(fn, stale) if caller[0] != pkg.restore] if fn in pkg.nodes else []


def _enters_off(pkg: Package) -> set[Fn]:
    """Callers whose ``async_mode_change`` can be the change into ``MODE_OFF``, the only one that restores."""
    off = pkg._const((pkg.restore, "<module>"), ast.Name(id="MODE_OFF", ctx=ast.Load()))
    out = set()
    for fn, call in _restore_calls(pkg, "async_mode_change"):
        if off is _UNKNOWN or any(new in (off, _UNKNOWN) and old != off for (old, new), _via in
                                  pkg.argument_values(fn, [_argument(call, 3, "old"), _argument(call, 4, "new")])):
            out.add(fn)
    return out


def discover_holds(repo: Path | str | Package) -> dict[str, Any]:
    """Discover hold registrations, arm sites, release triggers, and self-owned holds."""
    pkg = repo if isinstance(repo, Package) else Package(repo)
    stopped = pkg.stale_stopped()
    rooted = {
        "async_unload": pkg.reach([(pkg.root, "async_unload_entry")]),
        "async_let_go": pkg.reach([(pkg.root, "async_remove_entry")]),
    }
    releasing = {name: {fn for fn, _call in _restore_calls(pkg, name)} for name in RELEASE_TRIGGERS}
    for name, reached in rooted.items():
        releasing[name] &= reached
    releasing["async_cycle"] &= {fn for fn, given in _cycles(pkg, None) if given.get("off") is not False}
    releasing["async_mode_change"] &= _enters_off(pkg)
    on_stale = [given for fn, given in _cycles(pkg, True) if fn not in stopped]
    triggers = {name: sorted(f"{fn[0]}::{fn[1]}" for fn in fns) for name, fns in releasing.items()}
    return {
        "registrations": _discover_registrations(pkg),
        "arms": _discover_arms(pkg, stopped),
        "triggers": triggers,
        "cycles_when_stale": any(given.get("stale") is not False for given in on_stale),
        "restores_all_when_stale": any(given.get("off") is True for given in on_stale),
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

    # The arm guards the write from inside it, else from a direct caller, else from a helper of one.
    callers = {caller for caller, _node in pkg.callers[fn]}
    helpers = {f for caller in callers if caller[0] == fn[0] for f in local(caller)}
    matched: list[ArmSite] = []
    for scope in (local(fn), callers, helpers):
        matched = matched or [a for a in arms if (a.module, a.qualname) in scope]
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
            releases_on_remove=has["async_let_go"], retries_on_error=has["async_cycle"],
            recovers_post_upgrade=has["async_unload"] and has["async_cycle"],
            stale_gated=arm.stale_gated,
            releases_on_stale=holds["restores_all_when_stale"] or bool(reg and reg.stale and holds["cycles_when_stale"]),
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
                f.state == st and (f.key in keys or (f.module, f.qualname) == (site.module, site.qualname))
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


_JSON_TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool, "null": type(None)}


def _check_schema(value: Any, spec: dict[str, Any], where: str) -> None:
    """Refuse ``value`` where it breaks ``spec``; a keyword not implemented here is refused too."""
    for word, want in spec.items():
        ok = True
        if word == "type":
            kinds = want if isinstance(want, list) else [want]
            ok = any(isinstance(value, _JSON_TYPES[k]) and not (k == "integer" and isinstance(value, bool)) for k in kinds)
        elif word == "enum":
            ok = value in want
        elif word == "const":
            ok = value == want
        elif word == "minLength" or word == "minItems":
            ok = len(value) >= want
        elif word == "minimum":
            ok = value >= want
        elif word == "pattern":
            ok = re.search(want, value) is not None
        elif word == "required":
            ok = all(name in value for name in want)
        elif word == "additionalProperties":
            ok = want or set(value) <= set(spec["properties"])
        elif word == "properties":
            for name, sub in want.items():
                if name in value:
                    _check_schema(value[name], sub, f"{where}.{name}")
        elif word == "items":
            for i, item in enumerate(value):
                _check_schema(item, want, f"{where}[{i}]")
        elif word not in ("$schema", "title"):
            raise Refuse(f"{where}: unsupported schema keyword {word!r}")
        if not ok:
            raise Refuse(f"{where}: {value if isinstance(value, (str, int)) else type(value).__name__!r} breaks {word} {want!r}")


def validate_symbol_ledger(ledger: Any, repo: Path | str) -> list[SymbolSite]:
    """Validate ``ledger`` against ``schema()``, its keys' uniqueness, and its symbols against ``repo``."""
    _check_schema(ledger, schema(), "ledger")
    sites = discover_sites(repo)
    known = {(s.kind, s.module, s.qualname) for s in sites}
    seen: set[tuple[str, str, str]] = set()
    for i, rec in enumerate(ledger["records"]):
        ck = cell_key(rec["module"], rec["qualname"], rec["state"])
        if ck in seen:
            raise Refuse(f"record {i}: duplicate cell key {ck!r}")
        seen.add(ck)
        if (rec["kind"], *ck[:2]) not in known:
            raise Refuse(f"record {i}: symbol ({rec['kind']}, {ck[0]}, {ck[1]}) not found in repository")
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
        "    await off_restore.async_let_go(hass, entry)\n"
    )
    (pkg / "const.py").write_text("PUMP_DUTY_MODES = ('off', 'observe', 'control')\n")
    (pkg / "log_latch.py").write_text("def log_held(key):\n    return key\n")
    (pkg / "off_restore.py").write_text(
        "MODE_OFF = 'off'\n"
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
        "async def async_let_go(hass, entry):\n"
        "    pass\n"
        "async def async_cycle(hass, entry, config, off, stale, cooling=False):\n"
        "    return 0\n"
        "async def _tick(hass):\n"
        "    await async_cycle(hass, None, {}, True, True)\n"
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
        "        await off_restore.async_cycle(None, None, {}, self.off, _plan_let_go(self))\n"
        "        if _space_let_go(self):\n"
        "            return\n"
        "        await actuator.write_demo(None, None, {})\n"
    )


_CYCLE_CALL = "        await off_restore.async_cycle(None, None, {}, self.off, _plan_let_go(self))\n"
_GUARD = "        if _space_let_go(self):\n            return\n"
_WRITE = "        await actuator.write_demo(None, None, {})\n"
_FLIP = ("actuator.py", "stale=True", "stale=False")
_PUMPS = (
    "from . import off_restore\n"
    "UP, DOWN = 'x', 'y'\n"
    "SPACE = 'loop_space'\n"
    "DHW = 'loop_dhw'\n"
    "def _register(pump, stale):\n"
    "    off_restore.register_consumer(pump, None, stale=stale)\n"
    "_register(SPACE, stale=True)\n"
    "_register(DHW, False)\n"
    "async def command(hass, entry, config, pump, on):\n"
    "    if await off_restore.async_arm(hass, entry, config, pump):\n"
    "        await hass.services.async_call('switch', 'turn_on', {})\n"
)
_PUMP_DRIVER = (
    "from . import pumps\n"
    "from .coordinator import _space_let_go\n"
    "def _space_pump(coord):\n"
    "    if _space_let_go(coord):\n"
    "        return None\n"
    "    return coord.entity\n"
    "async def drive(coord):\n"
    "    space = _space_pump(coord)\n"
    "    await pumps.command(None, None, {}, pumps.DHW, True)\n"
    "    if space:\n"
    "        await pumps.command(None, None, {}, pumps.SPACE, True)\n"
)
_LATCH = (
    "class LatchSwitch:\n"
    "    def __init__(self):\n"
    "        self.owned = []\n"
    "    def turn_on(self, eid, ok):\n"
    "        self.owned.append(eid)\n"
    "        if not ok:\n"
    "            self.owned.remove(eid)\n"
    "    def release(self, eid):\n"
    "        self.owned.remove(eid)\n"
    "    def release_blind(self):\n"
    "        self.owned = []\n"
)
_LATCH_GUARD = (
    "from .latch import LatchSwitch\n"
    "class Other:\n"
    "    def release(self, eid):\n"
    "        pass\n"
    "class Guard:\n"
    "    def __init__(self, switch: LatchSwitch):\n"
    "        self.switch = switch\n"
    "    def track(self, on):\n"
    "        switch = self.switch\n"
    "        if on:\n"
    "            switch.turn_on('e', True)\n"
    "        else:\n"
    "            switch.release('e')\n"
    "    async def async_shutdown(self):\n"
    "        self.switch.release_blind()\n"
)
_UNRELATED = (
    "from . import off_restore\n"
    "_ = off_restore\n"
    "class Other:\n"
    "    async def async_unload(self): pass\n"
    "    async def async_let_go(self): pass\n"
    "async def elsewhere():\n"
    "    await Other().async_unload()\n"
    "    await Other().async_let_go()\n"
)


_LIB = (
    "from .deep import target as alias\nfrom .deep import loop\n"
    "class Base:\n"
    "    def inherited(self): pass\n"
    "class Thing(Base):\n"
    "    def __init__(self): pass\n"
    "    def go(self): pass\n"
    "    class Inner:\n"
    "        def go(self): pass\n"
    "class Holder:\n"
    "    def __init__(self, flag):\n"
    "        self.thing = None\n"
    "        self.thing = Thing()\n"
    "        self.either = Thing() if flag else None\n"
    "        self.mixed = Thing()\n"
    "        self.typed: Thing = flag\n"
    "    def rebind(self):\n"
    "        self.mixed = Base()\n"
    "    def helper(self): pass\n"
    "    def uses_self(self): self.helper()\n"
    "def make() -> Thing: pass\n"
    "def plain(): pass\n"
)
# Each function's one reference and the function it runs; None is a name nothing in the package settles.
_RESOLVES = {
    "def by_module(): lib.plain()": "lib.plain",
    "def by_name(): plain()": "lib.plain",
    "def by_alias(): renamed()": "lib.plain",
    "def by_reexport(): lib.alias()": "deep.target",
    "def by_absolute(): whole.plain()": "lib.plain",
    "def by_foreign(): json.dumps()": None,
    "def by_foreign_from(): dirname()": None,
    "def by_missing(): lib.nothing()": None,
    "def by_local_import():\n    from . import deep\n    deep.target()": "deep.target",
    "def by_constructor(): lib.Thing()": "lib.Thing.__init__",
    "def by_instance(): lib.Thing().go()": "lib.Thing.go",
    "def by_base(): lib.Thing().inherited()": "lib.Base.inherited",
    "def by_inner(): lib.Thing.Inner().go()": "lib.Thing.Inner.go",
    "def by_return(): lib.make().go()": "lib.Thing.go",
    "def by_variable():\n    x = lib.Thing()\n    x.go()": "lib.Thing.go",
    "def by_walrus():\n    if (x := lib.make()): x.go()": "lib.Thing.go",
    "def by_parameter(x: lib.Thing): x.go()": "lib.Thing.go",
    "def by_quoted(x: 'lib.Thing'): x.go()": "lib.Thing.go",
    "def by_optional(x: lib.Thing | None): x.go()": "lib.Thing.go",
    "def by_union(x: lib.Thing | lib.Base): x.go()": None,
    "def by_broken(x: 'lib Thing'): x.go()": None,
    "def by_untyped(x): x.go()": None,
    "def by_attribute(h: lib.Holder): h.thing.go()": "lib.Thing.go",
    "def by_typed_attribute(h: lib.Holder): h.mixed.go()": None,
    "def by_conditional_attribute(h: lib.Holder): h.either.go()": None,
    "def by_closure():\n    x = lib.Thing()\n    def nested(): x.go()\n    return 1": None,
    "def by_two(x):\n    y = lib.Thing()\n    y = lib.make\n    y.go()": None,
    "def by_loop(xs):\n    y = lib.Thing()\n    for y in xs: pass\n    y.go()": None,
    "def by_shadow(plain): plain()": None,
    "def by_package(): pkg.lib.plain()": "lib.plain",
    "def by_cycle(): deep.loop()": None,
    "def by_attribute_of_function(): lib.plain.go()": None,
    "def by_itself():\n    x = x\n    x.go()": None,
    "def by_lazy(): _async_lazy(None, 'deep').target()": "deep.target",
    "def by_lazy_missing(): _async_lazy(None, 'gone').target()": None,
}
# Each call of `arm(a, b=.., *, c=..)` and the values the call supplies for (a, b, c).
_SUPPLIES = {
    "arm('p')": ("p", "d", "e"),
    "arm('p', 'q', c='r')": ("p", "q", "r"),
    "arm(b='q', a=K)": ("k", "q", "e"),
    "arm(lib_k.K)": ("k", "d", "e"),
    "arm(K2)": ("k", "d", "e"),
    "arm(other())": (None, "d", "e"),
    "arm(K3)": (None, "d", "e"),
    "arm(*rest)": (None, None, None),
    "arm('p', **rest)": (None, None, None),
    "pass_on(arm)": (None, None, None),
}


# What a stale plan does to each statement shape, ``g`` being the guard: ``cut()`` is skipped, ``ran()``
# is not, ``dead()`` runs on no plan at all.
_FLOW_HEAD = (
    "from .coordinator import _plan_let_go as g\n"
    "def none_if(s):\n    if g(s): return None\n    return q()\n"
    "def bare_if(s):\n    if g(s): return\n    return q()\n"
    "def falls(s):\n    if not g(s): return 1\n"
    "def either(s): return g(s) or q()\n"
    "def two(s):\n    if q(): return 1\n    return 0\n"
    "def rec(s): return rec(s)\n"
)
_FLOWS = (
    "if g(s):\n  ran()\n  return\ncut()",
    "if g(s): raise E(ran(), g(s) or cut())\ncut()",
    "if g(s): ran()\nelse: cut()\nran()",
    "if not g(s): cut()\nelse: ran()",
    "for i in xs:\n  if g(s): continue\n  cut()\nran()",
    "for i in xs:\n  if g(s): break\n  cut()\nran()",
    "for i in xs:\n  if g(s): return\n  cut()\nran()",
    "for i in (g(s) or cut()): ran()",
    "for i in xs: pass\nelse:\n  if g(s): return\n  cut()\nran()",
    "while not g(s): cut()\nran()",
    "while g(s): ran()\nran()",
    "while q(): ran()",
    "while True:\n  if g(s): break\n  cut()\nran()",
    "x = g(s) and ran()",
    "x = g(s) or cut()",
    "x = not g(s) and cut()",
    "x = not g(s) or ran()",
    "x = q() or ran()",
    "x = q() and ran()",
    "if g(s) and 1: ran()\nelse: cut()",
    "if g(s) and q(): ran()\nelse: ran()",
    "if 0 or not g(s): cut()",
    "if q() or g(s): ran()\nelse: cut()",
    "if not q(): ran()\nelse: ran()",
    "x = ran() if g(s) else cut()",
    "x = cut() if not g(s) else ran()",
    "x = ran() if q() else ran()",
    "x = g(s) if q() else g(s)\nif not x: cut()",
    "x = g(s) if q() else 0\nif x: ran()\nelse: ran()",
    "x = g(s) if g(s) else 0\nif not x: cut()",
    "x = 0 if not g(s) else g(s)\nif not x: cut()",
    "if (x := g(s)): ran()\nelse: cut()\nif not x: cut()",
    "x = g(s)\nf = lambda: x and ran()\nh = lambda: x or cut()\nk = lambda x: x or ran()",
    "q(g(s) or cut(), k=g(s) or cut())",
    "assert g(s) or cut()",
    "return g(s) or cut()",
    "if await g(s): return\ncut()",
    "if none_if(s): cut()\nran()",
    "if bare_if(s): cut()\nran()",
    "if falls(s): cut()\nran()",
    "if not either(s): cut()\nran()",
    "if two(s): ran()\nelse: ran()",
    "if rec(s): ran()\nelse: ran()",
    "if E(s): ran()\nelse: ran()",
    "return\ndead()",
    "if 0: dead()",
    "if q(): return\nelse: return\ndead()",
    "if q(): x = g(s)\nelse: x = 0\nif x: ran()\nelse: ran()",
    "if q(): x = 1\nelse: x = g(s)\nif not x: cut()",
    "if q(): x = g(s)\nif not x: ran()",
    "if q():\n  x = 0\n  return\nelse: x = g(s)\nif not x: cut()",
    "x = g(s)\nfor i in xs: x = q()\nif not x: ran()",
    "x = g(s)\nfor i in xs:\n  if not x: ran()\n  x = q()",
    "x = g(s)\nfor x in xs: pass\nif not x: ran()",
    "x = g(s)\nx = q()\nif not x: ran()",
    "x = g(s)\nx &= q()\nif not x: ran()",
    "x = g(s)\nx, y = q()\nif not x: ran()",
    "x, y = g(s)\nif not x: ran()",
    "x: bool = g(s)\nif not x: cut()",
    "x = y = g(s)\nif not y: cut()",
    "x = g(s)\nfrom q import x\nif not x: ran()",
    "x = g(s)\ndef x(): pass\nif not x: ran()",
    "x = g(s)\ndef inner():\n  nonlocal x\n  x = 0\ninner()\nif not x: ran()",
    "def inner():\n  nonlocal x\n  x = 0\nx = g(s)\ninner()\nif not x: ran()",
    "try:\n  if g(s): return\n  cut()\nexcept E: return\ncut()",
    "try:\n  if g(s): return\n  cut()\nexcept E: pass\nran()",
    "try:\n  if g(s): raise E\n  cut()\nexcept E: ran()\nran()",
    "try: q()\nexcept E: return\nelse:\n  if g(s): return\n  cut()\ncut()",
    "try: x = g(s)\nexcept E: x = 1\nif not x: cut()",
    "try: x = g(s)\nexcept E: x = 0\nif not x: ran()",
    "x = g(s)\ntry: x = q()\nexcept E: pass\nif not x: ran()",
    "x = 0\ntry:\n  x = g(s)\n  q()\nexcept E:\n  if x: ran()",
    "x = g(s)\ntry: return\nexcept E as x: pass\nif not x: ran()",
    "try: return\nfinally: ran()",
    "try: q()\nfinally:\n  if g(s): return\n  cut()\ncut()",
    "x = g(s)\ntry: q()\nfinally: x = q()\nif not x: ran()",
    "x = g(s)\ntry: q()\nfinally:\n  if not x: cut()",
    "x = 0\ntry:\n  x = g(s)\n  q()\nfinally:\n  if x: ran()\n  else: ran()",
    "x = 0\nwith suppress(E): x = g(s)\nif x: ran()\nelse: ran()",
    "with g(s) or cut(): ran()",
    "with o():\n  if g(s): return\n  cut()\ncut()",
    "with suppress(E):\n  if g(s): return\n  cut()\nran()",
    "x = g(s)\nwith suppress(E): x = q()\nif not x: ran()",
    "with o(): x = g(s)\nif not x: cut()",
    "x = g(s)\nwith o() as x: pass\nif not x: ran()",
    "match g(s) or cut():\n  case 1: ran()\n  case _: return\nran()",
    "match q():\n  case 1:\n    if g(s): return\n    cut()\nran()",
    "x = g(s)\nmatch q():\n  case x: pass\nif not x: ran()",
    "x = g(s)\nmatch q():\n  case [*x]: pass\nif not x: ran()",
    "x = g(s)\nmatch q():\n  case {**x}: pass\nif not x: ran()",
)


# ``async_cycle(None, None, {}, <arguments>)`` in the cycle -> which of the off retry and the stale
# release it is. ``self.x`` is undecided; ``{pre}`` lines before the call are split off by ``|``.
_CYCLES: dict[str, str] = {
    "self.x, self.x": "off stale",
    "self.x, True": "off stale",
    "self.x, False": "off",
    "True, False": "off stale",
    "False, self.x": "stale",
    "False, True": "stale",
    "False, False": "",
    "False, False, True": "",
    "off=False, stale=False, cooling=True": "",
    "stale=self.x, off=False": "stale",
    "stale=False, off=self.x": "off",
    "NO, const.NO": "",
    "const.NO, self.x": "stale",
    "MOVED, MOVED": "off stale",
    "MODE, MODE": "off stale",
    "None, 0": "",
    "not True, not const.YES": "",
    "self.x and False, False or NO": "",
    "self.x or False, self.x and True": "off stale",
    "False if self.x else NO, self.x if NO else NO": "",
    "bool(self.x), self.x == 1": "off stale",
    "*self.pair": "off stale",
    "False, **self.rest": "off stale",
    "self.x, _plan_let_go(self)": "off stale",
    "self.x, not _plan_let_go(self)": "off",
    "self.x, _space_let_go(self) and not self.x": "off stale",
    "off, self.x|off = False": "stale",
    "off, stale|off = stale = False": "",
    "off, self.x|off = False|if self.x: off = True": "off stale",
    "NO, self.x|NO = self.x": "off stale",
    "self.x, (stale := False)": "off",
    "self.x, stale|stale = not _plan_let_go(self)": "off",
    "self.x, any(NO for NO in self.xs)": "off stale",
}
# The cycle calls ``helper`` with these arguments; ``helper(self, off, stale=False)`` passes both on.
_HANDED: dict[str, str] = {
    "self.x, self.x": "off stale",
    "False, self.x": "stale",
    "self.x": "off",
    "False": "",
    "off=False, stale=NO": "",
    "*self.pair": "off stale",
}
# A method holding the only ``async_cycle(None, None, {}, NO, NO)``, ``NO`` a False module constant, under what binds ``NO`` nearer.
_SCOPES: dict[str, str] = {
    "async def m(self):\n    CYCLE": "",
    "async def m(self, NO):\n    CYCLE": "off stale",
    "async def m(self):\n    for NO in self.xs:\n        CYCLE": "off stale",
    "async def m(self):\n    return [CYCLE for NO in self.xs]": "off stale",
    "async def m(self):\n    NO = const.NO\n    return [CYCLE for NO in self.xs]": "off stale",
    "async def m(self):\n    return lambda NO: CYCLE": "off stale",
    "async def m(self):\n    return lambda other: CYCLE": "",
    "async def m(self, NO):\n    async def inner():\n        CYCLE\n    return inner": "off stale",
    "async def m(self):\n    NO = self.x\n    async def inner():\n        CYCLE\n    return inner": "off stale",
    "async def m(self):\n    NO = not const.YES\n    async def inner():\n        CYCLE\n    return inner": "off stale",
    "async def m(self):\n    NO = const.YES\n    async def inner():\n        CYCLE\n    return inner": "off stale",
    "async def m(self):\n    NO = const.NO\n    async def inner():\n        CYCLE\n    return inner": "",
    "async def m(self):\n    NO = False\n    def move():\n        nonlocal NO\n        NO = True\n    async def inner():\n        CYCLE\n    return move, inner": "off stale",
}
# ``async_mode_change(None, None, {}, <old, new>)`` -> whether it can enter ``MODE_OFF``.
_CHANGES: dict[str, bool] = {
    "'auto', mode": True,
    "'auto', 'off'": True,
    "self.x, off_restore.MODE_OFF": True,
    "new=mode, old=self.x": True,
    "'auto', 'boost'": False,
    "self.x, 'auto'": False,
    "'off', mode": False,
    "off_restore.MODE_OFF, 'off'": False,
    "new='auto', old=self.x": False,
    "*self.pair": True,
    "'auto', MODE|MODE = 'boost'": False,
    "'auto', MODE|MODE = 'off'": True,
    "'auto', MODE|MODE = mode": True,
}


def _refuses(call: Any, *args: Any) -> bool:
    try:
        call(*args)
    except Refuse:
        return True
    return False


def self_test() -> tuple[int, list[str]]:
    """Run null controls, planted unreleased holds, and migration and schema refusals."""
    arms = 0
    fails: list[str] = []

    def arm(name: str, got: Any, want: Any) -> None:
        nonlocal arms
        arms += 1
        if got != want:
            fails.append(f"operation_runner: {name}: got {got!r}, want {want!r}")

    running = {"idle", "partial", "boost", "dhw_only"}
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        clean = base / "clean"
        _plant_clean_repo(clean)

        def plant(*edits: tuple[str, str, str], files: dict[str, str] | None = None) -> dict[str, Any]:
            """Audit a copy of the clean tree with ``files`` added and each edit applied."""
            root = Path(tempfile.mkdtemp(dir=base)) / "repo"
            shutil.copytree(clean, root)
            for name, text in (files or {}).items():
                (root / PKG / name).write_text(text)
            for name, old, new in edits:
                path = root / PKG / name
                text = path.read_text()
                if old not in text:
                    raise Refuse(f"self-test edit matches nothing in {name}: {old!r}")
                path.write_text(text.replace(old, new))
            return audit_repo(root)

        def gaps(*edits: tuple[str, str, str], files: dict[str, str] | None = None) -> set[tuple[str, str]]:
            return {(f.code, f.qualname) for f in plant(*edits, files=files)["findings"]}

        res = audit_repo(clean)
        arm("null: clean paired repo has zero findings", res["findings"], [])
        arm("null: all 6 lifecycle states generated per symbol", len(res["records"]), len(res["sites"]) * len(LIFECYCLE_STATES))
        arm("null: every actuator record passes", {r["verdict"] for r in res["records"] if r["classification"] == "actuator"}, {"pass"})

        # Every exit of a HoldSpec strands the states it alone releases, so none is a field nothing reads.
        good = HoldSpec("k", "m", "q", True, True, True, True, True, True, True, True)
        arm("null: a hold with every exit is released from every state", verify_hold(good), [])
        exits = {
            "has_release": set(LIFECYCLE_STATES), "releases_on_mode_off": running, "releases_on_unload": running,
            "releases_on_remove": running, "retries_on_error": {"error_exit"}, "recovers_post_upgrade": {"post_upgrade"},
            "releases_on_stale": running,
        }
        for field, states in exits.items():
            arm(f"planted: a hold without {field} strands its states",
                {f.state for f in verify_hold(dataclasses.replace(good, **{field: False}))}, states)
        arm("every HoldSpec exit is planted above",
            {f.name for f in dataclasses.fields(HoldSpec)} - {"key", "module", "qualname", "stale_gated"}, set(exits))
        arm("null: a hold no stale plan stops needs no stale release",
            verify_hold(dataclasses.replace(good, stale_gated=False, releases_on_stale=False)), [])

        # Arms, triggers and unowned writes.
        orphan = "\nasync def orphan_hold(hass, entry, cfg):\n    await off_restore.async_arm(hass, entry, cfg, key='unregistered_key')\n"
        arm("planted: an unregistered key names its arm", gaps(("actuator.py", "ACTUATOR = 'demo_actuator'\n", "ACTUATOR = 'demo_actuator'\n" + orphan)),
            {("unregistered_hold", "orphan_hold")})
        arm("planted: no async_cycle", gaps(("coordinator.py", _CYCLE_CALL, "")),
            {("error_exit_no_retry", "write_demo"), ("post_upgrade_unreleased", "write_demo"), ("stale_unreleased_hold", "write_demo")})
        # Each argument that decides what a release call releases.
        lack = {"off": {("error_exit_no_retry", "write_demo"), ("post_upgrade_unreleased", "write_demo")}, "stale": {("stale_unreleased_hold", "write_demo")}}
        names = {"const.py": "NO = False\nYES = True\nPUMP_DUTY_MODES = ('off',)\n"}
        imports = ("coordinator.py", "import off_restore, actuator\n",
                   "import off_restore, actuator, const\nfrom .const import NO\nMOVED = False\ndef move():\n    global MOVED\n    MOVED = True\nMODE = move()\n")

        def without(kept: str) -> set[tuple[str, str]]:
            return set().union(*(codes for flag, codes in lack.items() if flag not in kept.split()))

        for text, kept in _CYCLES.items():
            given, *before = text.split("|")
            body = "".join(f"        {line}\n" for line in before) + f"        await off_restore.async_cycle(None, None, {{}}, {given})\n"
            arm(f"async_cycle({text}) releases {kept or 'nothing'}", gaps(imports, ("coordinator.py", _CYCLE_CALL, body), files=names), without(kept))
        helper = "    async def helper(self, off, stale=NO):\n        await off_restore.async_cycle(None, None, {}, off, stale)\n"
        for text, kept in _HANDED.items():
            arm(f"async_cycle behind helper({text}) releases {kept or 'nothing'}",
                gaps(imports, ("coordinator.py", _CYCLE_CALL, f"        await self.helper({text})\n"), ("coordinator.py", "    async def _apply_action", helper + "    async def _apply_action"), files=names), without(kept))
        guarded = helper.replace("        await", "        if stale:\n            await")
        arm("a cycle its caller's own argument rules out releases nothing", gaps(
            ("coordinator.py", _CYCLE_CALL, "        await self.helper(self.off)\n"), imports, ("coordinator.py", "    async def _apply_action", guarded + "    async def _apply_action"), files=names), without(""))
        for text, kept in _SCOPES.items():
            method = "".join(f"    {line}\n" for line in text.replace("CYCLE", "await off_restore.async_cycle(None, None, {}, NO, NO)").split("\n"))
            arm(f"async_cycle in {text!r} releases {kept or 'nothing'}",
                gaps(imports, ("coordinator.py", _CYCLE_CALL, ""), ("coordinator.py", "    async def _apply_action", method + "    async def _apply_action"), files=names), without(kept))
        cooling = "    async def cool(self):\n        await off_restore.async_cycle(None, None, {}, off=False, stale=False, cooling=True)\n"
        beside = ("coordinator.py", "    async def _apply_action", cooling + "    async def _apply_action")
        arm("null: a cooling cycle beside the real one changes nothing", gaps(beside), set())
        arm("planted: the cooling cycle is the only one left", gaps(beside, ("coordinator.py", _CYCLE_CALL, "")), without(""))
        arm("a constantly off cycle restores a stale=False key too", gaps(_FLIP, ("coordinator.py", _CYCLE_CALL, _CYCLE_CALL.replace("self.off", "True"))), set())
        for text, enters in _CHANGES.items():
            given, *before = text.split("|")
            arm(f"async_mode_change({text}) {'can' if enters else 'cannot'} enter off",
                gaps(("coordinator.py", "        await off_restore.async_mode_change(None, None, {}, 'auto', mode)\n",
                      "".join(f"        {line}\n" for line in before) + f"        await off_restore.async_mode_change(None, None, {{}}, {given})\n")),
                set() if enters else {("missing_mode_off_release", "write_demo")})
        arm("planted: a mode change off_restore itself makes is no caller's", gaps(
            ("coordinator.py", "await off_restore.async_mode_change(None, None, {}, 'auto', mode)", "pass"),
            ("off_restore.py", "async def _tick(hass):\n", "async def _tick(hass):\n    await async_mode_change(hass, None, {}, 'auto', 'off')\n")),
            {("missing_mode_off_release", "write_demo")})
        arm("planted: no async_mode_change", gaps(("coordinator.py", "await off_restore.async_mode_change(None, None, {}, 'auto', mode)", "pass")),
            {("missing_mode_off_release", "write_demo")})
        unload = ("__init__.py", "await off_restore.async_unload(hass, entry, {}, final=False)", "pass")
        expire = ("__init__.py", "await off_restore.async_let_go(hass, entry)", "pass")
        arm("planted: no async_unload", gaps(unload), {("missing_unload_release", "write_demo"), ("post_upgrade_unreleased", "write_demo")})
        arm("planted: no async_let_go", gaps(expire), {("missing_unload_release", "write_demo")})
        arm("planted: another object's async_unload and async_let_go release nothing", gaps(unload, expire, files={"other.py": _UNRELATED}),
            {("missing_unload_release", "write_demo"), ("post_upgrade_unreleased", "write_demo")})
        arm("planted: an async_unload no unload runs releases nothing",
            gaps(unload, files={"other.py": "from . import off_restore\nasync def elsewhere():\n    await off_restore.async_unload(None, None, {}, final=False)\n"}),
            {("missing_unload_release", "write_demo"), ("post_upgrade_unreleased", "write_demo")})
        lazy = (
            "import importlib\nasync def _async_lazy(hass, module):\n    return importlib.import_module(module)\n"
            "async def async_unload_entry(hass, entry):\n"
            "    restore = (await _async_lazy(hass, 'off_restore')).async_unload\n"
            "    await restore(hass, entry, {}, final=False)\n"
            "async def async_remove_entry(hass, entry):\n"
            "    mod = await _async_lazy(hass, 'off_restore')\n"
            "    await mod.async_let_go(hass, entry)\n"
        )
        arm("null: lazily imported releases resolve", gaps(files={"__init__.py": lazy}), set())
        arm("planted: an unarmed write", gaps(("actuator.py", "ACTUATOR = 'demo_actuator'\n",
            "ACTUATOR = 'demo_actuator'\nasync def bare_write(hass):\n    await hass.services.async_call('switch', 'turn_off', {})\n")),
            {("unowned_write", "bare_write")})
        two_slots = ("actuator.py", "    if await off_restore.async_arm(hass, entry, cfg, ACTUATOR):\n",
                     "    if await _held_back(hass, entry, cfg):\n")
        helpers = ("actuator.py", "async def write_demo", "off_restore.register_release('row', None)\n"
                   "async def _arm_space(hass, entry, cfg):\n    return await off_restore.async_arm(hass, entry, cfg, ACTUATOR)\n"
                   "async def _held_back(hass, entry, cfg):\n"
                   "    if cfg:\n        return await _arm_space(hass, entry, cfg)\n"
                   "    return await off_restore.async_arm(hass, entry, cfg, 'row')\nasync def write_demo")
        arm("a write owns every key armed below it", {r["release_owner"] for r in plant(two_slots, helpers)["records"] if r["kind"] == "write"},
            {"off_restore:demo_actuator,off_restore:row"})

        nearer = (("actuator.py", "    if await off_restore.async_arm(hass, entry, cfg, ACTUATOR):\n        await hass.services",
                   "    if await off_restore.async_arm(hass, entry, cfg, ACTUATOR):\n        await _row(hass, entry, cfg)\n        await _send(hass)\n"
                   "async def _row(hass, entry, cfg):\n    await off_restore.async_arm(hass, entry, cfg, 'row')\n"
                   "async def _send(hass):\n    if hass:\n        await hass.services"),
                  ("actuator.py", "async def write_demo", "off_restore.register_release('row', None)\nasync def write_demo"))
        arm("a write owns its direct caller's key, not one a sibling arms", {r["release_owner"] for r in plant(*nearer)["records"] if r["kind"] == "write"},
            {"off_restore:demo_actuator"})
        # The exits as off_restore.HOLDS lists them, and the keys of a slot table, which an import hands on.
        bare = ("actuator.py", "_restorer, stale=True, cooling=True)", "_restorer)")
        for name, row, want in (("lists the stale plan", "STALE, COOLING", set()), ("does not", "COOLING", {("stale_unreleased_hold", "write_demo")})):
            arm(f"a hold whose row of the table of exits {name}", gaps(
                bare, ("off_restore.py", "MODE_OFF = 'off'\n", f"MODE_OFF = 'off'\nHOLDS: dict = {{'demo_actuator': _row('a pump', {row})}}\n")), want)
        keyed = [("actuator.py", "ACTUATOR = 'demo_actuator'\n", "from .slots import KEYS\n"), ("actuator.py", "register_consumer(ACTUATOR", "register_consumer(KEYS[slot]"),
                 ("actuator.py", "cfg, ACTUATOR)", "cfg, KEYS[slot])")]
        arm("a slot table's every key is armed and registered", {(r["release_owner"]) for r in plant(
            *keyed, files={"slots.py": "KEYS = {'a': 'key_a', 'b': 'key_b'}\n"})["records"] if r["qualname"] == "write_demo" and r["kind"] == "write"},
            {"off_restore:key_a,off_restore:key_b"})
        arm("planted: a table with no literal keys resolves none", {c for c, _q in gaps(*keyed, files={"slots.py": "KEYS = made()\n"})} >= {"unresolved_arm_key"}, True)

        arm("a finding's own symbol reads gap in the ledger", {r["verdict"] for r in plant(_FLIP)["records"] if r["state"] in running}, {"gap"})

        for name, text, want in (
            ("a call that returns its response", "async def ask(hass):\n    await hass.services.async_call('ai', 'go', {}, return_response=True)\n", "non_actuator"),
            ("one of two calls that does", "async def ask(hass):\n    await hass.services.async_call('ai', 'go', {}, return_response=True)\n"
             "    await hass.services.async_call('ai', 'go', {}, return_response=False)\n", "actuator"),
        ):
            arm(f"classify: {name}", {rec["classification"] for rec in plant(files={"ask.py": text})["records"] if rec["module"].endswith(".ask")}, {want})
        weather = plant(files={"ask.py": "async def ask(hass):\n    await hass.services.async_call('weather', 'get', {})\n    await hass.services.async_call(domain='ai')\n"})
        arm("a read-only domain is no write; a keyword domain is read", [(cs.domain, cs.call_index) for site in weather["sites"] if site.module.endswith(".ask") for cs in site.call_sites], [("ai", 0)])
        helper = plant(files={"ask.py": "from . import off_restore\nasync def _arm(h):\n    await off_restore.async_arm(h, None, {}, 'demo_actuator')\n"
                              "async def _send(h):\n    await h.services.async_call('ai', 'go', {})\nasync def go(h):\n    await _arm(h)\n    await _send(h)\n"})
        arm("a write owns the key its caller's helper arms", {rec["release_owner"] for rec in helper["records"] if rec["module"].endswith(".ask")}, {"off_restore:demo_actuator"})
        arm("a hold latch's own call sites and class", {(rec["classification"], rec["release_owner"], rec["verdict"], len(rec["call_sites"]), rec["call_sites"][0]["return_response"])
            for rec in res["records"] if rec["kind"] == "hold"}, {("hold_latch", "log_latch:log_held", "not_run", 1, False)})
        arm("the ledger says whether a stale plan releases a write", [{rec["release_paths"].get("stale_plan") for rec in run["records"] if rec["kind"] == "write"}
            for run in (res, plant(_FLIP))], [{"covered"}, {"not_stale_flagged"}])
        call = "async def {}(hass):\n    await hass.services.async_call('x', 'y', {{}})\n"
        named = plant(files={"inputs.py": call.format("write_setpoint"), "pump_mode.py": call.format("write_mode"),
                             "repairs.py": "class ARepairFlow:\n    async def go(self, hass):\n        await hass.services.async_call('x', 'y', {})\n"})
        arm("classify: the shared sink, the recovery writer and a repair flow own no hold",
            {(rec["classification"], rec["release_owner"], rec["verdict"]) for rec in named["records"] if not rec["module"].endswith(".actuator")},
            {("shared_sink", "callers:off_restore", "pass"), ("recovery_write", "none:recovery_write", "pass"), ("user_repair", "none:user_repair", "pass")})

        # What a name resolves to, and what a call supplies.
        root = base / "resolve"
        shutil.copytree(clean, root)
        head = ("import json\nimport custom_components.heatpump_optimizer as pkg\nimport custom_components.heatpump_optimizer.lib as whole\nfrom os.path import dirname\n"
                "from . import lib, deep\nfrom .lib import plain\nfrom .lib import plain as renamed\nfrom .loader import _async_lazy\n")
        for name, text in {"deep.py": "from .lib import loop\ndef target(): pass\n", "lib.py": _LIB, "loader.py": "def _async_lazy(hass, module): pass\n",
                           "use.py": head + "\n".join(_RESOLVES) + "\n",
                           "lib_k.py": "K = 'k'\n",
                           "supply.py": "from . import lib_k\nfrom .lib_k import K\nK2 = K\nK3 = 'x'\nK3 = 'y'\ndef other(): return 'x'\ndef pass_on(f): pass\n"
                           "def arm(a, b='d', *, c='e'): pass\n" + "\n".join(f"def s{i}(rest): {c}" for i, c in enumerate(_SUPPLIES)) + "\n"
                           "class M:\n    def arm(self, a): pass\n    def go(self): self.arm('p')\n"
                           "def outer(x): arm(x)\ndef top(): outer('deep')\ndef moved(a):\n    a = other()\n    return a\ndef callsmoved(): moved('p')\n"}.items():
            (root / PKG / name).write_text(text)
        pkg = Package(root)
        loader = "loader._async_lazy"
        for text, want in _RESOLVES.items():
            fn = ("heatpump_optimizer.use", text[4:text.index("(")])
            got = {f"{c[0].rsplit('.', 1)[-1]}.{c[1]}" for c, _n in pkg.edges[fn]} - {loader}
            ends = want.rsplit(".", 1)[-1] if want else "go"
            arm(f"resolve: {fn[1]}", sorted(c for c in got if c.rsplit(".", 1)[-1] == ends), [want] if want else [])
        arm("resolve: a closure's name", [c for c, _n in pkg.edges[("heatpump_optimizer.use", "by_closure.nested")]], [("heatpump_optimizer.lib", "Thing.go")])
        arm("resolve: self's method", [c for c, _n in pkg.edges[("heatpump_optimizer.lib", "Holder.uses_self")]], [("heatpump_optimizer.lib", "Holder.helper")])
        exprs = [ast.Name(id=n, ctx=ast.Load()) for n in "abc"]
        supplied = {via[0][0][1]: tuple(None if v is _UNKNOWN else v for v in vals)
                    for vals, via in pkg.argument_values(("heatpump_optimizer.supply", "arm"), exprs) if len(via) == 1}
        for i, (text, want) in enumerate(_SUPPLIES.items()):
            arm(f"supply: {text}", supplied.get(f"s{i}"), want)
        through = [([v for v in vals], [c[1] for c, _n in via]) for vals, via in pkg.argument_values(("heatpump_optimizer.supply", "arm"), exprs[:1]) if len(via) == 2]
        arm("supply: a value passed on by a caller", through, [(["deep"], ["outer", "top"])])
        arm("supply: a method's own argument, past self", [vals for vals, _v in pkg.argument_values(("heatpump_optimizer.supply", "M.arm"), exprs[:1])], [["p"]])
        arm("supply: a parameter rebound in the body is unknown", [vals[0] is _UNKNOWN for vals, _v in pkg.argument_values(("heatpump_optimizer.supply", "moved"), exprs[:1])], [True])

        # What a stale plan skips, shape by shape.
        lines = [_FLOW_HEAD]
        for i, body in enumerate(_FLOWS):
            lines.append(f"async def f{i}(s, xs):\n" + "".join(f"  {line}\n" for line in body.split("\n")))
        (root / PKG / "flows.py").write_text("".join(lines))
        pkg = Package(root)
        for i, body in enumerate(_FLOWS):
            fn = ("heatpump_optimizer.flows", f"f{i}")
            for name, want in (("ran", (False, False)), ("cut", (True, False)), ("dead", (False, True))):
                calls = [n for n in pkg.children[fn] if isinstance(n, ast.Call) and census.fname(n) == name]
                arm(f"flow: {name}() in {body!r}", {(pkg.skipped(fn, n), pkg.dead(fn, n)) for n in calls}, {want} if calls else set())

        # A key passed as a parameter.
        pumps = {"pumps.py": _PUMPS, "driver.py": _PUMP_DRIVER}
        arm("null: each key a caller passes is registered", gaps(files=pumps), set())
        arm("planted: one of two passed keys loses its registration",
            {f.key for f in plant(("pumps.py", "_register(SPACE, stale=True)\n", ""), files=pumps)["findings"]}, {"loop_space"})
        arm("planted: the stale-skipped key alone needs the stale release",
            {(f.code, f.key) for f in plant(("pumps.py", "_register(SPACE, stale=True)", "_register(SPACE, stale=False)"), files=pumps)["findings"]},
            {("stale_unreleased_hold", "loop_space")})
        arm("planted: a key no caller resolves", gaps(("driver.py", "pumps.SPACE", "coord.pump"), files=pumps), {("unresolved_arm_key", "command")})
        arm("planted: a key nothing passes", gaps(files={"pumps.py": _PUMPS}), {("unresolved_arm_key", "command")})
        arm("planted: a passed key keeps the arm's other exits", {c for c, _q in gaps(("coordinator.py", _CYCLE_CALL, ""), files=pumps)},
            {"error_exit_no_retry", "post_upgrade_unreleased", "stale_unreleased_hold"})

        # What a stale plan skips.
        stale = {("stale_unreleased_hold", "write_demo")}
        hop = ("coordinator.py", _WRITE, "        await self._call_demo()\n    async def _call_demo(self):\n" + _WRITE)
        skipped = {
            "an early return": (),
            "a self.<method>() hop": (hop,),
            "a name holding the guard": (("coordinator.py", _GUARD, "        stale = _plan_let_go(self)\n        if stale:\n            return\n"),),
            "an else": (("coordinator.py", _GUARD + _WRITE, "        if _space_let_go(self):\n            pass\n        else:\n    " + _WRITE),),
            "a negated guard": (("coordinator.py", _GUARD + _WRITE, "        if self.on and not _space_let_go(self):\n    " + _WRITE),),
            "a guard among alternatives": (("coordinator.py", _GUARD, "        if self.off or _space_let_go(self):\n            return\n"),),
            "a short circuit": (("coordinator.py", _GUARD + _WRITE, "        _plan_let_go(self) or await actuator.write_demo(None, None, {})\n"),),
            "a guard inside with and try": (("coordinator.py", _GUARD + _WRITE,
                "        try:\n            with self.lock:\n                if _space_let_go(self):\n                    return\n        except OSError:\n            return\n" + _WRITE),),
        }
        for name, edits in skipped.items():
            arm(f"planted: stale=False behind {name}", gaps(_FLIP, *edits), stale)
            arm(f"null: stale=True behind {name}", gaps(*edits), set())
        runs = {
            "an unconditional call after the guard is assigned": "        stale = _plan_let_go(self)\n",
            "a call after a guard that falls through": "        if _space_let_go(self):\n            self.log()\n",
            "a call after a name rebound since the guard": "        stale = _plan_let_go(self)\n        stale = self.other()\n        if stale:\n            return\n",
            "a call a guard only sometimes skips": "        if self.off and _space_let_go(self):\n            return\n",
            "a call after a handler that swallows the return": "        try:\n            self.risky()\n            if _space_let_go(self):\n                return\n        except OSError:\n            pass\n",
        }
        for name, text in runs.items():
            arm(f"null: stale=False on {name}", gaps(_FLIP, ("coordinator.py", _GUARD, text)), set())
        namesake = "def write_demo():\n    return None\n"
        arm("null: a skipped namesake in another module taints nothing",
            gaps(_FLIP, ("coordinator.py", _GUARD + _WRITE, _WRITE + _GUARD + "        namesake.write_demo()\n"),
                 ("coordinator.py", "import off_restore, actuator", "import off_restore, actuator, namesake"), files={"namesake.py": namesake}), set())
        writes_demo = "    async def go(self):\n        await self._apply_action()\n" + _WRITE
        two_up = "    async def between(self):\n        await self._apply_action()\n    async def go(self):\n        await self.between()\n" + _WRITE
        arm("null: a writer the caller's caller also reaches still runs", gaps(_FLIP, ("coordinator.py", _WRITE, _WRITE + two_up)), set())
        arm("null: a writer the guard's own caller also reaches still runs", gaps(_FLIP, ("coordinator.py", _WRITE, _WRITE + writes_demo)), set())
        arm("planted: a guarded function only itself calls", gaps(_FLIP, ("coordinator.py", _CYCLE_CALL, _CYCLE_CALL + "        await self._apply_action()\n")), stale)
        arm("null: a writer an unguarded call also reaches still runs", gaps(_FLIP, ("coordinator.py", _GUARD, _WRITE + _GUARD)), set())
        arm("planted: a stale release whose async_cycle a stale plan skips", gaps(("coordinator.py", _CYCLE_CALL + _GUARD, _GUARD + _CYCLE_CALL)), stale)

        # A class keeping its own holds.
        latch = {"latch.py": _LATCH, "latch_guard.py": _LATCH_GUARD}
        drop = ("latch_guard.py", "switch.release('e')", "pass")
        lost = {("missing_mode_off_release", "LatchSwitch.turn_on"), ("error_exit_no_retry", "LatchSwitch.turn_on"),
                ("post_upgrade_unreleased", "LatchSwitch.turn_on")}
        arm("null: a self-owned hold released by its owner", gaps(files=latch), set())
        handed = {**latch, "built.py": "from . import latch\ndef build(hass):\n    return latch.LatchSwitch(hass.services.async_call)\n"}
        arm("a write handed to a class keeping its own holds reads that class's exits", {(r["release_owner"], *r["release_paths"].values()) for r in
            plant(drop, files=handed)["records"] if r["module"].endswith(".built")}, {("self_owned:heatpump_optimizer.latch.LatchSwitch", "gap", "covered", "covered", "gap", "gap")})
        arm("planted: no caller of the release; the failed claim's rollback is none", gaps(drop, files=latch), lost)
        arm("planted: a release only the class itself calls is none",
            gaps(drop, ("latch.py", "    def release_blind(self):\n", "    def view(self):\n        self.release('e')\n    def release_blind(self):\n"), files=latch), lost)
        arm("planted: a release called past a return is none", gaps(("latch_guard.py", "            switch.release('e')", "            return\n            switch.release('e')"), files=latch), lost)
        arm("planted: a release only the unload reaches is no cycle release",
            gaps(drop, ("latch_guard.py", "self.switch.release_blind()", "self.last()\n    def last(self):\n        self.switch.release('e')"), files=latch), lost)
        arm("planted: another class's release() is none", gaps(("latch_guard.py", "switch.release('e')", "Other().release('e')"), files=latch), lost)
        arm("planted: a release past a return is none",
            gaps(("latch.py", "    def release(self, eid):\n", "    def release(self, eid):\n        return\n"), files=latch), lost)
        arm("planted: no unload release", gaps(("latch_guard.py", "self.switch.release_blind()", "pass"), files=latch),
            {("missing_unload_release", "LatchSwitch.turn_on"), ("post_upgrade_unreleased", "LatchSwitch.turn_on")})
        arm("planted: a rollback is the only release",
            gaps(("latch.py", _LATCH[_LATCH.index("    def release("):], ""), files={"latch.py": _LATCH}), {("unregistered_hold", "LatchSwitch.turn_on")})

        # The runtime map names the innermost function on a line.
        (clean / PKG / "one_line.py").write_text("async def f(h): await h.services.async_call('switch', 'turn_on', {})\n")
        arm("a one-line function's call maps to the function", build_symbol_map(clean)[f"{PKG}/one_line.py:1"], "heatpump_optimizer.one_line::f")
        (clean / PKG / "one_line.py").unlink()

        # Refactor invariance.
        shifted = base / "shifted"
        shutil.copytree(clean, shifted)
        act_s = shifted / PKG / "actuator.py"
        act_s.write_text("# padding\n" * 50 + act_s.read_text())
        clean_seed, shifted_seed = build_seed_ledger(clean), build_seed_ledger(shifted)
        keys = [[(r["module"], r["qualname"], r["state"]) for r in seed["records"]] for seed in (clean_seed, shifted_seed)]
        arm("refactor: shifting lines by +50 keeps symbol keys identical", keys[1], keys[0])
        arm("refactor: symbol ledger validates cleanly after line shift", len(validate_symbol_ledger(clean_seed, shifted)), len(res["sites"]))

        # Migration.
        legacy = base / "legacy.tsv"
        legacy.write_text(
            "# Legacy seed comment\n"
            f"write {PKG}/actuator.py:999 write_demo domain=switch | idle\ttests/demo.py::c1\n"
            "\n"
            f"hold {PKG}/actuator.py:888 write_demo | baseline\ttests/demo.py::c2\n"
            f"hold {PKG}/actuator.py:888 write_demo | baseline\ttests/demo.py::c2\n"
        )
        migrated = migrate_legacy_tsv(legacy, shifted)
        arm("migrate: stale line numbers resolve to current symbol",
            [(r["module"], r["qualname"], r["state"]) for r in migrated["records"]],
            [("heatpump_optimizer.actuator", "write_demo", "idle")])
        source = migrated["records"][0]["legacy_source"]
        arm("migrate: preserves legacy checks, lines, states, and comments",
            (source["checks"], source["legacy_lines"], source["legacy_states"], migrated["source_comments"]),
            (["tests/demo.py::c1", "tests/demo.py::c2"], [999, 888], ["idle", "baseline"], ["# Legacy seed comment"]))
        arm("migrate: each row counts, each cited item is listed once", (migrated["migrated_legacy_rows"], len(source["legacy_items"])), (3, 2))
        joined = build_seed_ledger(clean, legacy)
        arm("seed: a migrated row's citations join its cell",
            ([r["state"] for r in joined["records"] if "legacy_source" in r], joined["migrated_legacy_rows"], "# Legacy seed comment" in joined["source_comments"]),
            (["idle"], 3, True))
        arm("seed: no legacy ledger migrates no row", clean_seed["migrated_legacy_rows"], 0)
        bad_legacy = base / "bad.tsv"
        row = f"write {PKG}/actuator.py:1 write_demo domain=switch | idle"
        for name, text, says in (
            ("an unknown symbol", f"write {PKG}/actuator.py:1 no_such_fn domain=switch | idle\ttests/x.py::y\n", ":1: symbol"),
            ("a row with no check", f"# c\n{row}\n", ":2: expected"),
            ("a check naming no script", f"{row}\ttests/x.py\n", ":1: expected"),
            ("a symbol-keyed row", "write heatpump_optimizer.actuator::write_demo domain=switch | idle\ttests/x.py::y\n", ":1: not a legacy"),
            ("an unknown state", f"{row[:-4]}running\ttests/x.py::y\n", ":1: unknown legacy state"),
            ("no row at all", "# only a comment\n", ": no legacy ledger rows"),
        ):
            bad_legacy.write_text(text)
            try:
                migrate_legacy_tsv(bad_legacy, clean)
                said = "accepted"
            except Refuse as err:
                said = str(err)
            arm(f"refuse: migrating {name}", said.startswith(f"{bad_legacy}{says}"), True)

        # Ledger validation: one bad value per field.
        first = clean_seed["records"][0]
        site = first["call_sites"][0]
        for name, record in {
            "a file:line module": {"module": "actuator.py:10"},
            "a file:line qualname": {"qualname": "write_demo:10"},
            "an unknown symbol": {"qualname": "no_such_fn"},
            "an unknown lifecycle state": {"state": "running"},
            "an unknown kind": {"kind": "read"},
            "an unknown verdict": {"verdict": "bogus_verdict"},
            "an unknown classification": {"classification": "bogus_class"},
            "release_paths that is no object": {"release_paths": "not_an_object"},
            "an unknown release path value": {"release_paths": {**first["release_paths"], "unload": "maybe"}},
            "an unknown release path": {"release_paths": {**first["release_paths"], "sideways": "covered"}},
            "a missing release path": {"release_paths": {}},
            "an empty release_owner": {"release_owner": ""},
            "a domain that is no string": {"domain": 3},
            "a call_index that is a boolean": {"call_sites": [{**site, "call_index": True}]},
            "a line below 1": {"call_sites": [{**site, "line": 0}]},
        }.items():
            arm(f"refuse: {name}", _refuses(validate_symbol_ledger, {**clean_seed, "records": [{**first, **record}]}, clean), True)
        least = {**first, "module": "m", "qualname": "q", "release_owner": "o", "call_sites": [{**site, "call_index": 0, "line": 1}]}
        arm("null: the least value each bound admits", _refuses(_check_schema, least, schema()["properties"]["records"]["items"], "record"), False)
        cell = format_symbol_cell("write", "m", "q", "idle", "switch")
        arm("a symbol cell parses back", parse_symbol_cell(cell), {"kind": "write", "module": "m", "qualname": "q", "domain": "switch", "state": "idle"})
        arm("neither cell form parses the other", (parse_legacy_cell(cell), parse_symbol_cell("write a.py:3 q domain=switch | idle")), (None, None))
        arm("a finding prints its code, symbol and state", HoldFinding("c", "m", "q", "idle", "d").format(), "UNRELEASED [c] m::q | idle: d")
        arm("a site names its symbol", SymbolSite("write", "m", "q", "m.py", None, ()).symbol, "m::q")
        arm("null: the record those were planted in validates", _refuses(validate_symbol_ledger, {**clean_seed, "records": [first]}, clean), False)
        for field in first:
            if field in schema()["properties"]["records"]["items"]["required"]:
                arm(f"refuse: a record without {field}",
                    _refuses(validate_symbol_ledger, {**clean_seed, "records": [{k: v for k, v in first.items() if k != field}]}, clean), True)
        arm("refuse: a duplicate (module, qualname, state)", _refuses(validate_symbol_ledger, {**clean_seed, "records": [first, first]}, clean), True)
        arm("refuse: an empty ledger", _refuses(validate_symbol_ledger, {**clean_seed, "records": []}, clean), True)
        arm("refuse: another schema_version", _refuses(validate_symbol_ledger, {**clean_seed, "schema_version": 2}, clean), True)
        arm("refuse: a value off its pattern", _refuses(_check_schema, "a:1", {"pattern": r"^[a-z.]+$"}, "value"), True)
        arm("refuse: a schema keyword the checker does not implement", _refuses(_check_schema, "x", {"format": "date"}, "value"), True)

    # Live repository controls (the round-11 legacy ledger migrates, the round-12 one validates).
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
