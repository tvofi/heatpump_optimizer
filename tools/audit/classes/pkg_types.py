"""Static types of a package's expressions, for the class enumerators that need them.

Reads annotations, assignments, returns, loop and comprehension targets and the
package's own classes; no third-party checker, because the gate installs none.
`Package.infer(expr)` answers a frozenset of types; the empty set is "unknown",
never a guess from a variable's name.

A type is a tuple: ("dt",) a datetime of any zone, ("utc",) a datetime known to
be in UTC, ("scalar", name), ("seq", T), ("tup", (T, ...)), ("map", K, V),
("cls", key), ("fn", function node), ("bound", function node, owner key),
("mod", module), ("call", T) a callable returning T, ("?",) beside other types where
one source of the value was not read. T is itself such a frozenset.
"""
from __future__ import annotations

import ast
from pathlib import Path
from typing import Any, Iterator

FuncDef = (ast.FunctionDef, ast.AsyncFunctionDef)
Comp = (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)
Types = frozenset
UNKNOWN: Types = frozenset()
ROUNDS = 2   # the second reads the first across every cycle; on this package later rounds change no enumerator line
MIXED = frozenset({("?",)})
DT, UTC = frozenset({("dt",)}), frozenset({("utc",)})
SEQ_NAMES = frozenset({"list", "set", "frozenset", "deque", "Sequence", "Iterable", "Iterator", "Collection",
                       "List", "Set", "MutableSequence", "Generator"})
MAP_NAMES = frozenset({"dict", "Mapping", "MutableMapping", "Dict", "OrderedDict", "defaultdict", "WeakKeyDictionary"})
SCALARS = frozenset({"float", "int", "str", "bool", "bytes", "None", "date", "time", "timedelta", "Decimal"})
SCALAR_CALLS = frozenset({"float", "int", "str", "bool", "len", "round", "timestamp", "isoformat", "strftime",
                          "total_seconds", "date", "time", "weekday", "isoweekday", "toordinal", "timedelta"})
# Home Assistant's own stamps and helpers: State stamps and utcnow are UTC, the rest carry the configured zone.
HA_UTC_ATTRS = frozenset({"last_updated", "last_changed", "last_reported"})
UTC_CALLS = frozenset({"utcnow", "as_utc", "utc_from_timestamp"})
DT_CALLS = frozenset({"as_local", "parse_datetime", "start_of_local_day"})


def join(*parts: Types) -> Types:
    """The union, marked ("?",) where one part is unknown and another is not."""
    out = UNKNOWN.union(*parts)
    return out | MIXED if out and not all(parts) else out


def scalar(name: str) -> Types:
    return frozenset({("scalar", name)})


def dotted(node: ast.AST) -> str:
    return ast.unparse(node) if isinstance(node, (ast.Name, ast.Attribute)) else ""


def is_utc_zone(node: ast.AST | None) -> bool:
    return node is not None and dotted(node).rsplit(".", 1)[-1].lower() == "utc"


class Module:
    def __init__(self, name: str, rel: str, src: str) -> None:
        self.name, self.rel = name, rel
        self.tree = ast.parse(src, filename=rel)
        self.parent: dict[ast.AST, ast.AST] = {}
        self.defs: dict[str, ast.AST] = {}
        self.imports: dict[str, tuple[str, str | None]] = {}
        self.binds: dict[ast.AST, dict[str, list[tuple[ast.AST, ast.AST, Any]]]] = {}
        self.loops: set[int] = set()
        self.nested: dict[tuple[ast.AST, str], ast.AST] = {}
        self.block_of: dict[ast.AST, int] = {}   # statement -> id of the list holding it
        for node in ast.walk(self.tree):
            for child in ast.iter_child_nodes(node):
                self.parent[child] = node
            for field in ("body", "orelse", "finalbody"):
                if isinstance(body := getattr(node, field, None), list):
                    self.block_of |= dict.fromkeys(body, id(body))
        for node in ast.walk(self.tree):
            if isinstance(node, ast.ImportFrom):   # a package import is relative; any other source is "!"
                for a in node.names:
                    self.imports[a.asname or a.name] = ((node.module or "") if node.level else "!", a.name)
            elif isinstance(node, (ast.For, ast.AsyncFor, ast.While, *Comp)):
                self.loops.add(id(node))
            elif isinstance(node, FuncDef):
                self.nested[self.scope(node), node.name] = node
            self._bind(node)
        for stmt in self.tree.body:
            if isinstance(stmt, (*FuncDef, ast.ClassDef)):
                self.defs[stmt.name] = stmt

    def scope(self, node: ast.AST) -> ast.AST:
        """The innermost function (or the module, or a class body) that holds `node`."""
        node = self.parent.get(node, self.tree)
        while node in self.parent and not isinstance(node, (*FuncDef, ast.ClassDef, ast.Lambda)):
            node = self.parent[node]
        return node

    def _bind(self, node: ast.AST) -> None:
        """Record each name binding as (statement, target path source, how to read it)."""
        pairs: list[tuple[ast.expr, tuple[str, Any]]] = []
        if isinstance(node, ast.Assign):
            pairs = [(t, ("value", node.value)) for t in node.targets]
        elif isinstance(node, ast.AnnAssign):
            pairs = [(node.target, ("anno", node.annotation, node.value))]
        elif isinstance(node, ast.NamedExpr):
            pairs = [(node.target, ("value", node.value))]
        elif isinstance(node, ast.AugAssign):
            pairs = [(node.target, ("aug", node))]
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            pairs = [(node.target, ("iter", node.iter))]
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            pairs = [(i.optional_vars, ("none",)) for i in node.items if i.optional_vars is not None]
        for target, how in pairs:
            for name, path in unpack(target):
                self.binds.setdefault(self.scope(node), {}).setdefault(name, []).append((node, path, how))

    def above(self, node: ast.AST) -> set[int]:
        """The ids of `node` and everything that encloses it."""
        out = {id(node)}
        while node in self.parent:
            node = self.parent[node]
            out.add(id(node))
        return out

    def blocks(self, node: ast.AST) -> dict[int, ast.AST]:
        """Each statement list enclosing `node`, up to its function: id(list) -> the statement of it that leads to `node`."""
        out: dict[int, ast.AST] = {}
        while node in self.parent and not isinstance(node, FuncDef):
            if node in self.block_of:
                out[self.block_of[node]] = node
            node = self.parent[node]
        return out


