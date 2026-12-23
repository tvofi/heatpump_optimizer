"""Reviewer's own probe (not the finder's). Run at the head: PYTHONPATH=tests/hastub:custom_components:tools/audit/classes python3 p7_quiet_windows_probe.py
Traces the operand types of the ordered comparisons in quiet_windows.next_gchv_window, and their autumn-fold answer."""
import ast, inspect
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import p7_dst_compare as p7
from heatpump_optimizer import quiet_windows as qw
path = Path(qw.__file__); src = path.read_text()
listed = {int(s.split(":")[1].split()[0]) for s in p7.scan_module("quiet_windows.py", src)[1]}
class T(ast.NodeTransformer):
    def visit_Compare(self, n):
        self.generic_visit(n)
        if len(n.ops) == 1 and isinstance(n.ops[0], p7.ORDER_OPS):
            return ast.copy_location(ast.Call(ast.Name("_rec", ast.Load()), [ast.Constant(n.lineno), ast.Constant(type(n.ops[0]).__name__), n.left, n.comparators[0]], []), n)
        return n
import operator
OPS = dict(Lt=operator.lt, LtE=operator.le, Gt=operator.gt, GtE=operator.ge); seen = {}
def _rec(ln, op, a, b):
    r = OPS[op](a, b); dt = isinstance(a, datetime) and isinstance(b, datetime)
    utc = OPS[op](a.astimezone(timezone.utc), b.astimezone(timezone.utc)) if dt else r
    e = seen.setdefault(ln, [set(), 0, 0]); e[0].add((type(a).__name__, type(b).__name__, dt and a.tzinfo is b.tzinfo)); e[1] += r != utc; e[2] += 1; return r
tree = ast.parse(src); fn = next(n for n in tree.body if getattr(n, "name", "") == "next_gchv_window")
qw.__dict__["_rec"] = _rec
exec(compile(ast.fix_missing_locations(T().visit(ast.Module([fn], []))), str(path), "exec"), qw.__dict__)
import sys
z = ZoneInfo("Europe/Stockholm")
days = {d: [(1.0, 2.5), (22.0, 2.5)] for d in range(7)}
qw._gchv_days = lambda spec: days
for fold in (0, 1):
    for h in range(0, 5):
        for m in range(0, 60, 15):
            now = datetime(2026, 10, 25, h, m, tzinfo=z, fold=fold); got = qw.next_gchv_window(now, "x")
for ln, (types, wrong, n) in sorted(seen.items()):
    print(f"quiet_windows.py:{ln} listed_by_enumerator={ln in listed} operands={sorted(types)} evaluations={n} order_differs_from_utc={wrong}")
