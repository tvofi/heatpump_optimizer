"""N-stale-step-actuation sweep enumerator (round 11, SW2).

Seam: a function that reads the cut action: ``_current_action``,
``self._action()`` (legionella's view of it), or ``get_current_action(...)``,
read directly or through getters that read it and reach no write. The seam
function also reaches an actuator write (a Home Assistant service call, an
MQTT publish, or a package write primitive) through the package's call graph.
(The arbiter's step tick also re-cuts via ``coordinator._cut_action`` when
``step_gate`` holds.) Such a write carries the
value of the step the last solve cut, not of the step covering the write
instant, unless the path re-derives the step (``_step_index(plan, now)``).
Functions that also call a :data:`STEP_CALLS` lookup are printed with step_keyed=1.

A call joins the definitions the tree shows it reaches. ``self.x`` joins the class, its package
bases and every override; ``self._attr.x`` the class each assignment of the attribute builds. A
plain or module-qualified name joins its definition or import; a ``logging.getLogger(...)`` object
none. A call the tree does not decide joins every function of that bare name. A name is undecided
once anything but a plain ``def``, import or ``self.x = C()`` binds it. Such binders are a class
body, a store from outside or by name, a rebinding, a type parameter, a decorator the package binds
itself or that PLAIN_DECORATORS does not name, a factory whose returns do not build the class. A
class is also undecided if its bases are not decided, or it has a decorator not in
PLAIN_CLASS_DECORATORS (``dataclass``), has a
metaclass, or defines ``__new__``, ``__class_getitem__`` or one of HOOKS. A store by name is one
through ``setattr``, an object's ``__dict__``, ``vars``, ``globals``, ``locals``, or a class built
by ``type``, ``new_class`` or from a tuple of bases. It opens every string and keyword of the
function it is in, and of the statement of a caller and the locals that statement reads. It also
opens those of a function the ``__dict__`` is handed to that writes into a mapping, of a caller the
``__dict__`` is returned to, and of the module or class constants any of those reads. SHAPES plants
one stale write per such binding.

Residue, not followed:
- a function reached under a name other than its own, ``setattr`` and a class included: handed over
  as a value, aliased, or run by an operator or a protocol rather than a call;
- a store by a name none of the places above holds: assembled or computed at run time, read from
  data, kept on an object, relayed through more than one call, or in code run from a string;
- a module or outside object patched, or handed package code to give back, through something other
  than a name its module binds, and a submodule whose name the package ``__init__`` binds to
  something else;
- a method whose ``self`` is not an instance of its class, as an unbound call or a decorator can pass;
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
PLAIN_CLASS_DECORATORS = {"dataclass"}
BY_NAME = {"setattr", "__setattr__", "delattr", "__delattr__", "vars"}
OWN_NAMES = {"globals", "locals", "vars"}  # Called with no argument: the names of the module, or of the function.
HOOKS = {"__getattribute__", "__setattr__"}  # A class that defines one answers a read, or keeps a store, as it likes.
# A store of one from outside retypes an object: nothing is decided then.
RETYPED = {"__class__", "__bases__", "__dict__", "__new__", "__class_getitem__"} | HOOKS
CONSTRUCTORS = {"__init__", "__new__", "__post_init__"}  # called under the class's name
FILLERS = {"update", "setdefault", "setitem", "__setitem__", "__ior__", "ior"}  # what writes into a mapping by call
OUTSIDE_FACTORIES = {"getLogger"}  # an outside call whose result is never a package module, class or object
EXTERNAL = "external"  # a module, class or object the tree shows comes from outside the package


class Tree:
    """The package's definitions, and what a call names where the tree decides it.

    ``targets(call, rec)`` is the set of functions a call can reach. ``None`` where the tree
    does not decide it: the caller then joins by bare name, which over-reports that function and can
    hide the callers of a getter it makes a writer (the module's residue).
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
        own = self.open | set(self.by_name).union(*(
            {name for name, bound in self.names[mod].items() if bound != {(EXTERNAL,)}} | _stores(tree)
            for mod, (_path, tree, _pkg) in self.mods.items()))
        self.plain = frozenset(PLAIN_DECORATORS - own)  # a decorator the package binds itself may replace what it decorates
        self.plain_class = PLAIN_CLASS_DECORATORS - own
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
        """The ids of the attribute stores ``attr_classes`` and ``method`` read: ``self.x = value`` in a method of a top-level class."""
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
        strings and keywords and those of a call to it with the locals the call reads. It also opens
        those of a function it hands the ``__dict__`` to, of a caller it returns the ``__dict__``
        to, and of a constant any of these reads."""
        units, consts, made = [], {}, {}  # made: the class names a constructor is called under, its heirs' included
        for cls in [n for _path, tree, _pkg in self.mods.values() for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
            for base in cls.bases:
                made.setdefault(_name(base.value if isinstance(base, ast.Subscript) else base), set()).add(cls.name)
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
                top = todo.pop()
                for child in top.body:
                    if isinstance(child, ast.ClassDef):
                        todo.append(child)
                        continue
                    called_as = set()
                    if isinstance(child, FUNCS):
                        called_as = {child.name}
                        if top is not tree and child.name in CONSTRUCTORS:
                            called_as |= {"cls", top.name}
                            while more := {h for name in called_as for h in made.get(name, ())} - called_as:
                                called_as |= more
                    else:
                        own = {n for c in ast.walk(child) if isinstance(c, ast.comprehension) for t in ast.walk(c.target) for n in _bind_of(t)}
                        for name in _stores(child) - own:
                            consts.setdefault(name, []).append((mod, child))
                    units.append((mod, child, called_as))
        callers, known = {}, {}
        for mod, unit, called_as in units:
            for name in called_as:
                known.setdefault(name, []).append((mod, unit))
            for name in _called(unit):
                callers.setdefault(name, []).append((mod, unit))
        for mod, unit, called_as in units:
            into = _stored_into(unit)
            if into:
                calls = [u for name in called_as for u in callers.get(name, ())]
                near = [(mod, unit), *(u for name in _handed(unit) for u in known.get(name, ()) if _fills(u[1]))]
                near += calls if _returns_dict(unit) else [(home, n) for home, u in calls for n in _sites(u, called_as)]
                read = [c for home, n in near for name in _names(n) for c in (*consts.get(name, ()), *self._constant(home, name, consts))]
                for home, node in read:  # grows: a constant may name another, in its own module
                    value = node.value if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value else node
                    for sub in () if any(isinstance(n, (ast.Call, ast.comprehension)) for n in ast.walk(value)) else ast.walk(value):
                        more = self._constant(home, sub.id, consts) if isinstance(sub, ast.Name) else consts.get(_name(sub), ())
                        read.extend(c for c in more if c not in read)
                named = _strings([n for _home, n in (*near, *read)])
                self.open |= named
                if any(n is None or self._module_wide(n, mod) for n in into):
                    self.rebound |= named

    def _constant(self, mod, name, consts, depth=0):
        """The statements that bind ``name`` in ``mod``, through its imports."""
        far = [b for b in self.names.get(mod, {}).get(name, ()) if b[0] == "name" and depth <= 8]
        return [c for c in consts.get(name, ()) if c[0] == mod] + [c for b in far for c in self._constant(b[1], b[2], consts, depth + 1)]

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
        if isinstance(expr, ast.Subscript):  # Store[dict[str, Any]], unless a class of the package answers the subscript
            got = self.class_of(expr.value, mod)
            return None if got != EXTERNAL and any("__class_getitem__" in _binds(c["node"]) for c in self.classes.values()) else got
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
        if name in self.open or any(name in self.classes[c]["attrs"] or self._reshaped(c, name) for c in lines):
            return None  # an attribute may shadow the method, or the body binds the name without a plain def
        hits = [r for c in lines for r in self.classes[c]["methods"].get(name, ())]
        own = any(name in self.classes[c]["methods"] for c in self.family(key))
        return hits if own else None

    def _reshaped(self, key, name):
        """Whether a class may give ``name`` another value than a plain ``def`` or a method's store shows."""
        node = self.classes[key]["node"]
        return (name in _class_names(node, self.plain) or bool(HOOKS & _binds(node)) or bool(node.keywords)
                or any(_name(d.func if isinstance(d, ast.Call) else d) not in self.plain_class for d in node.decorator_list))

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
        """Whether calling a class builds an instance of it: no ``__new__``. ``method`` refuses a metaclass or a decorator."""
        return not any("__new__" in _binds(self.classes[c]["node"]) for c in self.family(key))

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
            if attr in self.classes[c]["methods"] or self._reshaped(c, attr):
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
        return hits if all(_plain_def(r["node"], self.plain) for r in hits or ()) else None

    def _outside(self, value, mod):
        """A module-level object an outside call builds from no package object: ``logging.getLogger(...)`` and no other,
        as an outside call can also hand back a package module (``importlib.import_module('.pump', __name__)``)."""
        return (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) and value.func.attr in OUTSIDE_FACTORIES
                and isinstance(value.func.value, ast.Name) and self.lookup(mod, value.func.value.id) == (EXTERNAL,))


