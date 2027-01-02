#!/usr/bin/env python3
"""The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT, design revision 5).

tests/features.py stays where it is, with every span and every mutation row
keyed to it; it may not grow. New tests go to a seam script,
`tests/features_<seam>.py`, whose seam this file's module table decides.
tests/entities.py runs `refusals` over the tree, so the freeze is a check
rather than a convention:

1. a span id in tests/features.py that the manifest does not list is refused
   (a section appended or inserted; a repeated title reads `#2`, `#3`, so a
   copy of an existing title is new too);
2. a line count above the manifest's `lines` is refused (no growth by edit,
   inside a span or outside one). A deleted span or line passes;
3. a span in a seam script whose home (`home`) is another seam is refused,
   naming its home. A span the manifest pins under `seam_pins` keeps the
   script it is pinned to. A later edit of the module table moves no already
   placed span: the PR that edits the table pins the spans it would move.
   A seam script whose name is no seam, or whose text imports or names
   tests/features.py (the two would share a process and a kill path), is
   refused too.
4. a top-level def, class or assignment of a seam script that is a copy of a
   top-level binding of tests/features.py or of tests/plants.py (the shared
   fixture plants, R11-ARBITER-PLANT) is refused, naming what it binds. Any
   fixture two scripts read is imported from tests/plants.py, never pasted.
   A copy is the same name bound by the same text up to comments, layout and
   import aliases (`ast.dump` after `canonical`), whose globals mean the same
   thing in the seam script. Each global read through an import expands to that
   import's origin in each file before comparing, with attribute reads joined
   to one dotted name. Thus `_SaCoord` and `Coord` from one module attribute
   match, as do `pkg.mod.X` and `_m.X` under `import pkg.mod as _m`, while
   names from tests/plants.py use their bare names there. A name bound both
   by import and locally compares as written; one bound nowhere in the seam
   script compares as the reference files spell it. Which reads are global is
   Python's scope rule (`_Scopes`): a name an inner scope binds, as a
   parameter, a comprehension variable or otherwise, is that scope's inside
   it and the module's outside it. A class body reads a name it binds by the
   order it runs: the module's before the binding, the class's after it. A
   read the source cannot order (a conditional or looped binding, a walrus,
   an annotation) is compared as written and must resolve like any other.
   Each other global it reads that the seam script binds at top level is
   bound there by another copy. A statement
   reading a helper the seam script wrote differently is the script's own
   and is not refused. The condition reads seam scripts only: a copy inside
   tests/features.py is growth, which condition 2 refuses.

The manifest is tests/features_frozen_budgets.json. Its `_budgets.json` name
puts it under budget-raise-gate, whose SCHEMA entry for it reads `lines` as a
cap (re-recorded down is routine) and `spans` and every `seam_pins` list as
FROZEN. A raise of `lines`, a new span id or a new pin
merges only on the owner's approving review or under a mandate's
`## Raise justification` (CLAUDE.md rule 2, decision 0013). A PR that appends
a span and re-records the manifest in the same diff is therefore refused by
the gate, not by this check. Option `--record` writes it; never edit it by hand.

The seam rule (design revision 1, step A): take the distinct production
modules a span names (imports and module aliases; `const`, `coordinator`, the
package `__init__` and the coordinator's solve step, `solve_pipeline`,
`solve_record` and `fuse_advisor`, and `step_pass`, excluded). The seam holding the most wins,
breaking ties to the first of ORDER. Any unlisted module counts as `surface`,
and a span naming none goes to `cycle`.

A seam script is created by the first PR that needs it, never empty in
advance. That PR adds its `run` line to tests/run.sh's lane beside
features.py, its closure (tests/derive_closures.sh on Linux), its
`case_select.SCRIPTS` entry and its spans (`--cases`). Each seam script adds
2 to `script_runs_per_push` and 2 to `script_runs_full_case_pr` in
tests/ci_budgets.json, both MAX keys. Raising those caps merges only on the
owner's approving review at head, or under a `budget-raise` or `all` mandate
with a `## Raise justification` listing payments tried and an
`Architecture score: dS` line. The freeze PR's own payment tried does not
carry over to those PRs.

What the freeze costs: a production change whose existing features.py test
needs one more line must net the line out elsewhere in the file, move the
test to a seam script, or raise `lines` through the gate. D5's s7 units
cannot grow by lines; they can still grow at a constant line count.

The split the owner asked for is not done. Its re-key was priced on the
spike (handoff-wip/r11-owner-features-split-spike ef2d5cd716) at an expected
372156 CPU-s, a point estimate biased low. Samples were n=6 (phase E: three
finished, three in flight) and n=4 (MOD), with no recorded seed, phase C's x2
assumed, and M and L strata counted at 0. It is no bound on the population
mean. The figure that alone exceeds the 150000 CPU-s cap is 166731 CPU-s,
stratum E's find pass (phase F) over the 340 rows first reached in spans 0-2,
on the same samples. Both print from the spike's `stratlb.py` (the design
note's `## Figures` names the command). Freeze instead of split is decision:
owner, taken by the orchestrator under mandate 6893738184 and pending owner
confirmation.

    python3 dev/audit/harnesses/features_freeze.py --check     # the refusals, exit 1 on any
    python3 dev/audit/harnesses/features_freeze.py --seam FILE # each span's home seam
    python3 dev/audit/harnesses/features_freeze.py --record    # re-write the manifest
"""
from __future__ import annotations