def unpack(target: ast.expr, path: tuple[int, ...] = ()) -> Iterator[tuple[str, tuple[int, ...]]]:
    if isinstance(target, ast.Name):
        yield target.id, path
    elif isinstance(target, (ast.Tuple, ast.List)):
        for i, elt in enumerate(target.elts):
            yield from unpack(elt, (*path, i))


class Package:
    def __init__(self, sources: dict[str, tuple[str, str]]) -> None:
        """`sources`: module name -> (path to print, source text)."""
        self.modules = {name: Module(name, rel, src) for name, (rel, src) in sources.items()}
        self.home: dict[ast.AST, Module] = {}
        self.by_name: dict[str, list[ast.ClassDef]] = {}
        for m in self.modules.values():
            for node in ast.walk(m.tree):
                self.home[node] = m
                if isinstance(node, ast.ClassDef):
                    self.by_name.setdefault(node.name, []).append(node)
        self.classes = {id(c): c for cs in self.by_name.values() for c in cs}
        self.memo: dict[int, Types] = {}
        self.last: dict[int, Types] = {}
        self.known: dict[tuple, Types] = {}
        self.annos: dict[int, Types] = {}
        self.busy: set[int] = set()
        self.fields: dict[int, dict[str, ast.expr]] = {}
        for cid, c in self.classes.items():
            self.fields[cid] = {s.target.id: s.annotation for s in c.body
                                if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name)}
        self.self_writes: dict[int, dict[str, list[ast.AST]]] = {}
        for cid, c in self.classes.items():
            found: dict[str, list[ast.AST]] = {}
            for node in ast.walk(c):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
                for t in targets:
                    if isinstance(t, ast.Attribute) and dotted(t.value) == "self":
                        found.setdefault(t.attr, []).append(node)
            self.self_writes[cid] = found

    @classmethod
    def read(cls, pkg: Path) -> "Package":
        root = pkg.parent.parent if pkg.parent.name == "custom_components" else pkg.parent
        return cls({".".join(p.relative_to(pkg).with_suffix("").parts): (str(p.relative_to(root)), p.read_text(encoding="utf-8"))
                    for p in sorted(pkg.rglob("*.py"))})

    # -- names -----------------------------------------------------------------

    def lookup_def(self, mod: Module, name: str) -> ast.AST | None:
        """A class or function `name` as `mod` sees it: its own, else the one it imports."""
        if name in mod.defs:
            return mod.defs[name]
        src, orig = mod.imports.get(name, (None, None))
        if src in self.modules and orig is not None:
            other = self.modules[src]
            return other.defs.get(orig) if orig in other.defs or orig not in other.imports else self.lookup_def(other, orig)
        return None

    def anno(self, node: ast.AST | None, mod: Module, depth: int = 0) -> Types:
        """The types an annotation admits."""
        if node is None or depth:
            return self._anno(node, mod, depth)
        if id(node) not in self.annos:
            self.annos[id(node)] = self._anno(node, mod, depth)
        return self.annos[id(node)]

    def _anno(self, node: ast.AST | None, mod: Module, depth: int) -> Types:
        if node is None or depth > 12:
            return UNKNOWN
        if isinstance(node, ast.Constant):
            if node.value is None:
                return scalar("None")
            if isinstance(node.value, str):
                try:
                    return self.anno(ast.parse(node.value, mode="eval").body, mod, depth + 1)
                except SyntaxError:
                    return UNKNOWN
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            return self.anno(node.left, mod, depth + 1) | self.anno(node.right, mod, depth + 1)
        if isinstance(node, ast.Subscript):
            head = dotted(node.value).rsplit(".", 1)[-1]
            args = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
            sub = [self.anno(a, mod, depth + 1) for a in args]
            if head == "Optional":
                return sub[0] | scalar("None")
            if head in ("Final", "ClassVar", "Annotated", "Awaitable"):
                return sub[0]
            if head == "Coroutine":
                return sub[-1]
            if head == "Union":
                return frozenset().union(*sub)
            if head in ("tuple", "Tuple"):
                if len(args) == 2 and isinstance(args[1], ast.Constant) and args[1].value is Ellipsis:
                    return frozenset({("seq", sub[0])})
                return frozenset({("tup", tuple(sub))})
            if head in SEQ_NAMES:
                return frozenset({("seq", sub[0])})
            if head in MAP_NAMES and len(sub) == 2:
                return frozenset({("map", sub[0], sub[1])})
            if head == "Callable":
                return frozenset({("call", sub[-1])})
            return self.anno(node.value, mod, depth + 1)
        text = dotted(node)
        last = text.rsplit(".", 1)[-1]
        if last == "datetime":
            return DT
        if last in SCALARS:
            return scalar(last)
        found = self.lookup_def(mod, last)
        if isinstance(found, ast.ClassDef):
            return frozenset({("cls", id(found))})
        owner = mod if last not in mod.imports else self.modules.get(mod.imports[last][0])
        for stmt in owner.tree.body if owner else ():   # a module-level alias, `X = tuple[...]` or `type X = ...`
            if isinstance(stmt, ast.Assign) and any(dotted(t) == last for t in stmt.targets):
                return self.anno(stmt.value, owner, depth + 1)
            if isinstance(stmt, ast.AnnAssign) and dotted(stmt.target) == last and dotted(stmt.annotation).endswith("TypeAlias"):
                return self.anno(stmt.value, owner, depth + 1)
            if type(stmt).__name__ == "TypeAlias" and dotted(stmt.name) == last:
                return self.anno(stmt.value, owner, depth + 1)
        return UNKNOWN

    # -- containers --------------------------------------------------------------

    @staticmethod
    def element(types: Types) -> Types:
        out = UNKNOWN
        for t in types:
            if t[0] in ("seq", "map"):
                out |= t[1]
            elif t[0] == "tup":
                out = out.union(*t[1])
        return out

    @staticmethod
    def item(types: Types, key: ast.expr | int | None) -> Types:
        out = UNKNOWN
        if isinstance(key, ast.UnaryOp) and isinstance(key.op, ast.USub) and isinstance(key.operand, ast.Constant):
            key = -key.operand.value
        elif isinstance(key, ast.Constant):
            key = key.value
        for t in types:
            if t[0] == "seq":
                out |= t[1]
            elif t[0] == "map":
                out |= t[2]
            elif t[0] == "tup":
                n = len(t[1])
                out = out | t[1][key] if type(key) is int and -n <= key < n else out.union(*t[1])
        return out

    def at(self, types: Types, path: tuple[int, ...]) -> Types:
        for i in path:
            types = self.item(types, i)
        return types

    # -- expressions ---------------------------------------------------------------

    def settle(self, nodes: list[ast.AST]) -> None:
        """Infer `nodes` in rounds: a definition that reads itself reads the last round's answer."""
        for _ in range(ROUNDS):
            self.last, self.memo, self.known = self.memo, {}, {}
            for node in nodes:
                self.infer(node)

    def infer(self, node: ast.AST | None) -> Types:
        """The types `node` may hold; UNKNOWN when nothing in the package says."""
        if node is None:
            return UNKNOWN
        key = id(node)
        if key not in self.memo:
            if key in self.busy:
                return self.last.get(key, UNKNOWN)
            self.busy.add(key)
            self.memo[key] = self._infer(node, self.home[node])
            self.busy.discard(key)
        return self.memo[key]

    def once(self, key: tuple, compute: Any) -> Types:
        """`compute()`, kept for this round."""
        if key not in self.known:
            self.known[key] = UNKNOWN
            self.known[key] = compute()
        return self.known[key]

    def _infer(self, node: ast.AST, mod: Module) -> Types:
        if isinstance(node, ast.Constant):
            return scalar(type(node.value).__name__ if node.value is not None else "None")
        if isinstance(node, (ast.JoinedStr, ast.Compare)):
            return scalar("str" if isinstance(node, ast.JoinedStr) else "bool")
        if isinstance(node, (ast.Await, ast.Starred, ast.NamedExpr)):
            return self.infer(node.value)
        if isinstance(node, ast.UnaryOp):
            return scalar("bool") if isinstance(node.op, ast.Not) else self.infer(node.operand)
        if isinstance(node, ast.BoolOp):   # a datetime is always true: `and` never answers one before its last value
            held = [self.infer(v) for v in node.values]
            return join(*(((t - DT - UTC) or scalar("None") if t else t for t in held[:-1]) if isinstance(node.op, ast.And) else held[:-1]), held[-1])
        if isinstance(node, ast.IfExp):
            return join(self.infer(node.body), self.infer(node.orelse))
        if isinstance(node, ast.Tuple):
            return frozenset({("tup", tuple(self.infer(e) for e in node.elts))})
        if isinstance(node, (ast.List, ast.Set)):
            return frozenset({("seq", join(*(self.infer(e) for e in node.elts)))})
        if isinstance(node, ast.Dict):
            return frozenset({("map", join(*(self.infer(k) for k in node.keys if k)),
                               join(*(self.infer(v) for v in node.values)))})
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
            return frozenset({("seq", self.infer(node.elt))})
        if isinstance(node, ast.DictComp):
            return frozenset({("map", self.infer(node.key), self.infer(node.value))})
        if isinstance(node, ast.BinOp):
            return self._binop(self.infer(node.left), self.infer(node.right), node.op)
        if isinstance(node, ast.Subscript):
            base = self.infer(node.value)
            return base if isinstance(node.slice, ast.Slice) else self.item(base, node.slice)
        if isinstance(node, ast.Name):
            return self._name(node, mod)
        if isinstance(node, ast.Attribute):
            return self.attribute(self.infer(node.value), node.attr)
        if isinstance(node, ast.Call):
            return self._call(node, mod)
        return UNKNOWN

    @staticmethod
    def _binop(left: Types, right: Types, op: ast.operator) -> Types:
        stamps = (left | right) & (DT | UTC)
        stamps |= (left | right) & MIXED if stamps else UNKNOWN
        if not stamps or not isinstance(op, (ast.Add, ast.Sub)):
            return (left | right) - scalar("None")
        if isinstance(op, ast.Sub) and right & (DT | UTC):
            return scalar("timedelta")
        return stamps

    def attribute(self, base: Types, attr: str) -> Types:
        out, known = UNKNOWN, False
        for t in base:
            if t[0] == "cls":
                known = True
                out |= self.member(t[1], attr)
            elif t[0] == "mod":
                known = True
                target = self.modules[t[1]]
                if (d := target.defs.get(attr)) is not None:
                    out |= frozenset({("fn", id(d))}) if isinstance(d, FuncDef) else frozenset({("cls", id(d))})
                else:
                    out |= self._bound(target, target.tree, attr, None)
        if known or base - scalar("None"):
            return out
        if attr in HA_UTC_ATTRS:
            return UTC
        return self.once(("any", attr), lambda: self._any_owner(attr))

    def _any_owner(self, attr: str) -> Types:
        if attr.startswith("__"):
            return UNKNOWN
        # An untyped owner: the attribute is what every package class declaring it says it is.
        said = [self.member(cid, attr) for cid, c in self.classes.items() if attr in self.fields[cid] or attr in self.self_writes[cid]
                or any(isinstance(s, FuncDef) and s.name == attr for s in c.body)]
        return frozenset().union(*said) if said and all(said) else UNKNOWN

    def bases(self, cid: int) -> Iterator[ast.ClassDef]:
        todo, seen = [self.classes[cid]], set()
        while todo:
            c = todo.pop(0)
            if id(c) in seen:
                continue
            seen.add(id(c))
            yield c
            todo += [b for x in c.bases if isinstance(b := self.lookup_def(self.home[c], dotted(x.value if isinstance(x, ast.Subscript) else x)
                                                                            .rsplit(".", 1)[-1]), ast.ClassDef)]

    def member(self, cid: int, attr: str) -> Types:
        return self.once(("member", cid, attr), lambda: self._member(cid, attr))

    def _member(self, cid: int, attr: str) -> Types:
        for c in self.bases(cid):
            mod = self.home[c]
            if attr in self.fields[id(c)]:
                got = self.anno(self.fields[id(c)][attr], mod)
                if got:
                    return got
            for stmt in c.body:
                if isinstance(stmt, FuncDef) and stmt.name == attr:
                    if any(dotted(d).rsplit(".", 1)[-1] in ("property", "cached_property") for d in stmt.decorator_list):
                        return self.returns(stmt)
                    return frozenset({("bound", id(stmt), cid)})
                if isinstance(stmt, ast.Assign) and any(dotted(t) == attr for t in stmt.targets):
                    return self.infer(stmt.value)
            out = join(*((self.anno(w.annotation, mod) if isinstance(w, ast.AnnAssign) else UNKNOWN) or self.infer(w.value)
                         for w in self.self_writes[id(c)].get(attr, ())))
            if out:
                return out
        return UNKNOWN

    def _name(self, node: ast.Name, mod: Module) -> Types:
        at, name = node, node.id
        while at in mod.parent:
            at = mod.parent[at]
            if isinstance(at, Comp):
                for gen in at.generators:
                    for bound, path in unpack(gen.target):
                        if bound == name and not any(x is node for x in ast.walk(gen.iter)):
                            return self.at(self.element(self.infer(gen.iter)), path)
            elif isinstance(at, ast.Lambda):
                if any(a.arg == name for a in at.args.args):
                    return self._lambda_arg(at, name, mod)
            elif isinstance(at, FuncDef):
                got = self._bound(mod, at, name, node)
                args = [*at.args.posonlyargs, *at.args.args, *at.args.kwonlyargs]
                if got or name in mod.binds.get(at, {}) or any(a.arg == name for a in args):
                    return got
                nested = mod.nested.get((at, name))
                if nested is not None:
                    return frozenset({("fn", id(nested))})
        if name in mod.binds.get(mod.tree, {}):
            return self._bound(mod, mod.tree, name, None)
        found = self.lookup_def(mod, name)
        if found is not None:
            return frozenset({("cls" if isinstance(found, ast.ClassDef) else "fn", id(found))})
        src, orig = mod.imports.get(name, (None, None))
        if src == "" and orig in self.modules:
            return frozenset({("mod", orig)})
        if src in self.modules and orig is not None:
            return self._bound(self.modules[src], self.modules[src].tree, orig, None)
        return UNKNOWN

    def _lambda_arg(self, lam: ast.Lambda, name: str, mod: Module) -> Types:
        """`key=lambda s: ...` of min/max/sorted/.sort/bisect: the element of what is sorted."""
        kw = mod.parent.get(lam)
        call = mod.parent.get(kw) if isinstance(kw, ast.keyword) and kw.arg == "key" else None
        if not isinstance(call, ast.Call) or lam.args.args[0].arg != name:
            return UNKNOWN
        if isinstance(call.func, ast.Attribute) and call.func.attr == "sort":
            return self.element(self.infer(call.func.value))
        name = call.func.attr if isinstance(call.func, ast.Attribute) else getattr(call.func, "id", "")
        if len(call.args) > 1 and name in ("min", "max"):
            return join(*(self.infer(a) for a in call.args))
        return self.element(self.infer(call.args[0])) if call.args else UNKNOWN

    def _bound(self, mod: Module, scope: ast.AST, name: str, use: ast.AST | None) -> Types:
        """What `name` holds in `scope` at `use`: its bindings from the last unconditional one before it."""
        binds = mod.binds.get(scope, {}).get(name, [])
        if use is not None and mod.scope(use) is scope:
            above, blocks = mod.above(use), mod.blocks(use)
            loops = {i for i in above if i in mod.loops}   # a later binding reaches an earlier use only round a shared loop
            binds = [b for b in binds if b[0].lineno <= use.lineno or loops & mod.above(b[0])]
            inside = {id(b[0]) for b in binds if id(b[0]) in above and not isinstance(b[0], (ast.For, ast.AsyncFor, ast.With, ast.AsyncWith))}
            certain = [b for b in binds if id(b[0]) not in inside and isinstance(b[0], (ast.Assign, ast.AnnAssign)) and b[0].value is not None
                       and (at := blocks.get(mod.block_of.get(b[0]))) is not None and b[0].lineno < at.lineno]
            if certain:
                last = max(b[0].lineno for b in certain)
                binds = [b for b in binds if b[0].lineno >= last and id(b[0]) not in inside]
                return join(*(self._read(mod, b) for b in binds))
            binds = [b for b in binds if id(b[0]) not in inside]
        declared = [b for b in binds if b[2][0] == "anno"]
        out = join(*(self._read(mod, b) for b in binds))
        if isinstance(scope, FuncDef):
            args = [*scope.args.posonlyargs, *scope.args.args, *scope.args.kwonlyargs]
            for i, a in enumerate(args):
                if a.arg == name:
                    owner = mod.parent.get(scope)
                    if i == 0 and isinstance(owner, ast.ClassDef) and name in ("self", "cls"):
                        return frozenset({("cls", id(owner))})
                    out = join(out, self.anno(a.annotation, mod)) if binds else self.anno(a.annotation, mod)
        return out if out or not declared else self.anno(declared[0][2][1], mod)

    def _read(self, mod: Module, bind: tuple[ast.AST, tuple[int, ...], Any]) -> Types:
        _stmt, path, how = bind
        if how[0] == "value":
            return self.at(self.infer(how[1]), path)
        if how[0] == "anno":
            said, held = self.anno(how[1], mod), self.infer(how[2])
            return held if held == UTC and said & DT else said or held
        if how[0] == "aug":
            return self._binop(self.infer(how[1].target), self.infer(how[1].value), how[1].op)
        if how[0] == "iter":
            return self.at(self.element(self.infer(how[1])), path)
        return UNKNOWN

    # -- calls -------------------------------------------------------------------

    def returns(self, fn: ast.AST) -> Types:
        """A function's return: its annotation, narrowed to UTC when every stamp it returns is UTC."""
        return self.once(("returns", id(fn)), lambda: self._returns(fn))

    def _returns(self, fn: ast.AST) -> Types:
        said = self.anno(fn.returns, self.home[fn])
        if said and "dt" not in repr(said):
            return said
        mod = self.home[fn]
        held = UNKNOWN
        for n in ast.walk(fn):
            if isinstance(n, ast.Return) and n.value is not None and mod.scope(n) is fn:
                held |= self.infer(n.value) or said or MIXED
        return self.narrow(said, held)

    @classmethod
    def narrow(cls, said: Types, held: Types) -> Types:
        """What is declared, with each stamp read as UTC where everything held there is UTC."""
        if not said or not held:
            return said or held
        out = (said - DT) | UTC if said & DT and held & UTC and not held & (DT | MIXED) else said
        for kind in ("tup", "seq"):
            a, b = [t for t in said if t[0] == kind], [t for t in held if t[0] == kind]
            if len(a) == 1 and b and not any(t[0] in ("tup", "seq") and t[0] != kind for t in held):
                if kind == "seq":
                    new = ("seq", cls.narrow(a[0][1], frozenset().union(*(t[1] for t in b))))
                elif all(len(t[1]) == len(a[0][1]) for t in b):
                    new = ("tup", tuple(cls.narrow(x, frozenset().union(*(t[1][i] for t in b))) for i, x in enumerate(a[0][1])))
                else:
                    continue
                out = (out - {a[0]}) | {new}
        return out

    def called(self, f: ast.expr) -> Types:
        """What a callable expression returns, UNKNOWN when the package does not say."""
        out = UNKNOWN
        for t in self.infer(f):
            out |= self.returns(self._fn(t[1])) if t[0] in ("fn", "bound") else t[1] if t[0] == "call" else UNKNOWN
        return out if out or dotted(f).rsplit(".", 1)[-1] not in UTC_CALLS else UTC

    def qualname(self, node: ast.AST) -> str:
        mod, names = self.home[node], []
        while node in mod.parent:
            node = mod.parent[node]
            if isinstance(node, (*FuncDef, ast.ClassDef)):
                names.append(node.name)
        return ".".join(reversed(names)) or "<module>"

    def _call(self, node: ast.Call, mod: Module) -> Types:
        f, args = node.func, node.args
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        kw = {k.arg: k.value for k in node.keywords}
        head = self.infer(f)
        out = self.called(f) if name not in UTC_CALLS else UNKNOWN
        out |= frozenset(t for t in head if t[0] == "cls")
        if out or any(t[0] in ("cls", "fn", "bound") for t in head):
            return out
        owner = self.infer(f.value) if isinstance(f, ast.Attribute) else UNKNOWN
        owned = dotted(f.value).rsplit(".", 1)[-1] if isinstance(f, ast.Attribute) else ""
        if name == "super":
            up = mod.scope(mod.scope(node))
            return frozenset(("cls", id(c)) for c in list(self.bases(id(up)))[1:2]) if isinstance(up, ast.ClassDef) else UNKNOWN
        if name in UTC_CALLS:
            return UTC
        if name == "astimezone" and args and is_utc_zone(args[0]):
            return UTC
        if name == "datetime" or (owned == "datetime" and name in ("now", "fromtimestamp", "combine", "fromisoformat", "strptime")):
            zone = kw.get("tzinfo") or kw.get("tz") or (args[{"now": 0, "fromtimestamp": 1, "combine": 2, "datetime": 7}[name]]
                    if name in ("now", "fromtimestamp", "combine", "datetime") and len(args) > {"now": 0, "fromtimestamp": 1, "combine": 2, "datetime": 7}[name] else None)
            return UTC if is_utc_zone(zone) else DT
        if name in DT_CALLS or name == "astimezone" or (name == "now" and owned.startswith("dt")):
            return DT
        if name == "replace" and owner & (DT | UTC):
            zone = kw.get("tzinfo")
            return owner & (DT | UTC | MIXED) if zone is None else UTC if is_utc_zone(zone) else DT
        if name in SCALAR_CALLS:
            return scalar("float" if name in ("total_seconds", "timestamp") else name)
        if name == "getattr" and len(args) > 1 and isinstance(args[1], ast.Constant):
            return self.attribute(self.infer(args[0]), str(args[1].value)) | (self.infer(args[2]) if len(args) > 2 else UNKNOWN)
        if name in ("min", "max"):
            got = self.element(self.infer(args[0])) if len(args) == 1 else join(*(self.infer(a) for a in args))
            return got | (self.infer(kw["default"]) if "default" in kw else UNKNOWN)
        if name in ("abs", "sum"):
            return self.element(self.infer(args[0])) if name == "sum" and args else self.infer(args[0]) if args else UNKNOWN
        if name in ("list", "tuple", "sorted", "set", "frozenset", "reversed", "iter", "deque") and args:
            return frozenset({("seq", self.element(self.infer(args[0])))})
        if name == "enumerate" and args:
            return frozenset({("seq", frozenset({("tup", (scalar("int"), self.element(self.infer(args[0]))))}))})
        if name == "zip":
            return frozenset({("seq", frozenset({("tup", tuple(self.element(self.infer(a)) for a in args))}))})
        if name == "range":
            return frozenset({("seq", scalar("int"))})
        if name == "next" and args:
            return self.element(self.infer(args[0])) | (self.infer(args[1]) if len(args) > 1 else UNKNOWN)
        if name in ("get", "pop", "setdefault", "popleft"):
            got = UNKNOWN
            for t in owner:
                got |= t[2] if t[0] == "map" else t[1] if t[0] == "seq" else UNKNOWN
            return got | (self.infer(args[1]) if got and len(args) > 1 else UNKNOWN)
        if name in ("items", "values", "keys", "copy"):
            maps = [t for t in owner if t[0] == "map"]
            if name == "copy":
                return owner
            return frozenset(("seq", frozenset({("tup", (t[1], t[2]))}) if name == "items" else t[2 if name == "values" else 1]) for t in maps)
        if name == "replace" and args and not owner:   # dataclasses.replace
            return self.infer(args[0])
        return UNKNOWN

    def _fn(self, key: int) -> ast.AST:
        if not hasattr(self, "_fns"):
            self._fns = {id(n): n for n in self.home if isinstance(n, FuncDef)}
        return self._fns[key]


