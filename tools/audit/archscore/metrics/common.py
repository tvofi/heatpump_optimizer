"""Shared static model of the package for the a3 architecture metrics.

Stdlib only (``ast``). Everything is derived from the source tree under
``<root>/custom_components/heatpump_optimizer``; nothing is imported or run.
The helpers follow ``tests/structure.py``'s style: small pure functions over
parsed trees, stable ordering, file:line evidence.

The one non-trivial piece is the ROLE engine (``propagate``), shared by
hub_solve_writes, shared_inplace_writes and private_reach. A role says what an
expression evaluates to, as far as the coordinator is concerned:

  ("coord",)              the coordinator instance (``self`` in its class,
                          ``getattr(self, "_ctx", self)``, ``self._ctx``,
                          ``entry.runtime_data``, a ``coord`` parameter ...)
  ("obj", path, cls)      an object reached FROM the coordinator along
                          ``path`` (attribute names, ``"[]"`` for an item),
                          ``cls`` its package class when the AST can type it
  ("self", cls)           a method's own ``self`` in a non-coordinator class
  ("inst", cls, binds)    a package object built on the path, ``binds`` the (attribute, role) pairs its
                          constructor or a later store put on it
  ("elem", role)          a container holding ``role``, at any depth
  ("fn", qual, selfrole)  a package callable that is not being called: a function or bound method
  ("def", id)             the same for a nested ``def`` or a lambda (``Engine.defs``)
  ("part", role, n)       a callable role a ``partial`` was made of, its first ``n`` positional arguments bound; the
                          reading ``_PARTIAL`` of the callable holds what they are

Roles flow into callees through arguments (a parameter's role set is the union
over every analysed call site that hands the function the same callable) and through local
aliases (flow-insensitive: ``x = self._a`` makes ``x`` an alias everywhere in
that function). That is the whole abstraction; its blind spots are listed in
ABOUT.md ("Known limits", "What it does not see").

A type label is what it labels: ``unlabelled`` reads ``cast(T, e)``, ``assert_type(e, T)`` and a call of a ``NewType`` as
``e``, under the names an import, a plain or annotated ``name = label`` or another module's gives them. A class may stand in a class (its key's name is dotted, ``Outer.Inner``), and a
class body may bind a function by assignment (``f = staticmethod(f)``, ``g = module_function``): ``Pkg.wrapper`` knows
the two builtins under any name, and ``Pkg.binds`` says how an attribute binds, which its def alone does not.
"""
from __future__ import annotations

import ast
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

PKG_REL = "custom_components/heatpump_optimizer"
COORD_CLASS = "HeatPumpOptimizerCoordinator"
COORD_MODULE = "coordinator"
HUBS = ("_opt_config", "_thermal_params", "_current_state")
CTX_ATTR = "_ctx"
MAX_PATH = 4

# Mutating container methods. Applied only when the receiver's class is
# unknown (a dict/list/set/deque) or is a package class that does not define
# the name itself (then it is a real method call and is resolved instead).
MUTATORS = frozenset({
    "append", "extend", "insert", "remove", "pop", "popitem", "clear",
    "update", "setdefault", "add", "discard", "sort", "reverse",
    "appendleft", "extendleft", "popleft", "difference_update",
    "intersection_update", "symmetric_difference_update", "__setitem__",
    "__delitem__",
})

#: The containers whose methods are also spelled unbound: ``list.append(xs, x)``.
BUILTIN_TYPES = frozenset({"list", "dict", "set", "object", "frozenset", "bytearray", "deque", "OrderedDict",
                           "defaultdict"})
#: Mutators that hand an item back, so a call whose result is used reads the container.
RETURNING_MUTATORS = frozenset({"pop", "popitem", "popleft", "setdefault"})
#: Standard-library functions that mutate their first argument -> the method each one spells.
MUTATING_FUNCTIONS = {
    "operator.setitem": "__setitem__", "operator.delitem": "__delitem__",
    "operator.iadd": "extend", "operator.iconcat": "extend", "operator.ior": "update",
    "operator.iand": "intersection_update", "operator.isub": "difference_update",
    "operator.ixor": "symmetric_difference_update",
    "heapq.heappush": "append", "heapq.heapify": "sort", "heapq.heappop": "pop",
    "heapq.heapreplace": "setdefault", "heapq.heappushpop": "setdefault",
    "bisect.insort": "append", "bisect.insort_left": "append", "bisect.insort_right": "append",
    "random.shuffle": "sort",
}
#: Annotations of values with no package state behind them: numbers, strings, dates, arrays.
SCALARS = frozenset({"float", "int", "bool", "str", "None", "datetime", "date", "time", "timedelta",
                     "np.ndarray", "numpy.ndarray", "np.floating"})
_INPLACE_DUNDERS = {"__ior__": "update", "__iadd__": "extend"}

# Names Home Assistant reaches by convention (tests/structure.py's lists).
HA_CONVENTION_NAMES = frozenset({
    "async_setup", "async_setup_entry", "async_unload_entry",
    "async_migrate_entry", "async_get_options_flow", "async_remove_entry",
    "async_remove_config_entry_device", "async_get_config_entry_diagnostics",
    "async_redact_data", "async_get_engine", "async_get_config_flow_dialect",
    "async_create_fix_flow", "CONFIG_SCHEMA", "PARALLEL_UPDATES", "PLATFORMS",
})


# ---------------------------------------------------------------------------
# the parsed package


@dataclass
class Mod:
    name: str
    path: Path
    rel: str
    tree: ast.Module
    lines: list[str]
    # local name -> ("mod", modname) | ("sym", modname, symbol) | ("ext", dotted)
    imports: dict[str, tuple] = field(default_factory=dict)
    tops: dict[str, ast.AST] = field(default_factory=dict)


@dataclass
class Cls:
    key: tuple[str, str]
    node: ast.ClassDef
    methods: dict[str, ast.AST]
    base_keys: list[tuple[str, str]]
    ext_bases: list[str]
    kinds: dict[str, str] = field(default_factory=dict)


@dataclass
class Fn:
    qual: str
    mod: str
    cls: tuple[str, str] | None
    node: ast.AST
    params: list[str]
    kind: str  # "function" | "method" | "staticmethod" | "classmethod"

    @property
    def name(self) -> str:
        return self.node.name

    @property
    def is_async(self) -> bool:
        return isinstance(self.node, ast.AsyncFunctionDef)


_WALK: dict[int, tuple[ast.AST, list]] = {}


def is_scalar(ann: ast.AST | None) -> bool:
    """``ann`` admits only ``SCALARS``. It is a claim, not a proof: what it is handed may still be a hub."""
    return ann is not None and set(ast.unparse(ann).strip("'\"").split(" | ")) <= SCALARS


#: (path in the tree, text) -> the parsed module; id of a module, class or function in one -> what is remembered of it.
#: A process that measures the red-team cases reads some sixty modules per case, of which a case changes one or two.
_PARSED: dict[tuple[str, str], ast.Module] = {}
_REMEMBERED: dict[int, dict] = {}
MAX_PARSED = 200


def parsed(path: Path, root: Path) -> ast.Module:
    """The module at ``path``, one tree for every reader of that text at that path: no metric changes a tree it did not
    copy. The path is in the key because two modules of one text are two modules to a reader keyed by node."""
    key = Path(path).relative_to(root).as_posix(), Path(path).read_text()
    if key not in _PARSED:
        if len(_PARSED) >= MAX_PARSED:
            _PARSED.clear()
            _REMEMBERED.clear()
        tree = _PARSED[key] = ast.parse(key[1], filename=key[0])
        _REMEMBERED.update((id(n), {}) for n in walk(tree) if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)))
    return _PARSED[key]


def remembered(node: ast.AST, key, make):
    """``make()``, kept while ``node`` is a module, class or function of a parsed tree, and made anew of any other node.
    ``key`` names what is made and holds all it depends on beside the node."""
    kept = _REMEMBERED.get(id(node))
    if kept is None:
        return make()
    if key not in kept:
        kept[key] = make()
    return kept[key]


def walk(node: ast.AST) -> list:
    """``ast.walk`` as a memoized list (the trees are never mutated)."""
    hit = _WALK.get(id(node))
    if hit is None or hit[0] is not node:
        out = [node]
        i = 0
        AST = ast.AST
        while i < len(out):
            n = out[i]
            i += 1
            for f in n._fields:
                v = getattr(n, f, None)
                if v.__class__ is list:
                    for x in v:
                        if isinstance(x, AST):
                            out.append(x)
                elif isinstance(v, AST):
                    out.append(v)
        hit = (node, out)
        _WALK[id(node)] = hit
    return hit[1]


def _decorator_names(node: ast.AST) -> set[str]:
    out = set()
    for d in getattr(node, "decorator_list", []):
        if isinstance(d, ast.Name):
            out.add(d.id)
        elif isinstance(d, ast.Attribute):
            out.add(d.attr)
        elif isinstance(d, ast.Call):
            f = d.func
            out.add(f.id if isinstance(f, ast.Name) else getattr(f, "attr", ""))
    return out


# ---------------------------------------------------------------------------
# bindings: the one walker of what a statement binds, shared by every metric that follows a name

#: Every ``(node class, field)`` of Python's grammar that stores to a target expression, and what the
#: target gets of the bound value. ``binding_spellings`` in ``tests/arch_score.py`` derives the same set
#: from the grammar and refuses one missing here.
TARGET_FIELDS = {
    ("Assign", "targets"): (), ("AnnAssign", "target"): (), ("NamedExpr", "target"): (),
    ("For", "target"): ("item",), ("AsyncFor", "target"): ("item",), ("comprehension", "target"): ("item",),
    ("withitem", "optional_vars"): ("enter",), ("AugAssign", "target"): ("aug",),
}
_VALUE_FIELD = {"For": "iter", "AsyncFor": "iter", "comprehension": "iter", "withitem": "context_expr"}


def unpack(target: ast.AST, value: ast.AST | None, ops: tuple[str, ...] = ()):
    """``(leaf target, value, ops)`` for each name, attribute or item ``target`` stores to. ``ops`` says
    what the leaf gets of ``value``, applied in order: ``()`` the value itself, ``"item"`` an item of it,
    ``"enter"`` what entering it gives, ``"aug"`` an in-place operation with it. A display is paired with
    its targets and a conditional is both its arms; anything else stays an ``item`` of the whole value, so
    no leaf is ever dropped."""
    if isinstance(target, ast.Starred):
        target = target.value
    while isinstance(value, ast.NamedExpr):
        value = value.value
    if isinstance(value, ast.IfExp):
        yield from unpack(target, value.body, ops)
        yield from unpack(target, value.orelse, ops)
        return
    display = isinstance(value, (ast.Tuple, ast.List, ast.Set))
    if ops[:1] == ("item",) and display:
        for v in value.elts:
            if isinstance(v, ast.Starred):
                yield from unpack(target, v.value, ops)
            else:
                yield from unpack(target, v, ops[1:])
        return
    if isinstance(target, (ast.Tuple, ast.List)):
        if not ops and display and len(value.elts) == len(target.elts) \
                and not any(isinstance(x, ast.Starred) for x in (*value.elts, *target.elts)):
            for t, v in zip(target.elts, value.elts):
                yield from unpack(t, v)
            return
        for t in target.elts:
            yield from unpack(t, value, (*ops, "item"))
        return
    yield target, value, ops


def _stored(name: str, at: ast.AST) -> ast.Name:
    return ast.copy_location(ast.Name(id=name, ctx=ast.Store()), at)


def _pattern(p: ast.AST, subject: ast.AST | None, ops: tuple[str, ...]):
    """The names a ``case`` pattern captures; what a class pattern captures has no readable value."""
    if isinstance(p, (ast.MatchAs, ast.MatchStar)) and p.name:
        yield _stored(p.name, p), subject, ops[:-1] if isinstance(p, ast.MatchStar) else ops
    if isinstance(p, ast.MatchMapping) and p.rest:
        yield _stored(p.rest, p), subject, ops
    if isinstance(p, ast.MatchClass):
        subject = None
    inner = ops if isinstance(p, (ast.MatchAs, ast.MatchOr)) else (*ops, "item")
    for c in ast.iter_child_nodes(p):
        if isinstance(c, ast.pattern):
            yield from _pattern(c, subject, inner)


