"""untyped_payload_keys: top-level keys the coordinator publishes in
``coordinator.data`` that no TypedDict contract declares.

Definition. The PRODUCER is ``_async_update_data`` of the
DataUpdateCoordinator subclass: what it returns is ``coordinator.data``. Its
key set is derived statically by following the returned dict:

  * dict literals (constant keys; ``**x`` spreads followed into ``x``),
  * ``d["k"] = ..`` (tuple targets too), ``d.update({..})`` / ``d.update(k=..)``,
    ``d.setdefault("k", ..)``, ``d |= {..}``,
  * ``d.update(f())`` / ``return f()`` / ``return await f()`` into the callee's
    returned dict, through methods (role engine) and module functions,
  * ``g(.., d, ..)`` into ``g``'s writes on that parameter,
  * a name into each binding of it (``common.node_bindings``), in any form.

Keys whose name is not a literal (``{k: .. for k in ..}``, ``d[var] = ..``)
are counted separately as DYNAMIC emission sites; they cannot be typed by
name and are a blind spot of the key count. So is an expression or a binding
the census has no arm for: a site, never an empty dict.

A key is TYPED when some dict on its path to ``coordinator.data`` is
annotated with a package ``TypedDict`` (class or functional form) that
declares it: the tracked variable's annotation, the parameter's annotation,
or the emitting function's return annotation. A TypedDict declared anywhere
else does not count -- a contract has to be attached to the producer.

Headline: produced keys that are not typed. Details: produced total, typed,
dynamic sites, the surfaces' top-level reads (the m2 enumerator's scope,
generalised to the role engine), keys read but never produced (dangling),
keys produced but read by no surface module.
"""
from __future__ import annotations

import ast
import copy
import time
from pathlib import Path

from . import common as C

SURFACE_MODULES = ("sensor", "binary_sensor", "climate", "switch", "entity", "button", "datetime", "diagnostics")


#: Counter C1b: an untyped key spelled other than a bare ``Any`` is untyped. ``vector.py`` switches it off.
ANY_SPELLINGS = True
#: Counter C14: a parameter annotated with a package class holds an instance of it. ``vector.py`` switches it off.
FOLLOW_ANNOTATED = True
_TYPE_ALIAS = getattr(ast, "TypeAlias", ())


def _parsed(ann: ast.AST) -> ast.AST:
    """A string annotation as the expression it spells; any other node as it is."""
    if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
        try:
            return ast.parse(ann.value, mode="eval").body
        except SyntaxError:
            return ann
    return ann


#: Wrappers that state no type of their own: the annotation is the first argument.
_QUALIFIERS = ("Required", "NotRequired", "ReadOnly")
_WRAPPERS = (*_QUALIFIERS, "Annotated")


def annotation_members(ann: ast.AST, spellings: bool = True) -> list[ast.AST]:
    """The types an annotation admits, each wrapper and union taken apart: ``Required`` /
    ``NotRequired`` / ``ReadOnly`` / ``Annotated[X, ..]`` are ``X``; ``Optional[X]`` is ``X`` and
    ``None``; ``Union[..]`` and ``a | b`` are their members, in any order; a string annotation is the
    expression it spells. The one reader of an annotation's spelling, shared by ``is_any`` (C1b) and
    ``Flow.seed`` (C14), so the two cannot disagree on what a spelling is (#2293's review).
    ``spellings=False`` is C1 alone: only the TypedDict qualifiers are taken apart."""
    if spellings:
        ann = _parsed(ann)
        if isinstance(ann, ast.BinOp) and isinstance(ann.op, ast.BitOr):
            return annotation_members(ann.left) + annotation_members(ann.right)
    if isinstance(ann, ast.Subscript):
        head = ast.unparse(ann.value).split(".")[-1]
        elts = ann.slice.elts if isinstance(ann.slice, ast.Tuple) else [ann.slice]
        if head in _QUALIFIERS or (spellings and head in _WRAPPERS):
            return annotation_members(elts[0], spellings)
        if spellings and head == "Optional":
            return annotation_members(elts[0]) + [ast.Constant(value=None)]
        if spellings and head == "Union":
            return [m for e in elts for m in annotation_members(e)]
    return [ann]


