#!/usr/bin/env python3
"""Enumerator for class P7 same-zone DST comparison blind spot (R12).

Mechanism: Python orders two aware datetimes sharing the same ``tzinfo`` object
by wall clock (PEP 495), ignoring ``fold``. Inside the repeated autumn hour,
``a < b`` between two zoned instants (e.g. ``Europe/Stockholm`` ``fold=0`` vs
``fold=1``) compares the wall clocks instead of the instants an hour apart.
Two stamps with DIFFERENT ``tzinfo`` objects are ordered by their UTC instants,
so one operand known to be UTC is enough to make the ordering true.
``tests/dst_checks.py`` traces ``-`` and ``+ timedelta``; this enumerator covers
the ordering blind spot recorded in ``dev/audit/config/bugclasses.json``.

Rule (custom_components/heatpump_optimizer):
  The orderings read are every ``<``, ``<=``, ``>``, ``>=`` pair, and every
  ``min``, ``max``, ``sorted``, ``.sort`` and ``bisect*`` call, by its ``key``
  where it has one. An operand's type is what ``pkg_types.py`` infers from
  annotations, assignments, returns, containers and dataclass fields, never the
  variable's name. An ordering is a datetime one when any operand may be a
  datetime (Python orders a datetime against nothing else). It is a seam unless
  an operand is known to be UTC: for a comparison either side, for a call every
  stamp it orders among themselves (or all but one of two arguments).

Residue, not enumerated: ``==``; a tuple ordered with a datetime inside it,
unless a ``key`` picks it out; and an ordering with no datetime operand:
only ``Compare`` nodes whose sides all lack a type are printed as ``UNTYPED``
and counted in ``untyped=`` (other untyped calls and one-typed comparisons are skipped).

Usage:
  python3 tools/audit/classes/p7_dst_compare.py [PKG]
  --null      clean fixture: UTC-normalized orderings, and float, date and
              timedelta ones under datetime-like names: seams=0, after
              pkg_types.py's own table of expressions reads as marked
  --perturb [SHAPE]
              plants one unguarded same-zone ordering in the clean fixture: seams=1
              (`untyped` moves untyped= instead)
  --misread   the table with one mark swapped: must refuse
  --controls  runs the class ratchet controls via ratchet.py
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pkg_types import DT, MIXED, UTC, Package, Types, scalar, self_check  # noqa: E402

PKG_DEFAULT = "custom_components/heatpump_optimizer"
ORDER_OPS = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)
ORDER_CALLS = frozenset({"min", "max", "sorted", "sort", "bisect", "bisect_left", "bisect_right", "insort"})
STAMPS = DT | UTC


def _operands(pkg: Package, node: ast.AST) -> tuple[list[Types], bool] | None:
    """The types one ordering call orders, and whether they are elements of one collection."""
    if not isinstance(node, ast.Call):
        return None
    f = node.func
    name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
    if name not in ORDER_CALLS or (isinstance(f, ast.Attribute) and name in ("min", "max", "sorted")):
        return None
    key = next((k.value for k in node.keywords if k.arg == "key"), None)
    if name == "sort":
        assert isinstance(f, ast.Attribute)
        groups, one = [pkg.element(pkg.infer(f.value))], True
    elif name.startswith(("bisect", "insort")):
        if len(node.args) < 2:
            return None
        groups, one = [pkg.element(pkg.infer(node.args[0])), pkg.infer(node.args[1])], False
    elif len(node.args) == 1:
        groups, one = [pkg.element(pkg.infer(node.args[0]))], True
    else:
        groups, one = [pkg.infer(a) for a in node.args], False
    if key is not None:   # an ordering by key orders what the key returns, for every element
        got = pkg.infer(key.body) if isinstance(key, ast.Lambda) else pkg.called(key)
        return ([got, *groups[1:]], False) if name.startswith("bisect") else ([got], True)
    return groups, one


def _read(node: ast.AST) -> list[ast.expr]:
    """The expressions whose types decide one node's orderings."""
    if isinstance(node, ast.Compare) and any(isinstance(op, ORDER_OPS) for op in node.ops):
        return [node.left, *node.comparators]
    if isinstance(node, ast.Call) and (node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")) in ORDER_CALLS:
        return [*node.args, *(k.value for k in node.keywords)]
    return []


def scan(pkg: Package) -> tuple[int, list[str], list[str]]:
    """(datetime orderings checked, seams, orderings with no type on any side)."""
    pkg.settle([x for n in pkg.home for x in _read(n)])
    checked, seams, untyped = 0, [], []
    for mod in pkg.modules.values():
        found = [n for n in ast.walk(mod.tree) if isinstance(n, (ast.Compare, ast.Call))]
        for n in sorted(found, key=lambda x: (x.lineno, x.col_offset)):
            sets: list[tuple[list[Types], bool, str]] = []
            if isinstance(n, ast.Compare):
                parts = [n.left, *n.comparators]
                sets = [([pkg.infer(parts[i]), pkg.infer(parts[i + 1])], False,
                         ast.unparse(ast.Compare(parts[i], [op], [parts[i + 1]])))
                        for i, op in enumerate(n.ops) if isinstance(op, ORDER_OPS)]
            elif (got := _operands(pkg, n)) is not None:
                sets = [(*got, " ".join(ast.unparse(n).split()))]
            for types, one, text in sets:
                where = f"{mod.rel}:{n.lineno} {pkg.qualname(n)} {text}"
                if not any(t & STAMPS for t in types):
                    if isinstance(n, ast.Compare) and not any(t - scalar("None") - MIXED for t in types):
                        untyped.append(where)
                    continue
                checked += 1
                # Two UTC stamps order truly, and so do one UTC stamp and any other; two open ones may share a zone.
                if sum(t & (STAMPS | MIXED) != UTC for t in types) >= (1 if one else 2):
                    seams.append(where)
    return checked, seams, untyped


CLEAN = """\
from __future__ import annotations
from dataclasses import dataclass
from bisect import bisect_right
from datetime import date, datetime, timedelta, timezone
from homeassistant.util import dt as dt_util

Window = tuple[float, float]

@dataclass
class Row:
    when: datetime
    ends: datetime
    hour: float

def _at(day: date, hour: float, tz) -> datetime:
    return datetime.combine(day, datetime.min.time(), tzinfo=tz) + timedelta(hours=hour)

def in_window(ts: datetime, start: datetime, end: datetime) -> bool:
    a = dt_util.as_utc(ts)
    b = dt_util.as_utc(start)
    c = dt_util.as_utc(end)
    return a >= b and a < c

def one_side(now: datetime, until: datetime) -> bool:
    return now.astimezone(timezone.utc) >= until

def windows(now: datetime, spec: list[Window], day: date, until: date) -> bool:
    for start, end in spec:
        if start < end and day <= until:
            return True
    return now - now > timedelta(0)

def held(rows: list[Row], starts: list[datetime], now: datetime, spec: list[Window]) -> bool:
    begin, finish = _at(now.date(), 1.0, now.tzinfo), _at(now.date(), 2.0, now.tzinfo)
    first = min((dt_util.as_utc(s) for s in starts), default=None)
    rows = sorted(rows, key=lambda r: dt_util.as_utc(r.when))
    late = sorted(spec, key=lambda w: w[1])
    late.sort()
    order = bisect_right(starts, dt_util.as_utc(now), key=dt_util.as_utc)
    index = bisect_right([w[0] for w in late], 1.0)
    soonest = min(now, dt_util.as_utc(finish))
    return bool(first) and max(r.hour for r in rows) > 1.0
"""

_IN, _HELD = "return a >= b and a < c", "return bool(first) and max(r.hour for r in rows) > 1.0"
PERTURBS = {
    "lt": (_IN, "return a >= b and ts < end"),
    "lte": (_IN, "return a >= b and ts <= end"),
    "gt": (_IN, "return a >= b and ts > end"),
    "gte": (_IN, "return a >= b and ts >= end"),
    "helper-return": (_HELD, "return now < finish"),
    "subscript": (_HELD, "return now < starts[0]"),
    "subscript-span": (_HELD, "return now < starts[1] + timedelta(hours=1)"),
    "attribute": (_HELD, "return any(begin < r.when for r in rows)"),
    "min-elements": ("(dt_util.as_utc(s) for s in starts)", "(s for s in starts)"),
    "sorted-key": ("key=lambda r: dt_util.as_utc(r.when)", "key=lambda r: r.when"),
    "sort-method": ("    late.sort()\n", "    starts.sort()\n"),
    "sort-method-key": ("late.sort()", "rows.sort(key=lambda r: r.ends)"),
    "bisect": ("1.0)\n    soonest", "1.0) + bisect_right(starts, now)\n    soonest"),
    "bisect-key": ("dt_util.as_utc(now), key=dt_util.as_utc)", "now, key=lambda s: s + timedelta(0))"),
    "min-key": (_HELD, "return min(begin, finish, key=lambda s: s + timedelta(0)) is now"),
    "untyped": (_HELD, "return unread(now) < unread(finish)"),
    "max-args": (_HELD, "return max(begin, finish) is now"),
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        import ratchet
        return ratchet.main(["--controls", "P7"])
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg", nargs="?", default=PKG_DEFAULT)
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--misread", action="store_true")
    ap.add_argument("--perturb", nargs="?", const="lt", choices=sorted(PERTURBS))
    args = ap.parse_args(argv)
    if (args.null or args.misread) and (wrong := self_check(spoil=args.misread)):
        print("\n".join(["pkg_types.py misreads:", *wrong]))
        return 1
    if args.null or args.perturb:
        src = CLEAN
        if args.perturb:
            old, new = PERTURBS[args.perturb]
            assert old in src, args.perturb
            src = src.replace(old, new, 1)
        pkg = Package({"fixture": ("fixture.py", src)})
    else:
        pkg = Package.read(Path(args.pkg))
    checked, seams, untyped = scan(pkg)
    for u in untyped:
        print(f"UNTYPED {u}")
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT comparisons_checked={checked} untyped={len(untyped)} seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