import ast
import copy
import functools
import json
import sys
from pathlib import Path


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


ROOT = repo_root(__file__)
sys.path.insert(0, str(ROOT / "tests"))
import case_select as cs  # noqa: E402

FROZEN_SCRIPT = "tests/features.py"
PLANTS = "tests/plants.py"
MANIFEST = "tests/features_frozen_budgets.json"
PKG = "heatpump_optimizer"
SEAMS = {
    "inputs": "inputs pump_signals pump_mode running_signal cycle_draw flow_meter heat_energy open_meteo external_heat "
              "setpoint_check rooms room_history room_record entry_config",
    "model": "thermal_model thermal_learning sysid accuracy comfort_learning curve_learning dhw_learning defrost learner_progress "
             "learning_freeze slab_seed drift flow_lift heat_curve presets batchmath cop_law emitters "
             "emitter_evidence emitter_learning",
    "plan": "optimizer lockstep zone_solver tariff price_model price_tiles pv pv_forecast battery grid_fee currency solve_gate solve_lead plan_slots plan_step published_plan plan_rows "
            "whatif early_cutoff comfort_band comfort_floor quiet_windows silent_mode freq_control duty_ledger "
            "duty_legs duty_switch dhw_approach wear runs driving_grade process_worker",
    "dhw": "dhw_planner dhw_schedule dhw_draws dhw_start disinfection legionella draw_range wood_fuel circulation running_cycle",
    "actuation": "pump_arbiter mixing_valve supply_hold flow_limit power_guard boost away off_restore "
                 "number_restore slot_drivers pump_schedule manual_plan climate switch datetime button",
    "surface": "store",
}
ORDER = ("inputs", "model", "plan", "dhw", "actuation", "surface")
ALL_SEAMS = ORDER + ("cycle",)
MOD2SEAM = {m: s for s, ms in SEAMS.items() for m in ms.split()}
# The coordinator, the solve step moved out of it and the minute pass, which drives every seam: a span naming only these is the cycle seam's.
EXCLUDED = frozenset({"const", "coordinator", "__init__", "solve_pipeline", "solve_record", "fuse_advisor", "step_pass"})


def _prod_module(path: str) -> str | None:
    if path.startswith("custom_components."):
        path = path[len("custom_components."):]
    if not (path == PKG or path.startswith(PKG + ".")):
        return None
    rest = path[len(PKG):].lstrip(".").split(".")
    return rest[0] if rest and rest[0] else "__init__"