def node_bindings(n: ast.AST):
    """``(leaf target, value or None, ops)`` for everything node ``n`` itself binds. ``None`` is a value
    no expression spells: an import, an ``except`` name, a ``def`` or a ``class``."""
    kind = type(n).__name__
    for field_ in ("targets", "target", "optional_vars"):
        ops = TARGET_FIELDS.get((kind, field_))
        t = getattr(n, field_, None)
        if ops is None or t is None:
            continue
        value = getattr(n, _VALUE_FIELD.get(kind, "value"))
        if value is None:  # a bare annotation binds nothing
            continue
        for x in t if isinstance(t, list) else [t]:
            yield from unpack(x, value, ops)
    if isinstance(n, ast.Match):
        for case in n.cases:
            yield from _pattern(case.pattern, n.subject, ())
    elif isinstance(n, (ast.Import, ast.ImportFrom)):
        for a in n.names:
            yield _stored(a.asname or a.name.split(".")[0], n), None, ()
    elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) \
            or (isinstance(n, ast.ExceptHandler) and n.name):
        yield _stored(n.name, n), None, ()


_BINDINGS: dict[int, tuple[ast.AST, list]] = {}


def bindings(node: ast.AST) -> list[tuple[ast.AST, ast.AST | None, tuple[str, ...]]]:
    """Every binding under ``node``, itself excluded when it is a ``def``; memoized like ``walk``."""
    hit = _BINDINGS.get(id(node))
    if hit is None or hit[0] is not node:
        hit = (node, [b for n in walk(node) if n is not node or not hasattr(node, "decorator_list")
                      for b in node_bindings(n)])
        _BINDINGS[id(node)] = hit
    return hit[1]


def dotted(e: ast.AST, imports: dict[str, str]) -> str | None:
    """The dotted name ``e`` spells, its first part read through ``imports`` (local name -> external path)."""
    if isinstance(e, ast.Name):
        return imports.get(e.id, e.id)
    if isinstance(e, ast.Attribute):
        base = dotted(e.value, imports)
        return imports.get(f"{base}.{e.attr}", f"{base}.{e.attr}") if base else None
    return None


def external_imports(tree: ast.AST) -> dict[str, str]:
    """Local name -> dotted path, for every absolute import under ``tree``."""
    out: dict[str, str] = {}
    for s in walk(tree):
        if isinstance(s, ast.ImportFrom) and s.level == 0 and s.module:
            for a in s.names:
                out.setdefault(a.asname or a.name, f"{s.module}.{a.name}")
        elif isinstance(s, ast.Import):
            for a in s.names:
                out.setdefault(a.asname or a.name.split(".")[0], a.name if a.asname else a.name.split(".")[0])
    return out


def _follow_labels(tree: ast.AST, out: dict[str, str]) -> None:
    for s in walk(tree):
        if isinstance(s, (ast.Assign, ast.AnnAssign)) and s.value is not None and (path := label_path(s.value, out)):
            out.update((t.id, path) for t in getattr(s, "targets", None) or [s.target] if isinstance(t, ast.Name))


def package_imports(trees: dict[Path, ast.AST]) -> dict[Path, dict[str, str]]:
    """``external_imports`` of each module, and each name bound to a type label: by an assignment, or taken from another
    module of ``trees`` by name (``from .m import as_``) or read off it (``m.as_``)."""
    out = {p: external_imports(t) for p, t in trees.items()}
    taken = [(p, p.parents[n.level - 1].joinpath(*(n.module or "").split(".")), a)
             for p, t in trees.items() for n in walk(t) if isinstance(n, ast.ImportFrom) and n.level for a in n.names]
    before = -1
    while before != (before := sum(map(len, out.values()))):
        for p, src, a in taken:
            bound = a.asname or a.name
            for at in (src.with_suffix(".py"), src / "__init__.py"):
                if (path := out.get(at, {}).get(a.name)) and _is_label(path):
                    out[p][bound] = path
            held_ = out.get(src / f"{a.name}.py", {})
            out[p].update((f"{bound}.{name}", path) for name, path in held_.items() if "." not in name and _is_label(path))
        for p, t in trees.items():
            _follow_labels(t, out[p])
    return out


#: Type label -> how many arguments a call of it takes and which it returns; ``label_path`` is what ``e`` names or makes, or None.
LABELS = {"cast": (2, 1), "assert_type": (2, 0), "NewType()": (1, 0)}


def _is_label(path: str) -> bool:
    *home, name = path.split(".")
    return name in LABELS and home in ([], ["typing"], ["typing_extensions"])


def label_path(e: ast.AST, imports: dict[str, str]) -> str | None:
    path = f"{dotted(e.func, imports)}()" if isinstance(e, ast.Call) else dotted(e, imports) or ""
    return path if _is_label(path) else None


def unlabelled(e: ast.AST, imports: dict[str, str]) -> ast.AST:
    while isinstance(e, ast.Call) and (path := label_path(e.func, imports)):
        count, kept = LABELS[path.split(".")[-1]]
        terms = [*e.args, *[k.value for k in sorted(e.keywords, key=lambda k: k.arg != "typ")]]
        if len(terms) != count:
            break
        e = terms[kept]
    return e


def unaliased(call: ast.Call, local: dict[str, ast.AST]) -> ast.Call:
    """``call`` with a method held in a local spelled out: ``add = xs.append; add(x)`` is ``xs.append(x)``."""
    held_ = local.get(call.func.id) if isinstance(call.func, ast.Name) else None
    if not isinstance(held_, ast.Attribute):
        return call
    return ast.copy_location(ast.Call(func=held_, args=call.args, keywords=call.keywords), call)


def mutation_of(call: ast.Call, imports: dict[str, str]) -> tuple[ast.AST, str, list[ast.AST]] | None:
    """``(receiver, method, remaining arguments)`` when ``call`` mutates a container in place, in any of
    its spellings: bound (``xs.append(x)``), unbound (``list.append(xs, x)``), or a standard-library
    function over it (``operator.setitem``, ``heapq.heappush``: ``MUTATING_FUNCTIONS``)."""
    f = call.func
    name = dotted(f, imports)
    if name in MUTATING_FUNCTIONS and call.args:
        return call.args[0], MUTATING_FUNCTIONS[name], call.args[1:]
    if not isinstance(f, ast.Attribute):
        return None
    method = _INPLACE_DUNDERS.get(f.attr, f.attr)
    if method not in MUTATORS:
        return None
    if name and name.split(".")[-2] in BUILTIN_TYPES and call.args:
        return call.args[0], method, call.args[1:]
    return f.value, method, call.args


def is_property(node: ast.AST) -> bool:
    names = _decorator_names(node)
    return bool(names & {"property", "cached_property", "setter", "getter", "deleter"})


def _type_checking_guard(node: ast.AST, real: bool) -> list:
    """The statements a POSITIVE ``if TYPE_CHECKING:`` runs never, or none. The branch is
    deferred only in the ``body``: an ``else`` runs at runtime. Only the bare sentinel defers:
    ``not TYPE_CHECKING`` and ``TYPE_CHECKING or x`` are true at runtime, so their bodies run --
    ``ast.unparse(test).endswith("TYPE_CHECKING")`` read both as guards (#2320 round 1). ``real``
    is False where the module rebinds the name, which makes the branch code that runs."""
    if not real or not isinstance(node, ast.If):
        return []
    t = node.test
    if isinstance(t, ast.Name):
        return node.body if t.id == "TYPE_CHECKING" else []
    if isinstance(t, ast.Attribute) and t.attr == "TYPE_CHECKING" \
            and isinstance(t.value, ast.Name) and t.value.id in ("typing", "typing_extensions"):
        return node.body
    return []


def _real_type_checking(tree: ast.Module) -> bool:
    """``TYPE_CHECKING`` here is typing's and never rebound: a module that assigns it
    (``TYPE_CHECKING = True``) makes ``if TYPE_CHECKING:`` code that runs."""
    imported = any(isinstance(n, ast.ImportFrom) and n.module in ("typing", "typing_extensions")
                   and any(a.name == "TYPE_CHECKING" and not a.asname for a in n.names)
                   for n in walk(tree))
    rebound = any(isinstance(n, ast.Name) and n.id == "TYPE_CHECKING"
                  and isinstance(n.ctx, ast.Store) for n in walk(tree))
    return imported and not rebound


def _in_type_checking(tree: ast.Module) -> set[int]:
    """ids of the Import nodes a positive ``if TYPE_CHECKING:`` defers (``_type_checking_guard``)."""
    out: set[int] = set()
    real = _real_type_checking(tree)
    for n in walk(tree):
        for stmt in _type_checking_guard(n, real):
            for m in walk(stmt):
                if isinstance(m, (ast.Import, ast.ImportFrom)):
                    out.add(id(m))
    return out


