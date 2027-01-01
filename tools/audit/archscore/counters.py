"""The counters: what keeps a score metric from being raised without improving the architecture.

The red team (``planted/redteam/``) raised the score with 13 of 16 moves that left the
architecture no better, from +0.5 to +160. A counter is a change to a metric's definition,
or a gate-only tripwire, so that the move reads as nothing or as inadmissible.

C1  an ``Any`` / ``object`` key is untyped              ``metrics/untyped_payload_keys.is_any``; C1b
    any other spelling of one (a union member, ``Optional``, ``Annotated``, a string, an alias)
C2  ``reflective_writes``, C2b ``computed_attr_access``  here; gate-only, weight 0. A write spelled
    reflectively is a write; the role engine does not yet read one as a write, so these
    only stop the count falling by re-spelling. They retire when it does.
C3  a clone window is any two statements of a block in order  ``gapped_clones``; replaces the shared
    census in the score's copy only (``vector.py``), so nothing interleaved splits a clone
C4  the coordinator is its whole package class hierarchy  ``flatten``
C5  a passthrough property is a reach, a view of a private name too  ``passthrough_properties``; applied to the
    shared reach census by ``vector.py``
C6  ``family_orphan_overrides``                          here; gate-only. C6b: an override's target
    is the first word of the entity's English name
C7  ``unread_private_globals``                           here; gate-only
C11 literal keys read from a function's own ``**kw`` are parameters  ``metrics/footprint.params_over_10``
C14 a parameter annotated with a package class holds an instance of it  ``metrics/untyped_payload_keys.Flow.seed``
C15 a call is what its callee returns; readers and rebinds of a hub are the hub  ``metrics/common.Engine``
C16 a callback handed outside the package is a hub root  ``metrics/hub_solve_writes.event_roots``; C16b so is one a
    package function passes on uncalled  ``metrics/hub_solve_writes._passes_on``
C17 every import the runtime runs is a layering edge -- a function-scope one, an absolute self-import,
    a constant-name ``importlib.import_module`` -- and only a positive ``if TYPE_CHECKING:`` ``body`` is
    not; C18 ``m._x`` crosses like ``from .m import _x``, and so does ``_x`` off a resolved
    ``import_module`` call;
C19 ``unused_boundary_imports``, gate-only: no module climbs a layer by an unread import  ``metrics/layering``
C20 literal specs normalised, an in-package callee's positionals bound; C21 a local or module constant bound once
    to a spec reads as it  ``metrics/literal_clones``
C22 a card function's own names numbered and its no-op and empty statements dropped  ``metrics/card``
C23 ``shape_copies``, gate-only: a function's own names numbered, numbers and strings abstracted  ``metrics/shapes``
C24 ``card_rule_copies``, gate-only: a one-statement card rule (an ``&&``/``||`` run testing one value, or a
    template's ``${..}`` run formatting one value, markup aside) spelled at a second site, its values numbered
    ``metrics/card.rule_copies``
"""
from __future__ import annotations

import ast
import hashlib
import re
import shutil
from collections import defaultdict
from pathlib import Path

from .metrics import common as C
from .metrics import family_splits as F
from .metrics.common import package_imports, unlabelled

PKG = C.PKG_REL
BUILTIN_TYPES = C.BUILTIN_TYPES
DUNDER_WRITES = {"__setattr__", "__delattr__", "__setitem__", "__delitem__"}


def trees(root: Path) -> dict[str, ast.Module]:
    return {p.stem: C.parsed(p, Path(root)) for p in sorted((Path(root) / PKG).glob("*.py"))}


# ---------------------------------------------------------------- C2
def _outside_dunders(t: ast.AST):
    """Nodes of t, skipping the bodies of dunder methods other than ``__init__`` (a descriptor's
    own ``__set__``, or a class's ``__setattr__`` implementing the protocol, writes nobody else's state)."""
    todo = [t]
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("__") \
                and n.name.endswith("__") and n.name != "__init__":
            continue
        yield n
        todo.extend(ast.iter_child_nodes(n))