def home(span, aliases: dict[str, str]) -> str:
    """The seam a span belongs to, by the step-A rule in the docstring."""
    mods = set()
    for top in span.stmts:
        for n in ast.walk(top):
            names = []
            if isinstance(n, ast.Import):
                names = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom) and n.module:
                names = [f"{n.module}.{a.name}" for a in n.names]
            elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in aliases:
                names = [aliases[n.id]]
            mods.update(m for m in map(_prod_module, names) if m)
    count: dict[str, int] = {}
    for m in mods - EXCLUDED:
        seam = MOD2SEAM.get(m, "surface")
        count[seam] = count.get(seam, 0) + 1
    if not count:
        return "cycle"
    best = max(count.values())
    return next(p for p in ORDER if count.get(p) == best)


def homes(source: str, tree: ast.Module | None = None) -> list[tuple[str, str]]:
    """(span id, home seam) for every span of one script's text."""
    tree = tree or ast.parse(source)
    aliases = cs._aliases(tree)
    return [(s.id, home(s, aliases)) for s in cs.split(source, tree)[2]]


# tests/features.py's text parsed, the last one kept: a text costs seconds, and no
# reader here changes a tree it did not copy.
frozen_parse = functools.lru_cache(maxsize=1)(ast.parse)


def measure(source: str, tree: ast.Module | None = None) -> dict:
    """The manifest's measured fields for tests/features.py's text: its span
    ids in order, as case_select.split yields them, and its line count, as
    `wc -l` counts it. `tree` is the text's parse, where the caller holds one."""
    return {"lines": source.count("\n"), "spans": [s.id for s in cs.split(source, tree)[2]]}


def _names_frozen(tree: ast.Module) -> bool:
    for n in ast.walk(tree):
        if isinstance(n, ast.Import) and any(a.name.split(".")[-1] == "features" for a in n.names):
            return True
        if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[-1] == "features":
            return True
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and "features.py" in n.value:
            return True
    return False


def _binds(node: ast.stmt) -> set[str]:
    """The names one top-level statement binds."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {node.name}
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return {(a.asname or a.name).split(".")[0] for a in node.names}
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return {n.id for t in targets if isinstance(t, (ast.Name, ast.Tuple, ast.List))
                for n in ast.walk(t) if isinstance(n, ast.Name)}
    return set()


def _class_sets(node: ast.stmt) -> set[str]:
    """The names one class-body statement leaves bound in the class once it
    has run, whichever way it ran (a conditional or looped binding is none)."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)):
        return _binds(node)
    if isinstance(node, ast.Assign):
        out, todo = set(), list(node.targets)
        while todo:
            t = todo.pop()
            if isinstance(t, ast.Name):
                out.add(t.id)
            elif isinstance(t, (ast.Tuple, ast.List)):
                todo.extend(t.elts)
            elif isinstance(t, ast.Starred):
                todo.append(t.value)
        return out
    if isinstance(node, (ast.AugAssign, ast.AnnAssign)) and isinstance(node.target, ast.Name) and node.value:
        return {node.target.id}
    return set()


def _before_binding(node: ast.stmt) -> list[ast.AST]:
    """The parts of a class-body statement that run before it binds anything:
    an assignment's value, a def's decorators and defaults, a class's
    decorators, bases and keywords."""
    if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
        return [node.value] if node.value else []
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return [*node.decorator_list, *node.args.defaults, *(d for d in node.args.kw_defaults if d)]
    if isinstance(node, ast.ClassDef):
        return [*node.decorator_list, *node.bases, *node.keywords]
    return []


def _annotations(node: ast.stmt) -> list[ast.AST]:
    """A class-body statement's annotations: Python 3.14 evaluates them lazily,
    in a scope that sees the class as it stands when they are read."""
    if isinstance(node, ast.AnnAssign):
        return [node.annotation]
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        a = node.args
        every = a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]
        return [x.annotation for x in every if x.annotation] + ([node.returns] if node.returns else [])
    return []


