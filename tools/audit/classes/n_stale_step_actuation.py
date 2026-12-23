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
function of that bare name, so it can only over-report. Calls made through a callback handed
over as a value are not followed.

Usage:  python3 n_stale_step_actuation.py [ROOT]   (default custom_components/heatpump_optimizer)
        python3 n_stale_step_actuation.py --null | --perturb direct|getter|helper|undecided | --controls
"""
import ast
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
EXTERNAL = "external"  # a module, class or object the tree shows comes from outside the package


class Tree:
    """The package's definitions, and what a call names where the tree decides it.

    ``targets(call, ctx)`` is the set of functions a call can reach. ``None`` where the tree
    does not decide it: the caller then joins by bare name, which can only over-report.
    """

    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.mods, self.defs, self.recs, self.classes = {}, {}, [], {}
        self.names, self.by_name, self.foreign = {}, {}, set()
        for name in ("method", "attr_classes", "is_self_node"):
            setattr(self, name, functools.cache(getattr(self, name)))
        for path in sorted(self.root.rglob("*.py")):
            parts = path.relative_to(self.root).with_suffix("").parts
            mod = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
            self.mods[mod] = (path, ast.parse(path.read_text(), filename=str(path)), parts[-1] == "__init__")
        for mod, (path, tree, _pkg) in self.mods.items():
            self._index(mod, path, tree)
        for mod in self.mods:
            self._bind(mod)
        self.subs = {}
        for key in self.classes:
            for base in self._bases(key)[0]:
                self.subs.setdefault(base, set()).add(key)

    def _index(self, mod, path, tree):
        def visit(node, cls, fns):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, ast.ClassDef):
                    key = (mod, child.name)
                    at_top = node is tree
                    if at_top:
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
                    out.setdefault(a.asname or a.name.split(".")[0], set()).add((EXTERNAL,))
            elif isinstance(node, ast.ImportFrom):
                base = self._source(mod, is_pkg, node)
                for a in node.names:
                    sub = None if base is None else f"{base}.{a.name}".lstrip(".")
                    bound = (EXTERNAL,) if base is None else ("mod", sub) if sub in self.mods else ("name", base, a.name)
                    out.setdefault(a.asname or a.name, set()).add(bound)
            elif isinstance(node, ast.Attribute) and isinstance(node.ctx, (ast.Store, ast.Del)):
                if not (isinstance(node.value, ast.Name) and node.value.id == "self"):
                    self.foreign.add(node.attr)  # set from outside its class: its type is open
        for node in tree.body:
            if isinstance(node, (*FUNCS, ast.ClassDef)):
                out.setdefault(node.name, set()).add(("class" if isinstance(node, ast.ClassDef) else "def", mod, node.name))
            else:
                for sub in ast.walk(node):
                    if isinstance(sub, (*FUNCS, ast.ClassDef)):  # defined under an if or a try
                        out.setdefault(sub.name, set()).add(("var", mod, None))
                    if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                        value = node.value if isinstance(node, (ast.Assign, ast.AnnAssign)) else None
                        out.setdefault(sub.id, set()).add(("var", mod, value))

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
        if len(bound) != 1 or depth > 8:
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
        elif isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
            home = self.lookup(mod, expr.value.id)
            got = self.lookup(home[1], expr.attr) if home and home[0] == "mod" else None
        if got and got[0] == "class":
            return (got[1], got[2])
        return None

    def _bases(self, key):
        """(package bases of a class, whether every base is one of them)."""
        named = [self.class_of(b, key[0]) for b in self.classes[key]["node"].bases]
        return [n for n in named if n in self.classes], all(n in self.classes for n in named)

    def family(self, key, seen=None):
        """A class and its package bases."""
        seen = [] if seen is None else seen
        if key not in seen:
            seen.append(key)
            for base in self._bases(key)[0]:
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
        if name in self.foreign or any(name in self._attrs(c) for c in lines):
            return None  # an instance attribute may shadow the method
        hits = [r for c in lines for r in self.classes[c]["methods"].get(name, ())]
        own = any(name in self.classes[c]["methods"] for c in self.family(key))
        return hits if own else None

    def _attrs(self, key):
        """attribute -> the values ``self.<attribute>`` is assigned in the class's own body."""
        rec = self.classes[key]
        if not rec["attrs"] and "scanned" not in rec:
            rec["scanned"] = True
            for node in ast.walk(rec["node"]):
                if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                    for t in node.targets if isinstance(node, ast.Assign) else [node.target]:
                        for sub in ast.walk(t):
                            if (isinstance(sub, ast.Attribute) and isinstance(sub.ctx, ast.Store)
                                    and isinstance(sub.value, ast.Name) and sub.value.id == "self"):
                                rec["attrs"].setdefault(sub.attr, []).append(node.value if sub is t else None)
                elif isinstance(node, (ast.For, ast.AsyncFor, ast.withitem, ast.NamedExpr)):
                    for sub in ast.walk(node.target if not isinstance(node, ast.withitem) else (node.optional_vars or ast.Pass())):
                        if isinstance(sub, ast.Attribute) and isinstance(sub.ctx, ast.Store):
                            rec["attrs"].setdefault(sub.attr, []).append(None)
        return rec["attrs"]

    def built(self, value, mod):
        """The package class ``value`` builds: ``C(...)``, or a call whose definition is annotated ``-> C``."""
        if not isinstance(value, ast.Call):
            return None
        cls = self.class_of(value.func, mod)
        if cls in self.classes:
            return cls
        if isinstance(value.func, ast.Attribute):  # C.from_dict(...) -> C
            owner = self.class_of(value.func.value, mod)
            hits = self.method(owner, value.func.attr) if owner in self.classes else None
            kinds = {self.class_of(r["node"].returns, r["mod"]) if r["node"].returns else None for r in hits or ()}
            if len(kinds) == 1:
                kind = kinds.pop()
                return kind if kind in self.classes else None
        return None

    def attr_classes(self, key, attr):
        """The package classes ``self.<attr>`` holds, ``None`` unless every assignment decides one."""
        if attr in self.foreign:
            return None
        found = set()
        for c in {c for k in (key, *self.heirs(key)) for c in self.family(k)}:
            if attr in self.classes[c]["methods"]:
                return None
            for value in self._attrs(c).get(attr, ()):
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
        return first == ["self"] and len(named) == 1 and "self" not in _stores(fn)

    def targets(self, call, rec):
        """The definitions a call reaches; ``None`` where the tree does not decide it."""
        f, mod = call.func, rec["mod"]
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
        return self.defs.get((got[1], got[2])) if got and got[0] == "def" else None

    def _outside(self, value, mod):
        """A module-level object an outside call builds from no package object (``logging.getLogger(__name__)``)."""
        return (isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute)
                and isinstance(value.func.value, ast.Name) and self.lookup(mod, value.func.value.id) == (EXTERNAL,)
                and all(isinstance(a, ast.Constant) or (isinstance(a, ast.Name) and a.id == "__name__")
                        for a in (*value.args, *(k.value for k in value.keywords))))