def is_any(ann: ast.AST) -> bool:
    """An annotation that states no type: ``Any`` or ``object``, under Required / NotRequired / ReadOnly.

    A key declared this way is not a contract: a ``total=False`` TypedDict of every
    key as ``Any`` read 164 -> 0 with no consumer checked (red-team attempt 01).
    C1b: nor is one that only spells it differently (ARCH-s3, round 10; attempt 17): a string
    annotation, ``Optional`` or ``Annotated`` around one, and a union with one member (``Any | None``,
    ``Union[float, Any]``), because a union with ``Any`` accepts every value. A package alias of one is
    resolved by the caller (``resolve_aliases``), which knows the package.
    """
    return any(ast.unparse(m).split(".")[-1] in ("Any", "object")
               for m in annotation_members(ann, ANY_SPELLINGS))


def _alias_bindings(stmts):
    """``(name, value)`` for every module-level binding (including compound bodies and tuple unpacks)
    that can be a type alias."""
    todo = list(stmts)
    while todo:
        s = todo.pop()
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        if isinstance(s, _TYPE_ALIAS):
            yield s.name.id, s.value
        for n in ast.walk(s) if not hasattr(s, "body") else [s]:
            for t, v, ops in C.node_bindings(n):
                if isinstance(t, ast.Name) and v is not None and not ops:
                    yield t.id, v
        for attr in ("body", "orelse", "finalbody"):
            sub = getattr(s, attr, None)
            if isinstance(sub, list) and sub and isinstance(sub[0], ast.stmt):
                todo.extend(sub)
        for h in getattr(s, "handlers", ()) or ():
            todo.extend(h.body)


def _import_any_aliases(pkg: C.Pkg) -> set[tuple[str, str]]:
    """(module, local_name) for direct imports of typing.Any, typing_extensions.Any, or builtins.object."""
    targets = {"typing.Any", "typing_extensions.Any", "builtins.object"}
    return {
        (m.name, local)
        for m in pkg.mods.values()
        for local, imp in m.imports.items()
        if imp[0] == "ext" and imp[1] in targets
    }


def _resolve_alias_sym(pkg: C.Pkg, mod: str, name: str, _seen: frozenset = frozenset()) -> tuple[str, str] | None:
    """Resolve a module symbol through package re-exports (including re-exported import aliases)."""
    if (mod, name) in _seen or mod not in pkg.mods:
        return None
    m = pkg.mods[mod]
    if name in m.tops:
        return (mod, name)
    imp = m.imports.get(name)
    if imp is None:
        return None
    if imp[0] == "ext":
        return (mod, name)
    if imp[0] == "sym":
        return _resolve_alias_sym(pkg, imp[1], imp[2], _seen | {(mod, name)})
    return None


def _resolve_alias_expr(pkg: C.Pkg, mod: str, e: ast.AST) -> tuple[str, str] | None:
    r = pkg.resolve_expr_static(mod, e)
    if r and r[0] == "var":
        return r[1]
    if isinstance(e, ast.Name):
        return _resolve_alias_sym(pkg, mod, e.id)
    if isinstance(e, ast.Attribute):
        base = pkg.resolve_expr_static(mod, e.value)
        if base and base[0] == "mod":
            return _resolve_alias_sym(pkg, base[1], e.attr)
    return None


def resolve_aliases(pkg: C.Pkg, mod: str, ann: ast.AST, aliases: set[tuple[str, str]]) -> ast.AST:
    """``ann`` (in module ``mod``) with every name bound to an untyped alias in ``aliases`` spelled ``Any``."""
    if not aliases:
        return ann

    def alias(e: ast.AST) -> bool:
        if isinstance(e, ast.Name) and (mod, e.id) in aliases:
            return True
        target = _resolve_alias_expr(pkg, mod, e)
        return target is not None and target in aliases

    class Spell(ast.NodeTransformer):
        def visit_Name(self, n):
            return ast.Name(id="Any", ctx=ast.Load()) if alias(n) else n

        def visit_Attribute(self, n):
            return ast.Name(id="Any", ctx=ast.Load()) if alias(n) else self.generic_visit(n)

        def visit_Constant(self, n):  # a string annotation, parsed and spelled in turn
            p = _parsed(n)
            return n if p is n else self.visit(p)

        def visit_JoinedStr(self, n):  # an f-string's parts are not annotations
            return n

    return Spell().visit(_parsed(copy.deepcopy(ann)))