class _Scope:
    """One scope of a top-level statement: what it binds, what it declares
    global, and the names it uses. A function's `nonlocal` declaration needs
    no record: it names a binding of an enclosing function, which the search
    meets. A class scope also records its body and, per name, the statements
    that bind it, because a class body reads a name by the order it runs."""

    def __init__(self, parent: _Scope | None, kind: str):
        # kind: module, function, class, comprehension, annotation (type parameters)
        self.parent, self.kind = parent, kind
        self.bound: set[str] = set()
        self.globals: set[str] = set()
        self.nonlocals: set[str] = set()
        self.uses: list[ast.Name] = []
        self.body: list[ast.stmt] = []
        self.stmt = -1  # the class-body statement being visited
        self.binds_at: dict[str, set[int]] = {}
        self.stmt_of: dict[int, int] = {}

    def bind(self, *names: str) -> None:
        self.bound.update(names)
        for name in names:
            self.binds_at.setdefault(name, set()).add(self.stmt)

    def use(self, node: ast.Name) -> None:
        self.uses.append(node)
        self.stmt_of[id(node)] = self.stmt

    def is_module(self, node: ast.Name) -> bool | None:
        """Whether a name used in this scope is the module's, by Python's rule:
        a global declaration wins, a binding here keeps it local, and an
        enclosing class scope is skipped by everything nested in it but an
        annotation scope. A class body's own read of a name the class binds is
        `_class_read`'s. None is a use the source cannot decide."""
        name = node.id
        scope, first = self, True
        while scope.kind != "module":
            if name in scope.globals:
                return True
            if first and scope.kind == "class" and name in scope.bound and name not in scope.nonlocals:
                return scope._class_read(node)
            if (first and scope.kind == "annotation" and name not in scope.bound
                    and scope.parent.kind == "class" and name in scope.parent.bound):
                return None  # it reads the class as it stands when evaluated, else the module
            if (first or scope.kind != "class") and name in scope.bound:
                return False
            scope, first = scope.parent, False
        return True

    def _class_read(self, node: ast.Name) -> bool | None:
        """A class body reads by LOAD_NAME: the class's binding if one has run,
        else the module's. Statements run once, in order, so a read is the
        module's before the class's first binding (that binding's own value,
        defaults, decorators and bases included) or after an unconditional
        `del`, and the class's after an unconditional binding. A conditional
        or looped binding, a walrus and an annotation leave it undecided."""
        if not isinstance(node.ctx, ast.Load):
            return False
        name, i = node.id, self.stmt_of[id(node)]
        at = self.binds_at.get(name, set())
        bare = lambda s: isinstance(s, ast.AnnAssign) and s.value is None  # noqa: E731
        state: bool | None = True
        for j, s in enumerate(self.body[:i]):
            if j not in at or bare(s):
                continue
            if isinstance(s, ast.Delete) and any(isinstance(t, ast.Name) and t.id == name for t in s.targets):
                state = True
            else:
                state = False if name in _class_sets(s) else None
        stmt = self.body[i]
        inside = lambda parts: any(n is node for p in parts for n in ast.walk(p))  # noqa: E731
        if inside(_annotations(stmt)):
            return None
        if i not in at:
            return state
        walrus = any(isinstance(n, ast.NamedExpr) and n.target.id == name for n in ast.walk(stmt))
        return state if inside(_before_binding(stmt)) and not walrus else None


