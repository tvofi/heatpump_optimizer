#!/usr/bin/env python3
"""Round 11 class sweep, N-swallowed-failure: every except handler of the package whose caught
failure is recorded below WARNING or not at all, and does not leave the handler.

Universe: `tools/audit/enumerate.py d1-excepts` (every except handler in the package).
Seam (static, AST of the handler body, nested defs excluded):
  - no `raise` in the handler, and its body can end without raising: a call of a module function
    counts as a raise when that function's own body cannot end any other way (`cannot_end`), and
  - the highest record it makes is below WARNING: direct `_LOGGER.<level>` calls, `log_held(...)`
    (a latched WARNING), `_LOGGER.exception`, and one level of functions in the handler's own file
    that it calls by name, whose own body logs at WARNING+ (e.g. `self._weather_fetch_failed`),
    count as records. Helpers in other package modules are not looked up.
Each seam carries: kind (broad/narrow), whether its try body awaits (an I/O operation), and whether
the handler hands the error object on (`err` in a returned/assigned value). It also carries the
finder's executed reading where an arm reached it. That is lifecycle injection (out/inj_*.jsonl:
WARNING+ records added over the fault-free control across the armed phases) or the local arm
(m5_table.tsv).

Command: PYTHONPATH=tests/hastub python3 <this> [--null] [--returning] [--star] [--perturb] [--json OUT]
  --null     a fixture module: a handler logging at WARNING, one re-raising, one returning the
             error, one narrow parse fallback, four that end in a call that always raises
             -> seams that are not 'carried'/'parse' = 0
  --returning  a fixture module of handlers that end in a call that can return: every one counts
  --star     the null's module with a star import after it: the four that end in a call count
  --perturb  a scratch copy of the package with one planted broad handler recording at debug
             appended to coordinator.py: every count 1 more
"""
import ast
import collections
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.getcwd()
ENUMERATE = os.path.join(ROOT, "tools", "audit", "enumerate.py")
RANK = {}
D1 = os.path.join(ROOT, "dev/audit/rounds/round11/D1/s3")
LEVEL = {"debug": 10, "info": 20, "warning": 30, "warn": 30, "error": 40, "exception": 40, "critical": 50}
PERSIST = ("async_save", "async_save_if_changed", "async_delay_save", "persist", "_persist", "async_remove")
NULL_SRC = '''
import logging
_LOGGER = logging.getLogger(__name__)
async def a(store):
    try:
        await store.async_save({})
    except Exception as err:
        _LOGGER.warning("x %s", err)
async def b(store):
    try:
        await store.async_save({})
    except Exception:
        raise
def c(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None
async def d(hass):
    try:
        await hass.services.async_call("a", "b", {})
    except Exception as err:
        return f"failed: {err}"
def _fail(err):
    _LOGGER.debug("failing: %s", err)
    raise RuntimeError(str(err)) from err
def _fail_by_way_of(err):
    if isinstance(err, OSError):
        _fail(err)
    else:
        raise RuntimeError("other") from err
async def _fail_async(err):
    _fail(err)
async def e(store):
    try:
        await store.async_save({})
    except Exception as err:
        _fail(err)
async def f(store):
    try:
        await store.async_save({})
    except Exception as err:
        _LOGGER.debug("x %s", err)
        _fail_by_way_of(err)
async def g(store):
    try:
        await store.async_save({})
    except Exception as err:
        await _fail_async(err)
async def h(store):
    try:
        await store.async_save({})
    except Exception as err:
        return _fail(store)
def reads(owner):
    return owner._fail
'''
# Handlers that end in a call that can return, one helper per way to get there. They are: a raise under
# a condition, either branch of two, a return before the raise, a raise caught inside, a suppressing
# `with`, a loop left early, a generator, a wrapped function, a coroutine never awaited. Also a recursion
# with no raise of its own, a name bound again later, a name bound locally, a function this module does
# not define, a generator by a nested default. A name bound by a `global` in a method or a nested
# function, by a match capture in the module or in the caller, by an import, by a string, a keyword,
# executed text or bytes. Also one bound by a store to the module's attribute, by a class around the
# handler, or mangled in one, from either side. And one handler that can go on with its loop before it
# reaches the call.
RETURNING_SRC = '''
import contextlib
import logging
from elsewhere import imported_fail
_LOGGER = logging.getLogger(__name__)
def _raises(err):
    raise RuntimeError(str(err)) from err
def _always(err):
    raise RuntimeError(str(err)) from err
def maybe(err):
    if isinstance(err, OSError):
        raise err
def half(err):
    if isinstance(err, OSError):
        raise err
    else:
        _LOGGER.debug("half")
def other_half(err):
    if isinstance(err, OSError):
        _LOGGER.debug("other half")
    else:
        raise err
def early(err):
    if err is None:
        return
    raise err
def caught(err):
    try:
        raise err
    except OSError:
        _LOGGER.debug("caught")
def suppressed(err):
    with contextlib.suppress(OSError):
        raise err
def looped(err):
    while True:
        if err is None:
            break
        raise err
def generated(err):
    yield err
    raise err
@contextlib.contextmanager
def wrapped(err):
    raise err
async def unawaited(err):
    raise err
def again(err):
    again(err)
def rebound(err):
    raise err
rebound = print
def by_default(err):
    if err:
        def inner(x=(yield)):
            return x
    raise err
def by_method(err):
    raise err
def by_nested(err):
    raise err
def by_match(err):
    raise err
def by_capture(err):
    raise err
def by_string(err):
    raise err
def in_class(err):
    raise err
def in_nested_class(err):
    raise err
def __mangled(err):
    raise err
def _Mangles__stored(err):
    raise err
def by_import(err):
    raise err
def by_keyword(err):
    raise err
def by_text(err):
    raise err
def by_bytes(err):
    raise err
def by_attribute(err):
    raise err
def _Mangles__mangled(err):
    return err
class Rebinds:
    def method(self):
        global by_method
        by_method = print
def rebinds():
    def nested():
        global by_nested
        by_nested = print
    nested()
match print:
    case by_match:
        pass
globals()["by_string"] = print
from elsewhere import other as by_import
globals().update(by_keyword=print)
exec("by_text = print")
exec(b"by_bytes = print")
sys.modules[__name__].by_attribute = print
def captures(store, handler):
    match handler:
        case by_capture:
            try:
                store.save()
            except Exception as err:
                by_capture(err)
class Binds:
    def in_class(err):
        return err
    try:
        print()
    except Exception as err:
        in_class(err)
class Outer:
    class Inner:
        def in_nested_class(err):
            return err
        try:
            print()
        except Exception as err:
            in_nested_class(err)
class Mangles:
    def use(self, store):
        try:
            store.save()
        except Exception as err:
            __mangled(err)
    def store(self):
        global __stored
        __stored = print
async def goes_on(stores):
    for store in stores:
        try:
            await store.async_save({})
        except Exception as err:
            if store is None:
                continue
            _always(err)
''' + "".join(f'''
async def use_{name}(store{", _raises=print" if name == "_raises" else ""}):
    try:
        await store.async_save({{}})
    except Exception as err:
        {name}(err)
''' for name in ("maybe", "half", "other_half", "early", "caught", "suppressed", "looped", "generated", "wrapped", "unawaited",
                 "again", "rebound", "_raises", "imported_fail", "by_default", "by_method", "by_nested",
                 "by_match", "by_import", "by_string", "by_keyword", "by_text", "by_bytes", "by_attribute",
                 "_Mangles__stored"))
