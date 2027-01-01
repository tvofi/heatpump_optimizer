#!/usr/bin/env python3
"""Round-11 class sweep P11 (D14 steps 3-4): every write the package records as made.

Class P11: the only oracle for an external counterpart is a test double written
from what the code needed. D16-s1-05 is the instance this round: Home Assistant's
entity service call SKIPS an entity whose state is unavailable (no error raised;
homeassistant/helpers/service.py entity_service_call drops entities that are not
`available`), while tests/harness.py:FakeServices.async_call records and dispatches
every call. So a production write path that books "written" after the call agrees
with the double and disagrees with Home Assistant.

SEAM: a function that sends a write and AFTER it, in the same function, records it: an
assignment/augassign to an attribute or subscript, or a call named in RECORD_CALLS.
A call sends a write when it is `<x>.async_call(...)` (read-only services excepted), or
reaches a function that does (`Package`, a fixed point). It may reach it through a wrapper,
a method of a held object, a lambda, a callback parameter, a callable field, a dispatch table.
What cannot be followed stays listed: an untyped receiver matches every namesake
method, a callable handed to code outside the package counts as run, and an awaited callable
nothing names counts as a write.
FLAG: one of those writes has no condition on its own path (an enclosing test, or an earlier
`if` of an enclosing block that leaves) that refuses it when the target is unavailable.
Accepted refusals are an "unavailable" / STATE_UNAVAILABLE comparison, `.available`,
`delivers_to(...)`, or a `number_reading(...)` compared with None or tested for truth. The last is
accepted although `number_reading` returns None only with no state object, so unavailable is not caught.
Text after the write, and text in no condition, is no guard.
A record made by the ANSWER of a write is none of this class: the write's callee is annotated `-> Sent`
(`write_record.Sent`, which the write door answers, false where the entity could not hear), and the record's
value, or a condition on its path, reads that answer. Which way the condition reads it is not checked.
Not read, so not claimed: which entity a condition tests, a service called by
`getattr` or a name computed at run time without `await`, and modules below the package's top level.

  python3 p11_write_record.py [--pkg DIR] [--null] [--perturb SHAPE]
--null: clean fixtures (each recorder checks availability first) -> flagged 0.
--perturb SHAPE: the same plus one planted instance (`PLANTS` names them) -> flagged 1.
"""
from __future__ import annotations

import argparse
import ast
import builtins
import re
import sys
import tempfile
from pathlib import Path

RECORD_CALLS = {"note_command", "append", "_record_write", "_report_write"}
READ_ONLY_DOMAINS = {"weather"}
AVAIL = re.compile(r"unavailable|STATE_UNAVAILABLE|\.available\b|\bdelivers_to\(")
READER = re.compile(r"number_reading\(")  # inputs.number_reading: accepted, though None only with no state object