class Pkg:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.dir = self.root / PKG_REL
        self.mods: dict[str, Mod] = {}
        for path in sorted(self.dir.rglob("*.py")):
            rel = path.relative_to(self.root).as_posix()
            name = path.relative_to(self.dir).as_posix()[:-3].replace("/", ".")
            src = path.read_text()
            self.mods[name] = Mod(name, path, rel, parsed(path, self.root), src.splitlines())
        self.type_checking_imports: set[int] = set()
        for m in self.mods.values():
            self.type_checking_imports |= _in_type_checking(m.tree)
            self._index_module(m)
        self.classes: dict[tuple[str, str], Cls] = {}
        self.funcs: dict[str, Fn] = {}
        self._class_body: dict[tuple[str, str], dict[str, ast.AST]] = {}
        self.external = package_imports({m.path: m.tree for m in self.mods.values()})
        for m in self.mods.values():
            for node in m.tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    self._add_fn(m.name, None, node)
                elif isinstance(node, ast.ClassDef):
                    self._add_cls(m, node)
        for c in self.classes.values():
            for b in c.node.bases:
                r = self.resolve_expr_static(c.key[0], b)
                if r and r[0] == "class":
                    c.base_keys.append(r[1])
                else:
                    c.ext_bases.append(ast.unparse(b))
        for c in self.classes.values():
            self._bind_attributes(c)
        # ``other_module.hook = local_function`` at import time (dependency
        # injection, e.g. ``setpoint_check.dhw_gated = dhw_gated``): a call of
        # ``hook`` inside other_module reaches local_function.
        self.injected: dict[tuple[str, str], str] = {}
        for m in self.mods.values():
            for node in m.tree.body:
                if isinstance(node, ast.Assign) and len(node.targets) == 1:
                    t = node.targets[0]
                    if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name):
                        imp = m.imports.get(t.value.id)
                        r = self.resolve_expr_static(m.name, node.value)
                        if imp and imp[0] == "mod" and r and r[0] == "func":
                            self.injected[(imp[1], t.attr)] = r[1]
        self._attrs: dict[tuple[str, str], set[str] | None] = {}
        self._attr_types: dict[tuple[str, str], dict[str, tuple[str, str]]] = {}
        self._subs: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
        for c in self.classes.values():
            for b in c.base_keys:
                self._subs[b].append(c.key)

    # -- indexing ----------------------------------------------------------
    def _index_module(self, m: Mod) -> None:
        pkg_parts = m.name.split(".")[:-1]
        for node in walk(m.tree):
            if isinstance(node, ast.ImportFrom):
                if node.level == 0:
                    for a in node.names:
                        m.imports.setdefault(a.asname or a.name, ("ext", f"{node.module}.{a.name}"))
                    continue
                base = pkg_parts[: len(pkg_parts) - node.level + 1]
                src = ".".join(base + [node.module] if node.module else base)
                for a in node.names:
                    bound = a.asname or a.name
                    target = f"{src}.{a.name}" if src else a.name
                    if target in self.mods:
                        m.imports[bound] = ("mod", target)
                    else:
                        m.imports[bound] = ("sym", src or "__init__", a.name)
            elif isinstance(node, ast.Import):
                for a in node.names:
                    m.imports.setdefault(a.asname or a.name.split(".")[0], ("ext", a.name))
        for node in m.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                m.tops[node.name] = node
            else:
                for t in getattr(node, "targets", [getattr(node, "target", None)]):
                    if isinstance(t, ast.Name):
                        m.tops.setdefault(t.id, node)

    def _add_fn(self, mod: str, cls: tuple[str, str] | None, node: ast.AST) -> Fn:
        decos = _decorator_names(node)
        kind = "function"
        if cls is not None:
            decos |= {self.wrapper(mod, d, cls) for d in node.decorator_list}
            kind = "staticmethod" if "staticmethod" in decos else "classmethod" if "classmethod" in decos else "method"
        a = node.args
        params = [p.arg for p in a.posonlyargs + a.args] + [p.arg for p in a.kwonlyargs]
        qual = f"{mod}:{cls[1]}.{node.name}" if cls else f"{mod}:{node.name}"
        if qual in self.funcs:  # property setter / overload: keep both under distinct quals
            qual = f"{qual}@{node.lineno}"
        fn = Fn(qual, mod, cls, node, params, kind)
        self.funcs[qual] = fn
        return fn

    def wrapper(self, mod: str, e: ast.AST, cls: tuple[str, str] | None = None) -> str | None:
        seen: set = set()
        while isinstance(e, (ast.Name, ast.Attribute)) and ast.dump(e) not in seen:
            seen.add(ast.dump(e))
            name = (dotted(e, self.external[self.mods[mod].path]) or "").removeprefix("builtins.")
            if name in ("staticmethod", "classmethod"):
                return name
            bound = self._class_body.get(cls, {}).get(name) or self.mods[mod].tops.get(name)
            e = getattr(bound, "value", None)
        return None

    def _bind_attributes(self, c: Cls) -> None:
        for name, s in self._class_body[c.key].items():
            e = getattr(s, "value", None)
            kind = self.wrapper(c.key[0], e.func, c.key) if isinstance(e, ast.Call) and len(e.args) == 1 else None
            e = e.args[0] if kind else e
            own = c.methods.get(e.id) if isinstance(e, ast.Name) else None
            r = ("func", own) if own else self.resolve_expr_static(c.key[0], e) if e is not None else None
            if r and r[0] == "func":
                c.methods[name] = r[1]
                c.kinds[name] = kind or ("method" if self.funcs[r[1]].kind == "function" else self.funcs[r[1]].kind)

    def _add_cls(self, m: Mod, node: ast.ClassDef, outer: str = "") -> None:
        key = (m.name, outer + node.name)
        self._class_body[key] = {t.id: s for s in node.body for t in getattr(s, "targets", [getattr(s, "target", None)])
                                 if isinstance(t, ast.Name)} if NAMED_METHODS else {}
        methods: dict[str, ast.AST] = {}
        for s in node.body:
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn = self._add_fn(m.name, key, s)
                methods.setdefault(s.name, fn.qual)
            elif isinstance(s, ast.ClassDef) and NAMED_METHODS:
                self._add_cls(m, s, f"{key[1]}.")
        self.classes[key] = Cls(key, node, methods, [], [])

    # -- resolution --------------------------------------------------------
    def resolve_name(self, mod: str, name: str, _seen: frozenset = frozenset()) -> tuple | None:
        """What a bare module-scope name refers to: ("func", qual) |
        ("class", key) | ("mod", modname) | ("var", (mod, name)) | None."""
        if (mod, name) in _seen or mod not in self.mods:
            return None
        m = self.mods[mod]
        node = m.tops.get(name)
        if node is not None:
            if isinstance(node, ast.ClassDef):
                return ("class", (mod, name))
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return ("func", f"{mod}:{name}")
            return ("var", (mod, name))
        imp = m.imports.get(name)
        if imp is None:
            return None
        if imp[0] == "mod":
            return ("mod", imp[1])
        if imp[0] == "sym":
            return self.resolve_name(imp[1], imp[2], _seen | {(mod, name)})
        return None

    def resolve_expr_static(self, mod: str, e: ast.AST) -> tuple | None:
        """Resolve ``Name`` / ``module.Name`` without any role information."""
        if isinstance(e, ast.Name):
            return self.resolve_name(mod, e.id)
        if isinstance(e, ast.Attribute):
            base = self.resolve_expr_static(mod, e.value)
            if base and base[0] == "mod":
                return self.resolve_name(base[1], e.attr)
            key = base[1] if base and base[0] == "class" else \
                self.instance_of(mod, e.value) if NAMED_METHODS and isinstance(e.value, ast.Call) else None
            for k in self.mro(key) if key else ():
                if (inner := (k[0], f"{k[1]}.{e.attr}")) in self.classes:
                    return ("class", inner)
            if base and base[0] == "class" and (q := self.member(key, e.attr)):
                return ("func", q)
        return None

    def instance_of(self, mod: str, e: ast.AST | None, seen: frozenset = frozenset()) -> tuple[str, str] | None:
        if isinstance(e, ast.Call):
            r = self.resolve_expr_static(mod, e.func)
            return r[1] if r and r[0] == "class" else None
        r = self.resolve_expr_static(mod, e) if e is not None else None
        if r and r[0] == "var" and r[1] not in seen:
            return self.instance_of(r[1][0], getattr(self.mods[r[1][0]].tops[r[1][1]], "value", None), seen | {r[1]})
        return None

    def bound_function(self, mod: str, name: str) -> tuple[str, tuple[str, str] | None] | None:
        seen: set = set()
        while (mod, name) not in seen:
            seen.add((mod, name))
            value = getattr(self.mods[mod].tops.get(name), "value", None)
            r = self.resolve_expr_static(mod, value) if value is not None else None
            if r and r[0] == "func":
                return r[1], None
            if r and r[0] == "var":
                mod, name = r[1]
                continue
            key = self.instance_of(mod, value.value) if isinstance(value, ast.Attribute) else None
            q = self.member(key, value.attr) if key else None
            return (q, key) if q else None
        return None

    def mro(self, key: tuple[str, str]) -> list[tuple[str, str]]:
        out, todo = [], [key]
        while todo:
            k = todo.pop(0)
            if k in out or k not in self.classes:
                continue
            out.append(k)
            todo.extend(self.classes[k].base_keys)
        return out

    def subclasses(self, key: tuple[str, str]) -> list[tuple[str, str]]:
        out, todo = [], list(self._subs.get(key, []))
        while todo:
            k = todo.pop()
            if k not in out:
                out.append(k)
                todo.extend(self._subs.get(k, []))
        return out

    def member(self, key: tuple[str, str], name: str) -> str | None:
        for k in self.mro(key):
            q = self.classes[k].methods.get(name)
            if q:
                return q
        return None

    def binds(self, key: tuple[str, str] | None, name: str, q: str) -> str:
        return next((self.classes[k].kinds[name] for k in self.mro(key) if name in self.classes[k].kinds),
                    self.funcs[q].kind) if key else self.funcs[q].kind

    def attr_types(self, key: tuple[str, str]) -> dict[str, tuple[str, str]]:
        """``self.A = K(...)`` / ``self.A: K`` anywhere in the class -> {A: K}."""
        if key in self._attr_types:
            return self._attr_types[key]
        out: dict[str, tuple[str, str]] = {}
        mod = key[0]
        for k in self.mro(key):
            cls_mod = k[0]
            for fn in [x for x in self.classes[k].node.body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]:
                pann = {}
                a = fn.args
                for p in (*a.posonlyargs, *a.args, *a.kwonlyargs):
                    if p.annotation is not None:
                        pr = self.resolve_expr_static(cls_mod, p.annotation)
                        if pr and pr[0] == "class":
                            pann[p.arg] = pr[1]
                for n in walk(fn):
                    tgt = val = ann = None
                    if isinstance(n, ast.Assign) and len(n.targets) == 1:
                        tgt, val = n.targets[0], n.value
                    elif isinstance(n, ast.AnnAssign):
                        tgt, val, ann = n.target, n.value, n.annotation
                    if not (isinstance(tgt, ast.Attribute) and isinstance(tgt.value, ast.Name) and tgt.value.id == "self"):
                        continue
                    r = None
                    if isinstance(val, ast.Call):
                        r = self.resolve_expr_static(cls_mod, val.func)
                        if r and r[0] == "func":  # K.from_dict(...) classmethod constructor
                            cfn = self.funcs[r[1]]
                            r = ("class", cfn.cls) if cfn.cls and cfn.kind == "classmethod" else None
                    elif isinstance(val, ast.Name) and val.id in pann:
                        r = ("class", pann[val.id])
                    if (r is None or r[0] != "class") and ann is not None:
                        r = self.resolve_expr_static(cls_mod, ann)
                    if r and r[0] == "class":
                        out.setdefault(tgt.attr, r[1])
            for n in self.classes[k].node.body:
                if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                    r = self.resolve_expr_static(cls_mod, n.annotation)
                    if r and r[0] == "class":
                        out.setdefault(n.target.id, r[1])
        self._attr_types[key] = out
        return out

    def attrs_of(self, key: tuple[str, str]) -> set[str] | None:
        """Every attribute ``key``'s instances can have, or None where a base outside the package may add one."""
        if key not in self._attrs:
            names: set[str] | None = {"__dict__", "__class__"}
            for k in self.mro(key):
                c = self.classes[k]
                bases = {b.split(".")[-1] for b in c.ext_bases}
                if "TypedDict" in bases:  # its keys are items; its attributes are a dict's methods
                    names = set(MUTATORS) | {"get", "items", "keys", "values", "copy"}
                    break
                if bases - {"object", "Protocol", "ABC"}:
                    names = None
                    break
                names |= set(c.methods) | {
                    n.id if isinstance(n, ast.Name) else n.attr for n in walk(c.node)
                    if (isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
                    or (isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store))}
            self._attrs[key] = names
        return self._attrs[key]

    @property
    def coord_key(self) -> tuple[str, str]:
        return (COORD_MODULE, COORD_CLASS)

    def fn_of_line(self, mod: str, lineno: int) -> Fn | None:
        best = None
        for fn in self.funcs.values():
            if fn.mod == mod and fn.node.lineno <= lineno <= fn.node.end_lineno:
                if best is None or fn.node.lineno > best.node.lineno:
                    best = fn
        return best


@lru_cache(maxsize=4)
def load(root: str) -> Pkg:
    return Pkg(Path(root))


def reset_caches() -> None:
    """Drop the per-process parse and engine memos (keyed by node id) between trees."""
    _WALK.clear()
    _BINDINGS.clear()
    _ENGINES.clear()
    joined.cache_clear()
    _reaches_hub.cache_clear()


# ---------------------------------------------------------------------------
# the role engine

COORD = ("coord",)
# By the package's naming convention a name ``coord`` / ``coordinator`` holds
# the coordinator (the m3 enumerator's rule); a binding the engine can see
# takes precedence.
COORD_NAMES = frozenset({"coord", "coordinator"})
EMPTY: frozenset = frozenset()
_CALLABLE = ("fn", "def", "part")
#: The reading of a function that every ``partial`` of it joins (``Engine._reading``).
_PARTIAL = ("partial",)
#: The calls outside the package that return a new object in place of their first argument.
_COPIES = frozenset({"dataclasses.replace", "copy.copy", "copy.deepcopy", "copy.replace"})


def _contained(r: tuple) -> bool:
    """A role a container or a built object keeps: the coordinator, a hub, an object of a package class, or a
    callable. Any other coordinator value is dropped, as every number the payload dict holds would be."""
    return r[0] != "obj" or r[2] is not None or (len(r[1]) == 1 and r[1][0] in HUBS)


@lru_cache(maxsize=1 << 16)
def _reaches_hub(r: tuple) -> bool:
    """``r`` is a hub or the coordinator, or a container or a built object that holds one."""
    if r[0] in ("elem", "inst"):
        return any(map(_reaches_hub, [r[1]] if r[0] == "elem" else [x for _attr, x in r[2]]))
    return r == COORD or (r[0] == "obj" and len(r[1]) == 1 and r[1][0] in HUBS)


def boxed(roles) -> frozenset:
    """The roles of a container holding ``roles``. A container of containers holds what they hold: the depth
    is not kept, so ``items`` gives both the item and a container of it."""
    return frozenset(r if r[0] == "elem" else ("elem", r) for r in roles if _contained(r))


