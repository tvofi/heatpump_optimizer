"""Independent AST-reachability dead-code census of custom_components/heatpump_optimizer (finder a2).

Deliberately CONSERVATIVE (any doubt keeps a symbol alive), and independent of tests/structure.py:

  symbols  every top-level def/class/assignment target (tuple targets and defs nested in module-level
           if/try blocks included) and every class-body function (a member).
  roots    every module-level statement that is not a def/class (it runs at import), every decorator
           and base expression of a top-level def/class, a live class's non-def body, its dunders,
           every member whose name the Home Assistant stub base (tests/hastub) or HA's convention
           names define (an override the framework calls), async_step_* and HA platform entry points.
  edges    a Name load resolves through the module's own symbols and its import bindings (re-exports
           followed); ``m.N`` on a module binding resolves to that module; any other ``x.N`` reaches
           EVERY symbol named N (receivers untyped); every string constant reaches every symbol so
           named (getattr/dynamic lookups, __all__, patch targets), and getattr(x, f"P{..}") reaches
           P + every string of that module.
  tests are not roots. Prints each unreachable symbol; ``--json`` for machine output.
  ``--strict``: a string constant reaches a symbol only as a getattr/hasattr name (and f-string prefix
  rule), a class whose HA base the stub lacks keeps only its async_step_*/convention members, and
  ``self.N``/``cls.N`` inside class C reaches only C's in-package family's N.
  ``--no-prefix``: drop the getattr f-string prefix rule too (what a runtime sentinel must then prove).
"""
from __future__ import annotations

import ast
import builtins
import importlib
import inspect
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(sys.argv[sys.argv.index("--root") + 1]) if "--root" in sys.argv else Path.cwd()
STRICT_EARLY = "--strict" in sys.argv
PKGDIR = ROOT / "custom_components" / "heatpump_optimizer"
PKGNAME = "custom_components.heatpump_optimizer"
sys.path.insert(0, str(Path.cwd() / "tests" / "hastub"))
sys.path.insert(0, str(Path.cwd() / "tests"))
import structure as S  # noqa: E402  (only its convention-name tables)

CONV = set(S.HA_CONVENTION_NAMES) | set(S.HA_CONVENTION_METHODS) | set(S.HA_ENTITY_METHODS) | {
    "async_setup", "async_setup_entry", "async_unload_entry", "async_remove_entry", "async_migrate_entry",
    "async_reload_entry", "async_get_config_entry_diagnostics", "async_get_device_diagnostics",
    "async_get_options_flow", "async_create_fix_flow", "async_register", "async_remove_config_entry_device",
    "CONFIG_SCHEMA", "PLATFORMS", "DOMAIN", "VERSION", "MINOR_VERSION"}


def modname(p: Path) -> str:
    return p.relative_to(PKGDIR).as_posix()[:-3].replace("/", ".")


mods = {modname(p): ast.parse(p.read_text()) for p in sorted(PKGDIR.rglob("*.py"))}


def flat_body(stmts):
    """Module-level statements, descending into if/try/with blocks (they run at import too)."""
    for s in stmts:
        if isinstance(s, (ast.If, ast.Try, ast.With)) or type(s).__name__ == "TryStar":
            yield from flat_body(s.body)
            for h in getattr(s, "handlers", []):
                yield from flat_body(h.body)
            yield from flat_body(getattr(s, "orelse", []))
            yield from flat_body(getattr(s, "finalbody", []))
        else:
            yield s


def targets_of(t):
    if isinstance(t, ast.Name):
        yield t.id
    elif isinstance(t, (ast.Tuple, ast.List)):
        for e in t.elts:
            yield from targets_of(e)
    elif isinstance(t, ast.Starred):
        yield from targets_of(t.value)