def _dict_of(v: ast.AST) -> bool:
    """``vars(x)`` or ``x.__dict__``."""
    return (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "vars") or \
        (isinstance(v, ast.Attribute) and v.attr == "__dict__")


def _reflective(t: ast.Module) -> int:
    n = 0
    for x in _outside_dunders(t):
        if isinstance(x, ast.Call):
            f = x.func
            if isinstance(f, ast.Attribute) and (f.attr in DUNDER_WRITES or f.attr in C.MUTATORS and _dict_of(f.value)):
                n += 1
            elif isinstance(f, ast.Name) and f.id in ("setattr", "delattr"):
                n += 1
            elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Call) \
                    and isinstance(f.value.func, ast.Name) and f.value.func.id == "type":
                n += 1
            elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) \
                    and f.value.id in BUILTIN_TYPES and f.attr in C.MUTATORS and x.args:
                n += 1
            elif isinstance(f, ast.Call) and isinstance(f.func, ast.Name) and f.func.id == "getattr":
                n += 1
            elif isinstance(f, ast.Attribute) and f.attr in ("setitem", "delitem") \
                    and isinstance(f.value, ast.Name) and f.value.id == "operator":
                n += 1
        tg = []
        if isinstance(x, (ast.Assign, ast.Delete)):
            tg = x.targets
        elif isinstance(x, (ast.AugAssign, ast.AnnAssign)):
            tg = [x.target]
        for s in tg:
            if isinstance(s, ast.Subscript) and _dict_of(s.value):
                n += 1
    return n


def reflective_writes(ts: dict[str, ast.Module]) -> int:
    """Writes and mutations spelled reflectively: explicit ``__setattr__``-family calls,
    ``setattr``/``delattr`` (any name), ``type(x).m(...)``, unbound builtin mutators
    (``list.append(x, ..)``), ``vars(x)[k] =`` / ``x.__dict__[k] =`` and a mutator called on either, ``getattr(o, n)(..)`` and
    ``operator.setitem``/``delitem``."""
    return sum(C.remembered(t, "reflective_writes", lambda: _reflective(t)) for t in ts.values())


def _computed_names(t: ast.Module) -> int:
    n = 0
    for x in _outside_dunders(t):
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) \
                and x.func.id in ("getattr", "hasattr", "setattr", "delattr") and len(x.args) >= 2 \
                and not isinstance(x.args[1], ast.Constant):
            n += 1
    return n


def computed_attr_access(ts: dict[str, ast.Module]) -> int:
    """C2b: ``getattr``/``hasattr``/``setattr``/``delattr`` whose NAME is not a literal. A
    computed-name read is how a hub handle escapes the role engine without any reflective
    write (red-team attempt 13's ``_live(name)``)."""
    return sum(C.remembered(t, "computed_attr_access", lambda: _computed_names(t)) for t in ts.values())


# ---------------------------------------------------------------- C3
_LOCAL = re.compile("\u27e6([^\u27e7]*)\u27e7")
ANNOTATED_AS_PLAIN = True


def _statement_form(S, s: ast.stmt, local: set[str], modalias: set[str], imports: dict[str, str]) -> str:
    """``S.normalized_window``'s form of one statement with the function's own names left marked, so a
    window of any two statements renumbers them by first use exactly as ``normalized_window`` does
    (``ast.dump`` prints in the order ``NodeTransformer`` visits)."""
    class Normalize(ast.NodeTransformer):
        def visit_Attribute(self, n):
            self.generic_visit(n)
            if isinstance(n.value, ast.Name) and n.value.id in modalias and n.value.id not in local:
                return ast.copy_location(ast.Name(id=n.attr, ctx=n.ctx), n)
            return n

        def visit_Name(self, n):
            if n.id in local:
                n.id = "\u27e6" + n.id + "\u27e7"
            return n

        def visit_Constant(self, n):
            if isinstance(n.value, str):
                n.value = "S"
            return n

        def visit_Call(self, n):
            e = unlabelled(n, imports) if ANNOTATED_AS_PLAIN else n
            return self.generic_visit(n) if e is n else self.visit(e)

        def visit_AnnAssign(self, n):
            self.generic_visit(n)
            if ANNOTATED_AS_PLAIN and n.value is not None:
                return ast.Assign(targets=[n.target], value=n.value)
            return n
    return ast.dump(Normalize().visit(ast.parse(ast.unparse(s)).body[0]))


