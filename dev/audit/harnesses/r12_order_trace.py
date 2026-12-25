"""R12-P7 runtime oracle for tools/audit/classes/p7_dst_compare.py: same-zone orderings the tests execute.

Each test script runs in its own child under HASTUB_TZ=Europe/Stockholm, with
every package module AST-rewritten at import so each <,<=,>,>= pair and each
min/max/sorted/bisect*/list.sort call records its operand types; results are
unchanged. Spawned subprocesses are not traced. The parent sets the record
against the enumerator's SEAM and UNTYPED lines, by (path, line).

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_order_trace.py SCRIPT [SCRIPT ...] [--timeout 200]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_order_trace.py --perturb

Expected for a sound enumerator: missed=0 (no line ordered two stamps of one
non-UTC zone without being a seam), false_numeric=0 (no seam line only ever
ordered non-datetimes). A line no script executed is unmeasured, not cleared.

One expected missed on tests/{dst_checks,manual_plan,open_meteo,debug_collect,
backtest}.py (--timeout 500): inputs.py:353 orders a State's last_reported
against last_updated, which Home Assistant writes in UTC and the enumerator
therefore reads as UTC; the test fixtures build States with local stamps.
Measured:
RESULT sites_executed=1152 datetime_sites=45 shared_zone_sites=1 missed=1 false_numeric=0 datetime_untyped=0 seams=31 seams_executed=17

--perturb (no SCRIPT) is the control: it traces its own script, which asks
quiet_windows.next_gchv_window about the 2026-10-25 repeated hour in Stockholm,
reads missed=0 against the full enumerator list, then drops the seam line with
the most shared evaluations: missed must rise by exactly one (missed counts
lines), else exit 1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"
import argparse, ast, atexit, bisect, builtins, functools, json, operator, runpy
import subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from importlib.machinery import SourceFileLoader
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
PKG_REL = "custom_components/heatpump_optimizer"
OPS = {ast.Lt: ("Lt", operator.lt), ast.LtE: ("LtE", operator.le),
       ast.Gt: ("Gt", operator.gt), ast.GtE: ("GtE", operator.ge)}
CALLS = ("min", "max", "sorted", "sort", "bisect", "bisect_left", "bisect_right", "insort")
BISECTS = {getattr(bisect, n): n for n in dir(bisect) if n.startswith(("bisect", "insort"))}

# Child state: record key -> [evaluations, both datetime, shared, differs, neither, ordered]
REC: dict = {}
NODES: list = []   # sid -> per-op (key, op) or None for a compare; key for a call
LOCK = threading.Lock()
LOCAL = threading.local()


def _is_utc(d):
    z = d.tzinfo
    return z is timezone.utc or (str(getattr(z, "key", z)) == "UTC" and not d.utcoffset())


def _instant(d):
    """The UTC instant as a span from datetime.min: no overflow at the range's edges, unlike astimezone."""
    return d.replace(tzinfo=None) - datetime.min - (d.utcoffset() or timedelta(0))


def _shared(values):
    seen = set()
    for d in values:
        if d.tzinfo is not None and not _is_utc(d):
            if id(d.tzinfo) in seen:
                return True
            seen.add(id(d.tzinfo))
    return False


def _add(key, ordered, dt, shared, differs, neither):
    with LOCK:
        r = REC.setdefault(key, [0, 0, 0, 0, 0, 0])
        r[0] += 1
        r[1] += dt
        r[2] += shared
        r[3] += differs
        r[4] += neither
        r[5] += ordered


def _note(sid, k, value):
    """Operand k of compare sid; the Compare node itself stays, so evaluation is Python's own."""
    ops = NODES[sid]
    stacks = getattr(LOCAL, "stacks", None)
    if stacks is None:
        stacks = LOCAL.stacks = {}
    stack = stacks.setdefault(sid, [])
    if k and ops[k - 1] is not None and stack:
        a, (key, op) = stack.pop(), ops[k - 1]
        x, y = isinstance(a, datetime), isinstance(value, datetime)
        shared = differs = False
        if x and y:
            shared = _shared((a, value))
            if (a.tzinfo is None) == (value.tzinfo is None):
                differs = op(a, value) != op(_instant(a), _instant(value))
        _add(key, 1, x and y, shared, differs, not (x or y))
    if k < len(ops) and ops[k] is not None:
        stack.append(value)
        del stack[:-64]   # a short-circuited chain leaves its middle operand behind
    return value