class _Scopes(ast.NodeVisitor):
    """Builds the scope tree of one top-level statement. A def's decorators,
    defaults and annotations, a class's bases and keywords, and a
    comprehension's first iterable are evaluated in the enclosing scope; a
    type parameter binds in a scope between the two. A walrus binds in the
    nearest scope that is no comprehension."""

    def __init__(self):
        self.scope = self.module = _Scope(None, "module")
        self.all = [self.module]

    def _enter(self, kind: str) -> _Scope:
        self.scope = _Scope(self.scope, kind)
        self.all.append(self.scope)
        return self.scope

    def _visit_in(self, scope: _Scope, nodes) -> None:
        saved, self.scope = self.scope, scope
        for n in nodes:
            if n is not None:
                self.visit(n)
        self.scope = saved

    def _type_params(self, node) -> _Scope:
        params = getattr(node, "type_params", None) or []
        if not params:
            return self.scope
        outer = self.scope
        tp = self._enter("annotation")
        tp.bind(*(p.name for p in params))
        self.scope = outer
        self._visit_in(tp, [b for p in params for b in (getattr(p, "bound", None), getattr(p, "default_value", None))])
        return tp

    def _function(self, node, args: ast.arguments, body) -> None:
        self._visit_in(self.scope, args.defaults + args.kw_defaults)
        outer = self.scope
        inner = self._type_params(node) if not isinstance(node, ast.Lambda) else outer
        every = args.posonlyargs + args.args + args.kwonlyargs + [a for a in (args.vararg, args.kwarg) if a]
        self._visit_in(inner, [a.annotation for a in every] + [getattr(node, "returns", None)])
        self.scope = inner
        fn = self._enter("function")
        fn.bind(*(a.arg for a in every))
        self._visit_in(fn, body if isinstance(body, list) else [body])
        self.scope = outer

    def visit_FunctionDef(self, node) -> None:
        self._visit_in(self.scope, node.decorator_list)
        self.scope.bind(node.name)
        self._function(node, node.args, node.body)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node) -> None:
        self._function(node, node.args, node.body)

    def visit_ClassDef(self, node) -> None:
        self._visit_in(self.scope, node.decorator_list)
        self.scope.bind(node.name)
        outer = self.scope
        inner = self._type_params(node)
        self._visit_in(inner, node.bases + node.keywords)
        self.scope = inner
        cls = self._enter("class")
        cls.body = node.body
        for cls.stmt, stmt in enumerate(node.body):
            self._visit_in(cls, [stmt])
        self.scope = outer

    def _comprehension(self, node, results) -> None:
        first, *rest = node.generators
        self.visit(first.iter)
        outer = self.scope
        comp = self._enter("comprehension")
        self._visit_in(comp, [first.target, *first.ifs]
                       + [n for g in rest for n in (g.target, g.iter, *g.ifs)] + results)
        self.scope = outer

    def visit_ListComp(self, node) -> None:
        self._comprehension(node, [node.elt])

    visit_SetComp = visit_GeneratorExp = visit_ListComp

    def visit_DictComp(self, node) -> None:
        self._comprehension(node, [node.key, node.value])

    def visit_NamedExpr(self, node) -> None:
        self.visit(node.value)
        scope = self.scope
        while scope.kind == "comprehension":
            scope = scope.parent
        scope.bind(node.target.id)
        scope.use(node.target)

    def visit_Global(self, node) -> None:
        self.scope.globals.update(node.names)

    def visit_Nonlocal(self, node) -> None:
        self.scope.nonlocals.update(node.names)

    def visit_Import(self, node) -> None:
        self.scope.bind(*((a.asname or a.name).split(".")[0] for a in node.names))

    def visit_ImportFrom(self, node) -> None:
        self.scope.bind(*(a.asname or a.name for a in node.names if a.name != "*"))

    def visit_ExceptHandler(self, node) -> None:
        if node.name:
            self.scope.bind(node.name)
        self.generic_visit(node)

    def visit_MatchAs(self, node) -> None:
        if node.name:
            self.scope.bind(node.name)
        self.generic_visit(node)

    def visit_MatchStar(self, node) -> None:
        if node.name:
            self.scope.bind(node.name)

    def visit_MatchMapping(self, node) -> None:
        if node.rest:
            self.scope.bind(node.rest)
        self.generic_visit(node)

    def visit_Name(self, node) -> None:
        if not isinstance(node.ctx, ast.Load):
            self.scope.bind(node.id)
        self.scope.use(node)