def _window_size(n: ast.AST, imports: dict[str, str]) -> int:
    label = None
    if ANNOTATED_AS_PLAIN:
        n, label = unlabelled(n, imports), getattr(n, "annotation", None) if isinstance(n, ast.AnnAssign) else None
    return 1 + sum(_window_size(c, imports) for c in ast.iter_child_nodes(n) if c is not label)


def _windows(S, tree: ast.Module, rel: str, imports: dict[str, str], gap: int | None):
    """(digest, owner) of every window of ``gapped_clones`` in one module."""
    modalias = S._module_aliases(tree)
    for fn in S.all_functions(tree):
        local, owner, stack = S._local_names(fn), (rel, fn.name, fn.lineno), [fn]
        while stack:
            node = stack.pop()
            stack += [c for c in ast.iter_child_nodes(node)
                      if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef))]
            blocks = [getattr(node, f) for f in ("body", "orelse", "finalbody")
                      if isinstance(getattr(node, f, None), list) and getattr(node, f)
                      and isinstance(getattr(node, f)[0], ast.stmt)]
            for block in blocks + [h.body for h in getattr(node, "handlers", []) or []]:
                block = [s for s in block if not S._is_docstring(s)
                         and not isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
                size = [_window_size(s, imports) for s in block]
                form: dict[int, str] = {}
                for i in range(len(block)):
                    for j in range(i + 1, len(block) if gap is None else min(len(block), i + 2 + gap)):
                        if size[i] + size[j] < S.DUP_MIN_NODES:
                            continue
                        for k in (i, j):
                            if k not in form:
                                form[k] = _statement_form(S, block[k], local, modalias, imports)
                        names: dict[str, str] = {}
                        key = _LOCAL.sub(lambda m: names.setdefault(m.group(1), f"v{len(names)}"),
                                         form[i] + form[j])
                        yield hashlib.sha1(key.encode()).hexdigest(), owner


def gapped_clones(S, trees, gap: int | None = None) -> list[list[tuple[str, str, int]]]:
    """``S.duplicate_clones`` with a window of ANY two statements of a block, in order, instead of two
    adjacent ones. A copy keeps every statement of its original in order, so whatever is interleaved
    into it -- any spelling, any count, an effect or none -- leaves the original's pairs intact and the
    clone joined: the interleaving game (attempt 04 and every variant) fails by construction rather than
    by an enumeration of junk. Its adjacent pairs are the shared census's windows (the same copies at gap
    0, pinned by ``tests/arch_score.py``), so the score's count is a superset of the ratchet's. Nested
    definitions sit outside every window, as in the census. An annotation runs nothing, so it is
    neither a difference nor a node (counter C26): labelling a copy hides no pair and lifts none over the
    threshold. ``gap`` bounds the statements a window skips; ``0`` is the shared census, which ``tests/arch_score_head.py`` holds it to."""
    windows: dict[str, set] = defaultdict(set)
    imported = package_imports(dict(trees))
    for path, tree in trees:
        rel, imports = str(path.relative_to(S.REPO_ROOT)), imported[path]
        key = "windows", rel, gap, S.DUP_MIN_NODES, ANNOTATED_AS_PLAIN, frozenset(imports.items())
        for digest, owner in C.remembered(tree, key, lambda: list(_windows(S, tree, rel, imports, gap))):
            windows[digest].add(owner)
    parent: dict = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for owners in windows.values():
        first, *rest = sorted(owners)
        for other in rest:
            parent[find(other)] = find(first)
    groups: dict = defaultdict(list)
    for member in parent:
        groups[find(member)].append(member)
    return sorted(sorted(g) for g in groups.values() if len(g) > 1)


# ---------------------------------------------------------------- C5
def _private_name(e: ast.AST) -> str | None:
    """``_a`` for the constant ``"_a"``, else None."""
    name = e.value if isinstance(e, ast.Constant) else None
    return name if isinstance(name, str) and name.isidentifier() and name.startswith("_") and not name.startswith("__") else None


def _first_read(e: ast.AST | None, owner: str) -> str | None:
    """The private attribute of ``owner`` that ``e`` is: ``owner._x`` or ``getattr(owner, "_x")``."""
    if isinstance(e, ast.Attribute) and isinstance(e.value, ast.Name) and e.value.id == owner:
        return _private_name(ast.Constant(e.attr))
    if isinstance(e, ast.Call) and isinstance(e.func, ast.Name) and e.func.id == "getattr" and len(e.args) >= 2 \
            and isinstance(e.args[0], ast.Name) and e.args[0].id == owner:
        return _private_name(e.args[1])
    return None


def passthrough_properties(coord: ast.ClassDef) -> dict[str, str]:
    """name -> private attribute, for each public name of the coordinator that hands a private on: a public face on a
    private, so reading it is reading the private.

    A ``@property`` whose body is just ``return self._x``, and a class-body name bound to a call given a private name
    or a lambda of one: ``mode = _view("_mode")``, ``property(attrgetter("_mode"))``, ``property(lambda s: s._mode)``
    (D7-s4-71). What lies inside a private collaborator (``self._sysid.active``, ``_view("_learned.measured_cop")``) is
    that collaborator's own public value, in either spelling. A private name needs no row here: reading it is a reach
    already."""
    out: dict[str, str | None] = {}
    for f in coord.body:
        if isinstance(f, ast.FunctionDef) and C.is_property(f):
            body = [s for s in f.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
            if len(body) == 1 and isinstance(body[0], ast.Return):
                out[f.name] = _first_read(body[0].value, f.args.args[0].arg if f.args.args else "self")
        elif isinstance(f, (ast.Assign, ast.AnnAssign)) and isinstance(f.value, ast.Call):
            reads = [_private_name(a) for n in ast.walk(f.value) if isinstance(n, ast.Call) for a in n.args]
            reads += [_first_read(n.body, n.args.args[0].arg) for n in ast.walk(f.value) if isinstance(n, ast.Lambda) and n.args.args]
            for t in f.targets if isinstance(f, ast.Assign) else [f.target]:
                if isinstance(t, ast.Name):
                    out[t.id] = next(filter(None, reads), None)
    return {name: private for name, private in out.items() if private and not name.startswith("_")}


# ---------------------------------------------------------------- C6
def family_orphan_overrides(root: Path, lead: bool = True) -> int:
    """``ENTITY_FAMILY_OVERRIDES`` entries whose target family has fewer than two members, or whose
    target is the key itself: a declaration that removes a member from its family and homes it
    nowhere (attempt 07 'cured' family_splits 3 -> 0 with one-member families).

    C6b (``lead``): nor does one home it whose target is not the family the user reads, the first
    word of the entity's English name -- two unrelated entities that sort adjacently, declared one
    invented family, passed the size test (ARCH-s3, round 10: ``family_pair_homing.py``; attempt 18).
    An override naming the family the key's own first token already names moves nothing and is not
    counted."""
    rows = F.load_rows(root)
    ov = F.overrides(root)
    fams: dict[str, set] = {}
    word: dict[str, str] = {}
    for _p, key, en, _sv in rows:
        fams.setdefault(ov.get(key, key.split("_")[0]), set()).add(key)
        word[key] = re.sub(r"\W", "", en.split()[0]).casefold() if en.split() else ""
    return sum(1 for k, v in ov.items() if v == k or len(fams.get(v, ())) < 2
               or (lead and v != k.split("_")[0] and word.get(k) != v))


# ---------------------------------------------------------------- C7
def _unread_ids(t: ast.AST) -> set[int]:
    """Ids of the Name / Attribute loads that read nothing: the receiver of an in-place mutation (in any
    spelling ``C.mutation_of`` knows, called or taken as ``add = _X.append``), a value an expression
    statement discards, and a name's own load in the value it is rebound to (``_X = _X + [..]``)."""
    imports = C.external_imports(t)
    skip: set[int] = set()
    kept = {id(x) for s in C.walk(t) if isinstance(s, ast.Expr) for c in C.walk(s.value)
            if isinstance(c, (ast.Call, ast.Await, ast.Yield, ast.YieldFrom)) for x in C.walk(c)}
    discarded = {id(x) for s in C.walk(t) if isinstance(s, ast.Expr) for x in C.walk(s.value)} - kept
    statement = {id(s.value) for s in C.walk(t) if isinstance(s, ast.Expr)}
    skip |= discarded
    for x in C.walk(t):
        if isinstance(x, ast.Subscript) and isinstance(x.ctx, (ast.Store, ast.Del)):
            skip.add(id(x.value))
        elif isinstance(x, ast.Attribute) and x.attr in C.MUTATORS - C.RETURNING_MUTATORS:
            skip.add(id(x.value))
        elif isinstance(x, ast.Call) and (hit := C.mutation_of(x, imports)) is not None \
                and (hit[1] not in C.RETURNING_MUTATORS or id(x) in statement):
            skip.add(id(hit[0]))
        for target, value, ops in C.node_bindings(x):
            if value is not None and "item" not in ops and isinstance(target, (ast.Name, ast.Attribute)):
                name = target.id if isinstance(target, ast.Name) else target.attr
                skip |= {id(y) for y in C.walk(value)
                         if (isinstance(y, ast.Name) and y.id == name) or (isinstance(y, ast.Attribute) and y.attr == name)}
    return skip


HA_ENTITY_CLASS_ATTRS = frozenset({
    "_attr_device_class",
    "_attr_entity_category",
    "_attr_entity_registry_enabled_default",
    "_attr_has_entity_name",
    "_attr_hvac_modes",
    "_attr_name",
    "_attr_native_temperature_unit",
    "_attr_native_unit_of_measurement",
    "_attr_options",
    "_attr_preset_modes",
    "_attr_state_class",
    "_attr_suggested_display_precision",
    "_attr_supported_features",
    "_attr_target_temperature_step",
    "_attr_translation_key",
    "_unrecorded_attributes",
})


def _is_pure_field_default(expr: ast.AST | None, class_names: set[str]) -> bool:
    """True when ``expr`` is a pure constant or package-class constructor default."""
    return (
        expr is None
        or isinstance(expr, ast.Constant)
        or (isinstance(expr, ast.UnaryOp) and isinstance(expr.op, (ast.UAdd, ast.USub, ast.Invert))
            and isinstance(expr.operand, ast.Constant))
        or (isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name) and expr.func.id in class_names
            and all(_is_pure_field_default(a, class_names) for a in expr.args)
            and all(_is_pure_field_default(kw.value, class_names) for kw in expr.keywords))
    )


def _private_bindings(stmts: list[ast.stmt], in_class: bool = False):
    """Private binding ``(in_class, stmt, name)`` tuples at module or class body scope.
    Home Assistant Entity protocol attributes (``HA_ENTITY_CLASS_ATTRS``) in class bodies are
    read by HA's base class, not in-package AST loads."""
    todo = [(s, in_class) for s in stmts]
    while todo:
        s, cls_scope = todo.pop()
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        if isinstance(s, ast.ClassDef):
            todo.extend((item, True) for item in s.body)
            continue
        if isinstance(s, (ast.Import, ast.ImportFrom)):
            continue
        bare = isinstance(s, ast.AnnAssign) and s.value is None and isinstance(s.target, ast.Name)
        names = [s.target.id] if bare else [
            t.id for t, _v, ops in C.node_bindings(s) if isinstance(t, ast.Name) and ops != ("aug",)]
        for name in names:
            if name.startswith("_") and not name.startswith("__") \
                    and not (cls_scope and name in HA_ENTITY_CLASS_ATTRS):
                yield (cls_scope, s, name)
        # every statement and expression that runs in this scope; a comprehension's target is its own
        todo.extend((c, cls_scope) for c in ast.iter_child_nodes(s) if not isinstance(c, ast.comprehension))


def unread_private_globals(ts: dict[str, ast.Module]) -> int:
    """Module-level and class-body private bindings (``_X = ...``) nothing in the package reads.
    Self-loading mutations (``_X.append(...)``, ``list.append(_X, ...)``, ``_X[k] = v``) are not
    reads; typed class-body instance-attribute defaults written on an instance inside functions
    with a pure default are excluded. A keep-alive registry that touches every dead member is one
    (attempt 08, #4675)."""
    loaded: set[str] = set()
    attr_stored: set[str] = set()
    class_names: set[str] = set()
    for t in ts.values():
        skip = C.remembered(t, "unread", lambda: _unread_ids(t))
        for x in ast.walk(t):
            if isinstance(x, ast.ClassDef):
                class_names.add(x.name)
            elif isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for n in ast.walk(x):
                    if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store):
                        attr_stored.add(n.attr)
            if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load) and id(x) not in skip:
                loaded.add(x.id)
            elif isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Load) and id(x) not in skip:
                loaded.add(x.attr)
            elif isinstance(x, ast.ImportFrom):
                loaded |= {a.name for a in x.names}
    n = 0
    for t in ts.values():
        counted: set[tuple[bool, str]] = set()
        for cls_scope, stmt, name in _private_bindings(t.body):
            if name in loaded or (cls_scope, name) in counted:
                continue
            if cls_scope and isinstance(stmt, ast.AnnAssign) and name in attr_stored \
                    and _is_pure_field_default(stmt.value, class_names):
                continue
            counted.add((cls_scope, name))
            n += 1
    return n