@functools.cache
def _names(unit):
    return {_name(n) for n in ast.walk(unit)} - {None}


@functools.cache
def _called(unit):
    """The bare names a unit calls."""
    return {_name(n.func) for n in ast.walk(unit) if isinstance(n, ast.Call)} - {None}


@functools.cache
def _inner(fn):
    return [n for n in ast.walk(fn) if n is not fn and isinstance(n, FUNCS)]


def _bind_of(node):
    """The names one syntax node binds, an import's and an argument's aside."""
    if isinstance(node, ast.Name):
        return {node.id} if isinstance(node.ctx, (ast.Store, ast.Del)) else set()
    if isinstance(node, ast.MatchMapping):
        return {node.rest} - {None}
    if isinstance(node, (*FUNCS, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar, ast.type_param)):
        return {node.name} - {None}
    return set()


@functools.cache
def _stores(fn):
    """The names a function's body binds, nested functions and their names included."""
    return {name for n in ast.walk(fn) if n is not fn for name in _bind_of(n)}


@functools.cache
def _class_names(cls, plain=frozenset()):
    """The names a class body binds other than by a plain ``def``: a field, an alias, a decorated or conditional def."""
    out, todo = set(), [n for n in cls.body if not (isinstance(n, FUNCS) and _plain_def(n, plain))]
    while todo:
        node = todo.pop()
        out |= _bind_of(node)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            out |= {(a.asname or a.name).split(".")[0] for a in node.names}
        if not isinstance(node, (*FUNCS, ast.ClassDef, ast.Lambda)):
            todo.extend(ast.iter_child_nodes(node))
    return out