def any_aliases(pkg: C.Pkg) -> set[tuple[str, str]]:
    """(module, name) of every module-level or import alias of an untyped annotation, chained included."""
    found: set[tuple[str, str]] = set()
    if not ANY_SPELLINGS:
        return found
    found |= _import_any_aliases(pkg)
    while True:
        new = {(m.name, name) for m in pkg.mods.values() for name, val in _alias_bindings(m.tree.body)
               if is_any(resolve_aliases(pkg, m.name, val, found))}
        if new <= found:
            return found
        found |= new


def typed_dicts(pkg: C.Pkg) -> dict[tuple[str, str], set[str]]:
    aliases = any_aliases(pkg)

    def typed(mod: str, ann: ast.AST) -> bool:
        return not is_any(resolve_aliases(pkg, mod, ann, aliases))

    out: dict[tuple[str, str], set[str]] = {}
    todo = list(pkg.classes.values())
    for _ in range(4):
        for c in todo:
            if c.key in out:
                continue
            if any(b.split(".")[-1] == "TypedDict" for b in c.ext_bases) or any(b in out for b in c.base_keys):
                keys = {s.target.id for s in c.node.body if isinstance(s, ast.AnnAssign)
                        and isinstance(s.target, ast.Name) and typed(c.key[0], s.annotation)}
                for b in c.base_keys:
                    keys |= out.get(b, set())
                out[c.key] = keys
    for m in pkg.mods.values():  # functional form: X = TypedDict("X", {"k": T})
        for s in m.tree.body:
            if isinstance(s, ast.Assign) and isinstance(s.value, ast.Call) and isinstance(s.value.func, (ast.Name, ast.Attribute)) \
                    and ast.unparse(s.value.func).split(".")[-1] == "TypedDict" and len(s.value.args) >= 2 \
                    and isinstance(s.value.args[1], ast.Dict) and isinstance(s.targets[0], ast.Name):
                out[(m.name, s.targets[0].id)] = {
                    k.value for k, v in zip(s.value.args[1].keys, s.value.args[1].values)
                    if isinstance(k, ast.Constant) and typed(m.name, v)}
    return out