# ---------------------------------------------------------------- C4
def flatten(src: Path, dst: Path, inline: bool = True) -> int:
    """Copy ``src``'s package to ``dst`` with the coordinator's package-local base classes inlined.

    The coordinator is its MRO, not one class node. Every member a local base (defined in
    ``coordinator.py``, recursively) defines and the coordinator does not is moved into the
    coordinator's body -- the coordinator's own win, as the MRO would have it -- and the
    coordinator's bases become the bases' external bases. Every metric keyed on the coordinator
    class is then measured on the class the runtime builds. Identity on a tree whose coordinator
    has no local base. Returns the number of inlined bases (attempts 05c and 05d moved the whole
    class behind a rename, +101).
    """
    src, dst = Path(src), Path(dst)
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src / PKG, dst / PKG, ignore=shutil.ignore_patterns("__pycache__"))
    p = dst / PKG / "coordinator.py"
    text = p.read_text()
    tree = ast.parse(text)
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    coord = classes[C.COORD_CLASS]
    lines = text.splitlines(keepends=True)

    def names(body_stmts: list[ast.stmt]) -> set[str]:
        out = set()
        for s in body_stmts:
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                out.add(s.name)
            elif isinstance(s, ast.Assign):
                out |= {t.id for t in s.targets if isinstance(t, ast.Name)}
            elif isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name):
                out.add(s.target.id)
        return out

    def start(s: ast.AST) -> int:
        return min([s.lineno] + [d.lineno for d in getattr(s, "decorator_list", [])])

    have = names(coord.body)
    extra, ext_bases, drop = [], [], []
    todo = [ast.unparse(b) for b in coord.bases]
    while todo:
        b = todo.pop(0)
        if b in classes and b != coord.name:
            base = classes[b]
            drop.append(base)
            for s in base.body:
                if isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant):
                    continue
                nm = names([s])
                if nm and nm <= have:
                    continue
                have |= nm
                extra.append("".join(lines[start(s) - 1:s.end_lineno]))
            todo += [ast.unparse(x) for x in base.bases]
        elif b not in ext_bases:
            ext_bases.append(b)
    if drop and inline:
        header = f"class {C.COORD_CLASS}({', '.join(ext_bases)}):\n"
        new = header + "".join(lines[coord.body[0].lineno - 1:coord.end_lineno]) + "\n" + "".join(extra)
        cut = {(start(c), c.end_lineno) for c in drop}
        out, i = [], 1
        for a, b in sorted(cut | {(start(coord), coord.end_lineno)}):
            out.append("".join(lines[i - 1:a - 1]))
            if (a, b) not in cut:
                out.append(new)
            i = b + 1
        out.append("".join(lines[i - 1:]))
        p.write_text("".join(out))
    return len(drop)