# symbol key: (mod, name) for top-level, (mod, cls, name) for a member
syms: dict[tuple, ast.AST] = {}
by_name: dict[str, set[tuple]] = defaultdict(set)
classes: dict[tuple[str, str], ast.ClassDef] = {}
root_nodes: list[tuple[str, ast.AST, str | None]] = []   # (mod, node, class) walked as live code
units: dict[tuple, list[ast.AST]] = {}                   # symbol -> nodes walked when it is live
for m, t in mods.items():
    for s in flat_body(t.body):
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            k = (m, s.name)
            syms[k] = s
            by_name[s.name].add(k)
            root_nodes += [(m, d, None) for d in s.decorator_list]
            if isinstance(s, ast.ClassDef):
                classes[k] = s
                root_nodes += [(m, b, None) for b in s.bases + s.keywords]
                body = []
                for it in s.body:
                    if isinstance(it, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        mk = (m, s.name, it.name)
                        syms[mk] = it
                        by_name[it.name].add(mk)
                        units[mk] = [it]
                        root_nodes += [(m, d, s.name) for d in it.decorator_list]
                    else:
                        body.append(it)
                units[k] = body
            else:
                units[k] = [s]
        elif isinstance(s, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            tg = s.targets if isinstance(s, ast.Assign) else [s.target]
            names = [n for x in tg for n in targets_of(x)]
            for n in names:
                if not (n.startswith("__") and n.endswith("__")):
                    syms[(m, n)] = s
                    by_name[n].add((m, n))
            # the VALUE of an assignment runs at import: it is a root, not the symbol's unit
            if s.value is not None:
                root_nodes.append((m, s.value, None))
            if isinstance(s, ast.AnnAssign):
                root_nodes.append((m, s.annotation, None))
            for x in tg:
                if not isinstance(x, (ast.Name, ast.Tuple, ast.List)):
                    root_nodes.append((m, x, None))
        elif not isinstance(s, (ast.Import, ast.ImportFrom)):
            root_nodes.append((m, s, None))

# import bindings: (mod, local) -> ("sym", src_mod, name) | ("mod", src_mod)


def resolve_from(m: str, node: ast.ImportFrom) -> str | None:
    if node.level:
        pkg = m.split(".")[:-1]
        base = pkg[:len(pkg) - node.level + 1]
        return ".".join(base + ([node.module] if node.module else []))
    if node.module and (node.module == PKGNAME or node.module.startswith(PKGNAME + ".")):
        return node.module[len(PKGNAME) + 1:] if node.module != PKGNAME else ""
    return None


bind: dict[tuple[str, str], tuple] = {}
for m, t in mods.items():
    for n in ast.walk(t):
        if isinstance(n, ast.ImportFrom):
            src = resolve_from(m, n)
            if src is None:
                continue
            for a in n.names:
                local = a.asname or a.name
                cand = (src + "." + a.name).lstrip(".") if src else a.name
                if cand in mods:
                    bind[(m, local)] = ("mod", cand)
                elif a.name == "*":
                    for k in list(syms):
                        if len(k) == 2 and k[0] == src:
                            bind.setdefault((m, k[1]), ("sym", src, k[1]))
                else:
                    bind[(m, local)] = ("sym", src or "__init__", a.name)
        elif isinstance(n, ast.Import):
            for a in n.names:
                if a.name.startswith(PKGNAME + "."):
                    sub = a.name[len(PKGNAME) + 1:]
                    if a.asname and sub in mods:
                        bind[(m, a.asname)] = ("mod", sub)


def resolve(m: str, name: str, depth=0):
    if (m, name) in syms:
        return (m, name)
    b = bind.get((m, name))
    if b and b[0] == "sym" and depth < 10:
        return resolve(b[1], b[2], depth + 1)
    return None


# HA stub base attribute names: a member a stub base defines is a framework override
ext_names: dict[tuple[str, str], set[str]] = {}
for (m, c), node in classes.items():
    names = set()
    for b in node.bases:
        dotted = ast.unparse(b).split("[")[0]
        last = dotted.split(".")[-1]
        b2 = bind.get((m, dotted.split(".")[0]))
        if b2 is not None or (m, last) in syms:
            continue  # in-package base
        # find what external module it was imported from
        for n in ast.walk(mods[m]):
            if isinstance(n, ast.ImportFrom) and n.level == 0 and n.module and any(
                    (a.asname or a.name) == dotted.split(".")[0] for a in n.names):
                try:
                    obj = getattr(importlib.import_module(n.module),
                                  next(a.name for a in n.names if (a.asname or a.name) == dotted.split(".")[0]))
                    if inspect.isclass(obj):
                        for kls in obj.__mro__:
                            names |= set(vars(kls))
                except Exception as err:  # stub missing: record, keep conservative
                    names.add("*" if not STRICT_EARLY else "async_step_")
                    print(f"# stub miss {m}.{c} base {dotted}: {type(err).__name__}", file=sys.stderr)
    ext_names[(m, c)] = names


_bases: dict = {}
_subs: dict = defaultdict(set)


def _base_key(m, b):
    d = ast.unparse(b).split("[")[0].split(".")
    if len(d) == 2 and bind.get((m, d[0]), ("",))[0] == "mod":
        return resolve(bind[(m, d[0])][1], d[1])
    return resolve(m, d[-1])


for _k, _n in classes.items():
    _bases[_k] = [r for r in (_base_key(_k[0], b) for b in _n.bases) if r in classes]
    for _r in _bases[_k]:
        _subs[_r].add(_k)
_fam_cache: dict = {}


def family(key):
    """In-package bases and subclasses, transitively (a member reached on one is reached on all)."""
    if key in _fam_cache:
        return _fam_cache[key]
    fam, todo = set(), [key]
    while todo:
        k = todo.pop()
        if k in fam or k not in classes:
            continue
        fam.add(k)
        todo += _bases[k] + list(_subs[k])
    _fam_cache[key] = fam
    return fam


live: set[tuple] = set()
work: list[tuple[str, ast.AST, str | None]] = list(root_nodes)


def mark(k):
    if k and k not in live:
        live.add(k)
        if len(k) == 3:
            work.extend((k[0], n, k[1]) for n in units.get(k, []))
        else:
            work.extend((k[0], n, None) for n in units.get(k, []))
            if k in classes:
                ext = set().union(*(ext_names.get(f, set()) for f in family(k)))
                for fk in family(k):
                    mark(fk)
                    for it in classes[fk].body:
                        if isinstance(it, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            nm = it.name
                            if (nm.startswith("__") and nm.endswith("__")) or nm in CONV \
                                    or nm.startswith("async_step_") or nm in ext or "*" in ext:
                                mark((fk[0], fk[1], nm))


STRICT = "--strict" in sys.argv
for m in mods:
    for k in [k for k in syms if len(k) == 2 and k[0] == m and k[1].startswith("__") and k[1].endswith("__")]:
        mark(k)
    for n in CONV:
        if (m, n) in syms:
            mark((m, n))

while work:
    m, node, cls = work.pop()
    strings = []
    prefixes = []
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            mark(resolve(m, n.id))
            b = bind.get((m, n.id))
            if b and b[0] == "sym" and resolve(b[1], b[2]) is None:
                mark((b[1], b[2]))
        elif isinstance(n, ast.Attribute):
            base = n.value.id if isinstance(n.value, ast.Name) else None
            b = bind.get((m, base)) if base else None
            if b and b[0] == "mod":
                mark(resolve(b[1], n.attr))
            elif STRICT and cls is not None and base in ("self", "cls") and (m, cls) in classes:
                fam = family((m, cls))
                for k in by_name.get(n.attr, ()):
                    if len(k) == 3 and (k[0], k[1]) in fam:
                        mark(k)
            else:
                for k in by_name.get(n.attr, ()):
                    mark(k)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            strings.append(n.value)
            if not STRICT:
                for k in by_name.get(n.value, ()):
                    mark(k)
        elif STRICT and isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
                and n.func.id in ("getattr", "hasattr") and len(n.args) >= 2 \
                and isinstance(n.args[1], ast.Constant) and isinstance(n.args[1].value, str):
            for k in by_name.get(n.args[1].value, ()):
                mark(k)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "getattr" \
                and len(n.args) >= 2 and isinstance(n.args[1], ast.JoinedStr) and n.args[1].values \
                and isinstance(n.args[1].values[0], ast.Constant):
            prefixes.append(n.args[1].values[0].value)
    if prefixes and "--no-prefix" not in sys.argv:
        allstr = {c.value for c in ast.walk(mods[m]) if isinstance(c, ast.Constant) and isinstance(c.value, str)}
        for p in prefixes:
            for s in allstr:
                for k in by_name.get(p + s, ()):
                    mark(k)

dead = sorted(k for k in syms if k not in live and not (k[-1].startswith("__") and k[-1].endswith("__")))
if "--json" in sys.argv:
    print(json.dumps([list(k) for k in dead]))
else:
    for k in dead:
        node = syms[k]
        print(f"UNREACHABLE {k[0]}.py:{node.lineno} {'.'.join(k[1:])}")
    print(f"RESULT unreachable={len(dead)} symbols={len(syms)}")
