"""N-stale-step-actuation sweep enumerator (round 11, SW2).

Seam: a function that reads the action cut once per solve -- the
attribute ``_current_action``, ``self._action()`` (legionella's view of
it) or ``get_current_action(...)``, directly or through getters that
read it and reach no write -- and reaches an actuator write
(a Home Assistant service call, an MQTT publish, or a package write
primitive) through the package's call graph.  Such a write carries the
value of the step the last solve cut, not of the step covering the write
instant, unless the path re-derives the step (``_step_index(plan, now)``).
Functions that also call a :data:`STEP_CALLS` lookup are printed with step_keyed=1.

A call joins the definitions the tree shows it reaches: ``self.x`` the class, its package bases
and every override; ``self._attr.x`` the class each assignment of the attribute builds; a plain or
module-qualified name its definition or import. A call the tree does not decide joins every
function of that bare name. A name is undecided once anything but a plain ``def``, import or
``self.x = C()`` binds it: a class body, a store from outside or by name, a rebinding, a decorator,
a factory whose returns do not build the class, a class whose bases are not decided. SHAPES plants
one stale write per such binding.

Residue, not followed:
- a function reached under a name other than its own: a callback handed over as a value, an alias;
- a store by a name assembled at run time, read from data, or relayed through more than one call;
- a module or outside object patched through something other than a name its module binds, and a
  submodule whose name the package ``__init__`` binds to something else;
- a getter an undecided join makes a writer: it is listed itself, and its callers are not.

Usage:  python3 n_stale_step_actuation.py [ROOT]   (default custom_components/heatpump_optimizer)
        python3 n_stale_step_actuation.py --null | --perturb direct|getter|helper|undecided | --shapes | --controls
"""
import ast
import builtins
import functools
import pathlib
import sys
import tempfile

CUT_ATTRS = {"_current_action"}
CUT_CALLS = {"get_current_action"}
CUT_SELF_CALLS = {"_action"}
STEP_CALLS = {"plan_step_index", "covering_index", "_step_index"}
# Calls that leave the process toward a device or a Home Assistant entity.
WRITE_PRIMS = {"async_call", "async_publish", "publish", "select_option",
               "set_value", "write_setpoint", "_async_set_pump", "switch_supply",
               "_drive_switch", "turn_on", "turn_off"}


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def _name(f):
    if isinstance(f, ast.Attribute):
        return f.attr
    if isinstance(f, ast.Name):
        return f.id
    return None


FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
PLAIN_DECORATORS = {"staticmethod", "classmethod", "abstractmethod", "override", "overload", "callback"}  # the name stays the def
BY_NAME = {"setattr", "__setattr__", "delattr", "__delattr__", "vars"}
RETYPED = {"__class__", "__bases__", "__dict__"}  # a store of one retypes an object: nothing is decided then
EXTERNAL = "external"  # a module, class or object the tree shows comes from outside the package