@functools.cache
def _inner(fn):
    return [n for n in ast.walk(fn) if n is not fn and isinstance(n, FUNCS)]


@functools.cache
def _stores(fn):
    """The names a function's body binds, nested functions and their names included."""
    out = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del))}
    out |= {n.name for n in ast.walk(fn) if n is not fn and isinstance(n, (*FUNCS, ast.ClassDef))}
    return out | {n.name for n in ast.walk(fn) if isinstance(n, ast.ExceptHandler) and n.name}


@functools.cache
def _bound(fn):
    """The names a function binds: its parameters (any lambda's too) and its body's stores."""
    args = [n for n in ast.walk(fn) if isinstance(n, ast.arg)]
    return {a.arg for a in args} | _stores(fn)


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
    "class Log:\n"
    "    def record(self, value):\n"
    "        self.last = value\n"
    "class Pump:\n"
    "    async def record(self, value):\n"
    "        await self.hass.services.async_call('number', 'set_value', {'value': value})\n"
    "class A:\n"
    "    def __init__(self):\n"
    "        self._log = Log()\n"
    "        self._pump = Pump()\n"
    "    async def tick(self, now):\n"
    "        i = plan_step_index(self.plan, now)\n"
    "        await self.hass.services.async_call('number', 'set_value', {'value': self.plan.freq[i]})\n"
    "    def payload(self):\n"
    "        return dict(self._current_action)\n"
    # a learner whose helper only shares its name with Pump's write: joined by bare name it read as a seam
    "    def learn(self):\n"
    "        self._log.record(self._current_action['i'])\n"
)
# One planted seam per shape: a write that reads the solve's cut instead of the covering step.
PLANTS = {
    "direct": "    async def planted(self):\n        await self.hass.services.async_call('n', 's', self._current_action)\n",
    "getter": "    async def planted(self):\n        await self.hass.services.async_call('n', 's', self.payload())\n",
    "helper": "    async def planted(self):\n        await self._pump.record(self._current_action['i'])\n",
    "undecided": "    async def planted(self, thing):\n        await thing.record(self._current_action['i'])\n",
}


def fixture(shape=None):
    """A clean fixture package (--null), or it with one planted seam (--perturb SHAPE)."""
    d = tempfile.mkdtemp(prefix="stale-step-")
    (pathlib.Path(d) / "m.py").write_text(CLEAN + PLANTS.get(shape, ""))
    return d


if __name__ == "__main__":
    if "--controls" in sys.argv:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-stale-step-actuation"]))
    if "--null" in sys.argv or "--perturb" in sys.argv:
        root = fixture(sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None)
    else:
        root = sys.argv[1] if len(sys.argv) > 1 else "custom_components/heatpump_optimizer"
    rows = scan(root)
    for f, ln, n, st in rows:
        print(f"{f}:{ln}\t{n}\tstep_keyed={st}")
    print(f"seams={len(rows)}")