def name_of(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def _target_names(node: ast.AST) -> set[str]:
    if isinstance(node, ast.Name):
        return {node.id}
    if isinstance(node, (ast.Tuple, ast.List)):
        out: set[str] = set()
        for elt in node.elts:
            out.update(_target_names(elt))
        return out
    if isinstance(node, ast.Starred):
        return _target_names(node.value)
    return set()


def functions(tree):
    out = []

    def walk(node, prefix):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.append((prefix + ch.name, ch))
                walk(ch, prefix + ch.name + ".")
            elif isinstance(ch, ast.ClassDef):
                walk(ch, prefix + ch.name + ".")
            else:
                walk(ch, prefix)
    walk(tree, "")
    return out


def own(fn):
    stack, out = list(ast.iter_child_nodes(fn)), []
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return out


def _is_service_write(call: ast.Call) -> bool:
    """True when ``call`` is a non-read-only ``<x>.async_call(...)``, whatever ``<x>`` is called."""
    if not (isinstance(call.func, ast.Attribute) and call.func.attr == "async_call"):
        return False
    if any(k.arg == "return_response" and isinstance(k.value, ast.Constant) and k.value.value is True
           for k in call.keywords):
        return False
    dom_node = call.args[0] if call.args else next((k.value for k in call.keywords if k.arg == "domain"), None)
    if isinstance(dom_node, ast.Constant) and isinstance(dom_node.value, str) and dom_node.value in READ_ONLY_DOMAINS:
        return False
    return True


def _module_imports(tree: ast.AST) -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    """Return ({local_name: (mod_file, orig_name)}, {mod_alias: mod_file}) for relative imports."""
    sym_map: dict[str, tuple[str, str]] = {}
    mod_map: dict[str, str] = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.level >= 1:
            if n.module:
                mod_file = n.module.split(".")[0] + ".py"
                for a in n.names:
                    sym_map[a.asname or a.name] = (mod_file, a.name)
            else:
                for a in n.names:
                    mod_map[a.asname or a.name] = a.name + ".py"
    return sym_map, mod_map


OUTSIDE = ("", "")  # the type of a value no package class builds: a literal, a standard-library object


class Package:
    """The package's functions, and which of them send a device write (a fixed point).

    A call is resolved by name scope, by relative import, by `self`, or by the class its
    receiver is built from or annotated with. A method call whose receiver cannot be typed is
    matched by bare name against every writer of the package: an unfollowed write stays listed.
    """

    def __init__(self, pkg: Path):
        self.fns: dict[tuple[str, str], ast.AST] = {}
        self.classes: dict[tuple[str, str], ast.ClassDef] = {}
        self.imports, self.external, self.globals, trees = {}, {}, {}, {}
        for p in sorted(pkg.glob("*.py")):
            tree = trees[p.name] = ast.parse(p.read_text())
            self.imports[p.name] = _module_imports(tree)
            self.external[p.name] = {(a.asname or a.name).split(".")[0] for n in ast.walk(tree)
                                     if isinstance(n, ast.Import) or (isinstance(n, ast.ImportFrom) and not n.level)
                                     for a in n.names}
            for n in tree.body:
                if isinstance(n, (ast.Assign, ast.AnnAssign)):
                    for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                        if isinstance(t, ast.Name):
                            self.globals.setdefault((p.name, t.id), []).append(((p.name, ""), n.value, None))
            self.fns.update({(p.name, q): fn for q, fn in functions(tree)})
            self.classes.update({(p.name, c.name): c for c in ast.walk(tree) if isinstance(c, ast.ClassDef)})
        self.nodes = {k: [n for n, _ in _descend(fn)] for k, fn in self.fns.items()}
        self.nodes.update({(f, ""): [n for n, _ in _descend(tree)] for f, tree in trees.items()})  # module level
        self.deferred = {id(c) for nodes in self.nodes.values() for n in nodes if isinstance(n, ast.Lambda)
                         for c, _ in _descend(n)}  # a lambda's body runs where the lambda is called
        self.calls = {k: [n for n in nodes if isinstance(n, ast.Call)] for k, nodes in self.nodes.items()}
        self.assigns = {k: [n for n in nodes if isinstance(n, ast.Assign)] for k, nodes in self.nodes.items()}
        self.locals: dict = {}  # function -> local name -> every value it is assigned
        self.shadowed: dict[tuple[str, str], set[str]] = {}
        for k, nodes in self.nodes.items():
            held = self.locals.setdefault(k, {})
            shad = self.shadowed.setdefault(k, set())
            for n in nodes:
                if isinstance(n, ast.Assign):
                    for t in n.targets:
                        if isinstance(t, ast.Name):
                            held.setdefault(t.id, []).append(n.value)
                        shad.update(_target_names(t))
                elif isinstance(n, ast.AnnAssign) and n.value is not None and isinstance(n.target, ast.Name):
                    held.setdefault(n.target.id, []).append(n.value)
                    shad.add(n.target.id)
                elif isinstance(n, ast.NamedExpr) and isinstance(n.target, ast.Name):
                    held.setdefault(n.target.id, []).append(n.value)
                    shad.add(n.target.id)
                elif isinstance(n, (ast.For, ast.AsyncFor)):
                    shad.update(_target_names(n.target))
                elif isinstance(n, (ast.With, ast.AsyncWith)):
                    for item in n.items:
                        if item.optional_vars is not None:
                            shad.update(_target_names(item.optional_vars))
                elif isinstance(n, ast.ExceptHandler) and n.name:
                    shad.add(n.name)
        self.by_name: dict[str, set[tuple[str, str]]] = {}
        for f, q in self.fns:  # the methods an untyped receiver may carry
            owner, _, name = q.rpartition(".")
            if (f, owner.split(".")[-1]) in self.classes and not name.startswith("__"):
                self.by_name.setdefault(name, set()).add((f, q))
        self.attr_values = self._attr_values()
        self._typed: dict = {}
        self._scope: dict = {}
        self._named: dict = {}  # targets() memo: the resolution does not move while the writers grow
        self.writers: set[tuple[str, str]] = set()
        self.slots: set[tuple[str, str, str]] = set()  # (file, function or class, name) holding a writer
        self.awaited = {id(n.value) for nodes in self.nodes.values() for n in nodes if isinstance(n, ast.Await)}
        self.filled: dict = {}  # function -> (dataclass, field, argument) of every instance it builds
        self.given: dict = {}  # (file, dataclass, field) -> the same, by field
        for key, calls in self.calls.items():
            for n in calls:
                cls = self._class_named(key, n.func)
                if cls and (cls[0], f"{cls[1]}.__init__") not in self.fns:
                    fields = [m.target.id for m in self.classes[cls].body
                              if isinstance(m, ast.AnnAssign) and isinstance(m.target, ast.Name)]
                    for name, v in [*zip(fields, n.args), *((k.arg, k.value) for k in n.keywords)]:
                        self.filled.setdefault(key, []).append((cls, name, v))
                        self.given.setdefault((*cls, name), []).append((key, v))
        # A coroutine function whose call the statement throws away sends nothing.
        self.dropped = {id(n.value.func) for nodes in self.nodes.values() for n in nodes
                        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)}
        self.handed: dict = {}  # (file, function, parameter) -> every (caller, argument) that fills it
        for key, calls in self.calls.items():
            for n in calls:
                for tgt, name, v in self._bound(key, n):
                    self.handed.setdefault((*tgt, name), []).append((key, v))
        self._loose: dict = {}
        self.fields: set[str] = set()  # the attribute names of `slots`, for a receiver that cannot be typed
        self.sync_fields: set[str] = set()  # those holding a callable that may send without being awaited
        size = -1
        while size != len(self.writers) + len(self.slots):
            size = len(self.writers) + len(self.slots)
            self._pass: dict = {}  # names_writer() memo of this pass
            for key in self.nodes:
                self._bind_slots(key)
                if key in self.fns and key not in self.writers and self.writes(key):
                    self.writers.add(key)

    def _attr_values(self):
        """(file, class, attribute) -> (function, value) of every `self.<attribute> = value`, and annotations."""
        out: dict[tuple[str, str, str], list] = {}
        for (f, q), nodes in self.nodes.items():
            cls = q.rsplit(".", 1)[0]
            for n in nodes:
                if isinstance(n, (ast.Assign, ast.AnnAssign)):
                    for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                        if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self":
                            note = getattr(n, "annotation", None)
                            out.setdefault((f, cls, t.attr), []).append(((f, q), n.value, note))
        for (f, c), node in self.classes.items():
            for n in node.body:
                if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                    out.setdefault((f, c, n.target.id), []).append(((f, c), n.value, n.annotation))
        return out

    def _symbol(self, f: str, name: str, table: dict):
        if (f, name) in table:
            return (f, name)
        got, hops = self.imports.get(f, ({}, {}))[0].get(name), 0
        while got and got not in table and hops < 5:  # a name re-exported by the module it is imported from
            got, hops = self.imports.get(got[0], ({}, {}))[0].get(got[1]), hops + 1
        return got if got in table else None

    def _class_named(self, key, func: ast.AST):
        """The package class the expression `func` names: `Guard`, or `module.Guard`."""
        if isinstance(func, ast.Name):
            return self._symbol(key[0], func.id, self.classes)
        if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
            mod = self.imports[key[0]][1].get(func.value.id)
            return self._symbol(mod, func.attr, self.classes) if mod else None
        return None

    def _annotated(self, f: str, note: ast.AST | None):
        """The one package class an annotation names, else None."""
        if isinstance(note, ast.Constant) and isinstance(note.value, str):
            note = ast.parse(note.value, mode="eval").body
        names = {n.id for n in ast.walk(note) if isinstance(n, ast.Name)} if note is not None else set()
        got = {self._symbol(f, n, self.classes) for n in names} - {None}
        return got.pop() if len(got) == 1 else None

    def _built(self, key, values):
        """The one class every (function, value, annotation) builds or names; None when any is unknown."""
        got = set()
        for owner, value, note in values:
            typed = self._annotated(owner[0], note) or (value is not None and self.type_of(owner, value))
            if typed:
                got.add(typed)
            elif not (isinstance(value, ast.Constant) and value.value is None):
                return None
        return got.pop() if len(got) == 1 else None

    def type_of(self, key, expr: ast.AST):
        """The package class `expr` is an instance of, OUTSIDE when it is none's, None when untold."""
        if (key, expr) not in self._typed:
            self._typed[key, expr] = None  # a value defined by itself is untold
            self._typed[key, expr] = self._type(key, expr)
        return self._typed[key, expr]

    def _type(self, key, expr: ast.AST):
        f, q = key
        if isinstance(expr, (ast.Dict, ast.List, ast.Set, ast.Tuple, ast.JoinedStr, ast.DictComp, ast.ListComp,
                             ast.SetComp, ast.Constant)):
            return OUTSIDE
        if isinstance(expr, ast.Await):
            return self.type_of(key, expr.value)
        if isinstance(expr, ast.Call):
            root = expr.func
            while isinstance(root, ast.Attribute):
                root = root.value
            if isinstance(root, ast.Name) and root.id in self.external[f] and root.id not in self._params(key) and root.id not in self.shadowed.get(key, ()):
                return OUTSIDE
            if self._class_named(key, expr.func):
                return self._class_named(key, expr.func)
            made = self.targets(key, expr.func)
            if len(made) == 1:
                (tgt,) = made
                note = self.fns[tgt].returns
                if isinstance(note, ast.Name) and note.id == "Self":
                    return self._symbol(tgt[0], tgt[1].split(".")[-2], self.classes)
                return self._annotated(tgt[0], note)
            return None
        if isinstance(expr, ast.Name):
            if expr.id == "self" and "." in q:
                return self._symbol(f, q.rsplit(".", 1)[0].split(".")[-1], self.classes)
            owner = self._params(key).get(expr.id)
            if owner:
                a = self.fns[owner].args
                return next(self._annotated(f, p.annotation) for p in a.posonlyargs + a.args + a.kwonlyargs
                            if p.arg == expr.id)
            values = [(key, v, None) for v in self.locals.get(key, {}).get(expr.id, ())]
            if values or self.globals.get((f, expr.id)):
                return self._built(key, values or self.globals.get((f, expr.id), []))
            if expr.id in self.external[f] and expr.id not in self.shadowed.get(key, ()):
                return OUTSIDE
            return None
        if isinstance(expr, ast.Attribute):
            owner = self.type_of(key, expr.value)
            if owner and owner != OUTSIDE:
                return self._built(key, self.attr_values.get((*owner, expr.attr), []))
        return None

    def _method(self, cls, name: str, above: bool = False):
        """The function `name` resolves to on package class `cls`, through its package bases."""
        if not above and (cls[0], f"{cls[1]}.{name}") in self.fns:
            return (cls[0], f"{cls[1]}.{name}")
        for b in self.classes[cls].bases:
            base = self._symbol(cls[0], b.id, self.classes) if isinstance(b, ast.Name) else None
            got = self._method(base, name) if base and base != cls else None
            if got:
                return got
        return None

    def targets(self, key, f: ast.AST) -> set[tuple[str, str]]:
        """Every package function the expression `f` may name: one when resolved, its namesakes when not."""
        if (key, f) not in self._named:
            self._named[key, f] = self._targets(key, f)
        return self._named[key, f]

    def _targets(self, key, f: ast.AST) -> set[tuple[str, str]]:
        file, q = key
        if isinstance(f, ast.Name):
            if f.id in self._params(key):
                return set()  # the caller's value: `slots` holds it
            parts = q.split(".")
            for i in range(len(parts), -1, -1):
                if (file, ".".join((*parts[:i], f.id))) in self.fns:
                    return {(file, ".".join((*parts[:i], f.id)))}
            got = self._symbol(file, f.id, self.fns)
            cls = self._symbol(file, f.id, self.classes)
            return {got} if got else {(cls[0], f"{cls[1]}.__init__")} & self.fns.keys() if cls else set()
        if not isinstance(f, ast.Attribute):
            return set()
        if isinstance(f.value, ast.Name) and f.value.id not in self._params(key):
            mod = self.imports[file][1].get(f.value.id)
            if mod:
                got, cls = self._symbol(mod, f.attr, self.fns), self._symbol(mod, f.attr, self.classes)
                return {got} if got else {(cls[0], f"{cls[1]}.__init__")} & self.fns.keys() if cls else set()
            cls = self._symbol(file, f.value.id, self.classes)
            if cls:
                got = self._method(cls, f.attr)
                return {got} if got else set()
            if f.value.id in self.external[file] and f.value.id not in self.shadowed.get(key, ()):
                return set()
        if isinstance(f.value, ast.Call) and name_of(f.value) == "super":
            own_cls = self._symbol(file, q.rpartition(".")[0].split(".")[-1], self.classes)
            got = self._method(own_cls, f.attr, above=True) if own_cls else None
            return {got} if got else set()
        cls = self.type_of(key, f.value)
        if cls == OUTSIDE:
            return set()
        got = self._method(cls, f.attr) if cls else None
        return {got} if got else self.by_name.get(f.attr, set())

    def _params(self, key) -> dict[str, tuple[str, str]]:
        """name -> the function that declares it, for `key` and the functions enclosing it."""
        if key in self._scope:
            return self._scope[key]
        out, (file, q) = self._scope.setdefault(key, {}), key
        while q:
            fn = self.fns.get((file, q))
            if fn is not None:
                a = fn.args
                for p in a.posonlyargs + a.args + a.kwonlyargs:
                    if p.arg not in ("self", "cls"):
                        out.setdefault(p.arg, (file, q))
            q = q.rpartition(".")[0]
        return out

    def _values(self, key, n: ast.AST, hops: int = 0) -> list:
        """Every (function, expression) that the name or field `n` was given, names followed to their value."""
        if isinstance(n, ast.Name):
            given = [(key, v) for v in self.locals.get(key, {}).get(n.id, ())] or [
                (k, v) for k, v, _ in self.globals.get((key[0], n.id), ())]
        elif isinstance(n, ast.Attribute):
            cls = self.type_of(key, n.value)
            given = self.given.get((*cls, n.attr), []) if cls else []
        else:
            return [(key, n)]
        return [got for k, v in given if hops < 4 for got in self._values(k, v, hops + 1)]

    def _choices(self, key, n: ast.AST) -> list | None:
        """The (function, expression) callables `n` picks from; None when `n` is no such choice."""
        if isinstance(n, ast.IfExp):
            return [(key, n.body), (key, n.orelse)]
        if isinstance(n, ast.BoolOp):
            return [(key, v) for v in n.values]
        if isinstance(n, ast.Subscript):  # a dispatch table
            table = self._values(key, n.value)
            if table and all(isinstance(v, ast.Dict) for _, v in table):
                return [(k, v) for k, d in table for v in d.values]
        if isinstance(n, ast.Call):
            if name_of(n) == "partial" and n.args:
                return [(key, n.args[0])]
            made = self.targets(key, n.func)
            if made:  # a function that returns a callable
                return [(t, m.value) for t in made for m in self.nodes[t] if isinstance(m, ast.Return) and m.value]
        return None

    def names_writer(self, key, n: ast.AST) -> bool:
        """True when the expression `n` is a callable that sends a write."""
        if (key, n) not in self._pass:
            self._pass[key, n] = False  # a value defined by itself adds nothing
            self._pass[key, n] = self._names_writer(key, n)
        return self._pass[key, n]

    def _names_writer(self, key, n: ast.AST) -> bool:
        if not isinstance(n, (ast.Lambda, ast.Name, ast.Attribute)):
            return any(self.names_writer(k, v) for k, v in self._choices(key, n) or ())
        if isinstance(n, ast.Lambda):
            return any(self.sends(key, c) for c, _ in _descend(n))
        if isinstance(n, ast.Attribute) and n.attr == "async_call":
            return True
        if isinstance(n, ast.Name):
            owner = self._params(key).get(n.id)
            if owner:
                return (*owner, n.id) in self.slots
            if any(self.names_writer(key, v) for v in self.locals.get(key, {}).get(n.id, ())):
                return True
        if isinstance(n, ast.Attribute):
            cls = self.type_of(key, n.value)
            if (*cls, n.attr) in self.slots if cls else n.attr in self.fields and (
                    id(n) not in self.dropped or n.attr in self.sync_fields):
                return True
        return isinstance(n, (ast.Name, ast.Attribute)) and bool(self.targets(key, n) & self.writers)

    def _settled(self, key, func: ast.AST) -> bool:
        """True when `func` is one known function or class of the package, not a namesake match."""
        if self._class_named(key, func):
            return True
        typed = not isinstance(func, ast.Attribute) or self.type_of(key, func.value) or (
            isinstance(func.value, ast.Name) and func.value.id in self.imports[key[0]][1])
        return bool(typed and self.targets(key, func))

    def sends(self, key, n: ast.AST) -> bool:
        """True when evaluating node `n` sends a write, or hands a callable that sends one to a call."""
        if not isinstance(n, ast.Call):
            return False
        if isinstance(n.func, ast.Attribute) and n.func.attr == "async_call":
            return _is_service_write(n)
        if id(n) in self.awaited and self.unfollowed(key, n.func):
            return True  # a service call is a coroutine: an awaited callable nothing names may be one
        if self.names_writer(key, n.func):
            return True
        # A settled callee sends only when its own body does (`slots` carries what it was handed), and a
        # partial is no call yet. Any other callee may run the callable it is given.
        return not (self._settled(key, n.func) or name_of(n) == "partial") and any(
            self.names_writer(key, a) for a in [*n.args, *(k.value for k in n.keywords)])

    def writes(self, key) -> list[ast.Call]:
        return [n for n in self.calls[key] if id(n) not in self.deferred and self.sends(key, n)]

    def _bound(self, key, n: ast.Call):
        """(function, parameter, argument) of every package function the call `n` may reach."""
        func, given = (n.args[0], n.args[1:]) if name_of(n) == "partial" and n.args else (n.func, n.args)
        for tgt in self.targets(key, func):
            a = self.fns[tgt].args
            names = [p.arg for p in a.posonlyargs + a.args]
            if names[:1] in (["self"], ["cls"]) and not (
                    isinstance(func, ast.Attribute) and self._class_named(key, func.value)):
                names = names[1:]  # bound: `Class.method(self, ...)` passes it instead
            for name, v in [*zip(names, given), *((k.arg, k.value) for k in n.keywords)]:
                yield tgt, name, v

    def unfollowed(self, key, f: ast.AST) -> bool:
        """True when nothing says which callable `f` is: a container's, an unbound parameter's, a computed one."""
        if (key, f) not in self._loose:
            self._loose[key, f] = False
            self._loose[key, f] = self._unfollowed(key, f)
        return self._loose[key, f]

    def _unfollowed(self, key, f: ast.AST) -> bool:
        if isinstance(f, ast.Name):
            owner = self._params(key).get(f.id)
            if owner:
                given = self.handed.get((*owner, f.id))
                return given is None or any(self.unfollowed(k, v) for k, v in given)
            if (self.targets(key, f) or self._symbol(key[0], f.id, self.classes) or f.id in self.external[key[0]]
                    or hasattr(builtins, f.id)):
                return False
            values = self.locals.get(key, {}).get(f.id)
            return values is None or any(self.unfollowed(key, v) for v in values)
        picks = self._choices(key, f)
        if picks:
            return any(self.unfollowed(k, v) for k, v in picks)
        return not isinstance(f, (ast.Attribute, ast.Lambda, ast.Constant))

    def _bind_slots(self, key) -> None:
        """Record each parameter, attribute and local name this function hands a writer to."""
        for n in self.assigns[key]:
            if self.names_writer(key, n.value):
                for t in n.targets:
                    cls = self.type_of(key, t.value) if isinstance(t, ast.Attribute) else None
                    if cls:
                        self._hold(cls, t.attr, key, n.value)
        for n in self.calls[key]:
            for tgt, name, v in self._bound(key, n):
                if self.names_writer(key, v):
                    self.slots.add((*tgt, name))
        for cls, name, v in self.filled.get(key, ()):
            if self.names_writer(key, v):
                self._hold(cls, name, key, v)

    def _hold(self, cls, attr: str, key, value: ast.AST) -> None:
        self.slots.add((*cls, attr))
        self.fields.add(attr)
        if not self._coroutine(key, value):
            self.sync_fields.add(attr)

    def _coroutine(self, key, n: ast.AST, hops: int = 0) -> bool:
        """True when calling `n` only builds a coroutine, so a discarded call sends nothing."""
        if isinstance(n, ast.Lambda):
            return isinstance(n.body, ast.Call) and self._coroutine(key, n.body.func, hops)
        if isinstance(n, ast.Attribute) and n.attr == "async_call":
            return True
        owner = self._params(key).get(n.id) if isinstance(n, ast.Name) else None
        picks = self.handed.get((*owner, n.id)) if owner else self._choices(key, n)
        if picks:
            return hops < 6 and all(self._coroutine(k, v, hops + 1) for k, v in picks)
        made = self.targets(key, n)
        return bool(made) and all(isinstance(self.fns[t], ast.AsyncFunctionDef) for t in made)