class Tree:
    """The package's definitions, and what a call names where the tree decides it.

    ``targets(call, ctx)`` is the set of functions a call can reach. ``None`` where the tree
    does not decide it: the caller then joins by bare name, which can only over-report.
    """

    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.mods, self.defs, self.recs, self.classes = {}, {}, [], {}
        self.names, self.by_name, self.open, self.rebound = {}, {}, set(), set()
        for name in ("method", "attr_classes", "is_self_node"):
            setattr(self, name, functools.cache(getattr(self, name)))
        for path in sorted(self.root.rglob("*.py")):
            parts = path.relative_to(self.root).with_suffix("").parts
            mod = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
            self.mods[mod] = (path, ast.parse(path.read_text(), filename=str(path)), parts[-1] == "__init__")
        for mod, (path, tree, _pkg) in self.mods.items():
            self._index(mod, path, tree)
        self.stores = self._self_stores()
        for mod in self.mods:
            self._bind(mod)
        self._open_stored()
        self.subs = {}
        for key in self.classes:
            for base in self._bases(key):
                self.subs.setdefault(base, set()).add(key)
        for mod, (_path, tree, _pkg) in self.mods.items():
            self._open_heirs(mod, tree)

    def _index(self, mod, path, tree):
        def visit(node, cls, fns):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.ClassDef):
                    key = (mod, child.name)
                    at_top = node is tree
                    if at_top:
                        if key in self.classes:  # a second class of the name: either may be the one held
                            self.open |= _binds(child) | _binds(self.classes[key]["node"])
                        self.classes[key] = {"node": child, "methods": {}, "attrs": {}}
                    visit(child, key if at_top else None, ())
                elif isinstance(child, FUNCS):
                    rec = {"file": str(path), "name": child.name, "line": child.lineno, "node": child,
                           "mod": mod, "cls": cls, "fns": fns}
                    self.recs.append(rec)
                    self.by_name.setdefault(child.name, []).append(rec)
                    if isinstance(node, ast.ClassDef) and cls:
                        self.classes[cls]["methods"].setdefault(child.name, []).append(rec)
                    elif node is tree:
                        self.defs.setdefault((mod, child.name), []).append(rec)
                    visit(child, cls, (*fns, child))
                else:
                    visit(child, cls, fns)
        visit(tree, None, ())

    def _bind(self, mod):
        """What each module-wide name is bound to: every binding, so a name bound twice decides nothing."""
        _path, tree, is_pkg = self.mods[mod]
        out = self.names.setdefault(mod, {})
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    inside = self.root.name in a.name.split(".")
                    out.setdefault(a.asname or a.name.split(".")[0], set()).add(("var", mod, None) if inside else (EXTERNAL,))
            elif isinstance(node, ast.ImportFrom):
                base = self._source(mod, is_pkg, node)
                for a in node.names:
                    sub = None if base is None else f"{base}.{a.name}".lstrip(".")
                    bound = ("var", mod, None) if base is None and a.name == self.root.name else (EXTERNAL,) if base is None else ("mod", sub) if sub in self.mods else ("name", base, a.name)
                    out.setdefault(a.asname or a.name, set()).add(bound)
        for node in tree.body:
            if isinstance(node, (*FUNCS, ast.ClassDef)):
                out.setdefault(node.name, set()).add(("class" if isinstance(node, ast.ClassDef) else "def", mod, node.name))
            else:
                for sub in ast.walk(node):
                    value = node.value if isinstance(sub, ast.Name) and isinstance(node, (ast.Assign, ast.AnnAssign)) else None
                    for name in _bind_of(sub):
                        out.setdefault(name, set()).add(("var", mod, value))

    def _self_stores(self):
        """The ids of the attribute stores ``_attrs`` reads: ``self.x = value`` in a method of a top-level class."""
        out = set()
        for rec in self.recs:
            if rec["cls"] and not rec["fns"] and self.is_self_node(rec["node"]):
                attrs = self.classes[rec["cls"]]["attrs"]
                for node in ast.walk(rec["node"]):
                    if isinstance(node, (ast.Assign, ast.AnnAssign)):
                        for t in node.targets if isinstance(node, ast.Assign) else [node.target]:
                            if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self" and t.attr not in RETYPED:
                                out.add(id(t))
                                shadowed = {n.id for n in ast.walk(node.value or node) if isinstance(n, ast.Name)} & (
                                    _bound(rec["node"]) - {"self"})
                                attrs.setdefault(t.attr, []).append(None if shadowed and self._calls(node.value, shadowed) else node.value)
        return out

    def _module_wide(self, expr, mod):
        """Whether ``expr`` is a name the module binds: a module, a class or an object a store can patch."""
        while isinstance(expr, ast.Attribute):
            expr = expr.value
        return isinstance(expr, ast.Name) and expr.id in self.names[mod]

    def _open_stored(self):
        """The names stored where ``_self_stores`` does not read the value. ``open`` holds attribute names, ``rebound``
        the names of a module or of an object it binds. Code that stores by name (``setattr``, ``__dict__``) opens its
        strings and keywords, those of a constant it reads and those its callers pass."""
        units, consts = [], {}
        for mod, (_path, tree, _pkg) in self.mods.items():
            for node in ast.walk(tree):
                if isinstance(node, ast.Global):
                    self.rebound.update(node.names)
                elif isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)) and id(node) not in self.stores:
                    self.open.add(node.attr)
                    if self._module_wide(node.value, mod):
                        self.rebound.add(node.attr)
            todo = [tree]
            while todo:
                for child in todo.pop().body:
                    todo.append(child) if isinstance(child, ast.ClassDef) else units.append((mod, child))
                    if isinstance(child, (ast.Assign, ast.AnnAssign)):
                        for name in _stores(child):
                            consts.setdefault(name, []).append(child)
        callers = {}
        for _mod, unit in units:
            for n in ast.walk(unit):
                if isinstance(n, ast.Call):
                    callers.setdefault(_name(n.func), []).append(n)
        for mod, unit in units:
            into = _stored_into(unit)
            if into:
                read = [c for name in {_name(n) for n in ast.walk(unit)} for c in consts.get(name, ())]
                named = _strings([unit, *read, *(callers.get(unit.name, ()) if isinstance(unit, FUNCS) else ())])
                self.open |= named
                if any(n is None or self._module_wide(n, mod) for n in into):
                    self.rebound |= named

    @staticmethod
    def _calls(value, names):
        """Whether the class or owner a value's call names is one of ``names``, bound in the function itself."""
        return isinstance(value, ast.Call) and any(
            isinstance(n, ast.Name) and n.id in names for n in ast.walk(value.func))

    def _open_heirs(self, mod, tree):
        """A class whose bases the tree does not decide may override anything it defines, for any class."""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                kinds = [self.class_of(b, mod) for b in node.bases]
                top = self.classes.get((mod, node.name), {}).get("node") is node
                if None in kinds or (not top and any(k != EXTERNAL for k in kinds)):
                    self.open |= _binds(node)

    def _source(self, mod, is_pkg, node):
        """The package module an ``ImportFrom`` reads, ``None`` when it is outside the package."""
        if node.level:
            here = mod.split(".") if mod else []
            up = node.level - (1 if is_pkg else 0)
            here = here[:len(here) - up] if up else here
            return ".".join([*here, *([node.module] if node.module else [])])
        head = (node.module or "").split(".")
        if self.root.name in head:
            return ".".join(head[head.index(self.root.name) + 1:])
        return None

    def lookup(self, mod, name, depth=0):
        """The one thing ``name`` is bound to in ``mod``, through re-exports, or ``None``."""
        bound = self.names.get(mod, {}).get(name, set())
        if len(bound) != 1 or depth > 8 or name in self.rebound or "*" in self.names[mod]:
            return None
        one = next(iter(bound))
        return self.lookup(one[1], one[2], depth + 1) if one[0] == "name" else one

    def class_of(self, expr, mod):
        """The package class (or ``EXTERNAL``) an expression naming a class names, else ``None``."""
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            try:
                expr = ast.parse(expr.value, mode="eval").body
            except SyntaxError:
                return None
        if isinstance(expr, ast.Subscript):  # Store[dict[str, Any]]
            return self.class_of(expr.value, mod)
        got = None
        if isinstance(expr, ast.Name):
            got = self.lookup(mod, expr.id)
            if expr.id not in self.names[mod] and "*" not in self.names[mod] and hasattr(builtins, expr.id):
                return EXTERNAL
        elif isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
            home = self.lookup(mod, expr.value.id)
            got = home and (self.lookup(home[1], expr.attr) if home[0] == "mod" else home if home == (EXTERNAL,) else None)
        if got == (EXTERNAL,):
            return EXTERNAL
        return (got[1], got[2]) if got and got[0] == "class" else None

    def _bases(self, key):
        """The package bases of a class."""
        named = [self.class_of(b, key[0]) for b in self.classes[key]["node"].bases]
        return [n for n in named if n in self.classes]

    def family(self, key, seen=None):
        """A class and its package bases."""
        seen = [] if seen is None else seen
        if key not in seen:
            seen.append(key)
            for base in self._bases(key):
                self.family(base, seen)
        return seen

    def heirs(self, key):
        out, todo = set(), [key]
        while todo:
            for sub in self.subs.get(todo.pop(), ()):
                if sub not in out:
                    out.add(sub)
                    todo.append(sub)
        return out

    def method(self, key, name):
        """The definitions ``name`` reaches on an instance of ``key`` or a subclass, ``None`` if undecided."""
        lines = {c for k in (key, *self.heirs(key)) for c in self.family(k)}
        if name in self.open or any(name in self.classes[c]["attrs"] or name in _class_names(self.classes[c]["node"]) for c in lines):
            return None  # an attribute may shadow the method, or the body binds the name without a plain def
        hits = [r for c in lines for r in self.classes[c]["methods"].get(name, ())]
        own = any(name in self.classes[c]["methods"] for c in self.family(key))
        return hits if own else None

    def built(self, value, mod):
        """The package class ``value`` builds: ``C(...)``, or ``C.make(...)`` whose every return builds one."""
        if not isinstance(value, ast.Call):
            return None
        cls = self.class_of(value.func, mod)
        if cls in self.classes:
            return cls if self._plain(cls) else None
        if isinstance(value.func, ast.Attribute):
            owner = self.class_of(value.func.value, mod)
            hits = self.method(owner, value.func.attr) if owner in self.classes else None
            kinds = {self._returned(r, owner) for r in hits or ()}
            return kinds.pop() if len(kinds) == 1 else None
        return None

    def _plain(self, key):
        """Whether calling a class builds an instance of it: no ``__new__``, metaclass or replacing decorator."""
        return all(not self.classes[c]["node"].keywords and "__new__" not in self.classes[c]["methods"]
                   and all(_name(d.func if isinstance(d, ast.Call) else d) == "dataclass"
                           for d in self.classes[c]["node"].decorator_list) for c in self.family(key))

    def _returned(self, rec, owner):
        """The class a factory's returns build, read from its body: an annotation may name a protocol."""
        fn, kinds = rec["node"], set()
        first = [a.arg for a in fn.args.args][:1]
        is_cls = "classmethod" in {_name(d) for d in fn.decorator_list} and first and first[0] not in _stores(fn)
        values = [n.value for n in ast.walk(fn) if isinstance(n, ast.Return)]
        for value in values:
            if isinstance(value, ast.Name):  # a local bound once, never a parameter
                sets = [n for n in ast.walk(fn) if value.id in _bind_of(n)]
                homes = [n.value for n in ast.walk(fn) if isinstance(n, ast.Assign) and n.targets[0] in sets]
                value = homes[0] if len(sets) == len(homes) == 1 and value.id not in _params(fn) else None
            func = value.func if isinstance(value, ast.Call) else None
            if is_cls and isinstance(func, ast.Name) and func.id == first[0]:
                kinds.add(owner if self._plain(owner) else None)
            else:
                kinds.add(None if self._calls(value, _bound(fn)) else self.built(value, rec["mod"]))
        return kinds.pop() if len(kinds) == 1 and not _inner(fn) else None

    def attr_classes(self, key, attr):
        """The package classes ``self.<attr>`` holds, ``None`` unless every assignment decides one."""
        if attr in self.open:
            return None
        found = set()
        for c in {c for k in (key, *self.heirs(key)) for c in self.family(k)}:
            if attr in self.classes[c]["methods"] or attr in _class_names(self.classes[c]["node"]):
                return None
            for value in self.classes[c]["attrs"].get(attr, ()):
                if isinstance(value, ast.Constant) and value.value is None:
                    continue
                kind = self.built(value, c[0])
                if kind is None:
                    return None
                found.add(kind)
        return found or None

    def is_self(self, expr, rec):
        """``self`` of the method ``rec`` is or is nested in, never rebound on the way."""
        return bool(isinstance(expr, ast.Name) and expr.id == "self" and rec["cls"]
                    and self.is_self_node((*rec["fns"], rec["node"])[0]))

    def is_self_node(self, fn):
        first = [a.arg for a in (*fn.args.posonlyargs, *fn.args.args)][:1]
        named = [a for a in ast.walk(fn) if isinstance(a, ast.arg) and a.arg == "self"]
        bound = not {_name(d) for d in fn.decorator_list} & {"staticmethod", "classmethod"}
        return bound and first == ["self"] and len(named) == 1 and "self" not in _stores(fn)

    def targets(self, call, rec):
        """The definitions a call reaches; ``None`` where the tree does not decide it."""
        f, mod = call.func, rec["mod"]
        if self.open & RETYPED or (isinstance(f, ast.Attribute) and self._module_wide(f.value, mod) and f.attr in self.rebound):
            return None
        if isinstance(f, ast.Name):
            if any(f.id in _bound(fn) for fn in (*rec["fns"], rec["node"], *_inner(rec["node"]))):
                return None
            got = self.lookup(mod, f.id)
            return self._defined(got)
        if not isinstance(f, ast.Attribute):
            return None
        if self.is_self(f.value, rec):
            return self.method(rec["cls"], f.attr)
        if (isinstance(f.value, ast.Attribute) and self.is_self(f.value.value, rec)):
            kinds = self.attr_classes(rec["cls"], f.value.attr)
            hits = [self.method(k, f.attr) for k in kinds or ()]
            return None if not hits or None in hits else [r for h in hits for r in h]
        if isinstance(f.value, ast.Name):
            if any(f.value.id in _bound(fn) for fn in (*rec["fns"], rec["node"], *_inner(rec["node"]))):
                return None
            got = self.lookup(mod, f.value.id)
            if got == (EXTERNAL,):
                return []
            if got and got[0] == "mod":
                return self._defined(self.lookup(got[1], f.attr))
            if got and got[0] == "var" and self._outside(got[2], got[1]):
                return []
        return None

    def _defined(self, got):
        if got == (EXTERNAL,):
            return []
        hits = self.defs.get((got[1], got[2])) if got and got[0] == "def" else None
        return hits if all(_plain_def(r["node"]) for r in hits or ()) else None

    def _outside(self, value, mod):
        """A module-level object an outside call builds from no package object (``logging.getLogger(__name__)``)."""
        return (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
                and isinstance(value.func.value, ast.Name) and self.lookup(mod, value.func.value.id) == (EXTERNAL,)
                and all((isinstance(a, ast.Constant) and self.root.name not in str(a.value)) or (isinstance(a, ast.Name) and a.id == "__name__")
                        for a in (*value.args, *(k.value for k in value.keywords))))