class Flow:
    def __init__(self, pkg: C.Pkg, eng: C.Engine):
        self.pkg, self.eng = pkg, eng
        self.td = typed_dicts(pkg)
        self.memo: dict[tuple, tuple[dict, set]] = {}
        self.envs: dict[str, dict] = {}
        #: The keys being built that a cycle cut short, and the modules and binding lists read so far.
        self.cut: set = set()
        self.modules: dict[str, C.Fn] = {}
        self._binds: dict[str, list] = {}
        self._callsite_args: dict[tuple[str, str], list[tuple[C.Fn, ast.AST]]] | None = None

    def env(self, fn: C.Fn) -> dict:
        if fn.qual not in self.envs:
            self.envs[fn.qual] = self.eng._local_env(fn.node, self.seed(fn), fn.cls, fn.mod)
        return self.envs[fn.qual]

    def seed(self, fn: C.Fn) -> dict:
        """The engine's seed, and C14: a parameter annotated with a package class (``X``, or ``X`` and
        ``None`` in any spelling ``annotation_members`` takes apart) holds an instance of it, the role
        a method's own ``self`` has,
        so ``state.as_dict()`` on ``state: away_mode.AwayState`` reaches the method whose dict is
        published (ARCH-s3, round 10: ten away keys were invisible; attempt 16)."""
        env = self.eng.seed_env(fn)
        a = fn.node.args
        for p in (a.posonlyargs + a.args + a.kwonlyargs) if FOLLOW_ANNOTATED else ():
            if p.annotation is None or p.arg in env:
                continue
            types = [m for m in annotation_members(p.annotation) if ast.unparse(m) != "None"]
            r = self.pkg.resolve_expr_static(fn.mod, types[0]) if len(types) == 1 else None
            if r and r[0] == "class" and r[1] not in self.td:
                env[p.arg] = frozenset({("self", r[1])})
        return env

    def contract(self, fn: C.Fn, ann: ast.AST | None) -> set[str]:
        if ann is None:
            return set()
        for m in annotation_members(ann):
            r = self.pkg.resolve_expr_static(fn.mod, m)
            if r and r[0] == "class" and r[1] in self.td:
                return self.td[r[1]]
            if isinstance(m, ast.Constant) and isinstance(m.value, str):
                r = self.pkg.resolve_name(fn.mod, m.value)
                if r and r[0] == "class" and r[1] in self.td:
                    return self.td[r[1]]
        return set()

    def loop_bindings(self, fn: C.Fn) -> dict[str, list]:
        out: dict[str, list] = {}
        for n in C.walk(fn.node):
            if isinstance(n, (ast.For, ast.AsyncFor)) and isinstance(n.target, ast.Name) \
                    and isinstance(n.iter, (ast.Tuple, ast.List)):
                out.setdefault(n.target.id, []).extend(n.iter.elts)
        return out

    @staticmethod
    def body_nodes(fn: C.Fn):
        """Nodes of fn excluding nested function / lambda bodies."""
        out, todo = [], list(ast.iter_child_nodes(fn.node))
        while todo:
            n = todo.pop()
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                continue
            out.append(n)
            todo.extend(ast.iter_child_nodes(n))
        return out

    def merge(self, acc: dict, keys: dict, typed: set[str], origin: str) -> None:
        for k, (t, o) in keys.items():
            t = t or k in typed
            if k not in acc:
                acc[k] = (t, o)
            else:
                acc[k] = (acc[k][0] or t, acc[k][1])

    def _is_dict_wrapper(self, fn: C.Fn, func: ast.AST) -> bool:
        imp = self.pkg.mods[fn.mod].imports
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            if func.attr in ("copy", "deepcopy") and (func.value.id == "copy" or imp.get(func.value.id) == ("ext", "copy")):
                return True
            if func.attr == "MappingProxyType" and (func.value.id == "types" or imp.get(func.value.id) == ("ext", "types")):
                return True
        if isinstance(func, ast.Name):
            target = imp.get(func.id)
            if target in (("ext", "copy.copy"), ("ext", "copy.deepcopy"), ("ext", "types.MappingProxyType")):
                return True
            if func.id == "MappingProxyType" and target is None:
                return True
        return False

    def expr_keys(self, fn: C.Fn, e: ast.AST, stack: frozenset) -> tuple[dict, set]:
        """(key -> (typed, origin), dynamic sites) for a dict-valued expr."""
        keys: dict = {}
        dyn: set = set()
        where = f"{self.pkg.mods[fn.mod].rel.rsplit('/', 1)[-1]}:{getattr(e, 'lineno', 0)}"
        if isinstance(e, ast.Await):
            return self.expr_keys(fn, e.value, stack)
        if isinstance(e, ast.NamedExpr):
            return self.expr_keys(fn, e.value, stack)
        if isinstance(e, ast.IfExp):
            a, da = self.expr_keys(fn, e.body, stack)
            b, db = self.expr_keys(fn, e.orelse, stack)
            self.merge(a, b, set(), where)
            return a, da | db
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.BitOr):
            a, da = self.expr_keys(fn, e.left, stack)
            b, db = self.expr_keys(fn, e.right, stack)
            self.merge(a, b, set(), where)
            return a, da | db
        if isinstance(e, ast.BoolOp) and isinstance(e.op, ast.Or):
            for v in e.values:
                sk, sd = self.expr_keys(fn, v, stack)
                self.merge(keys, sk, set(), where)
                dyn |= sd
            return keys, dyn
        if isinstance(e, ast.Dict):
            for k, v in zip(e.keys, e.values):
                if k is None:
                    sk, sd = self.expr_keys(fn, v, stack)
                    self.merge(keys, sk, set(), where)
                    dyn |= sd
                elif isinstance(k, ast.Constant) and isinstance(k.value, str):
                    keys.setdefault(k.value, (False, where))
                else:
                    dyn.add(where)
            return keys, dyn
        if isinstance(e, ast.Constant):  # ``None or d``: no dict, so no key
            return keys, dyn
        if isinstance(e, ast.DictComp):
            dyn.add(where)
            return keys, dyn
        if isinstance(e, ast.Name):
            return self.name_keys(fn, e, stack, where)
        if isinstance(e, ast.Attribute) and e.attr == "data" \
                and C.COORD in self.eng.ev(e.value, self.env(fn), fn.mod, fn.cls):
            return keys, dyn
        if isinstance(e, ast.Call):
            f = e.func
            if isinstance(f, ast.Name) and f.id == "dict":
                self.merged_keys(fn, e.args, e.keywords, stack, keys, dyn, where)
                return keys, dyn
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) \
                    and f.value.id == "dict" and f.attr == "fromkeys":
                if e.args and isinstance(e.args[0], (ast.List, ast.Tuple, ast.Set)):
                    for elt in e.args[0].elts:
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                            keys.setdefault(elt.value, (False, where))
                        else:
                            dyn.add(where)
                else:
                    dyn.add(where)
                return keys, dyn
            if isinstance(f, ast.Attribute) and f.attr == "copy" and not e.args and not e.keywords:
                return self.expr_keys(fn, f.value, stack)
            if self._is_dict_wrapper(fn, f) and e.args:
                return self.expr_keys(fn, e.args[0], stack)
            if isinstance(f, ast.Name) and f.id == "cast" and len(e.args) == 2:
                # Counter C12: a cast asserts a type and checks no key, so the census follows the
                # value through it and the cast types nothing (red-team attempt 15, #1852 round 1).
                return self.expr_keys(fn, e.args[1], stack)
            quals = [q for q, _s, _o in self.eng.callees(fn, e, self.env(fn))]
            if isinstance(f, ast.Name):
                # ``for view in (self._a_view, self._b_view): data.update(view())``
                for elt in self.loop_bindings(fn).get(f.id, []):
                    quals += [q for q, _s in self.eng.references(fn, elt, self.env(fn))]
            if quals:
                for q in quals:
                    sk, sd = self.returned_keys(q, stack)
                    self.merge(keys, sk, set(), where)
                    dyn |= sd
                return keys, dyn
            dyn.add(where)
            return keys, dyn
        dyn.add(where)
        return keys, dyn

    def merged_keys(self, fn: C.Fn, args: list, kws: list, stack: frozenset, keys: dict, dyn: set, where: str) -> None:
        """What ``dict(..)`` and ``d.update(..)`` take: mappings, displays of pairs, keywords and spreads."""
        for a in args:
            if isinstance(a, (ast.List, ast.Tuple)):
                for elt in a.elts:
                    if isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2:
                        self._key(elt.elts[0], keys, dyn, where)
                    else:
                        dyn.add(where)
            else:
                self._follow(self.expr_keys(fn, a, stack), keys, dyn)
        for kw in kws:
            if kw.arg:
                keys.setdefault(kw.arg, (False, where))
            else:
                self._follow(self.expr_keys(fn, kw.value, stack), keys, dyn)

    def _follow(self, got: tuple[dict, set], keys: dict, dyn: set) -> None:
        self.merge(keys, got[0], set(), "")
        dyn |= got[1]

    @staticmethod
    def _key(k: ast.AST | None, keys: dict, dyn: set, where: str) -> None:
        """One emitted key: its name where it is a literal, a dynamic site where it is not."""
        if isinstance(k, ast.Constant) and isinstance(k.value, str):
            keys.setdefault(k.value, (False, where))
        else:
            dyn.add(where)

    def bound_keys(self, fn: C.Fn, value: ast.AST | None, ops: tuple[str, ...], stack: frozenset,
                   where: str) -> tuple[dict, set]:
        """The keys a binding gives its target: the value's own, or -- for a ``for`` over a package generator
        or a ``with`` on a package context manager -- what that function yields. Any other binding form is a
        dynamic site: the target is a dict nobody has read, not an empty one."""
        if value is not None and ops in ((), ("aug",)):
            return self.expr_keys(fn, value, stack)
        if isinstance(value, ast.Call) and ops in (("item",), ("enter",)):
            quals = [q for q, _s, _o in self.eng.callees(fn, value, self.env(fn))]
            cm = {"contextmanager", "asynccontextmanager"}
            if quals and all(bool(C._decorator_names(self.pkg.funcs[q].node) & cm) == (ops == ("enter",))
                             and any(isinstance(n, ast.Yield) for n in self.body_nodes(self.pkg.funcs[q]))
                             for q in quals):
                keys: dict = {}
                dyn: set = set()
                for q in quals:
                    self._follow(self.returned_keys(q, stack, yields=True), keys, dyn)
                return keys, dyn
        return {}, {where}

    def _where(self, fn: C.Fn, n: ast.AST) -> str:
        return f"{self.pkg.mods[fn.mod].rel.rsplit('/', 1)[-1]}:{getattr(n, 'lineno', 0)}"

    def _memoised(self, key: tuple, stack: frozenset, build) -> tuple[dict, set]:
        """``build(stack with key)``, memoised unless a cycle back to a key still being built cut it short: a
        cut answer is right only inside that key's own."""
        if key in self.memo:
            return self.memo[key]
        if key in stack or len(stack) > 12:
            self.cut.add(key if key in stack else None)
            return {}, set()
        if not stack:
            self.cut = set()
        got = build(stack | {key})
        self.cut.discard(key)
        if not self.cut:
            self.memo[key] = got
        return got

    def returned_keys(self, qual: str, stack: frozenset = frozenset(), yields: bool = False) -> tuple[dict, set]:
        fn = self.pkg.funcs[qual]

        def build(stack: frozenset) -> tuple[dict, set]:
            typed = self.contract(fn, fn.node.returns)
            keys: dict = {}
            dyn: set = set()
            for n in self.body_nodes(fn):
                if isinstance(n, ast.Yield if yields else ast.Return) and n.value is not None:
                    self._follow(self.expr_keys(fn, n.value, stack), keys, dyn)
            return {k: (t or k in typed, o) for k, (t, o) in keys.items()}, dyn
        return self._memoised(("yield" if yields else "ret", qual), stack, build)

    def name_keys(self, fn: C.Fn, e: ast.Name, stack: frozenset, where: str) -> tuple[dict, set]:
        """A name read as a dict: a local or parameter of ``fn``, else a module-level name, followed in the
        module that binds it. A name neither binds is a dynamic site."""
        a = getattr(fn.node, "args", None)
        params = {p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg) if p} if a else set()
        if e.id in params:  # what the callers put in it is not read here (``harvest`` follows its own)
            keys, dyn = self.var_keys(fn, e.id, stack)
            return keys, dyn | {where}
        if any(isinstance(t, ast.Name) and t.id == e.id for t, _v, _o, _n in self.binds(fn)):
            return self.var_keys(fn, e.id, stack)
        r = self.pkg.resolve_name(fn.mod, e.id)
        if not r or r[0] != "var":
            return {}, {where}
        mod, name = r[1]
        qual = f"{mod}:<module>"
        if qual not in self.modules:
            self.modules[qual] = C.Fn(qual, mod, None, self.pkg.mods[mod].tree, [], "function")
            self.envs[qual] = {}
        return self.var_keys(self.modules[qual], name, stack)

    def binds(self, fn: C.Fn) -> list[tuple[ast.AST, ast.AST | None, tuple[str, ...], ast.AST]]:
        """Every binding of ``fn``'s own scope, with the node that makes it; a comprehension's is its own."""
        if fn.qual not in self._binds:
            self._binds[fn.qual] = [(t, v, ops, n) for n in self.body_nodes(fn) if not isinstance(n, ast.comprehension)
                                    for t, v, ops in C.node_bindings(n)]
        return self._binds[fn.qual]

    def writes(self, fn: C.Fn, is_it, stack: frozenset, keys: dict, dyn: set) -> None:
        """The keys ``fn`` writes into the dict ``is_it`` recognises: item stores through any target, every
        spelling of ``update`` / ``setdefault`` / ``__setitem__``, and a package function it is passed to."""
        for t, _v, _ops, n in self.binds(fn):
            if isinstance(t, ast.Subscript) and is_it(t.value):
                self._key(t.slice, keys, dyn, self._where(fn, n))
        local = {t.id: v for t, v, ops, _n in self.binds(fn) if isinstance(t, ast.Name) and not ops}
        imports = self.eng._imports(fn.mod)
        for n in self.body_nodes(fn):
            if not isinstance(n, ast.Call):
                continue
            hit = C.mutation_of(C.unaliased(n, local), imports)
            if hit is not None and is_it(hit[0]):
                _recv, method, args = hit
                if method in ("setdefault", "__setitem__"):
                    self._key(args[0] if args else None, keys, dyn, self._where(fn, n))
                elif method == "update":
                    self.merged_keys(fn, args, n.keywords, stack, keys, dyn, self._where(fn, n))
                continue
            argpos = [i for i, x in enumerate(n.args) if is_it(x)]
            kwpos = [kw.arg for kw in n.keywords if kw.arg and is_it(kw.value)]
            for q, _s, off in self.eng.callees(fn, n, self.env(fn)) if argpos or kwpos else ():
                params = self.pkg.funcs[q].params
                for p in [params[i + off] for i in argpos if i + off < len(params)] + [k for k in kwpos if k in params]:
                    self._follow(self.var_keys(self.pkg.funcs[q], p, stack), keys, dyn)

    def var_keys(self, fn: C.Fn, var: str, stack: frozenset) -> tuple[dict, set]:
        def is_var(x) -> bool:
            return isinstance(x, ast.Name) and x.id == var

        def build(stack: frozenset) -> tuple[dict, set]:
            keys: dict = {}
            dyn: set = set()
            typed: set[str] = set()
            a = getattr(fn.node, "args", None)
            for p in (*a.posonlyargs, *a.args, *a.kwonlyargs) if a else ():
                if p.arg == var:
                    typed |= self.contract(fn, p.annotation)
            for n in self.body_nodes(fn):
                if isinstance(n, ast.AnnAssign) and is_var(n.target):
                    typed |= self.contract(fn, n.annotation)
            for t, v, ops, n in self.binds(fn):
                if is_var(t):
                    self._follow(self.bound_keys(fn, v, ops, stack, self._where(fn, n)), keys, dyn)
                elif isinstance(t, ast.Name) and is_var(v) and not ops:  # another name for the same dict
                    self._follow(self.var_keys(fn, t.id, stack), keys, dyn)
            self.writes(fn, is_var, stack, keys, dyn)
            return {k: (t or k in typed, o) for k, (t, o) in keys.items()}, dyn
        return self._memoised(("var", fn.qual, var), stack, build)

    def _build_callsite_args(self, penv: dict[str, dict]) -> dict[tuple[str, str], list[tuple[C.Fn, ast.AST]]]:
        out: dict[tuple[str, str], list[tuple[C.Fn, ast.AST]]] = {}
        for fn in self.pkg.funcs.values():
            env = self.eng._local_env(fn.node, penv.get(fn.qual, self.seed(fn)), fn.cls, fn.mod)
            for n in self.body_nodes(fn):
                if not isinstance(n, ast.Call):
                    continue
                for q, _s, off in self.eng.callees(fn, n, env):
                    callee = self.pkg.funcs[q]
                    for i, a in enumerate(n.args):
                        if isinstance(a, ast.Starred):
                            break
                        if i + off < len(callee.params):
                            out.setdefault((q, callee.params[i + off]), []).append((fn, a))
                    for kw in n.keywords:
                        if kw.arg and kw.arg in callee.params:
                            out.setdefault((q, kw.arg), []).append((fn, kw.value))
        return out

    def extra_producers(self, contract_keys: set[str]) -> tuple[dict, set]:
        """D7-k1-26: keys published via ``<coord>.data = ...`` or ``<coord>.async_set_updated_data(...)``."""
        penv, _reached = self.eng.propagate(None)
        if self._callsite_args is None:
            self._callsite_args = self._build_callsite_args(penv)
        keys: dict = {}
        dyn: set = set()
        seen_params: set[tuple[str, str]] = set()

        def harvest(fn: C.Fn, expr: ast.AST, stack: frozenset = frozenset()) -> None:
            nonlocal dyn
            where = f"{self.pkg.mods[fn.mod].rel.rsplit('/', 1)[-1]}:{getattr(expr, 'lineno', 0)}"
            if isinstance(expr, ast.IfExp):
                harvest(fn, expr.body, stack)
                harvest(fn, expr.orelse, stack)
                return
            if isinstance(expr, ast.Name) and expr.id in fn.params:
                self.merge(keys, self.var_keys(fn, expr.id, stack)[0], contract_keys, where)
                pk = (fn.qual, expr.id)
                if pk not in seen_params:
                    seen_params.add(pk)
                    for caller, arg_expr in self._callsite_args.get(pk, ()):
                        harvest(caller, arg_expr, stack)
                return
            sk, sd = self.expr_keys(fn, expr, stack)
            self.merge(keys, sk, contract_keys, where)
            dyn |= sd

        for fn in self.pkg.funcs.values():
            env = self.eng._local_env(fn.node, penv.get(fn.qual, self.seed(fn)), fn.cls, fn.mod)

            def is_data(t: ast.AST) -> bool:
                return isinstance(t, ast.Attribute) and t.attr == "data" \
                    and C.COORD in self.eng.ev(t.value, env, fn.mod, fn.cls)

            for t, v, ops, n in self.binds(fn):
                if not is_data(t):
                    continue
                if v is not None and ops in ((), ("aug",)):
                    harvest(fn, v)
                else:
                    dyn.add(self._where(fn, n))
            written: dict = {}
            self.writes(fn, is_data, frozenset(), written, dyn)
            self.merge(keys, written, contract_keys, "")
            for n in self.body_nodes(fn):
                if not isinstance(n, ast.Call):
                    continue
                f = n.func
                arg = None
                if isinstance(f, ast.Attribute) and f.attr == "async_set_updated_data" \
                        and C.COORD in self.eng.ev(f.value, env, fn.mod, fn.cls):
                    arg = n.args[0] if n.args else next((k.value for k in n.keywords if k.arg == "data"), None)
                elif isinstance(f, ast.Name) and f.id == "setattr" and len(n.args) == 3 \
                        and isinstance(n.args[1], ast.Constant) and n.args[1].value == "data" \
                        and C.COORD in self.eng.ev(n.args[0], env, fn.mod, fn.cls):
                    arg = n.args[2]
                if arg is not None:
                    harvest(fn, arg)
        return keys, dyn


