#!/usr/bin/env python3
"""Print one audit universe, one item per line, so a finder can report `universe=N examined=n`.

Usage: python3 -I tools/audit/enumerate.py <universe> [--repo DIR] [options]
  d0-grid [--plane price-weather]   tests/profiles.py price x weather, x zones x dhw x plant x horizon
  d0-modules             package-internal import closure of optimizer.py + dhw_planner.py, plus coordinator.py
  d1-lifecycle           async_track_* / async_call_later / listener / task registrations and the entry points
  d1-stores              store_schema.py DOMAINS keys, and one `upgrade` line per earlier *_STORE_VERSION /
                         CONFIG_ENTRY_VERSION step
  d1-inputs              every configured entity slot: a config_flow.py `_F` key behind an entity selector,
                         and each key entry_config.py's FACTORY_KEPT keeps as an entity assignment
  d1-solve-state         every `self.<attr>` the solve-thread entries (SOLVE_FNS) touch
  d1-excepts             every except handler, broad or narrow
  d1-parsers             defs named *parse*, and json.loads / .json() / async_subscribe sites
  d2-identities [--cells | --emitter-configs]   dev/audit/config/identities.json, one line per identity; --cells crosses each
                         with its grid (population axes, tests/golden.py SCENARIOS, or levels the register states);
                         --emitter-configs prints JSON mapping each presets.py EMITTERS level to its config keys
  d3-sites [--state S] [--by-file] [--ast]   the mutation universe, `<file>:<line> <kind> <state>`, joined
                         to the ledger through tests/mutation_table.py's own `inventory` and
                         `disposition_matches`; state `debt:D3-s<k>` is an accepted gap or recorded survivor
                         routed to that D3 seat (`--state debt` all seats); --ast is the ledger-free fallback
  d8-cells               strings.json entity name / state / attribute, once per translation file
  d9-collections         coordinator.py `self.<attr>` bound to a container, once per class and attribute
  d9-attributes          classes defining or assigning extra_state_attributes
  d9-solves              calls of the solver entry, then of each function holding one, to a fixed point
  d12-cells [--pairs]    every level `check_scopes.py --population` reads, each level one of its NO-READ
                         axes declares in objective.json, the card and the blueprints
                         (--pairs: every pair of levels from two axes), each `not run` until a ledger row
  --ledger TSV           with any universe: each line beside its ledger row's asserting test, or `not run`
                         (rows: item, test; for d12-cells: cell, source, test); a row naming no item,
                         an unlisted source or no test is refused
  d12-installs [--markdown | --installs]   the supported-installs table of docs/setup.md, one line per cell
                         (`installs <row>\t<column>=<cell>`), each computed from the production gate its row in
                         dev/audit/config/supported_installs.json names, over every subset of the axes and every
                         control level; --markdown prints the docs block, --installs the null control's installs
  d14-classes [--status open]   dev/audit/config/bugclasses.json entries that carry a status
  d15-installs           dev/audit/config/bundles.json, one line per bundle an install sent
  d16-writes [--cells]   every call of, or reference to, `services.async_call` or the write door's senders (`write ... domain=<literal>`,
                         `domain=?` when the domain is no literal; a literal on READ_ONLY_DOMAINS is no write)
                         and every `log_held` site; --cells crosses each with the plan states of STATES, and
                         refuses unless const.py's PUMP_DUTY_MODES equal the duty modes those states name
  d17-features [--kind K]   services.yaml keys, strings.json steps/fields/entities, blueprints; --kind prints
                         the lines of one prefix (KINDS)
  --seat-counts          `<seat> <step> <lines>` for each step whose enumerator runs per seat (D5, D6, D15):
                         where it prints 0, that seat's universe of 0 stands (audit-find.js, `standing`)
  --briefs               the acceptance of a brief that names a universe: every `enumerate.py <universe>`
                         a dev/governance/dimensions/D*.md cites, with its --cells or --pairs, runs
                         non-empty; an unknown universe or a tree citing none is refused
Stdout is the universe only (deterministic, sorted; `wc -l` is its size); a second identical item on
one line gets a ` #2` suffix so no two lines are equal. Diagnostics go to stderr.
Exit 0 on success. Exit 2 with a message on stderr when a source is missing or yields zero items: an
empty universe is a refusal, never a pass.
Null control: --self-test runs every universe on the live tree (>=1 line, sorted, no duplicates).
Per universe it plants a fake repo (--repo) whose count it states, deletes one item and reads the
count move, then empties or removes the source and reads the refusal. It prints `SELF-TEST passed (N
arms)` or names the failing arm and exits 1. It runs in a bare python3 (the governance job installs
nothing), so it leaves out PRODUCTION's universes. Their gates import the integration and its
requirements. tests/doc_claims.py runs their arms as self_test(production=True), which `--self-test
--production` runs from an interpreter the integration imports in.
"""
import argparse, ast, collections, collections.abc, contextlib, dataclasses, importlib, inspect, io, itertools, json, os, re, shutil, subprocess, sys, tempfile, types
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "classes"))
from service_calls import domain_node, door_names, sender  # noqa: E402

PKG = "custom_components/heatpump_optimizer"
OBJECTIVE, IDENTITIES, BUNDLES = "dev/audit/config/objective.json", "dev/audit/config/identities.json", "dev/audit/config/bundles.json"
# D16.md's plan states, one axis: (state, the duty mode it runs under). A seat adds rows, never drops one.
STATES = (("idle", "control"), ("min-cold-tank", "control"), ("partial", "control"), ("full", "control"),
          ("dhw-only", "control"), ("both", "control"), ("boost-partial", "control"), ("disinfection", "control"),
          ("baseline", "control"), ("restart", "control"), ("upgrade", "control"), ("unavailable", "control"),
          ("observe", "observe"), ("off", "off"))
# service domains whose calls read and never command an entity
READ_ONLY_DOMAINS = ("weather",)
# d17-features' line prefixes; dev/audit/config/scopes.json's D17 `kind` axis is held equal by check_scopes.py
KINDS = ("service", "config-step", "config-field", "options-step", "option", "entity", "blueprint")
# D0.md step 4's axes; the last two plants are the cells round 10's escapes showed no seat drove
TOPOLOGY, DHW, HORIZON_H = ("single-zone", "two-zone"), ("dhw", "no-dhw"), (6, 24, 48)
PLANT = ("plain", "valve-storage", "wood", "manual-valve-buffer", "flow-setpoint-behind-valve")
USER_PLATFORMS = ("switch", "button", "climate", "datetime", "number", "select")
LIFE_CALLS = {"async_call_later", "async_on_unload", "async_create_task", "async_create_background_task",
              "async_add_executor_job", "async_listen", "async_listen_once", "add_update_listener"}
ENTRY_FNS = ("async_setup", "async_setup_entry", "async_unload_entry", "async_remove_entry",
             "async_migrate_entry", "async_update_options")
# D1.md step 4's executor dispatchers, D9.md's solver entry, and what counts as a retained collection
SOLVE_FNS, EXECUTOR_DISPATCHERS = ("_await_off_loop", "_await_optimize"), ("_await_off_loop", "_await_optimize")
SOLVER_ENTRY = "_multi_start_minimize"
CONTAINERS = {"dict", "list", "set", "deque", "defaultdict", "OrderedDict", "Counter"}
# decision 0018 section 1: the four sources that examine a generality cell
SOURCES = ("simulation", "bundle", "install-report", "property-test")


class Refuse(Exception):
    pass


def pkg_files(repo):
    return sorted((repo / PKG).glob("*.py"))


def rel(repo, p):
    return p.relative_to(repo).as_posix()


def parse(p):
    return ast.parse(p.read_text())  # a missing source is an OSError, which run() refuses


def scoped(tree):
    """Like walk, but a def/class node's children see the def's dotted name."""
    def go(node, q):
        for c in ast.iter_child_nodes(node):
            yield c, q
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                yield from go(c, c.name if q == "<module>" else f"{q}.{c.name}")
            else:
                yield from go(c, q)
    yield from go(tree, "<module>")


def fname(call):
    f = call.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""


def const_assign(tree, name):
    """The value node of a module-level `name = ...` / `name: T = ...`, or None."""
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets):
            return n.value
        if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == name and n.value:
            return n.value


def d16(repo, cells=False, **_):
    out = []
    for p in pkg_files(repo):
        tree = parse(p)
        calls, door = {id(n.func): n for n in ast.walk(tree) if isinstance(n, ast.Call)}, door_names(tree)
        for n, q in scoped(tree):
            if sender(n, door) is not None:
                # a reference handed on uncalled is a writer too: its domain is whatever the receiver passes
                c = calls.get(id(n))
                arg = c and domain_node(c, door)
                dom = arg.value if isinstance(arg, ast.Constant) and isinstance(arg.value, str) else "?"
                if dom not in READ_ONLY_DOMAINS:
                    out.append(f"write {rel(repo, p)}:{n.lineno} {q} domain={dom}")
            if isinstance(n, ast.Call) and fname(n) == "log_held":
                out.append(f"hold {rel(repo, p)}:{n.lineno} {q}")
    if cells:
        v = const_assign(parse(repo / PKG / "const.py"), "PUMP_DUTY_MODES")
        modes, named = {e.value for e in getattr(v, "elts", []) if isinstance(e, ast.Constant)}, {d for _, d in STATES}
        if modes != named:
            raise Refuse(f"const.py PUMP_DUTY_MODES {sorted(modes)} are not the duty modes STATES names {sorted(named)}: "
                         "a duty mode with no plan state is unrowed, and a state under no duty mode cannot run")
        out = [f"{s} | {name}" for s in out for name, _ in STATES]
    return out


def d17(repo, kind=None, **_):
    out, base = [], repo / PKG
    out += [f"service {m}" for m in re.findall(r"^([a-z_]+):", (base / "services.yaml").read_text(), re.M)]
    s = json.loads((base / "strings.json").read_text())
    for sec, kstep, kfield in (("config", "config-step", "config-field"), ("options", "options-step", "option")):
        for step, body in s.get(sec, {}).get("step", {}).items():
            out.append(f"{kstep} {step}")
            out += [f"{kfield} {step}.{k}" for k in (body.get("data") or {})]
            for sbody in (body.get("sections") or {}).values():
                out += [f"{kfield} {step}.{k}" for k in (sbody.get("data") or {})]
    ent = s.get("entity", {})
    out += [f"entity {pl}.{k}" for pl in USER_PLATFORMS for k in ent.get(pl, {})]
    out += [f"blueprint {b}" for b in sorted(tracked(repo)) if b.startswith("blueprints/")]
    stray = sorted({l.split(" ", 1)[0] for l in out} - set(KINDS))
    if stray:
        raise Refuse(f"d17-features prints a prefix KINDS does not name: {stray}")
    return [l for l in out if not kind or l.split(" ", 1)[0] == kind]


def d14(repo, status=None, **_):
    p = repo / "dev/audit/config/bugclasses.json"
    return [f"{v['status']} {v.get('kind', '?')} {k}" for k, v in json.loads(p.read_text()).items()
            if isinstance(v, dict) and "status" in v and status in (None, v["status"])]


def d0grid(repo, plane=None, **_):
    tree = parse(repo / "tests/profiles.py")
    lits = {}
    for fn in ("prices", "weather"):
        lits[fn] = sorted({c.value for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == fn
                           for n in ast.walk(f) if isinstance(n, ast.Compare) and isinstance(n.left, ast.Name)
                           and n.left.id == "profile" for c in n.comparators if isinstance(c, ast.Constant)})
    pw = [f"{a}/{b}" for a in lits["prices"] for b in lits["weather"]]
    if plane == "price-weather":
        return pw
    return [f"{x}/{t}/{d}/{pl}/{h}h" for x in pw for t in TOPOLOGY for d in DHW for pl in PLANT for h in HORIZON_H]


def imports(path, base):
    out = set()
    for n in ast.walk(parse(path)):
        names = []
        if isinstance(n, ast.ImportFrom):
            if n.level == 1 and n.module:
                names = [n.module.split(".")[0]]
            elif n.level == 1:
                names = [a.name for a in n.names]
            elif n.level == 0 and n.module and n.module.startswith(PKG.replace("/", ".")):
                tail = n.module[len(PKG):].lstrip(".")
                names = [tail.split(".")[0]] if tail else [a.name for a in n.names]
        elif isinstance(n, ast.Import):
            names = [a.name[len(PKG) + 1:].split(".")[0] for a in n.names if a.name.startswith(PKG.replace("/", ".") + ".")]
        out |= {x for x in names if (base / f"{x}.py").is_file()}
    return out


def d0modules(repo, **_):
    base = repo / PKG
    seen, todo = set(), ["optimizer", "dhw_planner"]
    while todo:
        m = todo.pop()
        if m not in seen:
            seen.add(m)
            todo += sorted(imports(base / f"{m}.py", base))
    if not (base / "coordinator.py").is_file():
        raise Refuse(f"missing source {base / 'coordinator.py'}")
    return [f"{PKG}/{m}.py" for m in seen | {"coordinator"}]


def d1stores(repo, **_):
    out = []
    st = parse(repo / PKG / "store_schema.py")
    d = const_assign(st, "DOMAINS")
    if not isinstance(d, ast.Dict):
        raise Refuse("no DOMAINS dict literal in store_schema.py")
    for k in d.keys:
        if isinstance(k, ast.Constant):
            out.append(f"store {k.value}")
        elif isinstance(k, ast.Name):
            v = const_assign(st, k.id)
            out.append(f"store {v.value if isinstance(v, ast.Constant) else k.id}")
    for p in pkg_files(repo):
        r = rel(repo, p)
        for n in parse(p).body:
            tg = n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else getattr(n, "target", None)
            if isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(tg, ast.Name) and isinstance(n.value, ast.Constant) \
                    and type(n.value.value) is int and (tg.id.endswith("STORE_VERSION") or (tg.id == "CONFIG_ENTRY_VERSION" and p.name == "const.py")):
                v = n.value.value
                out += [f"upgrade {r}:{tg.id} v{k}->{v}" for k in range(1, v)] or [f"upgrade {r}:{tg.id} v{v} (no earlier version)"]
    return out


def d1excepts(repo, **_):
    out = []
    for p in pkg_files(repo):
        for n, q in scoped(parse(p)):
            if isinstance(n, ast.ExceptHandler):
                ts = n.type.elts if isinstance(n.type, ast.Tuple) else [n.type]
                broad = n.type is None or any(isinstance(t, ast.Name) and t.id in ("Exception", "BaseException") for t in ts)
                out.append(f"{rel(repo, p)}:{n.lineno} {'broad' if broad else 'narrow'} {q}")
    return out