def _resolved(node: ast.stmt) -> list[tuple[ast.Name, bool | None]]:
    """Each name node in one top-level statement with `_Scope.is_module`'s answer."""
    scopes = _Scopes()
    scopes.visit(node)
    return [(n, s.is_module(n)) for s in scopes.all for n in s.uses]


def _module_names(node: ast.stmt) -> list[ast.Name]:
    """Every name node in one top-level statement that Python resolves to the
    module: a read, a write at its own level, or a write a `global`
    declaration sends there (any other write binds its own scope). A use the
    source cannot decide is not one, so it is compared as written."""
    return [n for n, mod in _resolved(node) if mod]


def _global_reads(node: ast.stmt) -> set[str]:
    """The names a top-level statement may read from its module, by Python's
    scope rule (`_Scopes`): a name an inner scope binds is that scope's
    wherever it is read there, and the module's wherever it is read outside.
    A read the source cannot decide counts, so its binding must resolve."""
    return {n.id for n, mod in _resolved(node) if mod is not False and isinstance(n.ctx, ast.Load)}


def _undecided_reads(node: ast.stmt) -> set[str]:
    """The names a top-level statement reads where the source cannot say whose
    binding answers: `canonical` leaves them as written, so even an import-bound
    one must resolve to the reference files' origin."""
    return {n.id for n, mod in _resolved(node) if mod is None and isinstance(n.ctx, ast.Load)}


def _import_origin(node: ast.Import | ast.ImportFrom, name: str) -> tuple:
    """The module attribute an import line binds `name` to."""
    for a in node.names:
        if (a.asname or a.name).split(".")[0] == name:
            if isinstance(node, ast.ImportFrom):
                return (node.module, node.level, a.name)
            return (a.name if a.asname else a.name.split(".")[0],)
    raise KeyError(name)


def _origin_text(origin: tuple, plants_names: frozenset[str]) -> str:
    """One import origin as a dotted name: `from a import b` and `import a.b`
    are `a.b`; an attribute of tests/plants.py that file binds is its bare name."""
    if len(origin) == 1:
        return origin[0]
    module, level, attr = origin
    if (module, level) == (Path(PLANTS).stem, 0) and attr in plants_names:
        return attr
    return "." * level + (f"{module}." if module else "") + attr


def import_names(tree: ast.Module, plants_names: frozenset[str] = frozenset()) -> dict[str, str]:
    """Each name the file binds at top level only by imports of one origin,
    mapped to that origin as `_origin_text` spells it. A name also bound by an
    assignment or a def, or imported from two origins, is left out: which
    binding a read meets then depends on the order of execution, so it is
    compared as written."""
    seen: dict[str, set[str | None]] = {}
    for node in tree.body:
        for name in _binds(node):
            seen.setdefault(name, set()).add(
                _origin_text(_import_origin(node, name), plants_names)
                if isinstance(node, (ast.Import, ast.ImportFrom)) else None)
    return {k: next(iter(v)) for k, v in seen.items() if len(v) == 1 and None not in v}


class _Origins(ast.NodeTransformer):
    """Spells each use of an import-bound global (`names`, the nodes
    `_module_names` returns) as its origin, and an attribute read on it as one
    dotted name, so `X`, `_A.X` and `pkg.mod.X` reading one module attribute
    dump alike. A use an inner scope binds is left as written."""

    def __init__(self, reads: dict[str, str], names: set[int]):
        self.reads, self.names = reads, names

    def visit_Name(self, n: ast.Name) -> ast.AST:
        if id(n) in self.names and n.id in self.reads:
            return ast.Name(id=self.reads[n.id], ctx=n.ctx)
        return n

    def visit_Global(self, n: ast.Global) -> ast.AST:
        n.names = [self.reads.get(name, name) for name in n.names]
        return n

    def visit_Attribute(self, n: ast.Attribute) -> ast.AST:
        base = n.value
        n.value = self.visit(base)
        if n.value is not base and isinstance(n.value, ast.Name):
            return ast.Name(id=f"{n.value.id}.{n.attr}", ctx=n.ctx)
        return n