def items(roles) -> frozenset:
    """The roles of an item of a container that has ``roles``."""
    return frozenset(x for r in roles if r[0] == "elem" for x in (r, r[1]))


def held(roles) -> frozenset:
    return frozenset(r for r in roles if r[0] == "elem")


def _objects(r: tuple, put) -> tuple:
    """``r`` with ``put(object)`` for the object it is, holds as an item, or is a method of."""
    if r[0] in ("inst", "within"):
        return put(r)
    if r[0] in ("elem", "part"):
        return (r[0], _objects(r[1], put), *r[2:])
    return ("fn", r[1], _objects(r[2], put)) if r[0] == "fn" and r[2] else r


def built(key: tuple, binds) -> tuple:
    """The role of an object of class ``key`` whose attributes hold ``binds``, ``(attribute, role)`` pairs. It keeps the
    attributes of every object below it as its own, and holds such an object as ``("within", class)``, which
    ``attributes`` reads back. So any depth is followed, only not told apart. An object built on itself, in a loop or
    a recursive call, is then the same role again. A nested one would be new each time round, with no fixpoint."""
    out, todo = set(), list(binds)

    def below(o: tuple) -> tuple:
        todo.extend(o[2] if o[0] == "inst" else ())
        return ("within", o[1])
    while todo:
        attr, r = todo.pop()
        out.add((attr, _objects(r, below)))
    return ("inst", key, tuple(sorted(out, key=repr)))


def attributes(o: tuple, attr: str) -> list:
    """What the attribute ``attr`` of the built object ``o`` holds."""
    return [_objects(r, lambda x: ("inst", x[1], o[2])) for k, r in o[2] if k == attr]


@lru_cache(maxsize=1 << 14)
def joined(roles: frozenset) -> frozenset:
    """``roles`` with the objects of one class as one object, which holds what each of them does, and the containers of
    them likewise: a set grows by what an object may hold, not by each combination of it."""
    binds: dict[tuple, set] = defaultdict(set)
    rest = set()
    for r in roles:
        core = r[1] if r[0] == "elem" else r
        if core[0] == "inst":
            binds[r[0], core[1]].update(core[2])
        else:
            rest.add(r)
    if len(rest) + len(binds) == len(roles):
        return roles
    one = {(kind, built(key, b)) for (kind, key), b in binds.items()}
    return frozenset(rest | {("elem", o) if kind == "elem" else o for kind, o in one})


def is_coord_annotation(ann: ast.AST | None) -> bool:
    if ann is None:
        return False
    s = ast.unparse(ann)
    return "Coordinator" in s or s.strip("'\"").endswith("Coord")


_ENGINES: dict[tuple, "Engine"] = {}
#: Counter C15: a call evaluates to what its callee returns, and a hub handed to a collaborator as a
#: zero-argument reader, or rebound onto one of its attributes, is the hub there. ``vector.py``
#: switches it off.
#: Counter C27 (``NAMED_METHODS``): a call of a module-level name bound to a function or method hands its
#: arguments to that one. ``vector.py`` switches it off.
FOLLOW_RETURNS = True
NAMED_METHODS = True


def engine(pkg: Pkg, seed_params: bool = True, indirect: bool = False) -> "Engine":
    """One Engine per (package, seeding, reach) -- run_all shares it across metrics."""
    key = (id(pkg), seed_params, indirect)
    if key not in _ENGINES or _ENGINES[key].pkg is not pkg:
        _ENGINES[key] = Engine(pkg, seed_params=seed_params, indirect=indirect)
    return _ENGINES[key]