# -- the engine's own check: each `x = <expression>  #= <type>` line of a small package ---------

CHECK = {
    "clock": '''\
from __future__ import annotations
from datetime import datetime, timedelta, timezone

EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
LOCAL: datetime = datetime(1970, 1, 1)
Window = tuple[float, float]
Stamp: TypeAlias = datetime
type Stamps = list[datetime]

def local(raw: str) -> datetime | None:
    return datetime.fromisoformat(raw)

def instant(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)

def bounds(value: datetime) -> tuple[datetime, datetime]:
    return instant(value), instant(value) + timedelta(days=1)

def many(value: datetime) -> list[datetime]:
    return [instant(value)]

def either(value: datetime, raw: str) -> datetime:
    if raw:
        return instant(value)
    return value

def half_read(value: datetime) -> datetime:
    if value:
        return instant(value)
    return unread()

def bare(value: datetime):
    return value - timedelta(1)
''',
    "rows": '''\
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional
from .clock import Window

@dataclass
class Base:
    when: datetime
    note: Optional[str] = None

@dataclass
class Row(Base):
    kind = "row"
    span: Window = (0.0, 1.0)
    raw: Any = None
    kids: "list[Row]" = ()

    @property
    def begun(self) -> datetime:
        return self.when

    def ends(self) -> datetime | None:
        return self.when

class Meter:
    def __init__(self, at: datetime):
        self.taken = at
        self.level = 1.5
        self.mark: datetime | None = None
''',
    "__init__": '''\
from __future__ import annotations
import bisect
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from homeassistant.util import dt as dt_util
from . import clock
from .clock import EPOCH, LOCAL, Stamp, Stamps, bare, bounds, either, half_read, instant, local, many
from .rows import Meter, Row

class Sub(Meter):
    def taken_at(self):
        x = super().taken  #= dt
        return x

def f(a: datetime, n: float, day: date, row: Row, rows: list[Row], by: dict[str, datetime], gap: timedelta,
      pair: tuple[float, datetime], maybe: datetime | None, m: Meter, u, *, late: datetime, fn: Callable[[str], datetime],
      un: Union[datetime, int], fin: Final[datetime], quoted: "datetime | None", many_of: tuple[datetime, ...], al: Stamp, als: Stamps,
      odd: "not a type", run: Coroutine[Any, Any, datetime], gen: Generic[datetime], opt: Optional[datetime]):
    x = un  #= dt|int
    x = fin  #= dt
    x = quoted  #= None|dt
    x = many_of  #= [dt]
    x = al  #= dt
    x = als[0]  #= dt
    x = odd  #= unknown
    x = await run  #= dt
    x = gen  #= unknown
    x = opt  #= None|dt
    x = row.kind  #= str
    x = by[u.k]  #= dt
    x = list(pair)  #= [dt|float]
    x = (instant(a) if n else u) + gap  #= ?|utc
    x = (lambda when: when)  #= unknown
    x = replace(late, minute=0)  #= dt
    x = a  #= dt
    x = late  #= dt
    x = maybe  #= None|dt
    x = u  #= unknown
    x = fn("")  #= dt
    x = day  #= date
    x = n  #= float
    x = instant(a)  #= utc
    x = clock.instant(a)  #= utc
    x = clock.LOCAL  #= dt
    x = clock.EPOCH  #= utc
    x = EPOCH  #= utc
    x = LOCAL  #= dt
    x = local("")  #= None|dt
    x = either(a, "")  #= dt
    x = half_read(a)  #= dt
    x = bare(a)  #= dt
    x = bounds(a)  #= (utc, utc)
    x = bounds(a)[0]  #= utc
    x = many(a)  #= [utc]
    x = many(a)[-1]  #= utc
    x = a.astimezone(timezone.utc)  #= utc
    x = a.astimezone(day)  #= dt
    x = a.replace(minute=0)  #= dt
    x = instant(a).replace(minute=0)  #= utc
    x = instant(a).replace(tzinfo=None)  #= dt
    x = a.replace(tzinfo=timezone.utc)  #= utc
    x = datetime.now()  #= dt
    x = datetime.now(timezone.utc)  #= utc
    x = datetime.now(tz=timezone.utc)  #= utc
    x = datetime.fromtimestamp(0, timezone.utc)  #= utc
    x = datetime.combine(day, u, tzinfo=timezone.utc)  #= utc
    x = datetime.combine(day, u, timezone.utc)  #= utc
    x = datetime.combine(day, u, tzinfo=u)  #= dt
    x = datetime(2026, 1, 1, 0, 0, 0, 0, timezone.utc)  #= utc
    x = date.fromisoformat("")  #= unknown
    x = dt_util.utcnow()  #= utc
    x = dt_util.as_utc(a)  #= utc
    x = dt_util.now()  #= dt
    x = dt_util.as_local(a)  #= dt
    x = u.now()  #= unknown
    x = a + gap  #= dt
    x = instant(a) + gap  #= utc
    x = gap + a  #= dt
    x = a - a  #= timedelta
    x = a - gap  #= dt
    x = n + n  #= float
    x = n * gap  #= float|timedelta
    x = a.timestamp()  #= float
    x = (a - a).total_seconds()  #= float
    x = a.date()  #= date
    x = f"{a}"  #= str
    x = a < a  #= bool
    x = not a  #= bool
    x = -n  #= float
    x = a if n else None  #= None|dt
    x = instant(a) if n else u  #= ?|utc
    x = maybe or instant(a)  #= None|dt|utc
    x = u and a.timestamp()  #= ?|float
    x = a and a.timestamp()  #= None|float
    x = (y := a)  #= dt
    x = y  #= dt
    x = [a, u]  #= [?|dt]
    x = {"k": a}  #= {str: dt}
    x = {"k": a}["k"]  #= dt
    x = [r.when for r in rows]  #= [dt]
    x = [r.when for r in rows][1:]  #= [dt]
    x = [w for r in rows if (w := r.when)]  #= [dt]
    x = {r.note: r.when for r in rows}  #= {None|str: dt}
    x = row.when  #= dt
    x = row.span  #= (float, float)
    x = row.span[1]  #= float
    x = row.span[u]  #= float
    x = row.raw  #= unknown
    x = row.kids[0].when  #= dt
    x = row.begun  #= dt
    x = row.ends()  #= None|dt
    x = row.nothing  #= unknown
    x = u.begun  #= dt
    x = u.last_updated  #= utc
    x = getattr(u, "last_reported", None)  #= None|utc
    x = getattr(row, "when")  #= dt
    x = replace(row, note="").when  #= dt
    x = m.taken  #= dt
    x = m.level  #= float
    x = m.mark  #= None|dt
    x = Meter(a).taken  #= dt
    x = pair[1]  #= dt
    x = pair[-2]  #= float
    x = by["k"]  #= dt
    x = by.get("k")  #= dt
    x = by.get("k", n)  #= dt|float
    x = list(by.values())  #= [dt]
    x = list(by.keys())  #= [str]
    x = list(by.items())  #= [(str, dt)]
    x = by.copy()  #= {str: dt}
    x = min(a, instant(a))  #= dt|utc
    x = max(r.when for r in rows)  #= dt
    x = max((r.when for r in rows), default=None)  #= None|dt
    x = max(rows, key=lambda r: r.when).when  #= dt
    x = sorted(rows)[0].when  #= dt
    x = next(iter(rows)).when  #= dt
    x = next((r.when for r in rows), None)  #= None|dt
    x = sum([n])  #= float
    x = abs(n)  #= float
    x = list(range(3))  #= [int]
    x = list(enumerate(by.values()))  #= [(int, dt)]
    x = list(zip(by, by.values()))  #= [(str, dt)]
    first, (second, third) = a, pair
    x = second  #= float
    x = third  #= dt
    for i, r in enumerate(rows):
        x = r.when  #= dt
        x = i  #= int
    held = n
    with u as held:
        x = held  #= ?|float
    grown = instant(a)
    if n:
        grown += gap
    x = grown  #= utc
    turned = u
    if n:
        turned = instant(a)
    x = turned  #= ?|utc
    again = a
    again = again if again is None else instant(again)
    x = again  #= dt|utc
    told: datetime = u
    x = told  #= dt
    told: datetime = instant(a)
    x = told  #= utc
    moved = instant(a)
    moved += gap
    x = moved  #= utc
    branch = n
    if n:
        branch = a
        x = branch  #= dt
    x = branch  #= dt|float
    a = instant(a)
    x = a  #= utc
    def inner(b=None):
        x = late  #= dt
        return x
    x = inner()  #= dt
    loop = None
    while n:
        x = loop  #= None|dt
        loop = late
    try:
        kept = instant(late)
    finally:
        x = kept  #= utc
''',
}