def canonical(node: ast.stmt, imports: dict[str, str]) -> str:
    """`ast.dump` of one top-level statement with every global it reads
    through an import spelled as that import's origin (`import_names`)."""
    if not any(n.id in imports for n in _module_names(node)):
        return ast.dump(node)
    node = copy.deepcopy(node)
    names = {id(n) for n in _module_names(node) if n.id in imports}
    return ast.dump(_Origins(imports, names).visit(node))


@functools.lru_cache(maxsize=2)
def _reference(tree: ast.Module, plants_names: frozenset[str]) -> tuple[dict, dict, dict]:
    """One reference tree's `import_names`, its import lines' origins and its
    other statements' canonical texts, each by bound name; kept per tree object."""
    imports = import_names(tree, plants_names)
    texts: dict[str, set[str]] = {}
    origins: dict[str, set[tuple]] = {}
    for node in tree.body:
        for name in _binds(node):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                origins.setdefault(name, set()).add(_import_origin(node, name))
            else:
                texts.setdefault(name, set()).add(canonical(node, imports))
    return imports, origins, texts


def copies(seam_tree: ast.Module, reference: list[ast.Module], plants_names: frozenset[str] = frozenset()
           ) -> list[ast.stmt]:
    """The top-level statements of a seam script that condition 4 refuses,
    against the `reference` trees (tests/features.py, tests/plants.py)."""
    is_import = lambda n: isinstance(n, (ast.Import, ast.ImportFrom))  # noqa: E731
    texts: dict[str, set[str]] = {}
    origins: dict[str, set[tuple]] = {}
    spelled: dict[str, set[str]] = {}
    for tree in reference:
        imports, tree_origins, tree_texts = _reference(tree, plants_names)
        for name, origin in imports.items():
            spelled.setdefault(name, set()).add(origin)
        for merged, one in ((origins, tree_origins), (texts, tree_texts)):
            for name, values in one.items():
                merged.setdefault(name, set()).update(values)
    plants_module = Path(PLANTS).stem
    seam_imports = import_names(seam_tree, plants_names)
    top: dict[str, list[ast.stmt]] = {}
    for node in seam_tree.body:
        for name in _binds(node):
            top.setdefault(name, []).append(node)
    # A global the seam script binds nowhere reads as the reference files spell it.
    spelling = {name: next(iter(o)) for name, o in spelled.items() if len(o) == 1 and name not in top}
    spelling.update(seam_imports)
    same = {id(n): n for n in seam_tree.body
            if not is_import(n) and any(canonical(n, spelling) in texts.get(b, ()) for b in _binds(n))}

    def resolves(binding: ast.stmt, name: str, written: bool) -> bool:
        if not is_import(binding):
            return id(binding) in same
        if name in seam_imports and not written:  # spelled as its origin, so the text comparison compared it
            return True
        origin = _import_origin(binding, name)
        return origin in origins.get(name, ()) or (origin == (plants_module, 0, name) and name in plants_names)

    changed = True
    while changed:  # dropping one statement can unresolve another's read: to a fixpoint
        changed = False
        for key, node in list(same.items()):
            written = _undecided_reads(node)
            if not all(resolves(b, g, g in written)
                       for g in _global_reads(node) - _binds(node) for b in top.get(g, ())):
                del same[key]
                changed = True
    return [n for n in seam_tree.body if id(n) in same]