def _descend(fn: ast.AST) -> list[tuple[ast.AST, ast.AST]]:
    """(node, parent) of every node `fn` itself runs or builds, lambda bodies included, nested defs not."""
    stack, out = [(c, fn) for c in ast.iter_child_nodes(fn)], []
    while stack:
        n, parent = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        out.append((n, parent))
        stack.extend((c, n) for c in ast.iter_child_nodes(n))
    return out


def _exits(body: list[ast.stmt]) -> bool:
    return bool(body) and (isinstance(body[-1], (ast.Return, ast.Raise, ast.Continue, ast.Break)) or (
        isinstance(body[-1], ast.If) and _exits(body[-1].body) and _exits(body[-1].orelse)))


class Guard:
    """Reads one function's conditions with the write's target unavailable."""

    def __init__(self, fn: ast.AST):
        self.fn, self.parent = fn, dict(_descend(fn))

    def value(self, e: ast.AST, line: int, depth: int = 0) -> bool | None:
        """The truth of `e` when the target is unavailable; None when `e` does not say."""
        if depth > 6:
            return None
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not):
            got = self.value(e.operand, line, depth + 1)
            return None if got is None else not got
        if isinstance(e, ast.BoolOp):
            got = [self.value(v, line, depth + 1) for v in e.values]
            stop = isinstance(e.op, ast.Or)
            return stop if stop in got else None if None in got else not stop
        if isinstance(e, ast.NamedExpr):
            return self.value(e.value, line, depth + 1)
        if isinstance(e, ast.Name):
            got = {self.value(n.value, line, depth + 1) for n in self.parent if isinstance(n, (ast.Assign, ast.NamedExpr))
                   and n.lineno < line and any(isinstance(t, ast.Name) and t.id == e.id for t in
                                               (n.targets if isinstance(n, ast.Assign) else [n.target]))}
            return got.pop() if len(got) == 1 else None
        if isinstance(e, ast.Compare) and len(e.ops) == 1:
            op, right = e.ops[0], e.comparators[0]
            if isinstance(op, (ast.Is, ast.IsNot)) and isinstance(right, ast.Constant) and right.value is None:
                return isinstance(op, ast.Is) if self._reads_none(e.left, line) else None
            words = {c.value for c in ast.walk(e) if isinstance(c, ast.Constant)} | {
                c.attr if isinstance(c, ast.Attribute) else getattr(c, "id", None) for c in ast.walk(e)}
            if words & {"unavailable", "STATE_UNAVAILABLE"} and isinstance(op, (ast.Eq, ast.In, ast.NotEq, ast.NotIn)):
                return isinstance(op, (ast.Eq, ast.In))
            return None
        if isinstance(e, ast.Await):
            return self.value(e.value, line, depth + 1)
        if isinstance(e, ast.Call) and name_of(e) == "bool" and e.args:
            return self.value(e.args[0], line, depth + 1)
        head = ast.unparse(e.func) + "(" if isinstance(e, ast.Call) else ast.unparse(e) if isinstance(e, ast.Attribute) else ""
        if READER.search(head) or (AVAIL.search(head) and "unavailable" not in head.lower()):
            return False  # `delivers_to(state)`, `entity.available`, a reading of None
        return None

    def _reads_none(self, e: ast.AST, line: int) -> bool:
        if isinstance(e, ast.NamedExpr):
            return self._reads_none(e.value, line)
        if isinstance(e, ast.Name):
            values = [n.value for n in self.parent if isinstance(n, ast.Assign) and n.lineno < line
                      and any(isinstance(t, ast.Name) and t.id == e.id for t in n.targets)]
            return bool(values) and all(self._reads_none(v, line) for v in values if not isinstance(v, ast.Name))
        return isinstance(e, ast.Call) and bool(READER.search(ast.unparse(e.func) + "("))

    def stops(self, write: ast.AST) -> bool:
        """True when a condition on the path to `write` refuses it while the target is unavailable."""
        cur = write
        while cur is not self.fn:
            par = self.parent[cur]
            if isinstance(par, (ast.If, ast.IfExp, ast.While)) and cur is not par.test:
                on_true = cur is par.body or (isinstance(par.body, list) and cur in par.body)
                if self.value(par.test, par.lineno + 1) is (not on_true):
                    return True
            if isinstance(par, ast.BoolOp):
                skip = isinstance(par.op, ast.Or)
                if any(self.value(v, par.lineno + 1) is skip for v in par.values[:par.values.index(cur)]):
                    return True
            for field in ("body", "orelse", "finalbody"):
                block = getattr(par, field, None)
                if isinstance(block, list) and cur in block:
                    for st in block[:block.index(cur)]:
                        if isinstance(st, ast.If):
                            got = self.value(st.test, st.lineno + 1)
                            if (got is True and _exits(st.body)) or (got is False and _exits(st.orelse)):
                                return True
            cur = par
        return False