@functools.cache
def _inner(fn):
    return [n for n in ast.walk(fn) if n is not fn and isinstance(n, FUNCS)]


def _bind_of(node):
    """The names one syntax node binds, an import's and an argument's aside."""
    if isinstance(node, ast.Name):
        return {node.id} if isinstance(node.ctx, (ast.Store, ast.Del)) else set()
    if isinstance(node, ast.MatchMapping):
        return {node.rest} - {None}
    if isinstance(node, (*FUNCS, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
        return {node.name} - {None}
    return set()


@functools.cache
def _stores(fn):
    """The names a function's body binds, nested functions and their names included."""
    return {name for n in ast.walk(fn) if n is not fn for name in _bind_of(n)}


@functools.cache
def _class_names(cls):
    """The names a class body binds other than by a plain ``def``: a field, an alias, a decorated or conditional def."""
    out, todo = set(), [n for n in cls.body if not (isinstance(n, FUNCS) and _plain_def(n))]
    while todo:
        node = todo.pop()
        out |= _bind_of(node)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in node.names}
        if not isinstance(node, (*FUNCS, ast.ClassDef, ast.Lambda)):
            todo.extend(ast.iter_child_nodes(node))
    return out


def _plain_def(fn):
    return all(_name(d) in PLAIN_DECORATORS for d in fn.decorator_list)


def _binds(cls):
    """Every name a class can define for an heir or a base: its body's, and any attribute stored inside it."""
    return (_class_names(cls) | {n.name for n in cls.body if isinstance(n, FUNCS)}
            | {n.attr for n in ast.walk(cls) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)})