def render(types: Types) -> str:
    """The compact spelling the `#=` marks use."""
    def one(t: tuple) -> str:
        if t[0] == "scalar":
            return t[1]
        if t[0] == "tup":
            return "(" + ", ".join(render(x) for x in t[1]) + ")"
        if t[0] == "seq":
            return f"[{render(t[1])}]"
        if t[0] == "map":
            return f"{{{render(t[1])}: {render(t[2])}}}"
        return t[0]
    return "|".join(sorted(one(t) for t in types)) or "unknown"


def self_check(spoil: bool = False) -> list[str]:
    """Each marked line of CHECK whose type reads otherwise; `spoil` swaps one mark first, which must then be named."""
    check = {name: src.replace("#= utc", "#= dt", 1) if spoil else src for name, src in CHECK.items()}
    pkg, bad, seen = Package({name: (f"{name}.py", src) for name, src in check.items()}), [], 0
    marked = [n for n in pkg.home if isinstance(n, ast.Assign)]
    pkg.settle([n.value for n in marked])
    for node in marked:
        line = check[pkg.home[node].name].split("\n")[node.lineno - 1]
        if "#= " in line:
            seen += 1
            want, got = line.split("#= ")[1], render(pkg.infer(node.value))
            if got != want:
                bad.append(f"{line.strip()} -- reads {got}")
    return bad if seen == sum(src.count("#= ") for src in check.values()) else [*bad, f"{seen} marks read"]