# A star import can bind any name of the module, so no call in it is resolved: the null's four count.
STAR_SRC = NULL_SRC + "from elsewhere import *\n"
FIXTURES = {"--null": NULL_SRC, "--returning": RETURNING_SRC, "--star": STAR_SRC}


def fixture():
    return next((src for flag, src in FIXTURES.items() if flag in sys.argv), None)


def handlers():
    if fixture() is not None:
        return [("fixture.py", n.lineno, "broad" if n.type is None or getattr(n.type, "id", "") == "Exception" else "narrow", "?")
                for n in ast.walk(ast.parse(fixture())) if isinstance(n, ast.ExceptHandler)]
    out = subprocess.run([sys.executable, ENUMERATE, "d1-excepts"], capture_output=True,
                         text=True, check=True, cwd=ROOT).stdout.split("\n")
    rows = []
    for line in out:
        if not line.strip():
            continue
        loc, kind, func = line.split()[:3]
        f, ln = loc.rsplit(":", 1)
        rows.append((f, int(ln), kind, func))
    return rows


def source(f):
    if f == "fixture.py":
        return fixture()
    s = open(os.path.join(ROOT, f), encoding="utf-8").read()
    return s


# One planted instance: a broad handler that records its failure at debug and goes on (D1-s3-05's shape).
PLANT = ("\n\ndef _planted_swallow(store):\n    try:\n        store.async_delay_save(dict)\n"
         "    except Exception as err:\n        _LOGGER.debug(\"planted: %s\", err)\n")