def _answers(pack: Package, key, guard: Guard) -> tuple[set[int], set[str]]:
    """The calls of ``key`` that answer `Sent`, by id, and the local names holding an answer."""
    calls, names = set(), set()
    for n in pack.writes(key):
        made = pack.targets(key, n.func)
        if not made or any(ast.unparse(pack.fns[t].returns or ast.Constant(None)) != "Sent" for t in made):
            continue
        calls.add(id(n))
        cur = n
        while isinstance(cur, ast.expr):
            cur = guard.parent[cur]
            if isinstance(cur, ast.NamedExpr):
                names |= _target_names(cur.target)
        if isinstance(cur, ast.Assign):
            names |= set().union(*(_target_names(t) for t in cur.targets))
    return calls, names


def _by_answer(guard: Guard, rec: ast.AST, calls: set[int], names: set[str]) -> bool:
    """True when the record's value, or a condition on its path, reads an answer."""
    def reads(e: ast.AST) -> bool:
        return any(id(c) in calls or (isinstance(c, ast.Name) and c.id in names) for c in ast.walk(e))
    if reads(getattr(rec, "value", None) or rec):
        return True
    cur = rec
    while cur is not guard.fn:
        par = guard.parent[cur]
        if isinstance(par, ast.If) and cur is not par.test and reads(par.test):
            return True
        for field in ("body", "orelse", "finalbody"):
            block = getattr(par, field, None)
            if isinstance(block, list) and cur in block and any(
                    isinstance(st, ast.If) and reads(st.test) and (_exits(st.body) or _exits(st.orelse))
                    for st in block[:block.index(cur)]):
                return True
        cur = par
    return False