def d1life(repo, **_):
    out = []
    for p in pkg_files(repo):
        t = parse(p)
        for n, q in scoped(t):
            if isinstance(n, ast.Call):
                k = fname(n)
                if k.startswith("async_track_") or k in LIFE_CALLS:
                    out.append(f"{k} {rel(repo, p)}:{n.lineno} {q}")
        if p.name == "__init__.py":
            out += [f"entry {n.name}" for n in t.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in ENTRY_FNS]
    return out


def d3(repo, state=None, by_file=False, ast_only=False, **_):
    rows = []  # (file, "file:line kind", state)
    if ast_only:
        for p in pkg_files(repo):
            for n, _q in scoped(parse(p)):
                k = ("if" if isinstance(n, ast.If) else "ifexp" if isinstance(n, ast.IfExp) else "except" if isinstance(n, ast.ExceptHandler)
                     else "minmax" if isinstance(n, ast.Call) and fname(n) in ("min", "max", "clip") else None)
                if k:
                    rows.append((rel(repo, p), f"{rel(repo, p)}:{n.lineno} {k}", None))
    else:
        mt = repo / "tests/mutation_table.py"
        if not mt.is_file():
            raise Refuse(f"missing source {mt} (use --ast for the ledger-free fallback)")
        sys.path.append(str(repo / "tests"))
        with contextlib.redirect_stdout(sys.stderr):
            import mutation_table as m
            b, inv = m.load_budgets(), m.inventory()
        kb, tr, sv = b.get("killed_by", {}), b.get("survivor_triage", {}), m.load_survivors()
        for s in inv:
            a = s["anchor"]
            st = "killed" if m.disposition_matches(kb.get(a), s) else "triaged" if m.disposition_matches(tr.get(a), s) else "unrecorded"
            # test debt routed to a D3 seat: an accepted gap, or a recorded survivor on its own line, owned debt:D3-s<k>
            owner = (tr.get(a) or {}).get("owner") if st == "triaged" and tr[a].get("verdict") == "gap" else \
                (sv.get(a) or {}).get("owner") if st == "unrecorded" and (sv.get(a) or {}).get("old") == s["old"] else None
            if isinstance(owner, str) and owner.startswith("debt:D3-"):
                st = owner
            if state in (None, st) or (state == "debt" and st.startswith("debt:")):
                rows.append((s["file"], f"{s['file']}:{s['line']} {s['kind']}", st))
    if by_file:
        c = collections.Counter(f for f, _l, _s in rows)
        if ast_only:
            return [f"{f} {c[f]}" for f in c]
        return [f"{f} {c[f]} " + " ".join(str(sum(1 for r in rows if r[0] == f and r[2].split(":")[0] == s)) for s in ("killed", "triaged", "unrecorded", "debt")) for f in c]
    return [f"{l} {s}" if s else l for _f, l, s in rows]



def flow_slots(repo):
    """The keys config_flow.py's `_F` rows offer through an entity selector: a row whose widget is a
    call of EntitySelector or of a def returning one, its key a name or a comprehension's loop name
    over a tuple of names. An entity selector in no such row is refused: the census would be short."""
    t = parse(repo / PKG / "config_flow.py")
    defs = [d for d in ast.walk(t) if isinstance(d, (ast.FunctionDef, ast.AsyncFunctionDef))]
    fac = {d.name for d in defs if any(isinstance(r, ast.Return) and isinstance(r.value, ast.Call)
                                       and fname(r.value) == "EntitySelector" for r in ast.walk(d))}
    # The renderer of setting_ranges.py's rows: what it draws is counted there (``table_slots``).
    drawn = [d for d in defs if d.name == "_widget"] + [
        n for n in t.body if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", None) == "_BUILT"]
    inside = {id(n) for d in [*(d for d in defs if d.name in fac), *drawn] for n in ast.walk(d)}
    loops = {}  # id(an _F call) -> {loop name: [the tuple's names]}
    for c in ast.walk(t):
        if isinstance(c, (ast.GeneratorExp, ast.ListComp, ast.SetComp)):
            b = {g.target.id: [e.id for e in g.iter.elts] for g in c.generators if isinstance(g.target, ast.Name)
                 and isinstance(g.iter, (ast.Tuple, ast.List)) and all(isinstance(e, ast.Name) for e in g.iter.elts)}
            loops.update({id(n): b for n in ast.walk(c.elt)})
    keys, rows = [], set()
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and fname(n) == "_F":
            a = {**dict(zip(("step", "key", "default", "widget"), n.args)), **{k.arg: k.value for k in n.keywords}}
            w, k = a.get("widget"), a.get("key")
            if isinstance(w, ast.Call) and (fname(w) in fac or fname(w) == "EntitySelector"):
                rows.add(id(w))
                if not isinstance(k, ast.Name):
                    raise Refuse(f"config_flow.py:{n.lineno}: an entity selector row whose key is no name")
                keys += loops.get(id(n), {}).get(k.id) or [k.id]
    for n in ast.walk(t):
        if isinstance(n, ast.Call) and id(n) not in inside and id(n) not in rows and (fname(n) in fac or fname(n) == "EntitySelector"):
            raise Refuse(f"config_flow.py:{n.lineno}: an entity selector outside an `_F` row is in no census")
    return keys + table_slots(repo)


#: The field kinds of setting_ranges.py that are an entity selector: the calls, and the constants holding one.
TABLE_ENTITY_FIELDS = ("Entity", "Slot", "FLAG", "SCENARIO_ENTITY")


def table_slots(repo):
    """The keys setting_ranges.py's `Row`s offer through an entity field: a `c.CONF_...` name, a comprehension's
    loop name over a tuple of them, or a parameter of the function holding the row, read from its every call."""
    path = repo / PKG / "setting_ranges.py"
    if not path.exists():
        return []
    t = parse(path)
    name = lambda n: n.attr if isinstance(n, ast.Attribute) else None
    bound = {}  # id(a Row call) -> {loop or parameter name: [the keys it stands for]}
    for n in ast.walk(t):
        if isinstance(n, ast.GeneratorExp):
            at = {g.target.id: [name(e) for e in g.iter.elts] for g in n.generators
                  if isinstance(g.target, ast.Name) and isinstance(g.iter, (ast.Tuple, ast.List))}
            bound.update({id(x): {**bound.get(id(x), {}), **at} for x in ast.walk(n.elt)})
        elif isinstance(n, ast.FunctionDef):
            calls = [c for c in ast.walk(t) if isinstance(c, ast.Call) and fname(c) == n.name]
            at = {p.arg: [name(c.args[i]) for c in calls] for i, p in enumerate(n.args.args)}
            bound.update({id(x): {**at, **bound.get(id(x), {})} for x in ast.walk(n)})
    keys = []
    for n in ast.walk(t):
        if not (isinstance(n, ast.Call) and fname(n) == "Row" and len(n.args) >= 4):
            continue
        key, field = n.args[1], n.args[3]
        if (fname(field) if isinstance(field, ast.Call) else getattr(field, "id", None)) not in TABLE_ENTITY_FIELDS:
            continue
        found = [name(key)] if name(key) else bound.get(id(n), {}).get(getattr(key, "id", None))
        if not found or None in found:
            raise Refuse(f"setting_ranges.py:{n.lineno}: an entity row whose key is no name")
        keys += found
    return keys


def wiring_slots(repo):
    """The keys entry_config.py's FACTORY_KEPT keeps for the reason its one comprehension gives (an
    entity assignment): the const.py names that comprehension's startswith/endswith tests select,
    and the dict entries FACTORY_KEPT spreads that give the same reason. Another test is refused."""
    t = parse(repo / PKG / "entry_config.py")
    fk = const_assign(t, "FACTORY_KEPT")
    comps = [c for c in ast.walk(fk) if isinstance(c, ast.DictComp)] if fk else []
    if len(comps) != 1 or not isinstance(comps[0].value, ast.Constant) or not isinstance(comps[0].generators[0].target, ast.Tuple):
        raise Refuse("entry_config.py: no FACTORY_KEPT holding one comprehension over (name, key): re-read the entity rule")
    c = comps[0]
    reason, (nv, kv) = c.value.value, [e.id for e in c.generators[0].target.elts]
    tests = []
    for e in [x for i in c.generators[0].ifs for x in (i.values if isinstance(i, ast.BoolOp) else [i])]:
        if isinstance(e, ast.Call) and fname(e) == "isinstance" and getattr(e.args[0], "id", None) == kv:
            continue
        if not (isinstance(e, ast.Call) and fname(e) in ("startswith", "endswith") and isinstance(e.func.value, ast.Name)
                and e.func.value.id in (nv, kv) and len(e.args) == 1 and isinstance(e.args[0], (ast.Constant, ast.Tuple))):
            raise Refuse(f"entry_config.py:{e.lineno}: FACTORY_KEPT's entity rule holds a test this census cannot read")
        tests.append((e.func.value.id == nv, fname(e), ast.literal_eval(e.args[0])))
    keys = []
    for n in parse(repo / PKG / "const.py").body:
        tg = n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else getattr(n, "target", None)
        v = getattr(n, "value", None)
        if isinstance(tg, ast.Name) and isinstance(v, ast.Constant) and isinstance(v.value, str) \
                and all(getattr(tg.id if on_name else v.value, how)(arg) for on_name, how, arg in tests):
            keys.append(tg.id)
    for d in [x for x in ast.walk(fk) if isinstance(x, ast.Dict)]:
        for k, v in zip(d.keys, d.values):
            src = const_assign(t, v.id) if k is None and isinstance(v, ast.Name) else None
            pairs = zip(src.keys, src.values) if isinstance(src, ast.Dict) else [(k, v)] if k is not None else []
            keys += [kk.attr if isinstance(kk, ast.Attribute) else kk.id for kk, vv in pairs
                     if isinstance(kk, (ast.Attribute, ast.Name)) and isinstance(vv, ast.Constant) and vv.value == reason]
    return keys


def d1inputs(repo, **_):
    """Step 3's inputs: every configured entity slot, by what the code treats as one: a key the
    options flow offers through an entity selector, or one a factory reset keeps as an entity
    assignment. A key in both prints once."""
    return [f"input {k}" for k in sorted(set(flow_slots(repo)) | set(wiring_slots(repo)))]


def d1solve(repo, **_):
    """Step 4's reads: coordinator-owned state passed into executor dispatchers (_await_off_loop/_await_optimize)."""
    tree = parse(repo / PKG / "coordinator.py")
    candidates = []
    for item in tree.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            candidates.append(item)
        elif isinstance(item, ast.ClassDef):
            candidates.extend(m for m in item.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)))
    out, found = set(), set()
    tracked_locals = {"experiment", "model", "solve_optimizer"}
    for n in candidates:
        dispatched = [
            c for c in ast.walk(n)
            if isinstance(c, ast.Call) and fname(c) in EXECUTOR_DISPATCHERS and c.args
        ]
        if not dispatched:
            continue
        owns_state = any(
            (isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name)
             and sub.value.id in ("self", "coord") and sub.attr.startswith("_"))
            or (isinstance(sub, ast.Name) and sub.id in tracked_locals)
            for c in dispatched for arg in c.args for sub in ast.walk(arg)
        )
        if not owns_state:
            continue
        found.add(n.name)
        for a in ast.walk(n):
            if isinstance(a, ast.Attribute) and isinstance(a.value, ast.Name) and a.value.id in ("self", "coord"):
                out.add(f"{n.name} {a.value.id}.{a.attr}")
            elif isinstance(a, ast.Name) and a.id in tracked_locals:
                out.add(f"{n.name} {a.id}")
    if not found:
        raise Refuse(
            f"coordinator.py has no function passing coordinator-owned state to {list(EXECUTOR_DISPATCHERS)}: "
            "the executor boundary moved, re-point EXECUTOR_DISPATCHERS"
        )
    return sorted(out)


def d1parsers(repo, **_):
    """Step 6's parsers: a def whose name holds `parse`, and each json.loads / .json() / async_subscribe site."""
    out = []
    for p in pkg_files(repo):
        for n, q in scoped(parse(p)):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and "parse" in n.name:
                out.append(f"def {rel(repo, p)}:{n.lineno} {n.name}")
            if isinstance(n, ast.Call):
                f, k = n.func, fname(n)
                if k == "loads" and isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "json":
                    out.append(f"json {rel(repo, p)}:{n.lineno} {q}")
                elif k == "json" and isinstance(f, ast.Attribute) and not n.args:
                    out.append(f"response {rel(repo, p)}:{n.lineno} {q}")
                elif k == "async_subscribe":
                    out.append(f"subscribe {rel(repo, p)}:{n.lineno} {q}")
    return out


def tracked(repo):
    r = subprocess.run(["git", "ls-files"], cwd=repo, capture_output=True, text=True)
    fs = r.stdout.split("\n") if r.returncode == 0 and (repo / ".git").exists() else []
    return {f for f in fs if f} or {rel(repo, Path(d) / f) for d, _, names in os.walk(repo) for f in names}


def population_axes(repo):
    """{axis: [levels]} as `check_scopes.py --population` reads them, by its own reader, and the
    two totals it prints; a binary axis key is its own axis with levels present and absent. An
    axis it prints NO-READ is an axis all the same once its row declares `levels` (the continuous
    ones: no source holds them), and both totals are raised by what those levels add."""
    obj = repo / OBJECTIVE
    sys.path.append(str(Path(__file__).resolve().parent))
    import check_scopes
    spec = json.loads(obj.read_text()).get("population", [])
    lines, ok = check_scopes.population(spec, tracked(repo), lambda f: (repo / f).read_text())
    if not ok:
        raise Refuse("the population is unreadable: " + "; ".join(l for l in lines if l.startswith("UNREADABLE")))
    declared = {a.get("axis"): [str(k) for k in a["levels"]] for a in spec if a.get("levels")}
    axes, totals, added = {}, {}, []
    for l in lines:
        if "\t" not in l:
            k, _, v = l.partition(": ")
            totals[k] = int(v)
            continue
        name, _, rest = l.partition("\t")
        n, _, lv = rest.partition("\t")
        if n == "NO-READ" and name in declared:
            axes[name] = declared[name]
            added.append(len(declared[name]))
            print(f"NO-READ axis {name}: its cells are the levels {OBJECTIVE} declares, which no reader compares with their source", file=sys.stderr)
        elif n == "NO-READ":
            print(f"NO-READ axis {name}: no cell until {OBJECTIVE} declares its levels", file=sys.stderr)
        elif n.endswith("binary axes"):
            axes.update({k: ["absent", "present"] for k in lv.split(",")})
        else:
            axes[name] = lv.split(",")
    totals["PAIRS"] += totals["LEVELS"] * sum(added) + (sum(added) ** 2 - sum(n * n for n in added)) // 2
    totals["LEVELS"] += sum(added)
    return axes, totals