def planted_root():
    """A scratch root holding a copy of the package with PLANT appended to coordinator.py."""
    import shutil
    import tempfile
    root = tempfile.mkdtemp(prefix="swallowed-")
    pkg = os.path.join(root, "custom_components", "heatpump_optimizer")
    shutil.copytree(os.path.join(ROOT, "custom_components", "heatpump_optimizer"), pkg,
                    ignore=shutil.ignore_patterns("__pycache__", "www"))
    with open(os.path.join(pkg, "coordinator.py"), "a", encoding="utf-8") as fh:
        fh.write(PLANT)
    return root


def walk_no_defs(nodes):
    stack = list(nodes)
    while stack:
        n = stack.pop()
        yield n
        for c in ast.iter_child_nodes(n):
            if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                stack.append(c)


def log_level(nodes):
    lv = 0
    for n in walk_no_defs(nodes):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr in LEVEL and isinstance(f.value, ast.Name) \
                    and "LOG" in f.value.id.upper():
                lv = max(lv, LEVEL[f.attr])
            elif isinstance(f, ast.Name) and f.id == "log_held":
                lv = max(lv, 30)
    return lv


def called_names(nodes):
    out = set()
    for n in walk_no_defs(nodes):
        if isinstance(n, ast.Call):
            f = n.func
            out.add(f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else "")
    return out


def raising_call(expr, defs, seen):
    """Whether `expr` is a call of a function of this module that can only raise, read from its body.
    Resolved only through `module_functions`; a method, an import, a decorated function and one holding
    any `yield` are not, and an unresolved call can return, so its handler still counts."""
    awaited = isinstance(expr, ast.Await)
    call = expr.value if awaited else expr
    if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)):
        return False
    name = call.func.id
    fn = defs.get(name)
    if fn is None or name in seen or fn.decorator_list or awaited != isinstance(fn, ast.AsyncFunctionDef):
        return False
    if any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)):
        return False
    return cannot_end(fn.body, defs, seen | {name})


def cannot_end(body, defs, seen=frozenset()):
    """Whether every way through `body` raises. Any statement this does not model can end."""
    for s in body:
        if isinstance(s, ast.Raise):
            return True
        if isinstance(s, (ast.Expr, ast.Return)) and s.value is not None and raising_call(s.value, defs, seen):
            return True
        if isinstance(s, ast.If) and cannot_end(s.body, defs, seen) and cannot_end(s.orelse, defs, seen):
            return True
        if any(isinstance(n, (ast.Return, ast.Break, ast.Continue)) for n in walk_no_defs([s])):
            return False
    return False


def mentions(tree):
    """How often the module spells each name in any way but a plain read or an attribute read. Every word
    of every text field of every other node is counted, whatever the node is: a binding form unknown here,
    a call's keyword and a word inside a string (a source text, a docstring) all count."""
    out = collections.Counter()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Attribute, ast.Name)) and isinstance(n.ctx, ast.Load):
            continue
        for _field, v in ast.iter_fields(n):
            v = v.decode("latin-1") if isinstance(v, bytes) else v
            out.update(re.findall(r"\w+", v) if isinstance(v, str) else ())
    return out


def module_functions(tree):
    """name -> def, for the module's own functions whose def is the only mention of the name in any
    scope. None in a module with a star import, and none whose name holds `__`: a class body can turn
    `__f` into `_K__f`, so either spelling can stand for the other.
    Not visible here: a rebinding from another module, and one that never spells the name in this one."""
    named = mentions(tree)
    star = any(isinstance(n, ast.alias) and n.name == "*" for n in ast.walk(tree))
    return {n.name: n for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and named[n.name] == 1
            and not star and "__" not in n.name}


def _rank_keys(ids_funcs):
    """(file, func, rank of the handler's line within its function): the finder's arms ran at 92d38ecb,
    whose line numbers differ from this tree; the rank within a function is stable."""
    by = {}
    for hid, func in ids_funcs:
        f, ln = hid.rsplit(":", 1)
        by.setdefault((f, func), []).append(int(ln))
    out = {}
    for (f, func), lns in by.items():
        for k, ln in enumerate(sorted(lns)):
            out[f"{f}:{ln}"] = (f, func, k)
    return out