def surface_reads(pkg: C.Pkg, eng: C.Engine) -> dict[str, list[str]]:
    """Top-level ``coordinator.data`` reads in the surface modules."""
    reads: dict[str, list[str]] = {}
    for q, fn in pkg.funcs.items():
        if fn.mod not in SURFACE_MODULES:
            continue
        env = eng._local_env(fn.node, eng.seed_env(fn), fn.cls, fn.mod)

        def is_data(e):
            if isinstance(e, ast.BoolOp):
                return any(is_data(v) for v in e.values)
            if isinstance(e, ast.Attribute) and e.attr == "data":
                return C.COORD in eng.ev(e.value, env, fn.mod, fn.cls)
            if isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and e.func.attr == "_data" \
                    and isinstance(e.func.value, ast.Name) and e.func.value.id == "self":
                return True
            return False

        bound = set()
        for n in C.walk(fn.node):
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and is_data(n.value):
                bound.add(n.targets[0].id)

        def top(e):
            return is_data(e) or (isinstance(e, ast.Name) and e.id in bound)

        for n in C.walk(fn.node):
            k = None
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args \
                    and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str) and top(n.func.value):
                k = n.args[0].value
            elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str) \
                    and top(n.value):
                k = n.slice.value
            if k:
                reads.setdefault(k, []).append(f"{fn.mod}.py:{n.lineno}")
    return reads