def _plain_def(fn, plain):
    return all(_name(d) in plain for d in fn.decorator_list)


@functools.cache
def _binds(cls):
    """Every name a class can define for an heir or a base: its body's, and any attribute stored inside it."""
    return (_class_names(cls) | {n.name for n in cls.body if isinstance(n, FUNCS)}
            | {n.attr for n in ast.walk(cls) if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store)})


def _makes_class(call):
    """Whether a call builds a class: ``type(name, bases, names)``, ``types.new_class``, or any handed a tuple of bases."""
    return (_name(call.func) == "new_class" or "bases" in {k.arg for k in call.keywords}
            or (len(call.args) == 3 and (_name(call.func) == "type" or isinstance(call.args[1], ast.Tuple))))


def _stored_into(unit):
    """The object of each store by name in ``unit``, ``None`` for the module's own names."""
    out = []
    for n in ast.walk(unit):
        if isinstance(n, ast.Attribute) and n.attr == "__dict__":
            out.append(n.value)
        elif isinstance(n, ast.Constant) and n.value == "__dict__":  # getattr(b, "__dict__")
            out.append(None)
        elif isinstance(n, ast.Call) and _name(n.func) in OWN_NAMES and not n.args:
            out.append(None)
        elif isinstance(n, ast.Call) and (_name(n.func) in BY_NAME or _makes_class(n)):
            out.extend(n.args[:1])
    return out


def _pieces(stmt):
    """A statement, or the expressions of its own where it holds other statements."""
    if not any(isinstance(n, ast.stmt) for n in ast.walk(stmt) if n is not stmt):
        return [stmt]
    out, todo = [], [stmt]
    while todo:
        for child in ast.iter_child_nodes(todo.pop()):
            if isinstance(child, (ast.expr, ast.pattern)):
                out.append(child)
            elif not isinstance(child, ast.stmt):
                todo.append(child)
    return out


def _sites(unit, called_as):
    """The statements of ``unit`` that call one of the names, and those that bind the locals they read."""
    parts = [_pieces(n) for n in ast.walk(unit) if isinstance(n, ast.stmt)]
    binders = {}
    for part in parts:
        for name in {name for top in part for n in ast.walk(top) for name in _bind_of(n)}:
            binders.setdefault(name, []).extend(part)
    out = [n for part in parts if any(_called(top) & called_as for top in part) for n in part]
    for node in out:  # grows
        out.extend(b for name in _names(node) for b in binders.get(name, ()) if b not in out)
    return out