def finder_ranks():
    p = os.path.join(D1, "out", "m5_table.tsv")
    return _rank_keys([(c[0], c[2]) for c in (l.rstrip("\n").split("\t") for l in open(p))]) if os.path.exists(p) else {}


def lifecycle_readings():
    rec = {}
    for p in sorted(glob.glob(os.path.join(D1, "out", "inj_*.jsonl"))):
        for line in open(p):
            r = json.loads(line)
            armed = [ph for ph in r["phases"] if ph["phase"] != "refreshB2"]
            rec[RANK.get(r["id"], r["id"])] = {"fired": r["fired"], "added_warn": sum(ph["added_warn"] for ph in armed),
                            "added_any": sum(ph["added"] + ph["mark_logged"] for ph in armed),
                            "escaped": any((not ph["ok"] and ph["mark_escaped"]) or ph.get("task_mark") for ph in armed)}
    return rec


def local_readings():
    out = {}
    p = os.path.join(D1, "out", "m5_table.tsv")
    if os.path.exists(p):
        for line in open(p):
            c = line.rstrip("\n").split("\t")
            out[RANK.get(c[0], c[0])] = (c[3], c[4])
    return out


def main():
    if "--controls" in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-swallowed-failure"]))
    trees, funcs, module = {}, {}, {}
    seams = []
    global RANK, ROOT
    if "--perturb" in sys.argv:
        ROOT = planted_root()
    RANK = finder_ranks()
    life, local = lifecycle_readings(), local_readings()
    rows = handlers()
    here = _rank_keys([(f"{f}:{ln}", func) for f, ln, _k, func in rows])
    for f, ln, kind, func in rows:
        if f not in trees:
            trees[f] = ast.parse(source(f))
            funcs[f] = {}
            module[f] = module_functions(trees[f])
            for n in ast.walk(trees[f]):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcs[f].setdefault(n.name, []).append(n)
        try_node, h = next((t, hh) for t in ast.walk(trees[f]) if isinstance(t, ast.Try)
                           for hh in t.handlers if hh.lineno == ln or (hh.body and hh.body[0].lineno == ln))
        if any(isinstance(n, ast.Raise) for n in walk_no_defs(h.body)):
            continue
        if cannot_end(h.body, module[f]):
            continue
        lv = log_level(h.body)
        for name in called_names(h.body):  # one level, the handler's own file only
            for fn in funcs[f].get(name, []):
                lv = max(lv, log_level(fn.body))
        if lv >= 30:
            continue
        errname = h.name
        carried = bool(errname) and any(
            isinstance(n, (ast.Return, ast.Assign)) and errname in {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
            for n in walk_no_defs(h.body))
        awaits = any(isinstance(n, ast.Await) for n in walk_no_defs(try_node.body))
        tcalls = called_names(try_node.body)
        persist = bool(tcalls & set(PERSIST))
        hid = f"{f}:{ln}"
        seams.append({"id": hid, "kind": kind, "func": func, "record_level": lv, "carried": carried,
                      "awaits": awaits, "persist": persist,
                      "lifecycle": life.get(here.get(hid)), "local": local.get(here.get(hid))})
    for s in seams:
        lc = s["lifecycle"]
        print("SEAM", s["id"], s["kind"], s["func"], f"level={s['record_level']}", f"carried={s['carried']}",
              f"awaits={s['awaits']}", f"persist={s['persist']}",
              f"life={'-' if not lc else ('warn%d/any%d/fired%d' % (lc['added_warn'], lc['added_any'], lc['fired']))}",
              f"local={s['local'][1] if s['local'] else '-'}")
    print(f"RESULT handlers={len(rows)}")
    print(f"RESULT seams={len(seams)}")
    print(f"RESULT seams_broad={sum(s['kind'] == 'broad' for s in seams)}")
    print(f"RESULT seams_persist={sum(s['persist'] for s in seams)}")
    print(f"RESULT seams_not_carried_not_narrow_parse={sum(not s['carried'] and (s['kind'] == 'broad' or s['awaits']) for s in seams)}")
    if "--json" in sys.argv:
        json.dump(seams, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)


if __name__ == "__main__":
    main()