class Engine:
    """Role propagation over the package (see the module docstring). ``indirect`` also follows a callable
    held as a value (an alias, a container, a parameter) and an object put into or taken out of a container
    by a call: the reading a hub's census needs, where a missed write is the defect. Without it a callable is
    followed only where it is named, and a container only through a display."""

    def __init__(self, pkg: Pkg, *, seed_params: bool = True, indirect: bool = False):
        self.pkg = pkg
        self.seed_params = seed_params
        self.indirect = False  # the derived tables below read what the constructors name, in either reach
        self.coord_attr_types = pkg.attr_types(pkg.coord_key) if pkg.coord_key in pkg.classes else {}
        #: The class of a hub the coordinator inherits as a descriptor, read where it is annotated. It says
        #: only what a role on the hub cannot be; the hub's own methods (its lazy caches) stay unfollowed.
        self.hub_types: dict[str, tuple[str, str]] = {}
        for key, c in pkg.classes.items():
            for n in c.node.body:
                if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id in HUBS \
                        and (r := pkg.resolve_expr_static(key[0], n.annotation)) and r[0] == "class":
                    self.hub_types.setdefault(n.target.id, r[1])
        self.alias: dict = {}
        self.slots: dict = {}
        self.readers: dict[tuple[str, str], tuple[str, ...]] = {}
        #: id of each nested ``def`` or lambda -> (its node, the package function it is written in).
        self.defs: dict[int, tuple[ast.AST, Fn]] = {
            id(n): (n, fn) for fn in pkg.funcs.values() for n in walk(fn.node)
            if n is not fn.node and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))}
        self._ext: dict[str, dict[str, str]] = {}
        self._names: dict[int, frozenset] = {}
        self._scalar_params: dict[int, set[str]] = {}
        self._scope_memo: dict[int, tuple[list, list]] = {}
        self._env_memo: dict[tuple, dict] = {}
        self._module_values: dict[tuple[str, str], frozenset] = {}
        self._returns_memo: dict = {}
        self._returns_stack: set = set()
        self.alias = self._derive_aliases()
        if FOLLOW_RETURNS:
            for k, v in self._derive_rebinds().items():
                self.alias.setdefault(k, v)
        self.slots = self._derive_coord_slots()
        self.indirect = indirect and FOLLOW_RETURNS
        # what the derivations above read without the tables they were building
        self._env_memo.clear()
        self._returns_memo.clear()

    # -- derived tables ----------------------------------------------------
    def _init_stores(self, cls_key: tuple[str, str]) -> dict[str, list[str]]:
        """param_name -> [self_attr_name, ...] for ``self.F = param`` stores in ``cls_key.__init__``."""
        init = self.pkg.member(cls_key, "__init__")
        if not init:
            return {}
        stores: dict[str, list[str]] = {}
        for s in walk(self.pkg.funcs[init].node):
            if isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.value, ast.Name):
                st = s.targets[0]
                if isinstance(st, ast.Attribute) and isinstance(st.value, ast.Name) and st.value.id == "self":
                    stores.setdefault(s.value.id, []).append(st.attr)
            elif isinstance(s, ast.AnnAssign) and isinstance(s.value, ast.Name):
                st = s.target
                if isinstance(st, ast.Attribute) and isinstance(st.value, ast.Name) and st.value.id == "self":
                    stores.setdefault(s.value.id, []).append(st.attr)
        return stores

    def _derive_aliases(self) -> dict[tuple[str, str], tuple[str, ...]]:
        """(coordinator attr A, field F) -> canonical path, when the
        coordinator constructs ``self.A = K(..., <coord path>, ...)`` and
        ``K.__init__`` stores that parameter as ``self.F`` (so
        ``self._thermal_model.params`` IS ``_thermal_params``). C15: when that argument is a
        zero-argument reader of a coordinator path (``lambda: ctx._thermal_params``, or a method
        reference returning one), ``self.F()`` is that path: ``self.readers``."""
        pkg = self.pkg
        out: dict[tuple[str, str], tuple[str, ...]] = {}
        if pkg.coord_key not in pkg.classes:
            return out
        cnode = pkg.classes[pkg.coord_key].node
        for fnode in [n for n in cnode.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            env = self._local_env(fnode, {"self": frozenset({COORD})}, pkg.coord_key, COORD_MODULE, bare=True)
            for n in walk(fnode):
                if not (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.value, ast.Call)):
                    continue
                t = n.targets[0]
                if not (isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"):
                    continue
                r = pkg.resolve_expr_static(COORD_MODULE, n.value.func)
                if not r or r[0] != "class":
                    continue
                init = pkg.member(r[1], "__init__")
                if not init:
                    continue
                stores = self._init_stores(r[1])
                if not stores:
                    continue
                params = pkg.funcs[init].params[1:]
                bound = {}
                for i, a in enumerate(n.value.args):
                    if i < len(params):
                        bound[params[i]] = a
                for kw in n.value.keywords:
                    if kw.arg:
                        bound[kw.arg] = kw.value
                for p, argexpr in bound.items():
                    if p not in stores:
                        continue
                    for role in self.ev(argexpr, env, COORD_MODULE, pkg.coord_key, bare=True):
                        if role[0] == "obj":
                            for attr in stores[p]:
                                out.setdefault((t.attr, attr), role[1])
                    for role in self._reader_roles(argexpr, env) if FOLLOW_RETURNS else ():
                        if role[0] == "obj":
                            for attr in stores[p]:
                                self.readers.setdefault((t.attr, attr), role[1])
        return out

    def _ctor_role(self, cls_key: tuple[str, str], call: ast.Call, env: dict, mod: str, cls, bare: bool) -> frozenset:
        """Role for a locally constructed package object ``K(...)``, capturing hub/coord args stored on self."""
        init = self.pkg.member(cls_key, "__init__")
        if init:
            params, stores = self.pkg.funcs[init].params[1:], self._init_stores(cls_key)
        else:  # a dataclass or NamedTuple: each annotated field is a parameter stored under its own name
            params = [s.target.id for k in reversed(self.pkg.mro(cls_key)) for s in self.pkg.classes[k].node.body
                      if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name)]
            stores = {p: [p] for p in params}
        binds = {(attr, role)
                 for p, roles in self._arg_roles(params, None, None, call.args, call.keywords, env, mod, cls, bare)
                 for role in roles if _contained(role)
                 for attr in stores.get(p, ())}
        return frozenset({built(cls_key, binds) if binds else ("self", cls_key)})

    def _arg_roles(self, params: list[str], vararg: str | None, kwarg: str | None, args: list, kws: list, env: dict,
                   mod: str, cls, bare: bool = False) -> list[tuple[str, frozenset]]:
        """``(parameter, roles)`` for a call's arguments: a ``*xs`` hands its items to every parameter from
        there on, a ``**kw`` its items to all of them, and a surplus argument lands in ``*vararg`` / ``**kwarg``."""
        out = []
        for i, a in enumerate(args):
            if isinstance(a, ast.Starred):
                r = items(self.ev(a.value, env, mod, cls, bare))
                out += [(p, r) for p in params[i:]] + ([(vararg, boxed(r))] if vararg else [])
            elif i < len(params):
                out.append((params[i], self.ev(a, env, mod, cls, bare)))
            elif vararg:
                out.append((vararg, boxed(self.ev(a, env, mod, cls, bare))))
        for kw in kws:
            r = self.ev(kw.value, env, mod, cls, bare)
            if kw.arg is None:
                out += [(p, items(r)) for p in params] + ([(kwarg, held(r))] if kwarg else [])
            elif kw.arg in params:
                out.append((kw.arg, r))
            elif kwarg:
                out.append((kwarg, boxed(r)))
        return [(p, r) for p, r in out if r]

    @staticmethod
    def _signature(node: ast.AST, off: int) -> tuple[list[str], str | None, str | None]:
        a = node.args
        return ([p.arg for p in (*a.posonlyargs, *a.args)][off:] + [p.arg for p in a.kwonlyargs],
                a.vararg.arg if a.vararg else None, a.kwarg.arg if a.kwarg else None)

    def _bound(self, node: ast.AST, off: int, args: list, kws: list, env: dict, mod: str, cls,
               bare: bool = False) -> dict[str, frozenset]:
        """What a call binds each parameter to, of what fits it (``_fits``)."""
        out: dict[str, frozenset] = {}
        for p, r in self._arg_roles(*self._signature(node, off), args, kws, env, mod, cls, bare):
            if r := self._fits(node, p, r):
                out[p] = out.get(p, EMPTY) | r
        return out

    def _fits(self, node: ast.AST, param: str, roles: frozenset) -> frozenset:
        """What of ``roles`` the parameter ``param`` of ``node`` keeps. One annotated a number keeps what reaches a
        hub and drops the rest: what the engine takes for an object there is a number the solve passes down."""
        if id(node) not in self._scalar_params:
            a = node.args
            self._scalar_params[id(node)] = {p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)
                                             if is_scalar(p.annotation)}
        return frozenset(filter(_reaches_hub, roles)) if param in self._scalar_params[id(node)] else roles

    def _reader_roles(self, e: ast.AST, env: dict) -> frozenset:
        """What calling ``e`` with no argument returns, for a zero-argument lambda or a reference to a
        coordinator method taking only ``self``; empty for anything else."""
        if isinstance(e, ast.Lambda) and not (e.args.args or e.args.posonlyargs or e.args.kwonlyargs):
            return self.ev(e.body, env, COORD_MODULE, self.pkg.coord_key, bare=True)
        if isinstance(e, ast.Attribute):
            out = set()
            for r in self.ev(e.value, env, COORD_MODULE, self.pkg.coord_key, bare=True):
                key = self._role_class(r)
                q = self.pkg.member(key, e.attr) if key in self.pkg.classes else None
                if q and self.pkg.funcs[q].kind == "method" and len(self.pkg.funcs[q].params) == 1:
                    out |= self._returns(q, frozenset({r}))
            return frozenset(out)
        return EMPTY

    def _derive_rebinds(self) -> dict[tuple[str, str], tuple[str, ...]]:
        """C15: (coordinator attr A, field F) -> hub, where some function rebinds ``<coord>.A.F`` to the
        hub, directly (``ctx._thermal_model.params = ctx._thermal_params``) or through a local it also
        rebinds the hub to (``params = replace(..); ctx._thermal_params = params;
        ctx._thermal_model.params = params``): from then on the field IS the hub object."""
        out: dict[tuple[str, str], tuple[str, ...]] = {}
        for fn in self.pkg.funcs.values():
            env = self._local_env(fn.node, self.seed_env(fn), fn.cls, fn.mod, bare=True)
            stores: list[tuple[ast.Attribute, ast.AST]] = [
                (n.targets[0], n.value) for n in walk(fn.node)
                if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Attribute)]
            hub_of: dict[str, str] = {}
            for t, v in stores:
                if isinstance(v, ast.Name) and t.attr in HUBS and COORD in self.ev(t.value, env, fn.mod, fn.cls, True):
                    hub_of[v.id] = t.attr
            for t, v in stores:
                hubs = {r[1][0] for r in self.ev(v, env, fn.mod, fn.cls, True)
                        if r[0] == "obj" and len(r[1]) == 1 and r[1][0] in HUBS}
                if isinstance(v, ast.Name) and v.id in hub_of:
                    hubs.add(hub_of[v.id])
                for base in self.ev(t.value, env, fn.mod, fn.cls, True):
                    if base[0] == "obj" and len(base[1]) == 1 and base[1][0] not in HUBS:
                        for h in sorted(hubs):
                            out.setdefault((base[1][0], t.attr), (h,))
        return out

    def _role_class(self, r: tuple) -> tuple[str, str] | None:
        return self.pkg.coord_key if r == COORD else r[2] if r[0] == "obj" else r[1] if r[0] in ("self", "inst") else None

    def _returns(self, q: str, selfroles: frozenset | None, bound: dict[str, frozenset] | tuple = ()) -> frozenset:
        """C15: the roles ``q`` returns or yields, ``self`` bound to ``selfroles`` and its parameters to
        ``bound``. Memoised; a recursive call reads empty."""
        key = (q, selfroles, frozenset(dict(bound).items()))
        if key in self._returns_memo:
            return self._returns_memo[key]
        if key in self._returns_stack or len(self._returns_stack) > 6:
            return EMPTY
        self._returns_stack.add(key)
        fn = self.pkg.funcs[q]
        env = self.seed_env(fn)
        if selfroles and fn.kind in ("method", "function") and fn.params:
            env[fn.params[0]] = selfroles
        for p, r in dict(bound).items():
            env[p] = env.get(p, EMPTY) | r
        res = self._result_roles(fn.node, self._local_env(fn.node, env, fn.cls, fn.mod, bare=True), fn.mod, fn.cls)
        self._returns_stack.discard(key)
        self._returns_memo[key] = res
        return res

    def _result_roles(self, node: ast.AST, full: dict, mod: str, cls) -> frozenset:
        """What a call of ``node`` (its local environment ``full``) evaluates to: a lambda's body, a
        function's ``return`` values, a generator's yields as the items of what it returns, and a context
        manager's yield as what entering it gives (its ``return`` value reaches nobody)."""
        if isinstance(node, ast.Lambda):
            return self.ev(node.body, full, mod, cls, True)
        is_cm = bool(_decorator_names(node) & {"contextmanager", "asynccontextmanager"})
        out: set = set()
        for n, scope in self._scopes(node)[0]:
            if scope or not isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom)) or n.value is None:
                continue
            r = self.ev(n.value, full, mod, cls, True)
            if isinstance(n, ast.Return):
                out |= EMPTY if is_cm else r
            elif isinstance(n, ast.Yield):
                out |= r if is_cm else boxed(r)
            else:
                out |= items(r) if is_cm else held(r)
        return frozenset(out)

    def _def_returns(self, e: ast.Call, did: int, off: int, env: dict, mod: str, cls, bare: bool) -> frozenset:
        """What calling the nested ``def`` or lambda ``did`` with ``e``'s arguments gives; a recursive call
        reads empty."""
        node, owner = self.defs[did]
        bound = self._bound(node, off, e.args, e.keywords, env, mod, cls, bare)
        names = self._spelled(node)
        seen = {k: v for k, v in env.items() if k in names}
        key = (did, frozenset(seen.items()), frozenset(bound.items()))
        if key not in self._returns_memo:
            if (did, "ret") in self._returns_stack:
                return EMPTY
            self._returns_stack.add((did, "ret"))
            full = self._child_env(node, seen, owner.mod, owner.cls, bound, bare)
            self._returns_memo[key] = self._result_roles(node, full, owner.mod, owner.cls)
            self._returns_stack.discard((did, "ret"))
        return self._returns_memo[key]

    def _callable_roles(self, e: ast.AST, env: dict, mod: str, cls, bare: bool = False) -> list[tuple[tuple, int]]:
        return [(r, off) for r, off, _at in self._called(self.ev(e, env, mod, cls, bare))]

    def _imports(self, mod: str) -> dict[str, str]:
        if mod not in self._ext:
            m = self.pkg.mods[mod]
            self._ext[mod] = {k: v[1] for k, v in m.imports.items() if v[0] == "ext"} \
                | {k: v for k, v in self.pkg.external[m.path].items() if _is_label(v)}
        return self._ext[mod]

    def _call_roles(self, e: ast.Call, env: dict, mod: str, cls, bare: bool) -> frozenset:
        """C15: a call is what its callee returns: a stored zero-argument reader (``self._params()``), or a
        package callable, however ``e.func`` reaches it. A call over a container that is no package
        callable (``d.get(k)``, ``d.items()``, ``enumerate(xs)``, ``next(it)``, ``sorted(xs)``) has no body to
        read, so it is each thing it may hand back: the container, an item, or a tuple of items."""
        f, out = e.func, set()
        fnode = f.value if isinstance(f, ast.Attribute) else None
        froles = self.ev(f, env, mod, cls, bare)
        for r in froles:
            if r[0] == "obj" and r[1] in self.readers:
                path = self.readers[r[1]]
                out.add(("obj", path, self.coord_attr_types.get(path[0]) if len(path) == 1 else None))
        targets = self._callable_roles(f, env, mod, cls, bare)
        for (kind, *who), off in targets:
            if kind == "fn":
                fn = self.pkg.funcs[who[0]]
                skip = off + self._takes_self((kind, *who))
                out |= self._returns(who[0], frozenset({who[1]}) if who[1] else None,
                                     self._bound(fn.node, skip, e.args, e.keywords, env, mod, cls, bare))
            else:
                out |= self._def_returns(e, who[0], off, env, mod, cls, bare)
        if targets:
            return frozenset(out)
        name = dotted(f, self._imports(mod)) or ""
        last = f.attr if isinstance(f, ast.Attribute) else name.split(".")[-1]
        if not self.indirect:
            return frozenset(out)
        if last in ("deepcopy", "type"):
            return frozenset(out)
        given = [self.ev(a.value if isinstance(a, ast.Starred) else a, env, mod, cls, bare) for a in e.args]
        kwargs = [(k.arg, self.ev(k.value, env, mod, cls, bare)) for k in e.keywords]
        if last == "partial":
            for role, off, _at in self._called(given[0]) if given else ():
                a = self._node(role).args
                room = len(a.posonlyargs) + len(a.args) - self._takes_self(role)  # past it, all go to ``*args``
                out.add(("part", role, min(off + len(e.args) - 1, room)))
            return frozenset(out)
        if last == "SimpleNamespace":
            return frozenset({built(("types", last), {(k, r) for k, rs in kwargs if k for r in rs})})
        if last in BUILTIN_TYPES:
            out |= {r for _k, rs in kwargs for r in boxed(rs)}
        if fnode is not None:
            given.append(held(self.ev(fnode, env, mod, cls, bare)))
            if last in ("get", "pop", "setdefault"):  # the default is handed back as it is
                out |= {r for rs in given[1:2] for r in rs}
        elif last in ("next", "anext"):
            out |= {r for rs in given[1:2] for r in rs}
        for rs in (*given, *(rs for _k, rs in kwargs)):
            out |= items(rs)
        return frozenset(out)

    def _module_value(self, mod: str, name: str) -> frozenset:
        """The callables a module-level name holds: ``_APPLY = _bump``, ``_STEPS = (_bump, ..)``."""
        key = (mod, name)
        if key not in self._module_values:
            self._module_values[key] = EMPTY
            value = getattr(self.pkg.mods[mod].tops.get(name), "value", None)
            if isinstance(value, ast.AST):
                def callable_(r: tuple) -> bool:
                    return callable_(r[1]) if r[0] == "elem" else r[0] in _CALLABLE
                self._module_values[key] = frozenset(
                    r for r in self.ev(value, {}, mod, None, True) if callable_(r))
        return self._module_values[key]

    def _entered(self, roles: frozenset) -> frozenset:
        """What ``with <roles> as x`` binds: a package class's ``__enter__`` result, else the value itself."""
        out: set = set()
        for r in roles:
            key = self._role_class(r)
            q = next((q for m in ("__enter__", "__aenter__") if key in self.pkg.classes
                      and (q := self.pkg.member(key, m))), None)
            out |= self._returns(q, frozenset({r})) if q else {r}
        return frozenset(out)

    def _derive_coord_slots(self) -> dict[tuple[str, str], set[str]]:
        """Per non-coordinator class: the ``self.X`` attributes that hold the
        coordinator. ``coordinator`` for CoordinatorEntity subclasses (HA sets
        it in the base __init__), plus ``self.X = <coord param>`` stores."""
        pkg = self.pkg
        out: dict[tuple[str, str], set[str]] = {}
        for key, c in pkg.classes.items():
            if key == pkg.coord_key:
                continue
            slots = set()
            for k in pkg.mro(key):
                if any("CoordinatorEntity" in b for b in pkg.classes[k].ext_bases):
                    slots.add("coordinator")
                for n in walk(pkg.classes[k].node):
                    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        a = n.args
                        cps = {p.arg for p in a.args + a.kwonlyargs
                               if p.arg in ("coord", "coordinator") or is_coord_annotation(p.annotation)}
                        for s in walk(n):
                            if isinstance(s, (ast.Assign, ast.AnnAssign)):
                                tg = s.targets[0] if isinstance(s, ast.Assign) else s.target
                                if (isinstance(tg, ast.Attribute) and isinstance(tg.value, ast.Name)
                                        and tg.value.id == "self" and isinstance(s.value, ast.Name)
                                        and s.value.id in cps):
                                    slots.add(tg.attr)
            if slots:
                out[key] = slots
        return out

    # -- evaluation ----------------------------------------------------------
    def canon(self, path: tuple[str, ...]) -> tuple[str, ...]:
        for _ in range(4):
            if len(path) >= 2 and (path[0], path[1]) in self.alias:
                path = self.alias[(path[0], path[1])] + path[2:]
            else:
                break
        return path

    def _typed(self, role: tuple) -> tuple[str, str] | None:
        """The class an ``obj`` role is known to have, a hub's annotated one included."""
        return role[2] or (self.hub_types.get(role[1][0]) if len(role[1]) == 1 else None)

    def step(self, role: tuple, attr: str) -> tuple | None:
        pkg = self.pkg
        if role == COORD:
            if attr == CTX_ATTR:
                return COORD
            return ("obj", (attr,), self.coord_attr_types.get(attr))
        if role[0] == "obj":
            path, cls = role[1], role[2]
            typed = self._typed(role)
            if len(path) >= MAX_PATH:
                return None
            if typed and (known := pkg.attrs_of(typed)) is not None and attr not in known:
                return None  # a type error, not a read: the role reached a name that never holds the object
            newpath = self.canon(path + (attr,))
            if newpath != path + (attr,):
                cls2 = self.coord_attr_types.get(newpath[0]) if len(newpath) == 1 else None
            else:
                cls2 = pkg.attr_types(cls).get(attr) if cls else None
            return ("obj", newpath, cls2)
        if role[0] == "self":
            if attr in self.slots.get(role[1], ()):
                return COORD
            return None
        return None

    def step_all(self, role: tuple, attr: str) -> list[tuple]:
        """What reading ``attr`` off ``role`` gives: its value, and the method it names, uncalled."""
        if role[0] in _CALLABLE and attr in ("__call__", "__func__"):
            return [("fn", role[1], None) if attr == "__func__" and role[0] == "fn" else role]
        key = self._role_class(role)
        q = self.pkg.member(key, attr) if self.indirect and key in self.pkg.classes else None
        method = [("fn", q, role if self.pkg.binds(key, attr, q) == "method" else None)] \
            if q and not is_property(self.pkg.funcs[q].node) else []
        if role[0] == "inst":
            hits = attributes(role, attr)
            if not hits and attr in self.slots.get(role[1], ()):
                hits = [COORD]
            return hits + method
        s = self.step(role, attr)
        return ([s] if s else []) + method

    def ev(self, e: ast.AST, env: dict, mod: str, cls, bare: bool = False) -> frozenset:
        if isinstance(e, ast.Name):
            r = env.get(e.id, EMPTY)
            if not r and self.seed_params and e.id in COORD_NAMES:
                return frozenset({COORD})
            if not r and self.indirect:
                st = self.pkg.resolve_name(mod, e.id)
                if st and st[0] == "func":
                    return frozenset({("fn", st[1], None)})
                if st and st[0] == "var":
                    return self._module_value(*st[1])
            return r
        if isinstance(e, ast.Lambda):
            return frozenset({("def", id(e))}) if self.indirect and id(e) in self.defs else EMPTY
        if isinstance(e, ast.Attribute):
            if e.attr == "runtime_data":
                return frozenset({COORD})
            out = set()
            st = self.pkg.resolve_expr_static(mod, e) if self.indirect else None
            if st and st[0] == "func":
                out.add(("fn", st[1], None))
            elif st and st[0] == "var":
                out |= self._module_value(*st[1])
            for r in self.ev(e.value, env, mod, cls, bare):
                out.update(self.step_all(r, e.attr))
            return frozenset(out)
        if isinstance(e, ast.Call):
            f = e.func
            if isinstance(f, ast.Name) and f.id == "vars" and len(e.args) == 1:  # ``e.__dict__`` (D7-k1-17)
                return frozenset().union(*(self.step_all(r, "__dict__") for r in self.ev(e.args[0], env, mod, cls, bare)))
            if isinstance(f, ast.Name) and f.id == "getattr" and len(e.args) >= 2 \
                    and isinstance(e.args[1], ast.Constant) and isinstance(e.args[1].value, str):
                name = e.args[1].value
                if name == "runtime_data":
                    return frozenset({COORD})
                base = self.ev(e.args[0], env, mod, cls, bare)
                if name == CTX_ATTR:
                    return base
                out = {s for r in base for s in self.step_all(r, name)}
                if len(e.args) > 2:
                    out |= self.ev(e.args[2], env, mod, cls, bare)
                return frozenset(out)
            if (inner := unlabelled(e, self._imports(mod))) is not e:
                return self.ev(inner, env, mod, cls, bare)
            r = self.pkg.resolve_expr_static(mod, f)
            if r and r[0] == "class":
                if r[1] == self.pkg.coord_key:
                    return frozenset({COORD})
                return self._ctor_role(r[1], e, env, mod, cls, bare) if FOLLOW_RETURNS else EMPTY
            return self._call_roles(e, env, mod, cls, bare) if FOLLOW_RETURNS else EMPTY
        if isinstance(e, (ast.List, ast.Tuple, ast.Set)):
            out = set()
            for elt in e.elts:
                if isinstance(elt, ast.Starred):
                    out |= held(self.ev(elt.value, env, mod, cls, bare))
                else:
                    out |= boxed(self.ev(elt, env, mod, cls, bare))
            return frozenset(out)
        if isinstance(e, ast.Dict):
            out = set()
            for k, v in zip(e.keys, e.values):
                r = self.ev(v, env, mod, cls, bare)
                out |= held(r) if k is None else boxed(r)
            return frozenset(out)
        if isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            return boxed(self.ev(e.value if isinstance(e, ast.DictComp) else e.elt, env, mod, cls, bare))
        if isinstance(e, ast.BinOp):
            return held(self.ev(e.left, env, mod, cls, bare) | self.ev(e.right, env, mod, cls, bare))
        if isinstance(e, ast.Subscript):
            roles = self.ev(e.value, env, mod, cls, bare)
            return items(roles) | (held(roles) if isinstance(e.slice, ast.Slice) else EMPTY) | {
                ("obj", r[1] + ("[]",), None) for r in roles
                if r[0] == "obj" and len(r[1]) < MAX_PATH and ("elem", r) not in roles}  # else ``items`` gave it
        if isinstance(e, (ast.NamedExpr, ast.Await, ast.Starred)):
            return self.ev(e.value, env, mod, cls, bare)
        if isinstance(e, ast.IfExp):
            return self.ev(e.body, env, mod, cls, bare) | self.ev(e.orelse, env, mod, cls, bare)
        if isinstance(e, ast.BoolOp):
            out = EMPTY
            for v in e.values:
                out = out | self.ev(v, env, mod, cls, bare)
            return out
        return EMPTY

    @staticmethod
    def _grow(env: dict, name: str, roles: frozenset) -> bool:
        had = env.get(name, EMPTY)
        if not roles or roles <= had or (new := joined(had | roles)) == had:
            return False
        env[name] = new
        return True

    def _store(self, leaf: ast.AST, roles: frozenset, env: dict) -> bool:
        """Bind ``roles`` to a leaf target: a name; the container a subscript stores into, one box per
        subscript; or, for a hub, the attribute of a package object built on this path."""
        if isinstance(leaf, ast.Name):
            return self._grow(env, leaf.id, roles)
        while isinstance(leaf, ast.Subscript):
            leaf, roles = leaf.value, boxed(roles)
            if isinstance(leaf, ast.Name):
                return self._grow(env, leaf.id, roles)
        if not (isinstance(leaf, ast.Attribute) and isinstance(leaf.value, ast.Name)):
            return False

        def hub(r: tuple) -> bool:
            return hub(r[1]) if r[0] == "elem" else r[0] == "obj" and r[1][0] in HUBS
        new = {(leaf.attr, r) for r in roles if hub(r)}
        old = env.get(leaf.value.id, EMPTY)
        grown = set()
        for key in {r[1] for r in old if r[0] in ("self", "inst")} if new else ():
            binds = new.union(*(r[2] for r in old if r[0] == "inst" and r[1] == key))
            grown.add(built(key, binds))
        return self._grow(env, leaf.value.id, frozenset(grown))

    def _put(self, call: ast.Call, env: dict, local: dict[str, ast.AST], mod: str, cls, bare: bool) -> bool:
        """A mutating call puts its arguments' roles into the container it mutates."""
        hit = mutation_of(unaliased(call, local), self._imports(mod))
        if hit is None or not (hit[2] or call.keywords):
            return False
        recv, method, args = hit
        given = [self.ev(a, env, mod, cls, bare) for a in args]
        if method in ("append", "add", "appendleft", "insert", "__setitem__", "setdefault"):
            roles = boxed(given[-1]) if given else EMPTY
        elif method in ("extend", "extendleft", "update", "symmetric_difference_update"):
            # the items of an iterable, a mapping's values, or a pair's second half
            roles = frozenset().union(*(held(r) for r in given),
                                      *(boxed(self.ev(k.value, env, mod, cls, bare)) for k in call.keywords))
        else:  # it takes items out or reorders them: ``xs.sort(key=f)`` keeps no ``f``
            return False
        return self._store(recv, roles, env)

    def _local_env(self, fnode: ast.AST, params: dict, cls, mod: str, bare: bool = False) -> dict:
        """``params`` and every local ``fnode`` binds, to a fixpoint. Memoised on the names ``fnode`` spells,
        the only ones its result depends on."""
        names = self._spelled(fnode)
        seen = {k: frozenset(v) for k, v in params.items() if k in names}
        key = (id(fnode), mod, cls, frozenset(seen.items()))
        if key not in self._env_memo:
            self._env_memo[key] = self._fix_env(fnode, seen, cls, mod, bare)
        return {**params, **self._env_memo[key]}

    def _spelled(self, node: ast.AST) -> frozenset:
        if id(node) not in self._names:
            self._names[id(node)] = frozenset(n.id for n in walk(node) if isinstance(n, ast.Name))
        return self._names[id(node)]

    def _fix_env(self, fnode: ast.AST, env: dict, cls, mod: str, bare: bool) -> dict:
        binds = [(t, v, ops) for t, v, ops in bindings(fnode) if v is not None]
        calls = [n for n in walk(fnode) if isinstance(n, ast.Call)] if self.indirect else []
        local = {t.id: v for t, v, ops in binds if isinstance(t, ast.Name) and not ops}
        for n in walk(fnode) if self.indirect else ():
            if n is not fnode and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and id(n) in self.defs:
                self._grow(env, n.name, frozenset({("def", id(n))}))
        for _ in range(4):
            changed = False
            for t, v, ops in binds:
                roles = self.ev(v, env, mod, cls, bare)
                for op in ops:
                    roles = items(roles) if op == "item" else held(roles) if op == "aug" else self._entered(roles)
                changed |= self._store(t, roles, env)
            for c in calls:
                changed |= self._put(c, env, local, mod, cls, bare)
            if not changed:
                break
        return env

    def _child_env(self, node: ast.AST, env: dict, mod: str, cls, bound: dict[str, frozenset],
                   bare: bool = False) -> dict:
        """The environment of a nested ``def`` or lambda: the enclosing one less what its parameters
        shadow, each parameter's default, and the roles ``bound`` to it at its calls."""
        a = node.args
        pos = [*a.posonlyargs, *a.args]
        params = [p.arg for p in (*pos, *a.kwonlyargs, a.vararg, a.kwarg) if p is not None]
        child = {k: v for k, v in env.items() if k not in params}
        defaults = [*zip(pos[len(pos) - len(a.defaults):], a.defaults), *zip(a.kwonlyargs, a.kw_defaults)]
        for p, d in defaults:
            if d is not None:
                self._grow(child, p.arg, self.ev(d, env, mod, cls, bare))
        for p, r in bound.items():
            self._grow(child, p, r)
        return self._local_env(node, child, cls, mod, bare)

    def _scopes(self, root: ast.AST) -> tuple[list[tuple[ast.AST, int]], list[tuple[ast.AST, int]]]:
        """``root``'s nodes as ``(node, scope)``, a parent before its children, and each scope as ``(its def,
        lambda or class, the scope around it)``: scope 0 is ``root``'s own."""
        if id(root) not in self._scope_memo:
            nodes: list = []
            scopes: list = [(root, 0)]
            todo = [(root, 0)]
            while todo:
                n, at = todo.pop()
                nodes.append((n, at))
                inner = at
                if n is not root and isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                    scopes.append((n, at))
                    inner = len(scopes) - 1
                body = getattr(n, "body", ())
                body = {id(b) for b in (body if isinstance(body, list) else [body])}
                todo.extend((c, inner if id(c) in body else at) for c in reversed(list(ast.iter_child_nodes(n))))
            self._scope_memo[id(root)] = (nodes, scopes)
        return self._scope_memo[id(root)]

    def scoped(self, fn: Fn, env: dict) -> list[tuple[ast.AST, dict]]:
        """``(node, environment it is evaluated in)`` for every node of ``fn``, a parent before its
        children. ``env`` is the function's own; a nested ``def`` or lambda reads the roles its calls bound,
        which ``propagate`` keeps in it under ``"<id>:<parameter>"``."""
        nodes, scopes = self._scopes(fn.node)
        envs = [env]
        for n, around in scopes[1:]:
            cur = envs[around]
            if id(n) in self.defs and FOLLOW_RETURNS:
                tag = f"{id(n)}:"
                cur = self._child_env(n, cur, fn.mod, fn.cls,
                                      {k[len(tag):]: v for k, v in cur.items() if k.startswith(tag)})
            envs.append(cur)
        return [(n, envs[at]) for n, at in nodes]

    def seed_env(self, fn: Fn) -> dict:
        """Roles a function has on its own, before any call site."""
        env: dict[str, frozenset] = {}
        a = fn.node.args
        if fn.cls == self.pkg.coord_key and fn.kind == "method":
            env[fn.params[0]] = frozenset({COORD})
        elif fn.cls is not None and fn.kind == "method" and fn.params:
            env[fn.params[0]] = frozenset({("self", fn.cls)})
        if self.seed_params:
            for p in a.posonlyargs + a.args + a.kwonlyargs:
                if p.arg in ("coord", "coordinator") or is_coord_annotation(p.annotation):
                    env[p.arg] = env.get(p.arg, EMPTY) | {COORD}
        return env

    # -- call resolution -----------------------------------------------------
    def _named(self, r: tuple | None, call: ast.Call | None = None) -> list[tuple[str, frozenset | None, int]]:
        """What a call of the module-scope name resolved to ``r`` runs, in ``callees``' form. Counter C27: a name
        the module binds to a function or a method (``hold = HoldOp.hold``, ``hold = HoldOp().hold``) is that one
        (``bound_function``: its qual, and the class of the receiver it is read off, or None). ``_running`` gives the
        same form for one function read off an instance of ``key`` (``receiver``: its roles) or off a class. The call
        decides whether a receiver is bound, not the decorator alone: one that leaves no room for it, with an argument
        for each parameter or the first one named, binds none."""
        pkg = self.pkg
        if r and r[0] == "func":
            return [(r[1], None, 0)]
        if r and r[0] == "class":
            init = pkg.member(r[1], "__init__")
            return [(init, frozenset({("self", r[1])}), 1)] if init else []
        if r and r[0] == "var" and NAMED_METHODS and (hit := pkg.bound_function(*r[1])):
            return self._running(*hit, call=call)
        return []

    def _running(self, q: str, key: tuple[str, str] | None, kind: str = "", receiver: frozenset | None = None,
                 call: ast.Call | None = None) -> list[tuple[str, frozenset | None, int]]:
        kind, a = kind or self.pkg.funcs[q].kind, self.pkg.funcs[q].node.args
        first, *others = [p.arg for p in (*a.posonlyargs, *a.args)] or [None]
        full = NAMED_METHODS and call is not None and (
            (first and any(k.arg == first for k in call.keywords))
            or (a.vararg is None and len(call.args) > len(others) and not any(isinstance(x, ast.Starred) for x in call.args)))
        bound = kind == "method" and key is not None and not full
        return [(q, (receiver or frozenset({("self", key)})) if bound else None, int(bound or kind == "classmethod"))]

    def callees(self, fn: Fn, call: ast.Call, env: dict) -> list[tuple[str, frozenset | None, int]]:
        """[(qual, self_roles or None, arg offset)] for a call expression."""
        return [c[:3] for c in self._callees(fn, call, env)]

    def _callees(self, fn: Fn, call: ast.Call, env: dict) -> list[tuple]:
        """``callees``, each one reached through a value followed by the reading a ``partial`` of it joins, or ``()``."""
        pkg, f, out = self.pkg, call.func, []
        if isinstance(f, ast.Name):
            r = pkg.resolve_name(fn.mod, f.id)
            if r and r[0] == "var" and r[1] in pkg.injected:
                r = ("func", pkg.injected[r[1]])
            out += self._named(r, call)
        elif isinstance(f, ast.Attribute):
            m = f.attr
            v = f.value
            st = pkg.resolve_expr_static(fn.mod, v)
            if st and st[0] == "mod":
                return self._named(pkg.resolve_name(st[1], m), call)
            if st and st[0] == "class":
                q = pkg.member(st[1], m)
                return self._running(q, None, pkg.binds(st[1], m, q)) if q else out
            if st and st[0] == "var" and NAMED_METHODS and (key := pkg.instance_of(fn.mod, v)):
                q = pkg.member(key, m)
                return self._running(q, key, pkg.binds(key, m, q), call=call) if q else out
            if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "super" and fn.cls:
                for b in pkg.classes[fn.cls].base_keys:
                    q = pkg.member(b, m)
                    if q:
                        out.append((q, env.get(fn.params[0], EMPTY) if fn.params else EMPTY, 1))
                        break
                return out
            roles = self.ev(v, env, fn.mod, fn.cls)
            for r in roles:
                key = None
                if r == COORD:
                    key = pkg.coord_key
                elif r[0] == "obj" and r[2]:
                    key = r[2]
                elif r[0] in ("self", "inst"):
                    key = r[1]
                if key and key in pkg.classes:
                    q = pkg.member(key, m)
                    if q:
                        out += self._running(q, key, pkg.binds(key, m, q), frozenset({r}), call)
        if not out:  # reached through a value: an alias, a parameter, a container, a ``partial``
            out = [(r[1], frozenset({r[2]}) if r[2] else None, off + self._takes_self(r), at)
                   for r, off, at in self._called(self.ev(f, env, fn.mod, fn.cls)) if r[0] == "fn"]
        return out

    def references(self, fn: Fn, node: ast.AST, env: dict) -> list[tuple[str, frozenset | None]]:
        """A method or function referenced without being called (a callback)."""
        pkg = self.pkg
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
            out = []
            for r in self.ev(node.value, env, fn.mod, fn.cls):
                key = pkg.coord_key if r == COORD else r[2] if r[0] == "obj" else r[1] if r[0] in ("self", "inst") else None
                if key and key in pkg.classes:
                    q = pkg.member(key, node.attr)
                    if q:
                        out.append((q, frozenset({r})))
            st = pkg.resolve_expr_static(fn.mod, node)
            if st and st[0] == "func":
                out.append((st[1], None))
            return out
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            r = pkg.resolve_name(fn.mod, node.id)
            if r and r[0] == "func":
                return [(r[1], None)]
        return []

    # -- propagation -----------------------------------------------------------
    def propagate(self, roots: dict[str, dict] | None = None) -> tuple[dict[str, dict], set[str]]:
        """Worklist to a fixpoint. ``roots`` maps qual -> initial param roles;
        None means every function, each with its ``seed_env``. Returns
        (param env per reached function, reached set)."""
        ck = None if roots is not None else "ALL"
        if ck and getattr(self, "_prop_all", None) is not None:
            return self._prop_all
        self.argued, self.received = {}, set()
        res = self._propagate(roots)
        if ck:
            self.handed_over = (self.argued, self.received)
            self._prop_all = res
        return res

    def _given(self, call: ast.Call, env: dict, mod: str, cls) -> set:
        """The values a call outside the package is given: what each operand of its receiver and its arguments
        evaluates to, at any depth, for what outside code makes of one is not known. An attribute and a
        package call are only what they evaluate to."""
        got: set = set()
        f = call.func
        todo = [*([f.value] if isinstance(f, ast.Attribute) else []), *call.args, *(k.value for k in call.keywords)]
        while todo:
            e = todo.pop()
            if isinstance(e, ast.expr):
                got |= self.ev(e, env, mod, cls)
            if isinstance(e, ast.Call):
                r = self.pkg.resolve_expr_static(mod, e.func)
                if (r and r[0] == "class") or self._callable_roles(e.func, env, mod, cls):
                    continue
                # a copy is not its first argument, whose items it may hold; a partial is the callable, bound
                new = dotted(e.func, self._imports(mod)) in _COPIES or any(r[0] == "part" for r in self.ev(e, env, mod, cls))
                todo += [*e.args[new:], *e.keywords]
            elif not isinstance(e, (ast.Attribute, ast.Lambda)):
                todo += ast.iter_child_nodes(e)
        return got | items(got)

    def _of_hub(self, r: tuple) -> bool:
        """``r`` is a hub, a part of one or holds one. A field the hub's class declares a number is no part:
        nothing is written through it."""
        return _reaches_hub(r) or (r[0] == "obj" and r[1][0] in HUBS and not self._number(r[1]))

    def _kept(self, roles) -> set:
        """What of ``roles``, and of their items, outside code may hand a callable to a hub's harm: a hub, a part of
        one, a callable, an object of a package class, and a container of any."""
        return {r for r in (*roles, *items(roles)) if _contained(r) or self._of_hub(r)}

    def _number(self, path: tuple[str, ...]) -> bool:
        """Whether ``path`` starts at a field its hub's class annotates, or defaults to, a number."""
        key = self.coord_attr_types.get(path[0]) or self.hub_types.get(path[0])
        for s in (s for k in self.pkg.mro(key) for s in self.pkg.classes[k].node.body) if key in self.pkg.classes else ():
            if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name) and s.target.id == path[1]:
                return is_scalar(s.annotation)
            if isinstance(s, ast.Assign) and any(isinstance(t, ast.Name) and t.id == path[1] for t in s.targets):
                return isinstance(s.value, ast.Constant) and isinstance(s.value.value, (int, float))
        return False

    def _stores(self, mod: str, call: ast.Call) -> bool:
        """Whether ``call`` only keeps what it is given: it builds a dataclass of the package, and no code but the dataclass's
        runs there (``_ctor_role`` reads its fields). So no base outside the package, no metaclass, no other decorator, no
        special method that has a part in building, no property setter, and no default that may be a descriptor."""
        r = self.pkg.resolve_expr_static(mod, call.func)
        if not r or r[0] != "class" or self.pkg.attrs_of(r[1]) is None:
            return False

        def named(m: str, e: ast.AST) -> str | None:
            return dotted(e.func if isinstance(e, ast.Call) else e, self._imports(m))
        if any(self.pkg.member(r[1], m) for m in ("__init__", "__new__", "__post_init__", "__setattr__")):
            return False
        for k in self.pkg.mro(r[1]):
            c = self.pkg.classes[k].node
            if c.keywords or any(named(k[0], d) != "dataclasses.dataclass" for d in c.decorator_list):
                return False
            for n in c.body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if any(isinstance(d, ast.Attribute) and d.attr == "setter" for d in n.decorator_list):
                        return False
                elif (v := getattr(n, "value", None)) and not isinstance(v, ast.Constant) and named(k[0], v) != "dataclasses.field":
                    return False
        return True

    def _handed(self, call: ast.Call, env: dict, mod: str, cls) -> list[tuple[tuple, dict[str, frozenset], tuple]]:
        """``(callable, what each of its parameters may hold, _PARTIAL or ())`` for each package callable a call outside the
        package is given, at any depth of its arguments, or that one of those returns. Outside code hands a callable
        what this call gave it, what a callable it was given returned, or what it got elsewhere, which is not
        followed; nor is a method it looks up on an object it was given. Which of the first two reaches which
        parameter is that code's own business, so each parameter may hold every value among them the engine keeps: a
        hub, a callable, an object of the package, a container of one (``_kept``). A value it does not keep, a number
        to a reader of hubs, goes where it stands: what follows the callable, as it is and as its items."""
        got = self._given(call, env, mod, cls)
        in_order = (dotted(call.func, self._imports(mod)) or "").split(".")[-1] == "partial"  # Python says which, and where each goes
        given = [*call.args, *call.keywords]
        called = set(self._called(got))
        if not called:
            return []
        rest: dict[tuple, dict[str, frozenset]] = {}
        for at, a in enumerate(given[:1] if in_order else given):
            others = [k for k in call.keywords if k is not a]
            whole = [*call.args[at + 1:], *others]
            spread = [ast.Starred(value=x.value if isinstance(x, ast.keyword) else x, ctx=ast.Load()) for x in whole]
            spread = [ast.Starred(value=ast.List(elts=spread, ctx=ast.Load()), ctx=ast.Load())]
            for role, off in self._callable_roles(a.value if isinstance(a, ast.keyword) else a, env, mod, cls):
                into = rest.setdefault((role, off), {})
                for args, kws in ((call.args[at + 1:], others), *(() if in_order else ((spread, []),))):
                    for p, r in self._bound(self._node(role), off + self._takes_self(role), args, kws, env, mod, cls).items():
                        into[p] = into.get(p, EMPTY) | r
        pool = joined(frozenset(self._kept(got)))
        while True:  # what the callables return is given to each, and called, until it adds nothing
            out, had = [], (pool, len(called))
            for role, off, at in called:
                bound = {} if in_order else self._filled(role, off, pool)
                for p, r in rest.get((role, off), {}).items():
                    bound[p] = bound.get(p, EMPTY) | r
                out.append((role, bound, _PARTIAL if in_order else at))
            if in_order:
                return out
            for (kind, *who), bound, _at in out:
                if kind == "fn":
                    back = self._returns(who[0], frozenset({who[1]}) if who[1] else None, bound)
                else:
                    node, owner = self.defs[who[0]]
                    back = self._result_roles(node, self._child_env(node, env, owner.mod, owner.cls, bound, True),
                                              owner.mod, owner.cls)
                pool = joined(pool | self._kept(back))
            called |= set(self._called(pool))
            if (pool, len(called)) == had:
                return out

    def _called(self, roles) -> list[tuple[tuple, int, tuple]]:
        """``(("fn", ..) or ("def", ..) role, positional arguments already bound, _PARTIAL if a partial or ())`` for
        each package callable among ``roles``."""
        out = []
        for r in roles:
            r, off, at = (*r[1:], _PARTIAL) if r[0] == "part" else (r, 0, ())
            if r[0] in ("self", "inst") and (q := self.pkg.member(r[1], "__call__")):
                r = ("fn", q, r)
            if r[0] in _CALLABLE:
                out.append((r, off, at))
        return out

    def _node(self, role: tuple) -> ast.AST:
        return self.defs[role[1]][0] if role[0] == "def" else self.pkg.funcs[role[1]].node

    def _takes_self(self, role: tuple) -> bool:
        """Whether the callable ``role`` fills its first parameter itself."""
        kind = "function" if role[0] == "def" else self.pkg.funcs[role[1]].kind
        return kind == "classmethod" or (role[0] == "fn" and kind != "staticmethod" and role[2] is not None)

    def _filled(self, role: tuple, off: int, roles: frozenset) -> dict[str, frozenset]:
        """``roles`` in every parameter of the callable ``role`` past the first ``off``, but not ``role`` itself: outside code
        hands a callable to itself only where it stands among what follows it, which ``_handed`` reads apart."""
        def itself(r: tuple) -> bool:
            return r == role or (r[0] in ("elem", "part") and itself(r[1]))
        roles, node = frozenset(r for r in roles if not itself(r)), self._node(role)
        names, vararg, kwarg = self._signature(node, off + self._takes_self(role))
        hubs = frozenset(filter(self._of_hub, roles))
        given = {p: self._fits(node, p, roles) | hubs for p in names} | {p: boxed(roles) for p in (vararg, kwarg) if p}
        return {p: r for p, r in given.items() if r}

    def _propagate(self, roots):
        pkg = self.pkg
        #: One environment per function and reading of it (``_reading``).
        envs: dict[str, dict[tuple, dict]] = {}
        if roots is None:
            roots = {q: self.seed_env(fn) for q, fn in pkg.funcs.items()}
        else:
            roots = {q: {**self.seed_env(pkg.funcs[q]), **{k: frozenset(v) for k, v in e.items()}}
                     for q, e in roots.items()}
        work = dict.fromkeys((q, ()) for q in roots)  # an ordered set: one visit answers every change since the last
        for q, e in roots.items():
            envs[q] = {(): dict(e)}

        def reach(role, bound, at=(), of=()) -> None:
            """Give the callable ``role`` what ``bound`` says of each parameter, and queue what that changed, in
            the reading ``at`` or the one ``bound`` joins from the reading ``of``, the caller's."""
            if role[0] == "def":
                cq, tag = self.defs[role[1]][1].qual, f"{role[1]}:"
                if cq not in envs:
                    return
                into = envs[cq]
            else:
                cq, tag = role[1], ""
                ours, by = envs.setdefault(cq, {}), at or self._reading(bound, of)
                into = {by: ours.get(by)}
                if into[by] is None:  # what its nested functions were handed is the same in each
                    into[by] = ours[by] = {**self.seed_env(pkg.funcs[cq]), **{
                        k: r for e in ours.values() for k, r in e.items() if ":" in k}}
                    work[cq, by] = None
            for by, new in into.items():
                changed = False
                if role[0] == "fn" and role[2] and pkg.funcs[cq].kind in ("method", "function") and pkg.funcs[cq].params:
                    self.received.add(cq)
                    changed |= self._grow(new, pkg.funcs[cq].params[0], role[2])
                if not tag:
                    self.argued.setdefault(cq, set()).update(p for p, r in bound.items() if COORD in r)
                for p, r in bound.items():
                    if tag:  # a value of no known type off a non-hub path is a number to a closure over the solve
                        r = frozenset(x for x in r if _contained(x) or x[1][0] in HUBS)
                    changed |= self._grow(new, tag + p, r)
                if changed:
                    work[cq, by] = None

        while work:
            (q, by), _ = work.popitem()
            fn = pkg.funcs[q]
            called_funcs = set()
            for n, env in self.scoped(fn, self._local_env(fn.node, envs[q][by], fn.cls, fn.mod)):
                if isinstance(n, ast.Call):
                    called_funcs.add(id(n.func))
                    cs = [(("fn", *c[:2]), *c[2:]) for c in self._callees(fn, n, env)]
                    cs += [c for c in self._called(self.ev(n.func, env, fn.mod, fn.cls)) if c[0][0] == "def"]
                    for role, off, *had in cs:
                        reach(role, self._bound(self._node(role), off, n.args, n.keywords, env, fn.mod, fn.cls), *had or ((),), by)
                    for role, held_, at in () if cs or self._stores(fn.mod, n) else self._handed(n, env, fn.mod, fn.cls):
                        reach(role if role[0] == "def" else ("fn", role[1], role[2] and frozenset({role[2]})), held_, at, by)
                elif id(n) not in called_funcs and isinstance(n, (ast.Attribute, ast.Name)):
                    for cq, selfroles in self.references(fn, n, env):
                        reach(("fn", cq, selfroles), {})
        penv: dict[str, dict] = {}
        for q, ours in envs.items():
            penv[q] = {}
            for env in ours.values():
                for name, r in env.items():
                    self._grow(penv[q], name, r)
        return penv, set(penv)

    @staticmethod
    def _reading(bound: dict[str, frozenset], of: tuple = ()) -> tuple:
        """Which reading of a function a call joins: ``(parameter, callable)`` for a parameter that holds exactly one
        callable, the first by name. A function that forwards one with its arguments, ``run(fn, *args)``, is read once
        per callable: read once for all its callers it would hand each callable the arguments of every other. A call that
        hands over none joins ``()``. One that hands over several in each parameter that has any does so for the callable
        its own function is read for, in the reading ``of``, and joins ``("several", callable)``. What a ``partial``
        binds and what its later call hands over join ``_PARTIAL``, whichever comes first and whatever they hold. So a
        function has at most one reading per callable of the package and parameter, one more per callable, and two."""
        several = False
        for p, roles in sorted(bound.items()):
            who = set()
            for r in roles:
                while r[0] == "part":
                    r = r[1]
                if r[0] in _CALLABLE:
                    who.add(r[:2])
            if len(who) == 1:
                return (p, *who)
            several |= bool(who)
        return ("several", *of[1:]) if several else ()

    # -- write sites -------------------------------------------------------------
    def write_sites(self, fn: Fn, env: dict, own_params: frozenset = frozenset()) -> list[dict]:
        """Every write this function performs through a role-carrying base. A write through ``own_params``, or
        through a method's receiver, is the object's ``own``.

        kind: "rebind"  coord.A = v            (a store ON the coordinator)
              "attr"    <obj>.F = v / del / setattr / augassign
              "item"    <obj>[k] = v / del / augassign
              "mutate"  <obj>.append(...) etc. on an untyped container
        """
        pkg, out = self.pkg, []
        full = self._local_env(fn.node, env, fn.cls, fn.mod)
        own_self = fn.params[0] if (fn.kind == "method" and fn.params and fn.cls != pkg.coord_key) else None

        def is_own(e, cur_env):
            while isinstance(e, (ast.Attribute, ast.Subscript)):
                if COORD in self.ev(e, cur_env, fn.mod, fn.cls):
                    return False
                e = e.value
            return isinstance(e, ast.Name) and e.id in own_names

        # locals that alias the method's own object or a part of it
        # (``state = self.state``): writes through them are the object
        # mutating itself, not a reach into someone else's state. What lies past
        # the coordinator (``self.c.box``) is the coordinator's.
        own_names = {*own_params, *([own_self] if own_self else [])}
        if own_names:
            for _ in range(3):
                for n in walk(fn.node):
                    if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                        if is_own(n.value, full):
                            own_names.add(n.targets[0].id)

        def emit(kind, roles, field_, node, via, cur_env, base):
            own = is_own(base, cur_env)
            for r in roles:
                if kind in ("item", "mutate") and r[0] == "obj" and (typed := self._typed(r)) \
                        and "__setitem__" not in (pkg.attrs_of(typed) or ("__setitem__",)):
                    continue  # an object of a class that is no container has no item to store
                if r == COORD and kind == "attr":
                    out.append(dict(kind="rebind", path=(field_,), field=field_, line=node.lineno, via=via, own=own))
                elif r[0] == "obj":
                    out.append(dict(kind=kind, path=r[1], field=field_, line=node.lineno, via=via, own=own))

        def store_target(t, node, via, cur_env):
            if isinstance(t, (ast.Tuple, ast.List)):
                for e in t.elts:
                    store_target(e.value if isinstance(e, ast.Starred) else e, node, via, cur_env)
            elif isinstance(t, ast.Attribute):
                emit("attr", self.ev(t.value, cur_env, fn.mod, fn.cls), t.attr, node, via, cur_env, t.value)
            elif isinstance(t, ast.Subscript):
                emit("item", self.ev(t.value, cur_env, fn.mod, fn.cls), "[]", node, via, cur_env, t.value)

        for n, cur_env in self.scoped(fn, full):
            for t, v, _ops in node_bindings(n):
                if v is not None:
                    store_target(t, n, "augassign" if isinstance(n, ast.AugAssign) else "assign", cur_env)
            if isinstance(n, ast.Delete):
                for t in n.targets:
                    store_target(t, n, "del", cur_env)
            elif isinstance(n, ast.Call):
                f = n.func
                if isinstance(f, ast.Name) and f.id in ("setattr", "delattr") and len(n.args) >= 2:
                    name = n.args[1].value if isinstance(n.args[1], ast.Constant) else "<dynamic>"
                    emit("attr", self.ev(n.args[0], cur_env, fn.mod, fn.cls), name, n, f.id, cur_env, n.args[0])
                elif (hit := mutation_of(n, self._imports(fn.mod))) is not None:
                    recv, method, _args = hit
                    called = f.attr if isinstance(f, ast.Attribute) else method
                    keep = {r for r in self.ev(recv, cur_env, fn.mod, fn.cls)
                            if r[0] == "obj" and (r[2] is None or not pkg.member(r[2], called))}
                    emit("mutate", frozenset(keep), called, n, called, cur_env, recv)
        return out


def site_key(fn: Fn, pkg: Pkg, s: dict) -> str:
    return f"{pkg.mods[fn.mod].rel.split('/')[-1]}:{s['line']}"