def golden_scenarios(repo):
    v = const_assign(parse(repo / "tests/golden.py"), "SCENARIOS")
    return [k.value for k in getattr(v, "keys", []) if isinstance(k, ast.Constant)]


def d2(repo, cells=False, **_):
    """The identity register, one line per identity, or under --cells one per identity and
    grid cell. A grid axis is a population axis by name, `golden` (tests/golden.py SCENARIOS),
    or an inline {"axis", "levels"} the register states because no source holds it."""
    p = repo / IDENTITIES
    rows, out, pop = json.loads(p.read_text()).get("identities", []), [], None
    for r in rows:
        if not (re.fullmatch(r"M\d+", str(r.get("step"))) and r.get("id") and r.get("identity") and r.get("grid")):
            raise Refuse(f"{IDENTITIES}: an identity needs step, id, identity and a non-empty grid: {r}")
        grid = []
        for g in r["grid"]:
            if isinstance(g, dict):
                name, lv = g.get("axis"), g.get("levels")
            elif g == "golden":
                name, lv = g, golden_scenarios(repo)
            else:
                pop = pop or population_axes(repo)[0]
                name, lv = g, pop.get(g)
            if not lv:
                raise Refuse(f"{IDENTITIES}: identity {r['id']} names grid axis {name!r}, which has no level")
            grid.append((name, lv))
        if not cells:
            out.append(f"{r['step']} {r['id']} grid=" + "x".join(n for n, _ in grid))
            continue
        combos = [[]]
        for name, lv in grid:
            combos = [c + [f"{name}={x}"] for c in combos for x in lv]
        out += [f"{r['step']} {r['id']} | " + " ".join(c) for c in combos]
    return out


# Uniform config-entry mapping for each presets.py EMITTERS level (D2.M5 booked-against-metered).
EMITTER_CONFIGS = {
    "floor": {"lower_floor_emitter": "floor", "upper_floor_emitter": "floor"},
    "radiators": {"lower_floor_emitter": "radiators", "upper_floor_emitter": "radiators"},
}


def emitter_configs(repo):
    """Return a copy of EMITTER_CONFIGS after verifying it matches presets.py:EMITTERS and const.py keys."""
    repo = Path(repo)
    try:
        pt, ct = parse(repo / PKG / "presets.py"), parse(repo / PKG / "const.py")
    except OSError as e:
        raise Refuse(f"missing or unreadable source: {e}")
    em = const_assign(pt, "EMITTERS")
    if not isinstance(em, (ast.Tuple, ast.List)):
        raise Refuse("presets.py: no EMITTERS tuple/list literal")
    from_const = {
        a.asname or a.name: a.name
        for n in pt.body
        if isinstance(n, ast.ImportFrom) and n.level == 1 and n.module == "const"
        for a in n.names
    }
    levels = []
    for e in em.elts:
        if isinstance(e, ast.Constant):
            v = e
        elif isinstance(e, ast.Name):
            v = const_assign(pt, e.id)
            if v is None and e.id in from_const:
                v = const_assign(ct, from_const[e.id])
        else:
            v = None
        if not isinstance(v, ast.Constant) or not isinstance(v.value, str):
            raise Refuse(f"presets.py: unreadable EMITTERS element {ast.dump(e)}")
        levels.append(v.value)
    if set(levels) != set(EMITTER_CONFIGS):
        raise Refuse(f"presets.py EMITTERS {sorted(levels)} are not the keys EMITTER_CONFIGS maps {sorted(EMITTER_CONFIGS)}")
    keys = []
    for sym in ("CONF_LOWER_EMITTER", "CONF_UPPER_EMITTER"):
        v = const_assign(ct, sym)
        if not isinstance(v, ast.Constant) or not isinstance(v.value, str):
            raise Refuse(f"const.py: missing string constant {sym}")
        keys.append(v.value)
    for lvl, cfg in EMITTER_CONFIGS.items():
        if set(cfg) != set(keys) or any(cfg[k] != lvl for k in keys):
            raise Refuse(f"EMITTER_CONFIGS[{lvl!r}] must map {sorted(keys)} to {lvl!r}, got {cfg!r}")
    return {lvl: dict(EMITTER_CONFIGS[lvl]) for lvl in sorted(EMITTER_CONFIGS)}


def d8(repo, **_):
    """Entity by state by language: every name, state, attribute and attribute state strings.json
    declares under `entity`, once per translation file (a file lacking the key is still a cell)."""
    sj, tr = repo / PKG / "strings.json", repo / PKG / "translations"
    langs = sorted(f.stem for f in tr.glob("*.json"))  # no translation file is no cell, which run() refuses
    facets = []
    for pl, ents in json.loads(sj.read_text()).get("entity", {}).items():
        for k, body in ents.items():
            facets.append(f"{pl}.{k} name")
            facets += [f"{pl}.{k} state={s}" for s in body.get("state", {})]
            for a, ab in body.get("state_attributes", {}).items():
                facets.append(f"{pl}.{k} attr={a}")
                facets += [f"{pl}.{k} attr={a}:state={s}" for s in (ab.get("state", {}) if isinstance(ab, dict) else {})]
    return [f"{lang} {f}" for f in facets for lang in langs]


def d9collections(repo, **_):
    """Every `self.<attr>` of a coordinator.py class bound to a container literal, comprehension
    or constructor, once per class and attribute, at its first binding."""
    first = {}
    for n, q in scoped(parse(repo / PKG / "coordinator.py")):
        tg = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) and n.value else []
        v = getattr(n, "value", None)
        kind = ({ast.Dict: "dict", ast.List: "list", ast.Set: "set", ast.DictComp: "dict", ast.ListComp: "list", ast.SetComp: "set"}.get(type(v))
                or (fname(v) if isinstance(v, ast.Call) and fname(v) in CONTAINERS else None))
        for t in tg:
            if kind and isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self" and "." in q:
                first.setdefault(f"{q.split('.')[0]}.{t.attr}", f"{kind} {PKG}/coordinator.py:{n.lineno}")
    return [f"{k} {v}" for k, v in first.items()]


def d9attributes(repo, **_):
    """Every class that publishes attributes: one defining or assigning `extra_state_attributes`."""
    out = []
    for p in pkg_files(repo):
        for c in ast.walk(parse(p)):
            if isinstance(c, ast.ClassDef) and any(
                    (isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name == "extra_state_attributes")
                    or (isinstance(m, (ast.Assign, ast.AnnAssign)) and any(isinstance(t, ast.Name) and t.id == "_attr_extra_state_attributes"
                                                                          for t in (m.targets if isinstance(m, ast.Assign) else [m.target])))
                    for m in c.body):
                out.append(f"{rel(repo, p)}:{c.lineno} {c.name}")
    return out


def d9solves(repo, **_):
    """The solve paths: each call of SOLVER_ENTRY, then each call of, or bare reference to, a
    function that holds one (a function handed to an executor is never called by name). The climb
    upward is by name inside the solver's own module. A site in another module is an entry into the
    solver, printed and not climbed (a name shared with an unrelated function stops there)."""
    sites, home = [], None
    for p in pkg_files(repo):
        t = parse(p)
        if any(isinstance(n, ast.FunctionDef) and n.name == SOLVER_ENTRY for n in t.body):
            home = rel(repo, p)
        called = {id(n.func) for n in ast.walk(t) if isinstance(n, ast.Call)}
        for n, q in scoped(t):
            if isinstance(n, ast.Call) and fname(n):
                sites.append((fname(n), "", rel(repo, p), n.lineno, q))
            elif isinstance(n, (ast.Name, ast.Attribute)) and isinstance(n.ctx, ast.Load) and id(n) not in called:
                sites.append((n.id if isinstance(n, ast.Name) else n.attr, " (ref)", rel(repo, p), n.lineno, q))
    names, grown = {SOLVER_ENTRY}, set()
    while names != grown:
        grown = set(names)
        names |= {q.split(".")[-1] for callee, _how, f, _line, q in sites if callee in grown and f == home and q != "<module>"}
    return [f"{'solve' if callee == SOLVER_ENTRY else 'path'} {callee} <- {f}:{line} {q}{how}" for callee, how, f, line, q in sites if callee in names]


def d12(repo, pairs=False, **_):
    """The generality cells: every level `--population` reads, the card and each blueprint,
    and under --pairs every pair of levels from two axes. The level and pair counts are asserted
    against the command's own."""
    axes, totals = population_axes(repo)
    cells = [f"level {a}={x}" for a, lv in axes.items() for x in lv]
    if len(cells) != totals.get("LEVELS"):
        raise Refuse(f"{len(cells)} level cells against the population's LEVELS: {totals.get('LEVELS')}")
    names = sorted(axes)
    if pairs:
        pc = [f"pair {a}={x} & {b}={y}" for i, a in enumerate(names) for b in names[i + 1:] for x in axes[a] for y in axes[b]]
        if len(pc) != totals.get("PAIRS"):
            raise Refuse(f"{len(pc)} pair cells against the population's PAIRS: {totals.get('PAIRS')}")
        cells += pc
    surf = [f"surface card {f}" for f in sorted(tracked(repo)) if f.startswith(f"{PKG}/www/") and f.endswith(".js")]
    surf += [f"surface blueprint {f}" for f in sorted(tracked(repo)) if f.startswith("blueprints/")]
    if not surf:
        raise Refuse("no card and no blueprint is tracked")
    return cells + surf


def d15(repo, **_):
    """The installs that sent a bundle, one line per bundle: its date, the round that read it and
    the steps run on it. A round's examined count is its own lines; the universe is every line."""
    p = repo / BUNDLES
    out = []
    for b in json.loads(p.read_text()).get("bundles", []):
        if not (b.get("install") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(b.get("date"))) and isinstance(b.get("round"), int)
                and isinstance(b.get("steps"), list) and b.get("evidence")):
            raise Refuse(f"{BUNDLES}: a bundle needs install, date (YYYY-MM-DD), round, steps and evidence: {b}")
        if not (repo / b["evidence"]).exists():
            raise Refuse(f"{BUNDLES}: evidence {b['evidence']} of {b['install']} {b['date']} is not in the tree")
        out.append(f"{b['install']} {b['date']} round={b['round']} steps={','.join(b['steps']) or 'none'}")
    return out


INSTALLS = "dev/audit/config/supported_installs.json"
SI_BEGIN, SI_END = "<!-- begin supported-installs: generated by `python3 tools/audit/enumerate.py d12-installs --markdown` -->", "<!-- end supported-installs -->"
SI_NONE, SI_DASH, SI_UNSUP = "none", "—", "not supported"
#: A k5 producer's sequences: empty, and one step, which must agree (R11-DOCS-SUPPORTED-INSTALLS note 1).
SI_STEP = {"prices": [1.0], "cops": [3.0], "runs": [False], "timestamps": [datetime(2026, 1, 1, tzinfo=timezone.utc)], "forecast_kw": [0.0]}


class SiReads(collections.abc.Mapping):
    """A read-only install that records every key a predicate reads: `get` and `in` go through
    `__getitem__`."""

    def __init__(self, data):
        self.data, self.log = dict(data), set()

    def __getitem__(self, k):
        self.log.add(k)
        return self.data[k]

    def __iter__(self):
        return iter(self.data)

    def __len__(self):
        return len(self.data)


def si_mapping(install):
    """Every gate call receives a fresh dict copy of a mapping, or the read-only recorder itself;
    None or anything else is refused."""
    if not isinstance(install, collections.abc.Mapping):
        raise Refuse(f"a gate is called on an install mapping only, got {install!r}")
    return install if isinstance(install, SiReads) else dict(install)