def refusals(frozen_source: str, manifest: dict, seam_sources: dict[str, str], *,
             plants_source: str = "") -> list[str]:
    """Every refusal of the freeze, as text naming its condition: `span`
    (condition 1), `lines` (2), `seam` and `header` (3), `copy` (4). Empty
    when the tree keeps the freeze. `seam_sources` maps each
    tests/features_*.py path to its text; `plants_source` is tests/plants.py's
    text, empty where the tree has none."""
    out = []
    frozen_tree = frozen_parse(frozen_source)
    got = measure(frozen_source, frozen_tree)
    known = set(manifest["spans"])
    for sid in got["spans"]:
        if sid not in known:
            out.append(f"span: {FROZEN_SCRIPT} has span {sid!r}, which {MANIFEST} does not list; "
                       f"tests/features.py is frozen, so the section goes to a seam script "
                       f"(`--seam` names its home)")
    if got["lines"] > manifest["lines"]:
        out.append(f"lines: {FROZEN_SCRIPT} has {got['lines']} lines, above the {manifest['lines']} "
                   f"{MANIFEST} records; net the growth out, move the test to a seam script, or raise "
                   f"`lines` through budget-raise-gate")
    pins = manifest.get("seam_pins", {})
    seam_trees = {path: ast.parse(text) for path, text in seam_sources.items()}
    for path in sorted(seam_sources):
        seam = Path(path).stem[len("features_"):]
        if seam not in ALL_SEAMS:
            out.append(f"seam: {path} is named for no seam; the seams are {', '.join(ALL_SEAMS)}")
            continue
        if _names_frozen(seam_trees[path]):
            out.append(f"header: {path} imports or names tests/features.py; a seam script shares "
                       f"no process and no kill path with the frozen file")
        pinned = set(pins.get(path, []))
        for sid, h in homes(seam_sources[path], seam_trees[path]):
            if h != seam and sid not in pinned:
                out.append(f"seam: {path} holds span {sid!r}, whose home is tests/features_{h}.py")
    if seam_sources:
        plants_tree = ast.parse(plants_source)
        reference = [frozen_tree, plants_tree]
        plants_names = frozenset(b for n in plants_tree.body for b in _binds(n))
        for path in sorted(seam_sources):
            for node in copies(seam_trees[path], reference, plants_names):
                out.append(f"copy: {path}:{node.lineno} binds {', '.join(sorted(_binds(node)))}, a copy of a "
                           f"top-level binding of {FROZEN_SCRIPT} or {PLANTS}; import it from {PLANTS}, "
                           f"moving it there if {FROZEN_SCRIPT} still holds it")
    return out


def tree_refusals(root: Path = ROOT) -> list[str]:
    """`refusals` over the files at `root`."""
    manifest = json.loads((root / MANIFEST).read_text())
    seams = {str(p.relative_to(root)): p.read_text()
             for p in sorted((root / "tests").glob("features_*.py"))}
    plants = root / PLANTS
    return refusals((root / FROZEN_SCRIPT).read_text(), manifest, seams,
                    plants_source=plants.read_text() if plants.exists() else "")


def record(root: Path = ROOT) -> dict:
    """The manifest for the tree at `root`, keeping its existing pins."""
    path = root / MANIFEST
    old = json.loads(path.read_text()) if path.exists() else {}
    new = measure((root / FROZEN_SCRIPT).read_text())
    new["seam_pins"] = old.get("seam_pins", {})
    return {"lines": new["lines"], "seam_pins": new["seam_pins"], "spans": new["spans"]}


def main(argv: list[str]) -> int:
    if argv[:1] == ["--check"]:
        bad = tree_refusals()
        for line in bad:
            print(line)
        print(f"FEATURES FREEZE: {'REFUSED' if bad else 'HOLDS'} ({len(bad)} refusal(s))")
        return 1 if bad else 0
    if argv[:1] == ["--seam"] and len(argv) == 2:
        for sid, h in homes(Path(argv[1]).read_text()):
            print(f"{h}\t{sid}")
        return 0
    if argv[:1] == ["--record"]:
        (ROOT / MANIFEST).write_text(json.dumps(record(), indent=1) + "\n")
        return 0
    print(__doc__.strip().splitlines()[-1].strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