def _record_call(key, name, values, needle):
    every = values + needle
    n = len(every)
    stamps = sum(isinstance(v, datetime) for v in every)
    dt = n >= 2 and stamps == n
    shared = differs = False
    if dt:
        shared = _shared(every)
        if len({v.tzinfo is None for v in every}) == 1:
            utc = [_instant(v) for v in values]
            if name in ("min", "max"):
                pick = min if name == "min" else max
                differs = _instant(pick(values)) != pick(utc)
            elif name in ("sorted", "sort"):
                differs = [_instant(v) for v in sorted(values)] != sorted(utc)
            elif needle:
                find = bisect.bisect_left if name.endswith("left") else bisect.bisect_right
                differs = find(values, needle[0]) != find(utc, _instant(needle[0]))
    _add(key, n >= 2, dt, shared, differs, n >= 2 and not stamps)


def _run(sid, name, fn, *args, **kwargs):
    seen, items, needle, key = [], [], [], kwargs.get("key")
    if key is not None:
        def traced(v):
            got = key(v)
            seen.append(got)
            return got
        kwargs["key"] = traced
    if name in ("min", "max", "sorted"):
        if len(args) == 1:
            def tee(it):   # lazy, so a generator still interleaves with the key
                for v in it:
                    items.append(v)
                    yield v
            args = (tee(iter(args[0])),)
        else:
            items = list(args)
    elif name == "sort":
        items = list(fn.__self__)
    else:
        a = args[0] if args else kwargs["a"]
        x = args[1] if len(args) > 1 else kwargs["x"]
        items = list(a) if key is None else []
        if key is None or not name.startswith("insort"):
            needle = [x]
    result = fn(*args, **kwargs)
    _record_call(NODES[sid], name, list(seen if key is not None else items), needle)
    return result


def _call(sid, fn):
    if fn is builtins.min or fn is builtins.max or fn is builtins.sorted:
        name = fn.__name__
    elif getattr(fn, "__name__", "") == "sort" and isinstance(getattr(fn, "__self__", None), list):
        name = "sort"
    else:
        name = BISECTS.get(fn) if getattr(fn, "__module__", "") in ("_bisect", "bisect") else None
    return fn if name is None else functools.partial(_run, sid, name, fn)


class Rewrite(ast.NodeTransformer):
    def __init__(self, rel):
        self.rel = rel

    def _wrap(self, helper, args, at):
        name = ast.copy_location(ast.Name(helper, ast.Load()), at)
        return ast.copy_location(ast.Call(name, [ast.copy_location(a, at) if isinstance(a, ast.Constant) else a
                                                  for a in args], []), at)

    def visit_Compare(self, node):
        self.generic_visit(node)
        ops = [((self.rel, node.lineno, OPS[type(o)][0], i), OPS[type(o)][1]) if type(o) in OPS else None
               for i, o in enumerate(node.ops)]
        if not any(ops):
            return node
        sid = len(NODES)
        NODES.append(ops)
        parts = [node.left, *node.comparators]
        for k, part in enumerate(parts):
            if (k and ops[k - 1]) or (k < len(ops) and ops[k]):
                parts[k] = self._wrap("_p7_note", [ast.Constant(sid), ast.Constant(k), part], part)
        node.left, node.comparators = parts[0], parts[1:]
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
        if name in CALLS and not (isinstance(f, ast.Attribute) and name in ("min", "max", "sorted")):
            sid = len(NODES)
            NODES.append((self.rel, node.lineno, name, 0))
            node.func = self._wrap("_p7_call", [ast.Constant(sid), f], f)
        return node


def child(out, script):
    original = SourceFileLoader.source_to_code
    package = str(ROOT / PKG_REL) + os.sep

    def source_to_code(self, data, path, *args, **kwargs):
        real = os.path.realpath(path)
        if not real.startswith(package):
            return original(self, data, path, *args, **kwargs)
        rel = Path(real).relative_to(ROOT).as_posix()
        tree = Rewrite(rel).visit(ast.parse(data, filename=path))
        return compile(tree, path, "exec", dont_inherit=True)

    def dump():
        with LOCK:
            rows = [[*k, *v] for k, v in REC.items()]
        Path(out).write_text(json.dumps(rows), encoding="utf-8")

    builtins._p7_note, builtins._p7_call = _note, _call
    SourceFileLoader.source_to_code = source_to_code
    sys.dont_write_bytecode = True
    sys.pycache_prefix = tempfile.mkdtemp(prefix="r12-pyc-")   # empty: no cached pyc is found
    atexit.register(os.rmdir, sys.pycache_prefix)
    atexit.register(dump)
    sys.argv = [script]
    sys.path[0] = str(Path(script).resolve().parent)
    runpy.run_path(script, run_name="__main__")