def si_production():
    """The package beside this script over the HA stub, as tests/doc_claims.py imports it: one
    interpreter imports one copy, so a --repo names the registry, never another package."""
    for sub in ("custom_components", "tests/hastub"):
        p = str(Path(__file__).resolve().parents[2] / sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    return lambda m: importlib.import_module(f"heatpump_optimizer.{m}")


def si_symbol(mod, dotted):
    m, _, name = dotted.rpartition(".")
    try:
        return getattr(mod(m), name)
    except (ImportError, AttributeError) as e:
        raise Refuse(f"{INSTALLS}: no production symbol {dotted}: {e}")


def si_gate(mod, spec):
    """A row or axis gate as a callable on an install, by its declared kind (k1-k3, k5)."""
    kind = spec.get("kind")
    if kind == "k1":
        fn, none = si_symbol(mod, spec["call"]), spec.get("true_when") == "none"
        return lambda c: (lambda r: r is None if none else bool(r))(fn(si_mapping(c)))
    if kind == "k2":
        key = si_key(mod, spec["key"])
        return lambda c: si_mapping(c).get(key) is not None
    if kind == "k3":
        params = mod("thermal_model").ThermalParameters.from_config
        call = spec["call"]
        if "." in call:
            fn = si_symbol(mod, call)
            return lambda c: bool(fn(types.SimpleNamespace(thermal_params=params(si_mapping(c)))))
        return lambda c: bool(getattr(params(si_mapping(c)), call))
    if kind == "k5":
        fn, producer = si_symbol(mod, spec["call"]), si_symbol(mod, spec["producer"])
        seqs = [p for p in inspect.signature(producer).parameters.values() if p.kind == p.KEYWORD_ONLY and p.default is p.empty]
        if any(p.name not in SI_STEP for p in seqs):
            raise Refuse(f"{spec['producer']}: a required sequence no one-step horizon fills: {[p.name for p in seqs]}")

        def k5(c):
            views = [SiReads(producer(si_mapping(c), **{p.name: h(p.name) for p in seqs})) for h in (lambda n: [], lambda n: list(SI_STEP[n]))]
            got = [bool(fn({spec["payload"]: v})) for v in views]
            if got[0] != got[1] or views[0].log != set(spec["reads"]):
                raise Refuse(f"{spec['call']} must read only {spec['reads']} of the view, alike on an empty and a one-step horizon: "
                             f"read {sorted(views[0].log)}, {got[0]} empty, {got[1]} on one step")
            return got[0]
        return k5
    if kind == "k6":
        producer, cfg_cls, params_cls = si_symbol(mod, spec["producer"]), si_symbol(mod, "entry_config.EntryConfig"), si_symbol(mod, "thermal_model.ThermalParameters")
        call, key = spec["call"], si_key(mod, spec["entity"])

        class _Hass:
            def __init__(self, st, eid):
                self.states = types.SimpleNamespace(get=lambda target: st if target == eid else None)

        def k6(c):
            m, now = si_mapping(c), datetime.now(timezone.utc)
            eid = m.get(key)
            st = types.SimpleNamespace(entity_id=eid, state=spec["value"], attributes={"unit_of_measurement": spec["unit"]}, last_updated=now, last_changed=now) if eid else None
            p = params_cls.from_config(m)
            return getattr(dataclasses.replace(p, **producer(_Hass(st, eid), cfg_cls.from_mapping(m), p, now)), call) is not None
        return k6
    raise Refuse(f"{INSTALLS}: unknown gate kind {kind!r} in {spec}")


def si_key(mod, name):
    v = getattr(mod("const"), name, None)
    if not isinstance(v, str):
        raise Refuse(f"{INSTALLS}: {name} is no const.py key")
    return v


def si_install(spec, on, level, form=0):
    """The base, each axis's key set removed, the axes in `on` at their present values (an absent
    axis with a second absent form at it when form=1), and one control level's keys."""
    c = dict(spec["base"])
    for ax in spec["axes"]:
        for k in ax["keys"]:
            c.pop(k, None)
        c.update(ax["present"] if ax["id"] in on else ax.get("absent_also", {}) if form else {})
    c.update(spec["levels"][level])
    return c


def si_table(gate, spec, extra=None, form=0):
    ids = [a["id"] for a in spec["axes"]]
    subsets = [frozenset(s) for r in range(len(ids) + 1) for s in itertools.combinations(ids, r)]
    return {(s, l): gate({**si_install(spec, s, l, form), **(extra or {})}) for s in subsets for l in spec["levels"]}


def si_render(table, spec):
    """R1: per column yes / needs X / needs X or Y / not with X, the control column by level, from a
    truth table over every axis subset and every level; refuses what no cell can say."""
    ids, levels = [a["id"] for a in spec["axes"]], list(spec["levels"])
    needs = {a["id"]: a["needs"] for a in spec["axes"]}
    up, down = set(), set()
    for (s, l), v in table.items():
        for a in ids:
            if a not in s and v != table[(s | {a}, l)]:
                (up if table[(s | {a}, l)] else down).add(a)
    if up & down:
        raise Refuse(f"not monotone in {sorted(up & down)}: flipping the column moves the feature both ways")
    g = {s: any(table[(s, l)] for l in levels) for s, _ in table}
    h = {l: any(table[(s, l)] for s in g) for l in levels}
    if any(v != (g[s] and h[l]) for (s, l), v in table.items()):
        return si_render_either(table, spec)
    true = [s for s in g if g[s]]
    m = [s for s in true if not any(t < s for t in true)]
    if len(m) > 1 and not (len(m) == 2 and all(len(s) == 1 for s in m)):
        raise Refuse(f"unreadable requirement {[sorted(s) for s in m]}: split the row or footnote it")
    cells = {}
    for a in ids:
        if a in down:
            cells[a] = f"not with {needs[a]}"
        elif a not in up:
            cells[a] = "yes"
        elif all(a in s for s in m):
            cells[a] = f"needs {needs[a]}"
        elif len(m) == 2 and any(a in s for s in m):
            cells[a] = "needs " + " or ".join(needs[x] for s in m for x in s)
        else:
            raise Refuse(f"column {a} gates the feature but is in no minimal install {[sorted(s) for s in m]}")
        if cells[a] == "yes" and not (any(v and a in s for (s, _), v in table.items()) and any(v and a not in s for (s, _), v in table.items())):
            raise Refuse(f"no install witnesses `yes` in {a} both with and without it")
    ok = [l for l in levels if h[l]]
    cells["control"] = ("yes" if len(ok) == len(levels) else "not with " + " or ".join(l for l in levels if not h[l]) if h.get(SI_NONE)
                        else "needs " + " or ".join(ok))
    return cells


def si_render_either(table, spec):
    """R1's one non-separable form: one axis OR some control levels (the peak guard's lever, a
    hot-water tank or a heat-curve entity), read `needs X or L` in that column and the control's."""
    ids, levels = [a["id"] for a in spec["axes"]], list(spec["levels"])
    alone = [l for l in levels if table[(frozenset(), l)]]
    axis = [a for a in ids if len(alone) < len(levels) > 0 < len(alone)
            and all(v == (a in s or l in alone) for (s, l), v in table.items())]
    if not axis:
        raise Refuse("not separable into axes and control surface: the control level it needs depends on the axes")
    either = " or ".join([spec["axes"][ids.index(axis[0])]["needs"], *alone])
    return {**{a: "yes" for a in ids}, axis[0]: f"needs {either}", "control": f"needs {either}"}


def si_row(gate, spec, row):
    """One row's cells under both absent forms, with the empty-M branch (C1): `also_needs`
    re-evaluates on E + K, `unsupported` renders every cell `not supported`, else refused."""
    also, unsup = row.get("also_needs"), row.get("unsupported")
    out = []
    for form in (0, 1):
        t = si_table(gate, spec, form=form)
        if any(t.values()):
            if also or unsup:
                raise Refuse(f"row {row['id']}: true without {'its also_needs key' if also else 'support'}, so it is no requirement")
            cells = {**si_render(t, spec), "also": SI_DASH}
        elif also:
            cells = {**si_render(si_table(gate, spec, {also["key"]: also["present"]}, form), spec), "also": f"needs {also['label']}"}
        elif unsup:
            cells = {c: SI_UNSUP for c in [a["id"] for a in spec["axes"]] + ["control", "also"]}
        else:
            raise Refuse(f"row {row['id']}: false on every install and declares neither also_needs nor unsupported")
        out.append(cells)
    if out[0] != out[1]:
        raise Refuse(f"row {row['id']}: its cells differ across the two absent forms of an axis: {out[0]} against {out[1]}")
    return out[0]


def si_load(repo):
    """The registry with keys resolved to const values, one gate per row and per defined axis."""
    reg = json.loads((Path(repo) / INSTALLS).read_text())
    mod = si_production()
    keys = lambda d: {si_key(mod, k): v for k, v in d.items()}
    spec = {"base": keys(reg["base"]), "levels": {l: keys(v) for l, v in reg["control"]["levels"].items()},
            "full": reg["control"]["full"], "invariant": [keys(p) for p in reg.get("invariant", [])],
            "axes": [{**a, "keys": [si_key(mod, k) for k in a["keys"]], "present": keys(a["present"]),
                      **({"absent_also": keys(a["absent_also"])} if "absent_also" in a else {}),
                      "gate": si_gate(mod, a["defined_by"]) if a.get("defined_by") else None,
                      "reads": (a.get("defined_by") or {}).get("kind") == "k1"} for a in reg["axes"]]}
    observed = [r for r in reg["rows"] if r["gate"].get("kind") == "k4"]
    if len(observed) != 1 or observed[0]["gate"].get("observed") != "plan_published":
        raise Refuse(f"{INSTALLS}: exactly one row, the null control, is observed (plan_published); got {[r['id'] for r in observed]}")
    rows = [{**r, **({"also_needs": {**r["also_needs"], "key": si_key(mod, r["also_needs"]["key"])}} if r.get("also_needs") else {}),
             "fn": None if r["gate"].get("kind") == "k4" else si_gate(mod, r["gate"])} for r in reg["rows"]]
    return reg, spec, rows


def si_check_spec(spec, rows):
    """An axis's defining predicate is true with it present and false with it absent on the full
    install. A config predicate (k1) reads no key outside the axis's set with it absent, so a key
    production starts inferring from reddens. No gate moves with emitters or price source (the
    invariant probes)."""
    ids = {a["id"] for a in spec["axes"]}
    full = si_install(spec, ids, spec["full"])
    for a in spec["axes"]:
        if not a.get("gate"):
            continue
        absent = SiReads(si_install(spec, ids - {a["id"]}, spec["full"]))
        if not a["gate"](full) or a["gate"](absent):
            raise Refuse(f"axis {a['id']}: its defining predicate is not true with it present and false with it absent")
        if a.get("reads") and absent.log - set(a["keys"]):
            raise Refuse(f"axis {a['id']}: its defining predicate reads {sorted(absent.log - set(a['keys']))}, outside its key set")
    si_check_bundles(spec, rows)
    for r in rows:
        for probe in spec["invariant"] if r["fn"] else ():
            for c in (full, si_install(spec, set(), SI_NONE)):
                if r["fn"](c) != r["fn"]({**c, **probe}):
                    raise Refuse(f"row {r['id']}: moves with {sorted(probe)}, which no column declares")


def si_check_bundles(spec, rows):
    """An axis is one install choice: on the full install and on E plus the axis alone, at the full
    level, every row that one of its keys moves by its own removal is moved by the same keys. Two
    keys that gate different rows are two optional sensors, and the bundle hides the install with
    one and not the other (D12: each optional sensor present/absent)."""
    ids = {a["id"] for a in spec["axes"]}
    for a in spec["axes"]:
        moved = {}
        for c in (si_install(spec, ids, spec["full"]), si_install(spec, {a["id"]}, spec["full"])):
            for r in rows:
                if r["fn"]:
                    ks = {k for k in a["keys"] if k in c and r["fn"](c) != r["fn"]({x: v for x, v in c.items() if x != k})}
                    moved.setdefault(r["id"], set()).update(ks)
        sets = {frozenset(s) for s in moved.values() if s}
        if len(sets) > 1:
            raise Refuse(f"axis {a['id']}: its keys gate different rows, so it bundles independent choices; split it: "
                         + "; ".join(f"{r} by {sorted(s)}" for r, s in sorted(moved.items()) if s))


def si_cells(repo):
    reg, spec, rows = si_load(repo)
    si_check_spec(spec, rows)
    cols = [a["id"] for a in spec["axes"]] + ["control", "also"]
    return reg, spec, [(r, {c: "yes" for c in cols[:-1]} | {"also": SI_DASH} if r["fn"] is None else si_row(r["fn"], spec, r)) for r in rows]


def si_markdown(repo):
    """docs/setup.md's block: one row per feature, one column per gating axis, footnotes after."""
    reg, spec, rows = si_cells(repo)
    head = ["Feature"] + [a["label"] for a in reg["axes"]] + [reg["control"]["label"], "Also needs"]
    out, notes = [SI_BEGIN, "| " + " | ".join(head) + " |", "|" + "---|" * len(head)], []
    for r, cells in rows:
        note = r.get("unsupported") or r.get("note") or (r.get("also_needs") or {}).get("note")
        if note:
            notes.append(note)
        label = r["label"] + (f" [{len(notes)}]" if note else "")
        out.append("| " + " | ".join([label] + list(cells.values())) + " |")
    return out + [x for i, n in enumerate(notes, 1) for x in ("", f"[{i}] {n}")] + [SI_END]


def si_installs(repo):
    """The installs the null control is observed on: E, F, F minus each axis, E plus each axis,
    E at each control level but none."""
    _, spec, _ = si_load(repo)
    ids, full = [a["id"] for a in spec["axes"]], spec["full"]
    named = [("E", set(), SI_NONE), ("F", set(ids), full)] + [(f"F - {a}", set(ids) - {a}, full) for a in ids]
    named += [(f"E + {a}", {a}, SI_NONE) for a in ids] + [(f"E + {l}", set(), l) for l in spec["levels"] if l != SI_NONE]
    return [{"name": n, "toggles": n.partition(" ")[2][2:] or None, "config": si_install(spec, s, l)} for n, s, l in named]


def d12installs(repo, markdown=False, installs=False, **_):
    """The supported-installs table, one line per cell (`installs <row>\t<column>=<cell>`); --markdown
    the docs block, --installs the null control's installs as JSON."""
    if installs:
        return [json.dumps(si_installs(repo), sort_keys=True)]
    if markdown:
        return si_markdown(repo)
    return [f"installs {r['id']}\t{c}={v}" for r, cells in si_cells(repo)[2] for c, v in cells.items()]


UNIVERSES = {"d16-writes": d16, "d17-features": d17, "d14-classes": d14, "d0-grid": d0grid, "d0-modules": d0modules,
             "d1-stores": d1stores, "d1-excepts": d1excepts, "d1-lifecycle": d1life, "d1-inputs": d1inputs,
             "d1-solve-state": d1solve, "d1-parsers": d1parsers, "d2-identities": d2, "d3-sites": d3, "d8-cells": d8,
             "d9-collections": d9collections, "d9-attributes": d9attributes, "d9-solves": d9solves,
             "d12-cells": d12, "d12-installs": d12installs, "d15-installs": d15}


def joined(name, items, ledger):
    """Each item beside its ledger row, or `not run`: the census with the test that drives each
    line. A row is item and asserting test, tab-separated; a generality cell also names, between
    them, which of decision 0018's four sources examined it, and prints `not run` with no ledger."""
    cell = name == "d12-cells"
    if not ledger and not cell:
        return items
    rows = {}
    for i, l in enumerate(Path(ledger).read_text().splitlines() if ledger else (), 1):
        c = [x.strip() for x in l.split("\t")]
        if not l.strip() or l.startswith("#"):
            continue
        if len(c) != 2 + cell or not c[-1] or (cell and c[1] not in SOURCES):
            raise Refuse(f"{ledger}:{i}: a row is the item, " + (f"its source ({', '.join(SOURCES)}), " if cell else "")
                         + "and its asserting test, tab-separated; a run that asserts nothing examines nothing")
        if c[0] not in items:
            raise Refuse(f"{ledger}:{i}: {c[0]!r} is no item of this universe as printed (check its options)")
        rows[c[0]] = "\t".join(c[1:])
    return [f"{x}\t{rows.get(x, 'not run')}" for x in items]


def run(name, repo, ledger=None, **kw):
    try:
        lines = joined(name, sorted(_dedupe(UNIVERSES[name](Path(repo), **kw))), ledger)
    except OSError as e:
        raise Refuse(f"missing or unreadable source: {e}")
    if not lines:
        raise Refuse(f"{name} yields zero items: an empty universe is a refusal")
    return lines


def _dedupe(lines):
    seen = collections.Counter()
    for l in lines:
        seen[l] += 1
        yield l if seen[l] == 1 else f"{l} #{seen[l]}"


def briefs(repo):
    """One `ok` line per (brief, cited command); Refuse on a citation that names no universe,
    one whose universe refuses, or a tree whose briefs cite none."""
    out, bad = [], []
    for f in sorted((repo / "dev/governance/dimensions").glob("D*.md")):
        text = re.sub(r"\s+", " ", f.read_text())
        for u, flags in sorted(set(re.findall(r"enumerate\.py (d\d+-[a-z-]+)((?: --(?:cells|pairs))*)", text))):
            opt = {k: True for k in re.findall(r"--(cells|pairs)", flags)}
            try:
                if u not in UNIVERSES:
                    raise Refuse("no such universe")
                with contextlib.redirect_stderr(io.StringIO()):
                    run(u, repo, **opt)
                out.append(f"ok {f.stem} {u}{flags}")
            except Refuse as e:
                bad.append(f"{f.stem} cites `enumerate.py {u}{flags}`: {e}")
    if bad or not out:
        raise Refuse("; ".join(bad) or "no dimension brief cites a universe")
    return out


def plant(root):
    P = root / PKG
    for d in ("tests", "dev/audit/config", "blueprints/automation", f"{PKG}/translations", f"{PKG}/www"):
        (root / d).mkdir(parents=True)
    w = lambda p, t: (root / p).write_text(t)
    w(f"{PKG}/x.py", "def f(hass):\n" + "    hass.services.async_call('a', 'b')\n" * 2 + "    log_held('x')\n"
      "    try:\n        pass\n    except Exception:\n        pass\n    except ValueError:\n        pass\n"
      "    async_track_time_interval(1)\n    hass.async_create_task(1)\n    hass.helpers.async_call('c')\n"
      "    y = min(1, 2) if hass else 0\n    if y:\n        pass\n")
    w(f"{PKG}/p.py", "import json\ndef parse_a(x):\n    return json.loads(x)\nasync def g(r, m):\n    await r.json()\n    r.json('k')\n"
      "    await m.async_subscribe('t')\n")
    w(f"{PKG}/e.py", "class E:\n    @property\n    def extra_state_attributes(self):\n        return {}\nclass F:\n    _attr_extra_state_attributes = {}\nclass G:\n    pass\ndef use(c):\n    return c.cycle()\n")
    w(f"{PKG}/const.py", "PUMP_DUTY_MODES: Final = ('off', 'observe', 'control')\nCONFIG_ENTRY_VERSION: Final = 3\n"
      "CONF_A_ENTITY = 'a_entity'\nCONF_B_ENTITY: Final = 'b_entity'\nCONF_F_SENSOR = 'f_sensor'\nCONF_H1 = 'h1'\nCONF_H2 = 'h2'\n"
      "CONF_W_SENSOR = 'w_sensor'\nCONF_NAME = 'n'\nX_ENTITY = 'x_entity'\nMODES = ('m1', 'm2')\n")
    w(f"{PKG}/config_flow.py", "def _entity_of(d):\n    return selector.EntitySelector(d)\ndef _text():\n    return selector.TextSelector()\n"
      "ROWS = (\n    _F('s', CONF_A_ENTITY, '', _entity_of('sensor')),\n    _F('s', CONF_F_SENSOR, '', widget=_entity_of('sensor')),\n"
      "    *(_F('s', key, '', _entity_of('number')) for key in (CONF_H1, CONF_H2)),\n    _F('s', CONF_NAME, '', _text()),\n)\n")
    w(f"{PKG}/entry_config.py", "_WIRING: dict = {const.CONF_W_SENSOR: 'an entity assignment', const.CONF_NAME: 'the name'}\n"
      "FACTORY_KEPT = MappingProxyType({**{key: 'an entity assignment' for name, key in vars(const).items()\n"
      "    if name.startswith('CONF_') and isinstance(key, str) and key.endswith('_entity')}, **_WIRING})\n")
    w(f"{PKG}/store.py", "LEDGER_STORE_VERSION = 2\nMAP_STORE_VERSION: Final = 1\n")
    w(f"{PKG}/store_schema.py", "K = 'b'\nDOMAINS = {'a': {}, K: {}}\n")
    w(f"{PKG}/__init__.py", "".join(f"async def {f}(h, e):\n    pass\n" for f in ENTRY) + "def helper():\n    pass\n")
    w(f"{PKG}/optimizer.py", "from .y import z\nfrom . import w\ndef _multi_start_minimize():\n    pass\ndef go(c):\n    return _multi_start_minimize() or go(c)\n")
    w(f"{PKG}/y.py", "from custom_components.heatpump_optimizer.v import q\nimport custom_components.heatpump_optimizer.u\n"
      "from custom_components.heatpump_optimizer import t\n")
    w(f"{PKG}/coordinator.py", "class C:\n    def __init__(self):\n        self.a = {}\n        self.b = deque(maxlen=3)\n        self.c = 0\n        self.a = {}\n"
      "    def _solve_record(self):\n        return self.a, self.c\n    def _solve_hubs(self):\n        return self.b\n"
      "    async def _run(self):\n        return await _await_optimize(self.hass, self._opt, self.a)\n"
      "    def cycle(self):\n        return go(self)\n    def held(self):\n        return submit(go)\n"
      "def helper(self):\n    self.z = {}\n")
    for n in ("w", "v", "u", "t", "dhw_planner"):
        w(f"{PKG}/{n}.py", "")
    w(f"{PKG}/services.yaml", "set_a:\n  fields: {}\nset_b:\n")
    w(f"{PKG}/strings.json", json.dumps({"config": {"step": {"user": {"data": {"f1": "", "f2": ""}}}},
                                         "options": {"step": {"init": {"data": {"o1": ""}, "sections": {"s1": {"data": {"o2": ""}}}}}},
                                         "entity": {"switch": {"s1": {}}, "sensor": {"z": {"state": {"on": "", "off": ""}, "state_attributes": {"k": {"state": {"u": ""}}}}}}}))
    w(f"{PKG}/translations/en.json", "{}"), w(f"{PKG}/translations/sv.json", "{}"), w(f"{PKG}/www/card.js", "")
    w("blueprints/automation/b.yaml", "")
    w("tests/profiles.py", "def prices(profile, s):\n    if profile == 'p1':\n        pass\n    elif profile == 'p2':\n        pass\n"
      "def weather(profile, s):\n    if profile == 'w1':\n        pass\n")
    w("tests/golden.py", "SCENARIOS: dict = {'g1': dict(), 'g2': dict()}\n")
    w("dev/audit/config/bugclasses.json", json.dumps({"_note": "x", "A": {"status": "open", "kind": "production"},
                                                       "B": {"status": "barriered", "kind": "instrument"}}))
    w(OBJECTIVE, json.dumps({"population": [{"axis": "mode", "kind": "tuple", "file": f"{PKG}/const.py", "symbol": "MODES"},
                                            {"axis": "price_shape", "kind": "compare", "file": "tests/profiles.py", "function": "prices", "argument": "profile"},
                                            {"axis": "size", "kind": None, "no_read": "r", "builder": "G"}]}))
    w(IDENTITIES, json.dumps({"identities": [{"step": "M1", "id": "i1", "identity": "x", "grid": ["mode"]},
                                             {"step": "M3", "id": "i2", "identity": "y", "grid": ["golden", {"axis": "noise", "levels": ["a", "b", "c"]}]}]}))
    plant_bundles(root)
    (root / INSTALLS).write_text(json.dumps(SI_PLANT))


SI_PLANT = {"base": {}, "control": {"label": "C", "levels": {SI_NONE: {}, "sw": {"CONF_HEAT_PUMP_SWITCH_ENTITY": "switch.p"}}, "full": "sw"},
            "axes": [{"id": "dhw", "label": "D", "needs": "d", "keys": ["CONF_DHW_ENABLED", "CONF_DHW_TANK_VOLUME", "CONF_DHW_TEMP_ENTITY", "CONF_DHW_WINDOWS"],
                      "present": {"CONF_DHW_ENABLED": True},
                      "defined_by": {"kind": "k1", "call": "thermal_model.dhw_enabled_from_config"}},
                     {"id": "zones", "label": "Z", "needs": "z", "keys": ["CONF_TWO_ZONE_MODE"], "present": {"CONF_TWO_ZONE_MODE": "on"}}],
            "rows": [{"id": "plan", "label": "P", "gate": {"kind": "k4", "observed": "plan_published"}},
                     {"id": "hot", "label": "H", "gate": {"kind": "k1", "call": "thermal_model.dhw_enabled_from_config"}},
                     {"id": "sw", "label": "S", "gate": {"kind": "k2", "key": "CONF_HEAT_PUMP_SWITCH_ENTITY"}}]}


def plant_bundles(root):
    (root / BUNDLES).write_text(json.dumps({"bundles": [{"install": f"i{k}", "date": "2026-01-02", "round": 1, "steps": ["M1"], "evidence": "tests/profiles.py"} for k in (1, 2)]}))


def cut(path, old, new=""):
    """An edit of the planted repo that refuses to match nothing."""
    def go(root):
        t = (root / path).read_text()
        if old not in t:
            raise AssertionError(f"self-test edit of {path} matched nothing: {old!r}")
        (root / path).write_text(t.replace(old, new, 1))
    return go


def put(path, text):
    return lambda root: (root / path).write_text(text)


def rm(*paths):
    return lambda root: [(root / p).unlink() for p in paths]


def both(*fs):
    return lambda root: [f(root) for f in fs]


def edit_json(path, fn):
    def go(root):
        d = json.loads((root / path).read_text())
        fn(d)
        (root / path).write_text(json.dumps(d))
    return go


X, CO, CF = f"{PKG}/x.py", f"{PKG}/coordinator.py", f"{PKG}/config_flow.py"
DUTY = "PUMP_DUTY_MODES: Final = ('off', 'observe', 'control')\n"
# the entry points the planted __init__.py defines, typed apart from ENTRY_FNS so a dropped one shows
ENTRY = ("async_setup", "async_setup_entry", "async_unload_entry", "async_remove_entry", "async_migrate_entry", "async_update_options")
# universe, options, the planted count, the edit deleting one item, the count after it, the edit emptying the source
PLANTED = [
    ("d0-grid", {}, 2 * 1 * 2 * 2 * 5 * 3, cut("tests/profiles.py", "    elif profile == 'p2':\n        pass\n"), 60,
     put("tests/profiles.py", "def prices(profile, s):\n    pass\ndef weather(profile, s):\n    pass\n")),
    ("d0-modules", {}, 8, cut(f"{PKG}/y.py", "import custom_components.heatpump_optimizer.u\n"), 7, rm(f"{PKG}/optimizer.py")),
    ("d1-lifecycle", {}, 2 + len(ENTRY), cut(X, "    async_track_time_interval(1)\n"), 1 + len(ENTRY), both(put(X, ""), put(f"{PKG}/__init__.py", ""))),
    ("d1-stores", {}, 6, cut(f"{PKG}/store_schema.py", ", K: {}"), 5, put(f"{PKG}/store_schema.py", "")),
    ("d1-inputs", {}, 6, cut(CF, "    _F('s', CONF_F_SENSOR, '', widget=_entity_of('sensor')),\n"), 5,
     both(put(CF, ""), put(f"{PKG}/entry_config.py", "FACTORY_KEPT = {}\n"))),
    ("d1-solve-state", {}, 3, cut(CO, "self.a)", "None)"), 2, put(CO, "")),
    ("d1-excepts", {}, 2, cut(X, "    except ValueError:\n        pass\n"), 1, put(X, "")),
    ("d1-parsers", {}, 4, cut(f"{PKG}/p.py", "    await m.async_subscribe('t')\n"), 3, put(f"{PKG}/p.py", "")),
    ("d2-identities", {}, 2, edit_json(IDENTITIES, lambda d: d["identities"].pop()), 1, edit_json(IDENTITIES, lambda d: d["identities"].clear())),
    ("d2-identities", {"cells": True}, 2 + 2 * 3, cut("tests/golden.py", ", 'g2': dict()"), 2 + 1 * 3, put("tests/golden.py", "SCENARIOS = {}\n")),
    ("d3-sites", {"ast_only": True}, 5, cut(X, "    except ValueError:\n        pass\n"), 4, put(X, "")),
    ("d8-cells", {}, 6 * 2, rm(f"{PKG}/translations/sv.json"), 6, rm(f"{PKG}/translations/sv.json", f"{PKG}/translations/en.json")),
    ("d9-collections", {}, 2, cut(CO, "self.b = deque(maxlen=3)", "self.b = None"), 1, put(CO, "")),
    ("d9-attributes", {}, 2, cut(f"{PKG}/e.py", "    _attr_extra_state_attributes = {}", "    pass"), 1, put(f"{PKG}/e.py", "")),
    ("d9-solves", {}, 4, cut(CO, "return submit(go)", "return None"), 3, cut(f"{PKG}/optimizer.py", "return _multi_start_minimize() or go(c)", "return None")),
    ("d12-installs", {}, 3 * (2 + 2), edit_json(INSTALLS, lambda d: d["rows"].pop()), 2 * (2 + 2), rm(INSTALLS)),
    ("d12-cells", {}, 4 + 2, rm("blueprints/automation/b.yaml"), 5, rm(OBJECTIVE)),
    ("d12-cells", {"pairs": True}, 4 + 4 + 2, cut(f"{PKG}/const.py", "MODES = ('m1', 'm2')", "MODES = ('m1',)"), 3 + 2 + 2,
     rm("blueprints/automation/b.yaml", f"{PKG}/www/card.js")),
    ("d14-classes", {}, 2, edit_json("dev/audit/config/bugclasses.json", lambda d: d.pop("B")), 1, put("dev/audit/config/bugclasses.json", "{}")),
    ("d15-installs", {}, 2, edit_json(BUNDLES, lambda d: d["bundles"].pop()), 1, edit_json(BUNDLES, lambda d: d["bundles"].clear())),
    ("d16-writes", {}, 3, cut(X, "    hass.services.async_call('a', 'b')\n"), 2, put(X, "")),
    ("d16-writes", {"cells": True}, 3 * len(STATES), cut(X, "    log_held('x')\n"), 2 * len(STATES), cut(f"{PKG}/const.py", DUTY)),
    ("d17-features", {}, 10, cut(f"{PKG}/services.yaml", "set_b:\n"), 9,
     both(put(f"{PKG}/services.yaml", ""), put(f"{PKG}/strings.json", "{}"), rm("blueprints/automation/b.yaml"))),
]

#: The universes whose items are production predicates' values: their arms import the integration.
PRODUCTION = ("d12-installs",)


def si_self_test(arm):
    """The cell rule on planted gates over three planted axes x, y, z and two levels, and the
    registry's refusals on the live tree's registry, edited."""
    ax = lambda i, **kw: {"id": i, "needs": i.upper(), "keys": [i], "present": {i: 1}, **kw}
    spec = {"base": {}, "levels": {SI_NONE: {}, "sw": {"s": 1}}, "axes": [ax("x"), ax("y"), ax("z")]}

    def row(gate, **r):
        try:
            return si_row(gate, spec, {"id": "t", **r})
        except Refuse:
            return "Refuse"
    yes = {"x": "yes", "y": "yes", "z": "yes", "control": "yes", "also": SI_DASH}
    arm("si an OR across two columns reads `needs X or Y` in both, never yes/yes", row(lambda c: bool(c.get("x") or c.get("y"))),
        {**yes, "x": "needs X or Y", "y": "needs X or Y"})
    arm("si an AND reads needs in each", row(lambda c: bool(c.get("x") and c.get("y"))), {**yes, "x": "needs X", "y": "needs Y"})
    arm("si a NOT reads `not with`", row(lambda c: not c.get("x")), {**yes, "x": "not with X"})
    arm("si a flipped predicate moves its cell", row(lambda c: bool(c.get("y"))), {**yes, "y": "needs Y"})
    arm("si a level gate reads needs that level", row(lambda c: bool(c.get("s"))), {**yes, "control": "needs sw"})
    arm("si a gate false at one level but none reads `not with`", row(lambda c: not c.get("s")), {**yes, "control": "not with sw"})
    arm("si an axis OR a level reads `needs X or sw` in that column and the control's",
        row(lambda c: bool(c.get("x") or c.get("s"))), {**yes, "x": "needs X or sw", "control": "needs X or sw"})
    for label, g in (("an XOR (not monotone)", lambda c: bool(c.get("x")) != bool(c.get("y"))),
                     ("a three-way OR", lambda c: bool(c.get("x") or c.get("y") or c.get("z"))),
                     ("an (X and Y) or Z", lambda c: bool((c.get("x") and c.get("y")) or c.get("z"))),
                     ("a level the axes choose (not separable)", lambda c: bool(c.get("x") and c.get("s") or c.get("y") and not c.get("s"))),
                     ("a constant-false gate", lambda c: False),
                     ("a constant-false gate with also_needs", lambda c: False)):
        arm(f"si {label} is refused", row(g, **({"also_needs": {"key": "k", "present": 1, "label": "K"}} if "also" in label else {})), "Refuse")
    arm("si a constant-false gate declared unsupported reads `not supported` everywhere", row(lambda c: False, unsupported="r"),
        {c: SI_UNSUP for c in yes})
    arm("si unsupported on a gate true somewhere is refused", row(lambda c: bool(c.get("x")), unsupported="r"), "Refuse")
    k = {"also_needs": {"key": "k", "present": 1, "label": "K"}}
    arm("si a gate true only with a non-axis key reads Also needs, its axis cells computed with it",
        row(lambda c: bool(c.get("k") and c.get("y")), **k), {**yes, "y": "needs Y", "also": "needs K"})
    arm("si `K or X` with also_needs is refused", row(lambda c: bool(c.get("k") or c.get("x")), **k), "Refuse")
    arm("si a column that only lifts another's veto is refused", row(lambda c: bool(c.get("x") and (c.get("y") or not c.get("z")))), "Refuse")
    spec["base"] = {"x": 1}
    arm("si an axis key in the base is removed with the axis", row(lambda c: bool(c.get("x"))), {**yes, "x": "needs X"})
    spec["base"] = {}
    ns = types.SimpleNamespace
    fake = {"m": ns(on=lambda c: bool(c.get("w")), none_when=lambda c: None if c.get("w") else "frozen", stub=lambda co: co.thermal_params.flag,
                    view=lambda config, *, prices, cops, runs, timestamps, forecast_kw: {"show": bool(config.get("w")), "cheap": bool(prices)},
                    view_extra=lambda config, *, prices, cops, runs, timestamps, forecast_kw, extra: {},
                    read_show=lambda d: bool(d["v"].get("show")), read_cheap=lambda d: bool(d["v"].get("cheap")),
                    read_both=lambda d: bool(d["v"].get("show") or d["v"].get("cheap"))),
            "thermal_model": ns(ThermalParameters=ns(from_config=lambda c: ns(flag=bool(c.get("w"))))), "const": ns(CONF_W="w")}

    def kinds(spec_, *installs):
        try:
            g = si_gate(fake.__getitem__, spec_)
            return tuple(g(c) for c in installs)
        except Refuse:
            return "Refuse"
    k5 = {"kind": "k5", "producer": "m.view", "payload": "v"}
    for label, spec_, want in (("k1 calls the predicate", {"kind": "k1", "call": "m.on"}, (True, False)),
                               ("k1 true_when none is true on None", {"kind": "k1", "call": "m.none_when", "true_when": "none"}, (True, False)),
                               ("k2 is the key's non-None presence", {"kind": "k2", "key": "CONF_W"}, (True, False)),
                               ("k3 reads a parameters property", {"kind": "k3", "call": "flag"}, (True, False)),
                               ("k3 calls a predicate on a coordinator stub", {"kind": "k3", "call": "m.stub"}, (True, False)),
                               ("k5 projects the producer's view", {**k5, "call": "m.read_show", "reads": ["show"]}, (True, False)),
                               ("k5 reading a field the empty horizon zeroes is refused", {**k5, "call": "m.read_cheap", "reads": ["cheap"]}, "Refuse"),
                               ("k5 reading a field it does not declare is refused", {**k5, "call": "m.read_both", "reads": ["show"]}, "Refuse"),
                               ("k5 whose producer needs a sequence no horizon fills is refused", {**k5, "producer": "m.view_extra", "call": "m.read_show", "reads": []}, "Refuse"),
                               ("a gate naming no symbol is refused", {"kind": "k1", "call": "m.gone"}, "Refuse"),
                               ("a key naming no const is refused", {"kind": "k2", "key": "CONF_GONE"}, "Refuse"),
                               ("an unknown kind is refused", {"kind": "k9"}, "Refuse")):
        arm(f"si {label}", kinds(spec_, {"w": 0} if spec_.get("kind") == "k2" else {"w": 1}, {}), want)
    try:
        si_mapping(None)
        got = "passed"
    except Refuse:
        got = "Refuse"
    arm("si the gate adaptor refuses None", got, "Refuse")
    spec["axes"][2] = {**ax("z"), "keys": ["z", "nz"], "present": {"z": 1, "nz": False}, "absent_also": {"z": 1, "nz": True}}
    arm("si a row whose cells differ across an axis's two absent forms is refused", row(lambda c: bool(c.get("z"))), "Refuse")
    arm("si a row reading the axis's defining key agrees across both forms", row(lambda c: c.get("nz") is False), {**yes, "z": "needs Z"})
    spec["axes"][2] = ax("z", gate=lambda c: bool(c.get("z") or c.get("z2")), reads=True)
    spec.update(full="sw", invariant=[])
    for label, edit, want in (("an axis whose key set holds every key its predicate infers from is accepted", {"keys": ["z", "z2"]}, "ok"),
                              ("an axis whose key set omits a key its predicate infers from is refused", {"keys": ["z"]}, "Refuse"),
                              ("an axis whose predicate is true with it absent is refused", {"keys": ["z", "z2"], "gate": lambda c: True}, "Refuse")):
        spec["axes"][2].update(edit)
        try:
            si_check_spec(spec, [])
            got = "ok"
        except Refuse:
            got = "Refuse"
        arm(f"si {label}", got, want)
    spec["axes"][2] = ax("z")
    spec["invariant"] = [{"e": 1}]
    for label, g, want in (("a gate no probe moves is accepted", lambda c: bool(c.get("x")), "ok"),
                           ("a gate a declared-invariant key moves is refused", lambda c: bool(c.get("x") or c.get("e")), "Refuse")):
        try:
            si_check_spec(spec, [{"id": "t", "fn": g}])
            got = "ok"
        except Refuse:
            got = "Refuse"
        arm(f"si {label}", got, want)
    spec["invariant"] = []
    two = lambda *a: {"id": a[0], "needs": a[0].upper(), "keys": list(a), "present": {k: 1 for k in a}}
    rows2 = lambda g1, g2: [{"id": "r1", "fn": g1}, {"id": "r2", "fn": g2}]
    for label, axes, rows_, want in (
            ("an axis two of whose keys gate different rows is refused", [ax("x"), two("w", "w2")],
             rows2(lambda c: bool(c.get("w")), lambda c: bool(c.get("w2"))), "Refuse"),
            ("the same rows over that axis split per key are accepted", [ax("x"), ax("w"), ax("w2")],
             rows2(lambda c: bool(c.get("w")), lambda c: bool(c.get("w2"))), "ok"),
            ("a key one row needs beside the key another needs alone is refused", [ax("x"), two("w", "w2")],
             rows2(lambda c: bool(c.get("w")), lambda c: bool(c.get("w") and c.get("w2"))), "Refuse"),
            ("an axis whose keys all gate the same rows is accepted", [ax("x"), two("w", "w2")],
             rows2(lambda c: bool(c.get("w") and c.get("w2")), lambda c: bool(c.get("w") and c.get("w2") and c.get("x"))), "ok")):
        try:
            si_check_spec({**spec, "axes": axes}, rows_)
            got = "ok"
        except Refuse:
            got = "Refuse"
        arm(f"si {label}", got, want)
    root = Path(__file__).resolve().parents[2]
    with contextlib.redirect_stderr(io.StringIO()):
        live = run("d12-installs", root)
    reg = json.loads((root / INSTALLS).read_text())
    arm("si the live registry prints one line per row and column", len(live), len(reg["rows"]) * (len(reg["axes"]) + 2))
    arm("si the live --installs are E, F, F - each axis, E + each axis and E + each level but none", len(si_installs(root)), 22)
    for flag, want in (("--markdown", "\n".join(si_markdown(root))), ("--installs", json.dumps(si_installs(root), sort_keys=True))):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["d12-installs", flag, "--repo", str(root)])
        arm(f"si the command line's {flag} prints it, unsorted", (rc, buf.getvalue().rstrip("\n")), (0, want))
    t = Path(tempfile.mkdtemp())
    try:
        (t / INSTALLS).parent.mkdir(parents=True)
        for label, edit in (("an empty registry", lambda d: d.update(rows=[])),
                            ("a registry with no axis", lambda d: d.update(axes=[])),
                            ("a second observed row", lambda d: d["rows"].append(dict(d["rows"][0], id="p2"))),
                            ("an observed row naming another observable", lambda d: d["rows"][0]["gate"].update(observed="plan_drawn")),
                            ("a gate naming no production symbol", lambda d: d["rows"][1]["gate"].update(kind="k1", call="thermal_model.no_such")),
                            ("a key naming no const", lambda d: d["base"].update(CONF_NO_SUCH=1)),
                            ("the wood axis without a key wood_furnace_on infers from", lambda d: _si_axis(d, "wood")["keys"].remove("CONF_EXTERNAL_HEAT_ENTITY")),
                            ("the indoor sensor and the room list bundled in one axis", lambda d: _si_bundle(d, "indoor", "rooms")),
                            ("the mixing valve and the buffer tank bundled in one axis", lambda d: _si_bundle(d, "buffer", "valve")),
                            ("a k5 projection declaring a field it does not read",
                             lambda d: next(r for r in d["rows"] if r["gate"]["kind"] == "k5")["gate"].update(reads=["show_whatif", "cheaper"])),
                            ("a buffer-room probe gate true on the number fallback (empty-M refusal)",
                             lambda d: next(r for r in d["rows"] if r["id"] == "buffer-room-sensor")["gate"].update(call="buffer_room_temp"))):
            reg = json.loads((root / INSTALLS).read_text())
            edit(reg)
            (t / INSTALLS).write_text(json.dumps(reg))
            arm(f"si {label} is refused", _si_refused(t), "Refuse")
        mod = si_production()
        k6_row = next(r for r in json.loads((root / INSTALLS).read_text())["rows"] if r["id"] == "buffer-room-sensor")
        k6_on_0 = si_gate(mod, {**k6_row["gate"], "value": "0.0"})
        k6_unavail = si_gate(mod, {**k6_row["gate"], "value": "unavailable"})
        k6_other = si_gate(mod, k6_row["gate"])
        ent = si_key(mod, k6_row["gate"]["entity"])
        arm("si k6 is True at 0.0 C (is not None, not truthy) and False when unavailable or unconfigured",
            (k6_on_0({ent: "sensor.buffer_room"}), k6_unavail({ent: "sensor.buffer_room"}), k6_other({})),
            (True, False, False))
    finally:
        shutil.rmtree(t, ignore_errors=True)