def scan(pkg: Path):
    pack, seams = Package(pkg), []
    for (f, q), fn in pack.fns.items():
        nodes, guard = pack.nodes[f, q], Guard(fn)
        answers = _answers(pack, (f, q), guard)
        rec = []
        for n in nodes:
            if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
                tgts = n.targets if isinstance(n, ast.Assign) else [n.target]
                made = any(isinstance(t, (ast.Attribute, ast.Subscript)) for t in tgts)
            else:
                made = isinstance(n, ast.Call) and name_of(n) in RECORD_CALLS
            if made and not (any(answers) and _by_answer(guard, n, *answers)):
                rec.append(n.lineno)
        writes = sorted((w for w in pack.writes((f, q)) if any(r > w.lineno for r in rec)), key=lambda w: w.lineno)
        if not writes:
            continue
        loose = [w for w in writes if not guard.stops(w)]
        first = (loose or writes)[0].lineno
        seams.append((f, q, first, min(r for r in rec if r > first), bool(loose)))
    return seams


FIXTURE = '''
async def write(hass, held, entity_id, value, now):
    state = hass.states.get(entity_id)
    if state is None or state.state == "unavailable":
        return
    await hass.services.async_call("number", "set_value", {"entity_id": entity_id, "value": value})
    held.written = (value, now)
'''
CLEAN = FIXTURE + '''
class Watchdog:
    def __init__(self, arm):
        self.arm = arm

    async def command(self, target, send):
        await send(target)


class Pump:
    async def lambda_guarded(self, hass, state, target):
        if not self.on or not delivers_to(state):
            return
        await self._wd.command(target, lambda hz: hass.services.async_call("number", "set_value", {"value": hz}))
        self.last = target

    async def on_path(self, hass, state):
        ready = delivers_to(state)
        if ready:
            await hass.services.async_call("switch", "turn_on", {})
            self.memo = True

    async def reads(self, hass, inputs):
        if (now := inputs.number_reading("x")) is None:
            return
        await hass.services.async_call("number", "set_value", {"value": now})
        self.memo = now

    async def door(self, hass, state) -> Sent:
        if not delivers_to(state):
            return Sent.OWED
        await hass.services.async_call("switch", "turn_on", {})
        return Sent.LANDED

    async def told_under(self, hass, state):
        if sent := await self.door(hass, state):
            self.memo = True
        self.owed = sent is Sent.OWED

    async def told_after(self, hass, state):
        if not await self.door(hass, state):
            return
        self.memo = True

    async def no_write(self, stdin):
        await hass.services.async_call("weather", "get_forecasts", {})
        await hass.services.async_call("ai_task", "generate_data", {}, return_response=True)
        self.memo = True
'''
PLANTS = {
    "answer-dropped": '''

async def planted(hass, held: Pump, state):
    sent = await held.door(hass, state)
    held.memo = True
''',
    "answer-untyped": '''

async def planted_send(hass):
    await hass.services.async_call("switch", "turn_on", {})
    return True


async def planted(hass, held):
    if await planted_send(hass):
        held.memo = True
''',
    "direct": '''
async def planted(self, hass, eid):
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "lambda": '''
async def planted(self, hass, now, target):
    await self._wd.command(target, lambda: None, lambda hz: hass.services.async_call("number", "set_value", {"value": hz}))
    self.last = now
''',
    "held-object": '''
class PlantedSwitch:
    async def _send(self, eid):
        await self._hass.services.async_call("switch", "turn_on", {"entity_id": eid})


class PlantedGuard:
    async def drive(self, eid):
        await self.switch._send(eid)
        self.memo = True
''',
    "callback-parameter": '''
async def planted(held, value, deliver):
    await deliver(value)
    held.memo = value


async def planted_caller(hass, held):
    await planted(held, 1, lambda v: hass.services.async_call("number", "set_value", {"value": v}))
''',
    "callable-field": '''
class PlantedRestorer:
    write: object


async def _planted_send(hass, value):
    await hass.services.async_call("number", "set_value", {"value": value})


def planted_build():
    return PlantedRestorer(_planted_send)


async def planted(held, hass, rows):
    await rows[0].write(hass, 1)
    held.memo = True
''',
    "sync-field": '''
class PlantedWiring:
    push: object


def planted_build(hass):
    return PlantedWiring(lambda v: hass.async_create_task(hass.services.async_call("number", "set_value", {"value": v})))


def planted(held, rows):
    rows[0].push(1)
    held.memo = True
''',
    "alias": '''
async def planted(self, hass, eid):
    send = hass.services.async_call
    await send("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "services-alias": '''
async def planted(self, hass, eid):
    services = hass.services
    await services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "dispatch-table": '''
async def _planted_send(hass):
    await hass.services.async_call("switch", "turn_on", {})


_PLANTED = {"on": _planted_send}


def planted(self, hass, key):
    hass.async_create_task(_PLANTED[key](hass))
    self.memo = True
''',
    "unfollowed": '''
async def planted(self, senders, key):
    await senders.get(key)(1)
    self.memo = True
''',
    "outside-callee": '''
async def _planted_send(hass):
    await hass.services.async_call("switch", "turn_on", {})


def planted(self, hass):
    hass.async_run_job(_planted_send, hass)
    self.memo = True
''',
    "text-after-write": '''
async def planted(self, hass, eid):
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
    _LOGGER.debug("the entity may be unavailable")
''',
    "text-before-write": '''
async def planted(self, hass, eid):
    _LOGGER.debug("the entity may be unavailable")
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "guard-elsewhere": '''
async def planted(self, hass, state, eid):
    if self.fast:
        if state.state == "unavailable":
            return
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "guard-inverted": '''
async def planted(self, hass, state, eid):
    if state.state != "unavailable":
        return
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "guard-namesake": '''
async def planted(self, hass, state, eid):
    if state.unavailable_count == 0:
        return
    await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    self.memo = True
''',
    "second-write": '''
async def planted(self, hass, state, eid):
    if delivers_to(state):
        await hass.services.async_call("switch", "turn_on", {"entity_id": eid})
    await hass.services.async_call("switch", "turn_on", {"entity_id": self.other})
    self.memo = True
''',
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", default="custom_components/heatpump_optimizer")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", choices=sorted(PLANTS), metavar="SHAPE")
    a = ap.parse_args()
    pkg = Path(a.pkg)
    if a.null or a.perturb:
        pkg = Path(tempfile.mkdtemp())
        src = CLEAN + PLANTS.get(a.perturb, "")
        (pkg / "fixture.py").write_text(src)
    seams = scan(pkg)
    for f, q, w, r, flag in seams:
        print(f"SEAM {f}::{q} write@{w} record@{r} {'FLAG' if flag else 'ok'}")
    print(f"RESULT seams={len(seams)}")
    print(f"RESULT flagged={sum(1 for s in seams if s[4])}")
    return 0


def alias_controls() -> int:
    """Offline regression checks for external-module aliasing and shadowed local bindings."""
    with tempfile.TemporaryDirectory() as td:
        pkg = Path(td)
        (pkg / "a.py").write_text(
            "import os\n"
            "class Writer:\n"
            "    async def send(self, hass):\n"
            "        await hass.services.async_call('switch', 'turn_on', {})\n"
            "        self.memo = True\n"
            "    def pipe_direct(self, fd, data):\n"
            "        os.write(fd, data)\n"
            "    def pipe_alias(self, fd, data):\n"
            "        p = os\n"
            "        p.write(fd, data)\n"
            "    def shadow_for(self, xs, fd, data):\n"
            "        for os in xs:\n"
            "            os.send(fd)\n"
            "    def shadow_with(self, ctx, fd):\n"
            "        with ctx as os:\n"
            "            os.send(fd)\n"
            "    def shadow_ann(self, w, fd):\n"
            "        os: Writer = w\n"
            "        os.send(fd)\n"
            "    def shadow_walrus(self, w, fd):\n"
            "        if (os := w):\n"
            "            os.send(fd)\n"
            "    def make(self) -> 'Writer':\n"
            "        return self\n"
            "    def shadow_except(self, fd):\n"
            "        try:\n"
            "            pass\n"
            "        except Exception as os:\n"
            "            os.send(fd)\n"
            "    def shadow_call(self, xs, fd):\n"
            "        for os in xs:\n"
            "            r = os.make()\n"
            "            r.send(fd)\n"
        )
        p = Package(pkg)
        checks = [
            ("real writer included", ("a.py", "Writer.send") in p.writers),
            ("os.write excluded", ("a.py", "Writer.pipe_direct") not in p.writers),
            ("aliased p=os; p.write excluded", ("a.py", "Writer.pipe_alias") not in p.writers),
            ("for os in xs shadows external", ("a.py", "Writer.shadow_for") in p.writers),
            ("with ctx as os shadows external", ("a.py", "Writer.shadow_with") in p.writers),
            ("os: Writer = w shadows external", ("a.py", "Writer.shadow_ann") in p.writers),
            ("walrus (os := w) shadows external", ("a.py", "Writer.shadow_walrus") in p.writers),
            ("except Exception as os shadows external", ("a.py", "Writer.shadow_except") in p.writers),
            ("shadowed call-return os.make().send", ("a.py", "Writer.shadow_call") in p.writers),
            ("null: Writer.make itself is not a writer", ("a.py", "Writer.make") not in p.writers),
        ]
        failed = [name for name, ok in checks if not ok]
        for name, ok in checks:
            print(f"{'ok' if ok else 'FAIL'} {name}")
        print(f"p11_write_record alias_controls: {len(checks)} checks, {len(failed)} failed")
        return 1 if failed else 0


if __name__ == "__main__":
    if "--controls" in sys.argv:  # the class's null control and perturbation (ratchet.py)
        rc = alias_controls()
        if rc:
            sys.exit(rc)
        sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "P11"]))
    sys.exit(main())