def measure(root: Path) -> dict:
    t0 = time.perf_counter()
    pkg = C.load(str(root))
    eng = C.engine(pkg)
    flow = Flow(pkg, eng)
    producer = f"{C.COORD_MODULE}:{C.COORD_CLASS}._async_update_data"
    keys, dyn = flow.returned_keys(producer) if producer in pkg.funcs else ({}, set())
    keys = dict(keys)
    dyn = set(dyn)
    contract_keys = flow.contract(pkg.funcs[producer], pkg.funcs[producer].node.returns) if producer in pkg.funcs else set()
    ek, ed = flow.extra_producers(contract_keys)
    flow.merge(keys, ek, contract_keys, "")
    dyn |= ed
    untyped = sorted(k for k, (t, _o) in keys.items() if not t)
    reads = surface_reads(pkg, eng)
    dangling = sorted(k for k in reads if k not in keys)
    return {
        "metric": "untyped_payload_keys",
        "value": len(untyped),
        "details": {
            "produced_keys": len(keys),
            "typed_keys": len(keys) - len(untyped),
            "typeddict_classes": len(flow.td),
            "dynamic_key_sites": sorted(dyn),
            "surface_keys_read": len(reads),
            "read_but_not_produced": {k: reads[k] for k in dangling},
            "produced_but_unread_by_surfaces": len([k for k in keys if k not in reads]),
            "untyped": untyped,
        },
        "runtime_s": round(time.perf_counter() - t0, 3),
    }