def _si_axis(reg, i):
    return next(a for a in reg["axes"] if a["id"] == i)


def _si_bundle(reg, keep, fold):
    """`fold`'s keys and present values moved into axis `keep`, `fold` dropped: the bundled form."""
    a, b = _si_axis(reg, keep), _si_axis(reg, fold)
    a["keys"] += b["keys"]
    a["present"].update(b["present"])
    reg["axes"].remove(b)


def _si_refused(repo):
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            run("d12-installs", repo)
        return "passed"
    except Refuse:
        return "Refuse"


def self_test(production=False):
    """Every universe's arms but PRODUCTION's on a stdlib interpreter; production=True runs
    PRODUCTION's alone, from an interpreter the integration imports in."""
    arms, fails = 0, []

    def arm(name, got, want):
        nonlocal arms
        arms += 1
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    def count(u, t, **opt):
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                return len(run(u, t, **opt))
        except Refuse:
            return "Refuse"

    def finish():
        if fails:
            print("SELF-TEST FAILED: " + "; ".join(fails), file=sys.stderr)
            return 1
        print(f"SELF-TEST passed ({arms} arms)")
        return 0

    def planted_arms(us):
        for u, opt, n, delete, after, empty in PLANTED:
            if u not in us:
                continue
            for label, edit, want in (("planted", None, n), ("one item deleted", delete, after), ("source emptied", empty, "Refuse")):
                t = Path(tempfile.mkdtemp())
                try:
                    plant(t)
                    if edit:
                        edit(t)
                    arm(f"{u} {opt or ''} {label}", count(u, t, **opt), want)
                finally:
                    shutil.rmtree(t, ignore_errors=True)

    us = [u for u in UNIVERSES if (u in PRODUCTION) == production]
    live = Path(__file__).resolve().parents[2] if production else Path(".")
    for u in us:
        for opt in ({}, *[o for n, o, *_ in PLANTED if n == u and o and "ast_only" not in o], *([{"plane": "price-weather"}] if u == "d0-grid" else [])):
            try:
                with contextlib.redirect_stderr(io.StringIO()):
                    ls = run(u, live, **opt)
            except Refuse as e:
                ls = []
                fails.append(f"live {u} {opt}: {e}")
            arm(f"live {u} {opt}", (len(ls) >= 1, ls == sorted(ls), len(ls) == len(set(ls))), (True, True, True))
    if production:
        planted_arms(us)
        si_self_test(arm)
        return finish()
    print(f"leaving out {', '.join(PRODUCTION)}: tests/doc_claims.py runs its arms", file=sys.stderr)
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            d3_all = run("d3-sites", live)
            by_state = {st: run("d3-sites", live, state=st) for st in ("killed", "triaged", "unrecorded", "debt") if any(l.split(" #")[0].rsplit(" ", 1)[1].split(":")[0] == st for l in d3_all)}
            by_file = [l.split() for l in run("d3-sites", live, by_file=True)]
        arm("live d3-sites: the --state filters partition the universe", sorted(l for ls in by_state.values() for l in ls), d3_all)
        arm("live d3-sites: each --state filter holds only its state", all(l.split(" #")[0].rsplit(" ", 1)[1].split(":")[0] == st for st, ls in by_state.items() for l in ls), True)
        seats = {k: run("d3-sites", live, state=f"debt:D3-{k}") for k in ("s1", "s2", "s3")}
        arm("live d3-sites: --state debt:D3-s<k> holds that seat's debt, and the seats partition --state debt",
            (all(l.split(" #")[0].endswith(f" debt:D3-{k}") for k, ls in seats.items() for l in ls),
             sorted(l for ls in seats.values() for l in ls) == sorted(by_state.get("debt", []))), (True, True))
        arm("live d3-sites --by-file: each file's four state counts sum to its total, and the totals to the universe",
            (all(int(r[1]) == sum(map(int, r[2:6])) for r in by_file), sum(int(r[1]) for r in by_file)), (True, len(d3_all)))
    except Refuse as e:
        fails.append(f"live d3-sites options: {e}")
    try:
        arm("live briefs", len(briefs(live)) >= 1, True)
    except Refuse as e:
        fails.append(f"live briefs: {e}")
    arm("every universe has a planted arm", sorted({n for n, *_ in PLANTED}), sorted(UNIVERSES))
    planted_arms(us)
    t = Path(tempfile.mkdtemp())
    try:
        plant(t)
        arm("d0-grid plane", run("d0-grid", t, plane="price-weather"), ["p1/w1", "p2/w1"])
        arm("d14 open", run("d14-classes", t, status="open"), ["open production A"])
        arm("d1-stores lines: DOMAINS keys, each earlier step of CONFIG_ENTRY_VERSION and of a *_STORE_VERSION, a v1 store once",
            run("d1-stores", t), ["store a", "store b", f"upgrade {PKG}/const.py:CONFIG_ENTRY_VERSION v1->3", f"upgrade {PKG}/const.py:CONFIG_ENTRY_VERSION v2->3",
                                  f"upgrade {PKG}/store.py:LEDGER_STORE_VERSION v1->2", f"upgrade {PKG}/store.py:MAP_STORE_VERSION v1 (no earlier version)"])
        arm("d1-inputs lines: a flow key behind an entity selector (one outside the CONF_*_ENTITY shape, two a loop binds), "
            "and a key the reset keeps as an entity assignment by the wiring's rule or its literal entry",
            run("d1-inputs", t), [f"input {k}" for k in ("CONF_A_ENTITY", "CONF_B_ENTITY", "CONF_F_SENSOR", "CONF_H1", "CONF_H2", "CONF_W_SENSOR")])
        g = Path(tempfile.mkdtemp())
        try:
            plant(g)
            cut(f"{PKG}/entry_config.py", "endswith('_entity')", "endswith(('_entity', '_entities'))")(g)
            cut(f"{PKG}/const.py", "CONF_H1 = 'h1'\n", "CONF_H1 = 'h1'\nCONF_G_LIST = 'g_entities'\n")(g)
            arm("d1-inputs reads a wiring rule whose endswith takes a tuple: a key by either ending",
                [k for k in run("d1-inputs", g) if k in ("input CONF_B_ENTITY", "input CONF_G_LIST")], ["input CONF_B_ENTITY", "input CONF_G_LIST"])
        finally:
            shutil.rmtree(g, ignore_errors=True)
        for label, edit in (("an entity selector outside an `_F` row", cut(CF, "ROWS = (", "LOOSE = _entity_of('x')\nROWS = (")),
                            ("an entity selector row whose key is no name", cut(CF, "_F('s', CONF_A_ENTITY,", "_F('s', 'a_entity',")),
                            ("a wiring rule holding a test the census cannot read", cut(f"{PKG}/entry_config.py", "key.endswith('_entity')", "key[-7:] == '_entity'")),
                            ("a FACTORY_KEPT holding a second comprehension", cut(f"{PKG}/entry_config.py", "**_WIRING})", "**_WIRING, **{k: 'other' for k in ()}})")),
                            ("an isinstance test on the loop's name, not its value", cut(f"{PKG}/entry_config.py", "isinstance(key, str)", "isinstance(name, str)"))):
            g = Path(tempfile.mkdtemp())
            try:
                plant(g)
                edit(g)
                arm(f"d1-inputs {label} is refused", count("d1-inputs", g), "Refuse")
            finally:
                shutil.rmtree(g, ignore_errors=True)
        arm("d1-excepts lines carry broad or narrow", [l.split()[1] for l in run("d1-excepts", t)], ["broad", "narrow"])
        arm("d1-lifecycle lines: an async_track_* call, a LIFE_CALLS call and every entry point",
            run("d1-lifecycle", t), sorted([f"async_create_task {X}:12 f", f"async_track_time_interval {X}:11 f", *[f"entry {f}" for f in ENTRY]]))
        arm("d16-writes lines: the .services.async_call sites and log_held, not an async_call on another receiver",
            run("d16-writes", t), [f"hold {X}:4 f", f"write {X}:2 f domain=a", f"write {X}:3 f domain=a"])
        arm("d1-parsers lines: a parse def, json.loads, a bare .json() and async_subscribe, not a .json(x) with an argument",
            run("d1-parsers", t), [f"def {PKG}/p.py:2 parse_a", f"json {PKG}/p.py:3 parse_a", f"response {PKG}/p.py:5 g", f"subscribe {PKG}/p.py:7 g"])
        arm("d0-modules follows `from <package> import <module>`", f"{PKG}/t.py" in run("d0-modules", t), True)
        arm("d9-collections a module-level function's self is no class's collection", [l for l in run("d9-collections", t) if l.startswith("helper.")], [])
        arm("d9-solves lines: the solver's call, the recursive call inside its module, the coordinator's call and its bare reference",
            [(l.split(" <- ")[0], l.rsplit(" ", 1)[-1]) for l in run("d9-solves", t)],
            [("path go", "C.cycle"), ("path go", "(ref)"), ("path go", "go"), ("solve _multi_start_minimize", "go")])
        # D16's site rule and its one axis; D17's kinds. Each edit is of a fresh plant.
        def planted(*edits, u="d16-writes", **opt):
            d = Path(tempfile.mkdtemp())
            try:
                plant(d)
                for e in edits:
                    e(d)
                with contextlib.redirect_stderr(io.StringIO()):
                    return run(u, d, **opt)
            except Refuse:
                return "Refuse"
            finally:
                shutil.rmtree(d, ignore_errors=True)
        CALL, more = "    hass.services.async_call('a', 'b')\n", lambda line: cut(X, "    log_held('x')\n", "    log_held('x')\n" + line)
        writes = lambda ls: sorted(l.split(" ", 2)[2] for l in ls if l.startswith("write "))
        arm("d16 a write line names its literal domain", writes(planted()), ["f domain=a", "f domain=a"])
        arm("d16 a call on a read-only domain is no write (the count stays)", len(planted(more("    hass.services.async_call('weather', 'get_forecasts')\n"))), 3)
        arm("d16 null control: the same call on another domain is a write", len(planted(more("    hass.services.async_call('number', 'set_value')\n"))), 4)
        arm("d16 a reference handed on uncalled is a write with no literal domain", writes(planted(more("    g = hass.services.async_call\n"))), ["f domain=?", "f domain=a", "f domain=a"])
        arm("d16 a call whose domain is no literal is a cell, never dropped", writes(planted(cut(X, CALL, "    hass.services.async_call(*svc(e), {})\n"))), ["f domain=?", "f domain=a"])
        arm("d16 a command through the write door is a write of its caller, by either import; another `call` is none",
            writes(planted(more("    call('c')\n    write_door.send_command(hass, 'number', 's', {})\n"))) + writes(planted(cut(
                X, "def f(hass):\n", "from .write_door import call\ndef f(hass):\n    call(hass, 'select', 's', {})\n"))),
            ["f domain=a", "f domain=a", "f domain=number", "f domain=a", "f domain=a", "f domain=select"])
        arm("d16 a domain passed by keyword is read", writes(planted(cut(X, CALL, "    hass.services.async_call(domain='weather', service='s')\n"))), ["f domain=a"])
        real_states = STATES
        try:
            globals()["STATES"] = tuple(st for st in real_states if st[0] != "idle")
            arm("d16 --cells is sites x states: one state cut drops one cell per site", len(planted(cells=True)), 3 * (len(real_states) - 1))
        finally:
            globals()["STATES"] = real_states
        arm("d16 --cells each site carries every state once", sorted({l.rsplit(" | ", 1)[1] for l in planted(cells=True)}), sorted(n for n, _ in STATES))
        arm("d16 --cells a duty mode added in production and rowed by no state is refused",
            planted(cut(f"{PKG}/const.py", "('off', 'observe', 'control')", "('off', 'observe', 'control', 'eco')"), cells=True), "Refuse")
        arm("d16 --cells a duty mode a state names and production dropped is refused",
            planted(cut(f"{PKG}/const.py", "('off', 'observe', 'control')", "('off', 'control')"), cells=True), "Refuse")
        arm("d17 --kind prints one prefix's lines", planted(u="d17-features", kind="service"), ["service set_a", "service set_b"])
        def cli(*argv):
            d = Path(tempfile.mkdtemp())
            try:
                plant(d)
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                    rc = main([*argv, "--repo", str(d)])
                return rc, buf.getvalue().splitlines()
            finally:
                shutil.rmtree(d, ignore_errors=True)
        arm("d17 the command line's --kind reaches the filter", cli("d17-features", "--kind", "service"), (0, ["service set_a", "service set_b"]))
        arm("d17 the kinds partition the universe", sorted(l for k in KINDS for l in (lambda r: [] if r == "Refuse" else r)(planted(u="d17-features", kind=k))), planted(u="d17-features"))
        real_kinds = KINDS
        try:
            globals()["KINDS"] = tuple(k for k in real_kinds if k != "blueprint")
            arm("d17 a printed prefix KINDS does not name is refused", planted(u="d17-features"), "Refuse")
        finally:
            globals()["KINDS"] = real_kinds
        arm("d0-modules follows an absolute import of the package", f"{PKG}/u.py" in run("d0-modules", t), True)
        arm("d3-sites --ast --by-file counts the sites per file", run("d3-sites", t, ast_only=True, by_file=True), [f"{X} 5"])
        quiet = contextlib.redirect_stderr(io.StringIO())
        cells = run("d0-grid", t)
        arm("d0-grid a cell names D0.md step 4's axis levels", [sorted({c.split("/")[k] for c in cells}) for k in (2, 3, 4, 5)],
            [sorted(TOPOLOGY), sorted(DHW), sorted(PLANT), ["24h", "48h", "6h"]])
        arm("d0-grid the two plants round 10's escapes name are levels", {"manual-valve-buffer", "flow-setpoint-behind-valve"} <= set(PLANT), True)
        arm("d3-sites with no ledger source and no --ast is refused", count("d3-sites", t), "Refuse")
        rm(CO)(t)
        arm("d0-modules with no coordinator.py is refused", count("d0-modules", t), "Refuse")
        shutil.rmtree(t)
        t.mkdir()
        plant(t)
        arm("d9-solves a caller outside the solver's module is printed and not climbed", [l for l in run("d9-solves", t) if "cycle <-" in l], [])
        with quiet:
            arm("d12 a cell with no ledger row is not run", {l.split("\t", 1)[1] for l in run("d12-cells", t)}, {"not run"})
        led = t / "ledger.tsv"
        for label, text, want in (("a ledger row is joined", "level mode=m1\tsimulation\ttests/x.py::t\n", 6),
                                  ("an unknown source is refused", "level mode=m1\thearsay\ttests/x.py::t\n", "Refuse"),
                                  ("a row asserting nothing is refused", "level mode=m1\tsimulation\t \n", "Refuse"),
                                  ("a row naming no cell is refused", "level mode=m9\tsimulation\ttests/x.py::t\n", "Refuse"),
                                  ("a pair row without --pairs is refused", "pair mode=m1 & price_shape=p1\tbundle\ttests/x.py::t\n", "Refuse")):
            led.write_text(text)
            arm(f"d12 ledger: {label}", count("d12-cells", t, ledger=str(led)), want)
        led.write_text("level mode=m1\tsimulation\ttests/x.py::t\n")
        with contextlib.redirect_stderr(io.StringIO()):
            arm("d12 ledger: the joined row prints its source and test", [l for l in run("d12-cells", t, ledger=str(led)) if "not run" not in l],
                ["level mode=m1\tsimulation\ttests/x.py::t"])
        led.write_text("# a comment\nlevel mode=m9\tsimulation\ttests/x.py::t\n")
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                run("d12-cells", t, ledger=str(led))
            msg = "passed"
        except Refuse as e:
            msg = str(e)
        arm("a ledger refusal names the row's line", f"{led}:2:" in msg, True)
        arm("d12 a missing ledger is refused", count("d12-cells", t, ledger=str(t / "none.tsv")), "Refuse")
        edit_json(OBJECTIVE, lambda d: d["population"][2].update(levels={"min": 1, "max": 9}))(t)
        with contextlib.redirect_stderr(io.StringIO()):
            arm("d12 a NO-READ axis whose levels are declared is one cell per level", [l for l in run("d12-cells", t) if "size" in l],
                ["level size=max\tnot run", "level size=min\tnot run"])
        arm("d12 a declared level pairs with every level of another axis", count("d12-cells", t, pairs=True), (4 + 2) + (4 + 4 * 2) + 2)
        led.write_text("level size=min\tsimulation\ttests/x.py::t\n")
        arm("d12 ledger: a declared level's row is joined", count("d12-cells", t, ledger=str(led)), 4 + 2 + 2)
        edit_json(OBJECTIVE, lambda d: d["population"].append({"axis": "area", "kind": None, "levels": {"lo": 1, "hi": 2}, "no_read": "r", "builder": "G"}))(t)
        arm("d12 two declared axes pair with each other once", count("d12-cells", t, pairs=True), (4 + 4) + (4 + 4 * 4 + 2 * 2) + 2)
        edit_json(OBJECTIVE, lambda d: (d["population"].pop(), d["population"][2].update(levels={})))(t)
        arm("d12 a NO-READ axis declaring no level is no cell", count("d12-cells", t), 4 + 2)
        arm("with no ledger a census prints its items alone", run("d1-inputs", t)[:2], ["input CONF_A_ENTITY", "input CONF_B_ENTITY"])
        for label, text, want in (("a census line is joined to its driving test, the rest not run", "# c\n\ninput CONF_A_ENTITY\ttests/x.py::t\n",
                                   ["input CONF_A_ENTITY\ttests/x.py::t"] + [f"input {k}\tnot run" for k in ("CONF_B_ENTITY", "CONF_F_SENSOR", "CONF_H1", "CONF_H2", "CONF_W_SENSOR")]),
                                  ("a census row naming no test is refused", "input CONF_A_ENTITY\t\n", "Refuse"),
                                  ("a census row with a source column is refused", "input CONF_A_ENTITY\tsimulation\ttests/x.py::t\n", "Refuse"),
                                  ("a census row naming no item is refused", "input CONF_Z_ENTITY\ttests/x.py::t\n", "Refuse")):
            led.write_text(text)
            try:
                got = run("d1-inputs", t, ledger=str(led))
            except Refuse:
                got = "Refuse"
            arm(f"ledger: {label}", got, want)
        bd = t / "dev/governance/dimensions"
        bd.mkdir(parents=True)

        def cited(text):
            (bd / "D1.md").write_text(text)
            try:
                return briefs(t)
            except Refuse:
                return "Refuse"
        arm("briefs: a cited universe that prints is ok, across a line wrap", cited("1. Per line of `python3 tools/audit/enumerate.py\n   d2-identities --cells`.\n"), ["ok D1 d2-identities --cells"])
        arm("briefs: a citation of no universe is refused", cited("1. `enumerate.py d1-nothing`\n"), "Refuse")
        arm("briefs: a tree whose briefs cite none is refused", cited("1. Enumerate by hand.\n"), "Refuse")
        arm("briefs: one refused citation beside a good one refuses the tree", cited("1. `enumerate.py d1-inputs` and `enumerate.py d1-nothing`\n"), "Refuse")
        arm("briefs: a citation's options are run as cited", (cut(f"{PKG}/const.py", DUTY)(t), cited("1. `enumerate.py d16-writes --cells`\n"))[1], "Refuse")
        (t / BUNDLES).write_text('{"bundles": []}')
        arm("briefs: a cited universe that is empty is refused", cited("1. `enumerate.py d15-installs`\n"), "Refuse")
        plant_bundles(t)
        edit_json(BUNDLES, lambda d: d["bundles"][0].update(evidence="tests/gone.py"))(t)
        arm("d15 a bundle whose evidence is not in the tree is refused", count("d15-installs", t), "Refuse")
        cut(CO, "    async def _run(self):\n        return await _await_optimize(self.hass, self._opt, self.a)\n")(t)
        arm("d1-solve-state an executor caller that moved is refused, not read short", count("d1-solve-state", t), "Refuse")
        edit_json(IDENTITIES, lambda d: d["identities"][0].update(grid=["no_such_axis"]))(t)
        arm("d2 a grid axis with no level is refused", count("d2-identities", t), "Refuse")
        edit_json(IDENTITIES, lambda d: d["identities"][0].update(grid=["mode"], id=""))(t)
        arm("d2 an identity with no id is refused", count("d2-identities", t), "Refuse")
        edit_json(IDENTITIES, lambda d: d["identities"][0].update(id="i1", step="S1"))(t)
        arm("d2 an identity whose step is not M<n> is refused", count("d2-identities", t), "Refuse")
        # emitter_configs: live tree, CLI output, and drift/missing-source refusals.
        live_em = emitter_configs(live)
        arm("d2 emitter_configs maps live presets.py EMITTERS", sorted(live_em), ["floor", "radiators"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["d2-identities", "--emitter-configs", "--repo", str(live)])
        arm("d2 --emitter-configs prints JSON mapping", (rc, json.loads(buf.getvalue())), (0, live_em))
        live_em["floor"]["lower_floor_emitter"] = "mutated"
        arm("d2 emitter_configs returns a copy", EMITTER_CONFIGS["floor"]["lower_floor_emitter"], "floor")
        em_dir = Path(tempfile.mkdtemp())
        try:
            (em_dir / PKG).mkdir(parents=True)
            em_presets = "EMITTER_FLOOR = 'floor'\nEMITTER_RADIATORS = 'radiators'\nEMITTERS = (EMITTER_FLOOR, EMITTER_RADIATORS)\n"
            em_const = "CONF_LOWER_EMITTER = 'lower_floor_emitter'\nCONF_UPPER_EMITTER = 'upper_floor_emitter'\n"
            (em_dir / PKG / "presets.py").write_text(em_presets)
            (em_dir / PKG / "const.py").write_text(em_const)
            def em_try(repo):
                try:
                    return emitter_configs(repo)
                except Refuse:
                    return "Refuse"
            arm("d2 emitter_configs accepts planted presets and const", em_try(em_dir), EMITTER_CONFIGS)
            for label, fname_p, text in (
                ("extra level", "presets.py", "EMITTERS = ('floor', 'radiators', 'fan_coil')\n"),
                ("dropped level", "presets.py", "EMITTERS = ('floor',)\n"),
                ("unreadable element", "presets.py", "EMITTERS = (get_emitter(), 'radiators')\n"),
                ("non-tuple EMITTERS", "presets.py", "EMITTERS = {'floor': 1}\n"),
                ("renamed CONF_LOWER_EMITTER", "const.py", "CONF_LOWER_EMITTER = 'other'\nCONF_UPPER_EMITTER = 'upper_floor_emitter'\n"),
                ("missing CONF_UPPER_EMITTER", "const.py", "CONF_LOWER_EMITTER = 'lower_floor_emitter'\n"),
            ):
                (em_dir / PKG / "presets.py").write_text(em_presets)
                (em_dir / PKG / "const.py").write_text(em_const)
                (em_dir / PKG / fname_p).write_text(text)
                arm(f"d2 emitter_configs refuses {label}", em_try(em_dir), "Refuse")
            (em_dir / PKG / "presets.py").unlink()
            (em_dir / PKG / "const.py").write_text(em_const)
            arm("d2 emitter_configs refuses missing presets.py", em_try(em_dir), "Refuse")
            (em_dir / PKG / "presets.py").write_text(em_presets)
            saved_em = EMITTER_CONFIGS["floor"]["upper_floor_emitter"]
            try:
                EMITTER_CONFIGS["floor"]["upper_floor_emitter"] = "radiators"
                arm("d2 emitter_configs refuses mismatched config value", em_try(em_dir), "Refuse")
            finally:
                EMITTER_CONFIGS["floor"]["upper_floor_emitter"] = saved_em
        finally:
            shutil.rmtree(em_dir, ignore_errors=True)
        edit_json(BUNDLES, lambda d: d["bundles"][0].update(evidence="tests/profiles.py", date="yesterday"))(t)
        arm("d15 a bundle with no date is refused", count("d15-installs", t), "Refuse")
        for total in ("LEVELS", "PAIRS"):
            real = population_axes
            try:
                globals()["population_axes"] = lambda repo: (real(repo)[0], {**real(repo)[1], total: 0})
                arm(f"d12 a cell count that disagrees with the population's {total} is refused", count("d12-cells", t, pairs=True), "Refuse")
            finally:
                globals()["population_axes"] = real
        edit_json(OBJECTIVE, lambda d: d["population"][0].update(symbol="NO_SUCH_TUPLE"))(t)
        arm("d12 an unreadable population axis is refused", count("d12-cells", t), "Refuse")
        # --seat-counts: a seat whose files are code prints 0 outline rows, one holding a document does not; D15 prints
        # the register. The null control is the same seat once it holds the document.
        sc = Path(tempfile.mkdtemp())
        try:
            for f, text in {"a.md": "# A\n\n[x](b.md)\n", "b.py": "# one comment\nx = 1\n", "e.py": "",
                            BUNDLES: json.dumps({"bundles": [{"install": "i", "date": "2026-01-01", "round": 1, "steps": ["M1"], "evidence": "e.py"}]}),
                            "dev/audit/config/scopes.json": json.dumps({d: {"steps": ms, "seats": {k: [{"steps": ms}] for k in ks}} for d, ms, ks in (
                                ("D5", ["M1", "M2", "M3", "M4"], ("s1", "s2")), ("D6", ["M1", "M2"], ("s1",)), ("D15", ["M1"], ("s1",)))})}.items():
                (sc / f).parent.mkdir(parents=True, exist_ok=True)
                (sc / f).write_text(text)
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import text_ledger
            real_files, held = text_ledger.seat_files, {"D5-s1": ["a.md"], "D5-s2": ["b.py"], "D6-s1": ["a.md"]}
            try:
                text_ledger.seat_files = lambda seat, repo, ref: held[seat]
                got = dict(l.rsplit(" ", 1) for l in seat_counts(sc, sc, "HEAD"))
                arm("seat-counts: a code-only seat prints 0 for the document steps and not for its comments",
                    [got[f"D5-s2 M{i}"] == "0" for i in (1, 2, 3, 4)], [True, True, True, False])
                arm("seat-counts: a seat holding a document prints none of them 0", [got["D5-s1 M1"], got["D5-s1 M2"], got["D5-s1 M3"] == "0"], ["1", "2", False])
                arm("seat-counts: D15 prints the register's lines, and a step no enumerator counts per seat prints no line",
                    [got["D15-s1 M1"], "D6-s1 M2" in got], ["1", False])
                held["D5-s2"] = ["b.py", "a.md"]
                arm("seat-counts: the same seat given the document moves off 0", "D5-s2 M1 1" in seat_counts(sc, sc, "HEAD"), True)
            finally:
                text_ledger.seat_files = real_files
        finally:
            shutil.rmtree(sc, ignore_errors=True)
        g = Path(tempfile.mkdtemp())
        try:
            plant(g)
            (g / "blueprints/automation/untracked.yaml").write_text("")
            sys.path.append(str(Path(__file__).resolve().parents[2] / "tests"))
            from throwaway_git import throwaway_git_init
            env = throwaway_git_init(g, "-q")
            for a in (["add", "-A", ":!blueprints/automation/untracked.yaml"], ["commit", "-q", "-m", "plant"]):
                subprocess.run(["git", *a], cwd=g, env=env, capture_output=True, check=True)
            arm("in a git checkout an untracked file is in no universe", [l for l in run("d17-features", g) if "blueprint" in l], ["blueprint blueprints/automation/b.yaml"])
        finally:
            shutil.rmtree(g, ignore_errors=True)
    finally:
        shutil.rmtree(t, ignore_errors=True)
    return finish()


def text_lines(kinds, dim=None):
    """How many lines a text_ledger.py enumerator prints for one seat's files: outline rows of these kinds, or
    the units of `dim`; `documents` keeps the files outline has a row for (D5.md step 3: "those documents")."""
    def count(t, root, files):
        outlined = {f: t.outline(f, t.read(root, f)) for f in files}
        if dim is None:
            return sum(k in kinds for rows in outlined.values() for _, k, _ in rows)
        return len(list(t.enumerate_units(root, [f for f in files if outlined[f]] if kinds == "documents" else files, dim)))
    return count


# The steps whose brief names an enumerator that runs for one seat. A step not here prints no line.
SEAT_LINES = {"D5.M1": text_lines(("document",)), "D5.M2": text_lines(("heading", "link")),
              "D5.M3": text_lines("documents", "D6"), "D5.M4": text_lines("all", "D5"), "D6.M1": text_lines("all", "D6")}


def seat_counts(root, git, ref):
    """`<seat> <step> <lines>`: what each step's own enumerator prints for each seat that owns it, 0 among
    them. audit-find.js takes a universe of 0 from a seat only where this prints 0. D15's universe is the
    whole register, whichever seat owns the step."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import text_ledger
    from concurrent.futures import ThreadPoolExecutor
    scopes, out = json.loads((root / "dev/audit/config/scopes.json").read_text()), []
    seats = [f"{d}-{k}" for d in ("D5", "D6") for k in scopes[d]["seats"]]
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        cells = dict(zip(seats, pool.map(lambda x: text_ledger.seat_files(x, str(git), ref), seats)))
    for dim in ("D5", "D6", "D15"):
        for key, blocks in scopes[dim]["seats"].items():
            steps = [m for m in scopes[dim]["steps"] if any(m in b["steps"] for b in blocks)]
            files = cells.get(f"{dim}-{key}", [])
            for m in steps:
                if dim == "D15":
                    out.append(f"{dim}-{key} {m} {len(run('d15-installs', root))}")
                elif f"{dim}.{m}" in SEAT_LINES:
                    out.append(f"{dim}-{key} {m} {SEAT_LINES[f'{dim}.{m}'](text_ledger, root, files)}")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("universe", nargs="?", choices=sorted(UNIVERSES))
    ap.add_argument("--repo", default=".")
    ap.add_argument("--cells", action="store_true")
    ap.add_argument("--emitter-configs", action="store_true")
    ap.add_argument("--pairs", action="store_true")
    ap.add_argument("--kind", choices=KINDS)
    ap.add_argument("--ledger")
    ap.add_argument("--status")
    ap.add_argument("--plane", choices=("price-weather",))
    ap.add_argument("--state", help="killed, triaged, unrecorded, debt, or debt:D3-s<k> for one D3 seat's routed test debt")
    ap.add_argument("--by-file", action="store_true")
    ap.add_argument("--ast", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--production", action="store_true", help="with --self-test: PRODUCTION's arms alone")
    ap.add_argument("--briefs", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--installs", action="store_true")
    ap.add_argument("--seat-counts", action="store_true", help="lines each per-seat enumerator prints, per seat and step")
    ap.add_argument("--git", help="with --seat-counts: the checkout check_scopes.py reads --ref from (default --repo)")
    ap.add_argument("--ref", default="HEAD")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test(production=a.production)
    if not a.universe and not a.briefs and not a.seat_counts:
        ap.error("universe required")
    try:
        if a.seat_counts:
            print("\n".join(seat_counts(Path(a.repo), a.git or a.repo, a.ref)))
            return 0
        if a.universe == "d2-identities" and a.emitter_configs:
            print(json.dumps(emitter_configs(Path(a.repo)), sort_keys=True))
            return 0
        if a.universe == "d12-installs" and (a.markdown or a.installs):
            print("\n".join(d12installs(Path(a.repo), markdown=a.markdown, installs=a.installs)))
            return 0
        ls = briefs(Path(a.repo)) if a.briefs else run(a.universe, a.repo, cells=a.cells, pairs=a.pairs, kind=a.kind, ledger=a.ledger, status=a.status, plane=a.plane,
                 state=a.state, by_file=a.by_file, ast_only=a.ast)
    except (Refuse, SyntaxError, json.JSONDecodeError) as e:
        print(f"REFUSE: {e}", file=sys.stderr)
        return 2
    print("\n".join(ls))
    return 0


if __name__ == "__main__":
    sys.exit(main())