def trace(script, out, timeout):
    env = {**os.environ, "HASTUB_TZ": "Europe/Stockholm"}
    began = time.monotonic()
    try:
        done = subprocess.run([sys.executable, __file__, "--child", str(out), script], cwd=ROOT, env=env,
                              timeout=timeout, capture_output=True)
        code = done.returncode
    except subprocess.TimeoutExpired:
        code = "timeout"
    rows = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
    return script, code, time.monotonic() - began, rows


CONTROL = """\
import os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.abspath("custom_components"))
from heatpump_optimizer.quiet_windows import next_gchv_window
zone = ZoneInfo("Europe/Stockholm")
for hour in (2, 12):
    for fold in (0, 1):
        next_gchv_window(datetime(2026, 10, 25, hour, 15, fold=fold, tzinfo=zone), "22:00-02:30")
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scripts", nargs="*")
    ap.add_argument("--timeout", type=float, default=200)
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    if args.perturb == bool(args.scripts):
        ap.error("give SCRIPTs, or --perturb alone")
    merged: dict = {}
    failed = False
    with tempfile.TemporaryDirectory(prefix="r12-order-") as tmp, ThreadPoolExecutor(4) as pool:
        if args.perturb:
            control = Path(tmp) / "control.py"
            control.write_text(CONTROL, encoding="utf-8")
            args.scripts = [str(control)]
        jobs = [pool.submit(trace, str(Path(s).resolve()), Path(tmp) / f"{i}.json", args.timeout)
                for i, s in enumerate(args.scripts)]
        for job in jobs:
            script, code, secs, rows = job.result()
            name = "control" if args.perturb else os.path.relpath(script, ROOT)
            print(f"SCRIPT {name} exit={code} secs={secs:.1f}" + ("" if rows is not None else " NO RECORD"))
            failed |= code != 0 or rows is None
            for *key, evals, dt, shared, differs, neither, ordered in rows or ():
                got = merged.setdefault(tuple(key), [0] * 6)
                for i, v in enumerate((evals, dt, shared, differs, neither, ordered)):
                    got[i] += v

    sys.path.insert(0, str(ROOT / "tools/audit/classes"))
    import p7_dst_compare as p7
    from pkg_types import Package

    _, seams, untyped = p7.scan(Package.read(ROOT / PKG_REL))

    def at(text):
        path, line = text.split(" ", 1)[0].rsplit(":", 1)
        return path, int(line)

    lines: dict = {}   # (path, line) -> summed counters
    for (path, line, _, _), v in merged.items():
        got = lines.setdefault((path, line), [0] * 6)
        for i, n in enumerate(v):
            got[i] += n

    def report(seams):
        on_seam = {at(s) for s in seams}
        missed = sorted(k for k, v in lines.items() if v[2] and k not in on_seam)
        numeric = [s for s in seams if at(s) in lines and lines[at(s)][5] and lines[at(s)][4] == lines[at(s)][5]]
        dt_untyped = [u for u in untyped if at(u) in lines and lines[at(u)][4] < lines[at(u)][5]]
        ran = [s for s in seams if at(s) in lines]
        for s in ran:
            v = lines[at(s)]
            print(f"EXECUTED evaluations={v[0]} datetime={v[1]} shared={v[2]} differs={v[3]} {s}")
        for path, line in missed:
            for (p, n, op, i), v in sorted(merged.items()):
                if (p, n) == (path, line) and v[2]:
                    print(f"missed {p}:{n} {op}[{i}] evaluations={v[0]} shared={v[2]} differs={v[3]}")
        for s in numeric:
            print(f"false_numeric {s}")
        for u in dt_untyped:
            print(f"datetime_untyped {u}")
        print(f"RESULT sites_executed={len(merged)} datetime_sites={sum(bool(v[1]) for v in merged.values())} "
              f"shared_zone_sites={sum(bool(v[2]) for v in merged.values())} missed={len(missed)} "
              f"false_numeric={len(numeric)} datetime_untyped={len(dt_untyped)} seams={len(seams)} "
              f"seams_executed={len(ran)}")

        return len(missed)

    missed = report(seams)
    if not args.perturb:
        return int(failed)
    top = max((at(s) for s in seams), key=lambda k: lines.get(k, [0] * 6)[2])
    print(f"PERTURB removed {top[0]}:{top[1]} shared={lines.get(top, [0] * 6)[2]}")
    rose = report([s for s in seams if at(s) != top]) - missed
    print(f"CONTROL missed rose by {rose}")
    return int(failed or rose != 1)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child(sys.argv[2], sys.argv[3])
    else:
        sys.exit(main())