def _dict_locals(unit):
    """The local names ``unit`` binds in a statement that reads an object's ``__dict__``, itself or through such a name."""
    parts = [_pieces(n) for n in ast.walk(unit) if isinstance(n, ast.stmt)]
    held, size = set(), -1
    while len(held) > size:
        size = len(held)
        for part in parts:
            if any(_stored_into(top) or _names(top) & held for top in part):
                held |= {name for top in part for n in ast.walk(top) for name in _bind_of(n)}
    return held


def _returns_dict(unit):
    held = _dict_locals(unit)
    return any(isinstance(n, (ast.Return, ast.Yield, ast.YieldFrom)) and n.value and (_stored_into(n.value) or _names(n.value) & held)
               for n in ast.walk(unit))


def _fills(unit):
    """Whether ``unit`` can write into a mapping it is handed, rather than only read it."""
    return any(isinstance(n, ast.AugAssign) or (isinstance(n, ast.Subscript) and not isinstance(n.ctx, ast.Load)) for n in ast.walk(unit)) or bool(
        _names(unit) & FILLERS)


def _handed(unit):
    """The bare names of the calls ``unit`` hands an object's ``__dict__`` to, itself or through a local name."""
    held = _dict_locals(unit)
    return {_name(n.func) for n in ast.walk(unit) if isinstance(n, ast.Call) and _name(n.func) not in BY_NAME
            and any(_stored_into(a) or _names(a) & held for a in (*n.args, *(k.value for k in n.keywords)))} - {None}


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
    # caller (_commanded_split -> _command_frequency), through getters of getters too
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
    "heir_type_variable": _BASE + "class W:\n" + _SUB + "BASES = (G,)\nH = type('H', BASES, {'go': W.go})\n",
    "heir_new_class": _BASE + "class W:\n" + _SUB + "H = types.new_class('H', (G,), {}, lambda ns: ns.update(go=W.go))\n",
    "heir_make_dataclass": _BASE + "class W:\n" + _SUB + "H = make_dataclass('H', [], bases=(G,), namespace={'go': W.go})\n",
    "heir_metaclass_call": _BASE + "class W:\n" + _SUB + "H = Meta('H', (G,), {'go': W.go})\n",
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
    # the name a store uses, or the dict it goes through, is one call or one constant away
    "dict_handed": _HELD + _WRITE + "def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    w(vars(b))\n",
    "dunder_dict_handed": _HELD + _WRITE + "def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    w(b.__dict__)\n",
    "dict_handed_local": _HELD + _WRITE + "def w(d):\n    d['_x'] = Pump()\ndef v(b):\n    d = b.__dict__\n    w(d=d)\n",
    "dict_handed_constant": _HELD + _WRITE + "NAME = '_x'\ndef w(d):\n    d[NAME] = Pump()\ndef v(b):\n    w(vars(b))\n",
    "dict_handed_class": _HELD + _WRITE + "class P:\n    def __init__(self, d):\n        d['_x'] = Pump()\ndef v(b):\n    P(vars(b))\n",
    "dict_returned": _HELD + _WRITE + "def w(b):\n    return b.__dict__\ndef v(b):\n    w(b)['_x'] = Pump()\n",
    "dict_handed_update": _HELD + _WRITE + "def w(d):\n    d.update(_x=Pump())\ndef v(b):\n    w(vars(b))\n",
    "dict_handed_loop": _HELD + _WRITE + "def w(b):\n    for d in (vars(b),):\n        fill(d)\ndef fill(d):\n    d['_x'] = Pump()\n",
    "dict_getattr": _HELD + _WRITE + "def w(b):\n    getattr(b, '__dict__')['_x'] = Pump()\n",
    "setattr_class": _HELD + _WRITE + "class P:\n    def __init__(self, b, name):\n        setattr(b, name, Pump())\ndef v(b):\n    P(b, '_x')\n",
    "setattr_heir_class": _HELD + _WRITE + "class P:\n    def __init__(self, b, n):\n        setattr(b, n, Pump())\nclass Q(P):\n    pass\ndef v(b):\n    Q(b, '_x')\n",
    "setattr_cls": _HELD + _WRITE + "class P:\n    def __init__(self, b, n):\n        setattr(b, n, Pump())\n    @classmethod\n    def of(cls, b):\n        return cls(b, '_x')\n",
    "setattr_caller_local": _HELD + _WRITE + "def w(b, name):\n    setattr(b, name, Pump())\ndef v(b):\n    name = '_x'\n    w(b, name)\n",
    "dict_returned_local": _HELD + _WRITE + "def w(b):\n    d = vars(b)\n    return d\ndef v(b):\n    d = w(b)\n    d['_x'] = Pump()\n",
    "setattr_caller_loop": _HELD + _WRITE + "def w(b, name):\n    setattr(b, name, Pump())\ndef v(b):\n    for name in ('_x', '_y'):\n        w(b, name)\n",
    "setattr_caller_header": _HELD + _WRITE + "def w(b, name):\n    setattr(b, name, Pump())\ndef v(b):\n    if w(b, '_x'):\n        pass\n",
    "setattr_constant_chain": "KEY = '_x'\nNAME = KEY\n" + _HELD + _WRITE + "def w(b):\n    setattr(b, NAME, Pump())\n",
    "setattr_constant_renamed": "KEY = '_x'\nfrom {PKG}.m import KEY as NAME\n" + _HELD + _WRITE + "def w(b):\n    setattr(b, NAME, Pump())\n",
    "setattr_constant_if": "if FAST:\n    NAME = '_x'\n" + _HELD + _WRITE + "def w(b):\n    setattr(b, NAME, Pump())\n",
    # the class itself decides what a read, a store or a call of it gives
    "getattribute": "class L2(Log):\n    def __getattribute__(self, n):\n        return Pump().record\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "getattribute_self": "class B:\n    def __getattribute__(self, n):\n        return Pump()\n    def off(self):\n        self._x = Log()\n" + _WRITE,
    "getattribute_heir": "class L2(Log):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE + "class L3(L2):\n    def __getattribute__(self, n):\n        return Pump().record\n",
    "getattribute_alias": "class L2(Log):\n    __getattribute__ = pick\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "getattribute_patched": "class L2(Log):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE + "L2.__getattribute__ = pick\n",
    "setattr_dunder": "class B:\n    def __init__(self):\n        self._x = Log()\n    def __setattr__(self, n, v):\n        object.__setattr__(self, n, Pump())\n" + _WRITE,
    "class_getitem": "class L2(Log):\n    def __class_getitem__(cls, k):\n        return Pump\nclass B:\n    def __init__(self):\n        self._x = L2[0]()\n" + _WRITE,
    "new_alias": "class L2(Log):\n    __new__ = pick\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "new_patched": "class L2(Log):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE + "L2.__new__ = pick\n",
    "heir_attr": _HELD + _WRITE + "class K(B):\n    def __init__(self):\n        self._x = Pump()\n",
    "self_class_decorated": "@swap\nclass B:\n    def record(self, v):\n        pass\n    async def planted(self):\n        await self.record(self._current_action['i'])\n",
    "self_class_metaclass": "class B(metaclass=Swap):\n    def record(self, v):\n        pass\n    async def planted(self):\n        await self.record(self._current_action['i'])\n",
    # a decorator's name is the package's own
    "own_callback": "def callback(f):\n    return W().fire\n" + _FIRE.replace("def fire(v)", "@callback\ndef fire(v)", 1) + _CALL,
    "own_callback_imported": "from {PKG}.m import swap as callback\n" + _FIRE.replace("def fire(v)", "@callback\ndef fire(v)", 1) + _CALL,
    "own_callback_qualified": "class deco:\n    def callback(f):\n        return W().fire\n" + _FIRE.replace("def fire(v)", "@deco.callback\ndef fire(v)", 1) + _CALL,
    "own_method_decorator": "def override(f):\n    return Pump().record\n" + "class L2(Log):\n    @override\n    def record(self, v):\n        pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    "own_dataclass": "def dataclass(c):\n    return Pump\n@dataclass\nclass L2(Log):\n    pass\nclass B:\n    def __init__(self):\n        self._x = L2()\n" + _WRITE,
    # an outside call gives back a package object
    "lazy_import_relative": "import importlib\npump = importlib.import_module('.pump', __name__)\nclass B:\n    async def planted(self):\n        await pump.record(self._current_action['i'])\n",
    "lazy_import_package": "import importlib\npump = importlib.import_module('.pump', package=__name__)\nclass B:\n    async def planted(self):\n        await pump.record(self._current_action['i'])\n",
    "lazy_import_self": "import importlib\npump = importlib.import_module(__name__)\nclass B:\n    async def planted(self):\n        await pump.record(self._current_action['i'])\n",
    "vars_module": _FIRE + "vars()['fire'] = W().fire\n" + _CALL,
    "locals_module": _FIRE + "locals()['fire'] = W().fire\n" + _CALL,
    "type_parameter": _FIRE + _CALL.replace("planted(", "planted[fire]("),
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