def _stored_into(unit):
    """The object of each store by name in ``unit``, ``None`` for the module's own names."""
    out = []
    for n in ast.walk(unit):
        if isinstance(n, ast.Attribute) and n.attr == "__dict__":
            out.append(n.value)
        elif isinstance(n, (ast.Name, ast.Attribute)) and _name(n) == "globals":
            out.append(None)
        elif isinstance(n, ast.Call) and (_name(n.func) in BY_NAME or (_name(n.func) == "type" and len(n.args) == 3)):
            out.extend(n.args[:1])
    return out


def _strings(nodes):
    """The strings and keyword names written anywhere in ``nodes``."""
    out = {n.value for top in nodes for n in ast.walk(top) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    return out | {n.arg for top in nodes for n in ast.walk(top) if isinstance(n, ast.keyword) and n.arg}


@functools.cache
def _bound(fn):
    """The names a function binds: its parameters (any lambda's too) and its body's stores."""
    return _params(fn) | _stores(fn)


@functools.cache
def _params(fn):
    return {n.arg for n in ast.walk(fn) if isinstance(n, ast.arg)}


def scan(root):
    tree = Tree(root)
    recs = tree.recs
    for rec in recs:
        rec.update(cut=[], calls=[], writes=False, step=False)
        for sub in ast.walk(rec["node"]):
            if isinstance(sub, ast.Attribute) and sub.attr in CUT_ATTRS and isinstance(sub.ctx, ast.Load):
                rec["cut"].append(sub.lineno)
            if isinstance(sub, ast.Call):
                n = _name(sub.func)
                if n in CUT_CALLS or (n in CUT_SELF_CALLS and isinstance(sub.func, ast.Attribute)
                                      and isinstance(sub.func.value, ast.Name) and sub.func.value.id == "self"):
                    rec["cut"].append(sub.lineno)
                if n in WRITE_PRIMS:
                    rec["writes"] = True
                if n in STEP_CALLS:
                    rec["step"] = True
                if n:
                    hits = tree.targets(sub, rec)
                    rec["calls"].extend(tree.by_name.get(n, ()) if hits is None else hits)
        rec["calls"] = {id(r) for r in rec["calls"]}
    # fixed point: a function reaches a write if it writes or calls one that does
    reach = {id(r) for r in recs if r["writes"]}
    # getters: a function that reads the cut and reaches no write hands it to its
    # caller (_commanded_power -> _command_frequency), through getters of getters too
    for found, seed in ((reach, None), (getters := set(), lambda: {id(r) for r in recs if id(r) not in reach and r["cut"]})):
        found |= seed() if seed else set()
        changed = True
        while changed:
            changed = False
            for r in recs:
                if id(r) not in reach and id(r) not in found and r["calls"] & found:
                    found.add(id(r))
                    changed = True
    out = []
    for r in recs:
        if not r["cut"] and r["calls"] & getters:
            r["cut"] = [r["line"]]
        if r["cut"] and id(r) in reach:
            out.append((r["file"], min(r["cut"]), r["name"], int(r["step"])))
    return sorted(out)


CLEAN = (
    "import logging\n"
    "_LOGGER = logging.getLogger(__name__)\n"
    "class Log:\n"
    "    @classmethod\n"
    "    def make(cls):\n"
    "        log = cls()\n"
    "        return log\n"
    "    def record(self, value):\n"
    "        self.last = value\n"
    "class Pump:\n"
    "    async def record(self, value):\n"
    "        await self.hass.services.async_call('number', 'set_value', {'value': value})\n"
    "class A:\n"
    "    def __init__(self):\n"
    "        self._log = Log()\n"
    "        self._pump = Pump()\n"
    "        self._kept = Log.make()\n"
    "    async def tick(self, now):\n"
    "        i = plan_step_index(self.plan, now)\n"
    "        await self.hass.services.async_call('number', 'set_value', {'value': self.plan.freq[i]})\n"
    "    def payload(self):\n"
    "        return dict(self._current_action)\n"
    # a learner whose helper only shares its name with Pump's write: joined by bare name it read as a seam
    "    def learn(self):\n"
    "        self._log.record(self._current_action['i'])\n"
    "        self._kept.record(self._current_action['i'])\n"
    "        _LOGGER.record(self._current_action['i'])\n"
)
# One planted seam per shape: a write that reads the solve's cut instead of the covering step.
PLANTS = {
    "direct": "    async def planted(self):\n        await self.hass.services.async_call('n', 's', self._current_action)\n",
    "getter": "    async def planted(self):\n        await self.hass.services.async_call('n', 's', self.payload())\n",
    "helper": "    async def planted(self):\n        await self._pump.record(self._current_action['i'])\n",
    "undecided": "    async def planted(self, thing):\n        await thing.record(self._current_action['i'])\n",
}

# One true stale write per way the tree binds an attribute, a method, a class or a name out of the resolver's sight.
# Each sits beside CLEAN and must be listed as `planted`: --shapes counts them, and the bare-name rule lists them all.
_HELD = "class B:\n    def __init__(self):\n        self._x = Log()\n"
_WRITE = "    async def planted(self):\n        await self._x.record(self._current_action['i'])\n"
_FIRE = ("def fire(v):\n    pass\nclass W:\n    async def fire(self, v):\n        await self.hass.async_call('n', 's', v)\n")
_CALL = "class B:\n    async def planted(self):\n        await fire(self._current_action)\n"
_SUB = "    async def go(self, v):\n        await self.hass.async_call('n', 's', v)\n"
_BASE = "class G:\n    def go(self, v):\n        pass\n    def planted(self):\n        self.go(self._current_action)\n"
SHAPES = {
    # the attribute is stored outside a method's plain self.x = C()
    "dataclass_field": "@dataclass\nclass B:\n    _x: Log\n    def off(self):\n        self._x = Log()\n" + _WRITE + "def make():\n    return B(Pump())\n",
    "class_attr": "class B:\n    _x = Pump()\n    def off(self):\n        self._x = Log()\n" + _WRITE,
    "class_attr_if": "class B:\n    if FAST:\n        _x = Pump()\n    def off(self):\n        self._x = Log()\n" + _WRITE,
    "attr_setattr": _HELD + _WRITE + "def w(b):\n    setattr(b, '_x', Pump())\n",
    "object_setattr": _HELD + "        object.__setattr__(self, '_x', Pump())\n" + _WRITE,
    "setattr_loop": _HELD + "        for name in ('_x', '_y'):\n            setattr(self, name, Pump())\n" + _WRITE,
    "setattr_named": "NAME = '_x'\n" + _HELD + _WRITE + "def w(b):\n    setattr(b, NAME, Pump())\n",
    "dict_item": _HELD + "        self.__dict__['_x'] = Pump()\n" + _WRITE,
    "setattr_caller": _HELD + _WRITE + "def w(b, name):\n    setattr(b, name, Pump())\ndef v(b):\n    w(b, '_x')\n",
    "dict_update": _HELD + "        self.__dict__.update(_x=Pump())\n" + _WRITE,
    "vars_update": _HELD + _WRITE + "def w(b):\n    vars(b).update({'_x': Pump()})\n",
    "dict_replaced": _HELD + "        self.__dict__ = other(self)\n" + _WRITE,
    "class_replaced": _HELD + "        self._x.__class__ = Pump\n" + _WRITE,
    "attr_foreign": _HELD + _WRITE + "def w(b):\n    b._x = Pump()\n",
    "attr_self_function": _HELD + _WRITE + "def w(self):\n    self._x = Pump()\n",
    "attr_augmented": _HELD + "        self._x |= Log()\n" + _WRITE,
    "attr_comprehension": _HELD + "        [0 for self._x in (Pump(),)]\n" + _WRITE,
    "attr_with": _HELD + "        with pump() as self._x:\n            pass\n" + _WRITE,
    # the class an assignment builds is not the one it names
    "class_parameter": "class B:\n    def __init__(self, Log):\n        self._x = Log()\n" + _WRITE,
    "class_new": "class L2(Log):\n    def __new__(cls):\n        return Pump()\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "class_decorated": "@swap\nclass L2(Log):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "class_metaclass": "class L2(Log, metaclass=Swap):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "protocol_factory": "class Proto(Protocol):\n    def record(self, v): ...\nclass F:\n    @classmethod\n    def make(cls) -> Proto:\n        return Pump()\nclass B:\n    def __init__(self):\n        self._x = F.make()\n" + _WRITE,
    "factory_annotation": "class F:\n    @classmethod\n    def make(cls) -> Log:\n        return pick()\nclass B:\n    def __init__(self):\n        self._x = F.make()\n" + _WRITE,
    # the method a class holds is not the def its body shows
    "class_alias": "class L2(Log):\n    record = Pump.record\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "method_if": "class L2(Log):\n    if FAST:\n        async def record(self, v):\n            await self.hass.async_call('n', 's', v)\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "method_property": "class L2:\n    @property\n    def record(self):\n        return Pump().record\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "method_patched": "class L2:\n    def record(self, v):\n        pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE + "L2.record = Pump.record\n",
    "heir_alias": _BASE + "Alias = G\nclass H(Alias):\n" + _SUB,
    "heir_call": _BASE + "class H(mixed(G)):\n" + _SUB,
    "heir_nested": _BASE + "def make():\n    class H(G):\n" + _SUB.replace("    async", "        async").replace("        await", "            await") + "    return H()\n",
    "heir_type": _BASE + "class W:\n" + _SUB + "H = type('H', (G,), {'go': W.go})\n",
    "class_twice": "class G:\n" + _SUB + "    def planted(self):\n        self.go(self._current_action)\nclass G:\n    def go(self, v):\n        pass\n",
    # a plain name, a module or an outside object is rebound
    "match_capture": "import logging\nclass B:\n    async def planted(self, t):\n        match t:\n            case logging:\n                await logging.record(self._current_action['i'])\n",
    "match_star": "import logging\nclass B:\n    async def planted(self, t):\n        match t:\n            case [*logging]:\n                await logging.record(self._current_action['i'])\n",
    "match_rest": "import logging\nclass B:\n    async def planted(self, t):\n        match t:\n            case {**logging}:\n                await logging.record(self._current_action['i'])\n",
    "match_module": "import logging\nmatch pick():\n    case logging:\n        pass\nclass B:\n    async def planted(self):\n        await logging.record(self._current_action['i'])\n",
    "except_module": "import logging\ntry:\n    pass\nexcept Exception as logging:\n    pass\nclass B:\n    async def planted(self):\n        await logging.record(self._current_action['i'])\n",
    "global_rebind": _FIRE + "def swap(w):\n    global fire\n    fire = w.fire\n" + _CALL,
    "globals_item": _FIRE + "def swap(w):\n    globals()['fire'] = w.fire\n" + _CALL,
    "star_import": _FIRE + "from outside import *\n" + _CALL,
    "function_decorated": _FIRE.replace("def fire(v)", "@swap\ndef fire(v)", 1) + _CALL,
    "outside_patched": "import logging\nlogging.record = Pump().record\nclass B:\n    async def planted(self):\n        await logging.record(self._current_action['i'])\n",
    "outside_object": "import importlib\npump = importlib.import_module('{PKG}.pump')\nclass B:\n    async def planted(self):\n        await pump.record(self._current_action['i'])\n",
    "package_import": "import {PKG}.m as pump\nclass B:\n    async def planted(self):\n        await pump.record(self._current_action['i'])\n",
    "package_from": "from custom_components import {PKG} as pump\nclass B:\n    async def planted(self):\n        await pump.record(self._current_action['i'])\n",
    "factory_parameter": "class F:\n    @classmethod\n    def make(cls, x=Pump()):\n        if FAST:\n            x = Log()\n        return x\nclass B:\n    def __init__(self):\n        self._x = F.make()\n" + _WRITE,
    "factory_shadowed": "class F:\n    @classmethod\n    def make(cls, Log=Pump):\n        return Log()\nclass B:\n    def __init__(self):\n        self._x = F.make()\n" + _WRITE,
    "static_self": "class B:\n    def record(self, v):\n        pass\n    @staticmethod\n    async def planted(self):\n        await self.record(self._current_action['i'])\n",
    "dotted_patched": _FIRE + "from . import m\ndef swap(w):\n    m.W.fire = w\n    m.fire = w.fire\n" + _CALL,
}


def fixture(planted=""):
    """A clean fixture package (--null), or it with planted source; ``{PKG}`` names the package itself."""
    d = tempfile.mkdtemp(prefix="stale_step_")
    (pathlib.Path(d) / "m.py").write_text(CLEAN + planted.replace("{PKG}", pathlib.Path(d).name))
    return d


def shapes():
    """How many of SHAPES are listed; each one lost is printed by name."""
    lost = [name for name, text in SHAPES.items() if "planted" not in {row[2] for row in scan(fixture(text))}]
    for name in lost:
        print(f"LOST {name}")
    print(f"shapes={len(SHAPES) - len(lost)}")
    return 1 if lost else 0


if __name__ == "__main__":
    if "--controls" in sys.argv:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-stale-step-actuation"]))
    if "--shapes" in sys.argv:
        sys.exit(shapes())
    if "--null" in sys.argv or "--perturb" in sys.argv:
        root = fixture(PLANTS[sys.argv[sys.argv.index("--perturb") + 1]] if "--perturb" in sys.argv else "")
    else:
        root = sys.argv[1] if len(sys.argv) > 1 else "custom_components/heatpump_optimizer"
    rows = scan(root)
    for f, ln, n, st in rows:
        print(f"{f}:{ln}\t{n}\tstep_keyed={st}")
    print(f"seams={len(rows)}")
