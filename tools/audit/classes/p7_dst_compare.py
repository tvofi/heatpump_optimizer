#!/usr/bin/env python3
"""Enumerator for class P7 same-zone DST comparison blind spot (R12).

Mechanism: Python orders two aware datetimes sharing the same ``tzinfo`` object
by wall clock (PEP 495), ignoring ``fold``. Inside the repeated autumn hour,
``a < b`` / ``a <= b`` / ``a > b`` / ``a >= b`` between two zoned instants
(e.g. ``Europe/Stockholm`` ``fold=0`` vs ``fold=1``) compare as equal instead
of one hour apart. ``tests/dst_checks.py`` traces ``-`` and ``+ timedelta``;
this enumerator covers the open ``<``, ``<=``, ``>``, ``>=`` comparison blind
spot recorded in ``dev/audit/config/bugclasses.json``.

Rule (custom_components/heatpump_optimizer):
  Every ``<``, ``<=``, ``>``, ``>=`` comparison pair ``(left, right)`` whose
  operands are both datetime-typed (via annotations, known datetime constructors
  such as ``dt_util.now`` / ``fromisoformat`` / ``parse_datetime`` /
  ``stored_instant``, datetime attribute names such as ``last_updated`` /
  ``expires_at``, or datetime-named locals not annotated as numeric/date/str)
  is a seam unless both sides are normalized to UTC (``as_utc``, ``utcnow``,
  ``astimezone(timezone.utc)``, ``comparable_ts``, ``.timestamp()``) or the
  expression explicitly uses ``utcoffset`` / ``fold``.

Usage:
  python3 tools/audit/classes/p7_dst_compare.py [PKG]
  --null      clean fixture with UTC-normalized datetime comparisons: seams=0
  --perturb [lt|lte|gt|gte]
              plants one unguarded same-zone comparison in the clean fixture: seams=1
  --controls  runs the class ratchet controls via ratchet.py
"""
from __future__ import annotations

import argparse
import ast
import sys
import tempfile
from pathlib import Path

PKG_DEFAULT = "custom_components/heatpump_optimizer"
ORDER_OPS = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)
NON_DT_ANNO_TOKENS = (
    "float", "int", "str", "bool", "timedelta", "Window", "bytes",
    "date", "Decimal",
)
DT_NAMES = frozenset({
    "now", "ts", "dt", "start", "end", "when", "at", "expires", "expiry",
    "expires_at", "created_at", "updated_at", "written_at", "started_at",
    "ended_at", "last_fed", "last_tick", "since", "until", "deadline",
    "cutoff", "horizon_end", "anchor", "step_start", "step_end", "ref_at",
    "return_time", "stamp", "t0", "t1", "prev_ts", "next_ts", "cur_ts",
})
DT_ATTRS = frozenset({
    "expires_at", "created_at", "last_updated", "last_changed",
    "last_reported", "written_at", "started_at", "ended_at",
    "valid_until", "observed_at",
})
DT_CALLS = frozenset({
    "now", "as_local", "parse_datetime", "fromisoformat", "stored_instant",
    "utc_shift", "fromtimestamp",
})
UTC_CALLS = frozenset({
    "utcnow", "as_utc", "comparable_ts", "timestamp", "utcfromtimestamp",
})


def _call_name(node: ast.Call) -> str:
    f = node.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")


def _anno_text(node: ast.expr | None) -> str:
    return ast.unparse(node) if node is not None else ""


def _is_dt_anno(node: ast.expr | None) -> bool:
    text = _anno_text(node)
    return "datetime" in text


def _is_non_dt_anno(node: ast.expr | None) -> bool:
    text = _anno_text(node)
    if not text or "datetime" in text:
        return False
    # Check token boundaries so "update" does not match "date".
    import re
    pat = "[" + "A-Za-z_" + "][" + "A-Za-z0-9_" + "]*"
    tokens = set(re.findall(pat, text))
    return bool(tokens & set(NON_DT_ANNO_TOKENS))


def _is_utc_expr(node: ast.expr) -> bool:
    if isinstance(node, ast.Call):
        nm = _call_name(node)
        if nm in UTC_CALLS:
            return True
        if nm == "astimezone" and node.args and "utc" in ast.unparse(node.args[0]).lower():
            return True
        if nm == "datetime":
            return any(
                kw.arg == "tzinfo" and "utc" in ast.unparse(kw.value).lower()
                for kw in node.keywords
            )
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
        return _is_utc_expr(node.left)
    return False


def _is_dt_name(name: str) -> bool:
    s = name.lower()
    if s in DT_NAMES:
        return True
    bad = (
        "_s", "_h", "_min", "_m", "_sec", "_hours", "_minutes", "_days",
        "_idx", "_index", "_count", "_temp", "_kw", "_c", "_kwh", "_price",
        "_pct", "_len", "_size", "_id", "_str", "_iso", "_raw", "_text",
        "_date", "_day", "_hour", "_minute", "_month", "_year", "_hz",
        "_step", "_steps", "_slot", "_slots", "_rate", "_frac", "_ratio",
        "_ms", "_age", "_gap", "_span", "_lag", "_delta", "_dur", "_offset",
        "_limit", "_max", "_min", "_cap", "_band", "_floor", "_ceil", "_tol",
        "_num", "_val", "_value", "_err", "_flag", "_bool", "_ok", "_bad",
    )
    if any(s.endswith(b) for b in bad):
        return False
    return any(
        s.endswith("_" + k) or s.startswith(k + "_")
        for k in ("ts", "dt", "at", "now", "time", "start", "end", "expires", "expiry", "since", "until", "cutoff", "stamp", "when")
    )


def _is_dt_call(node: ast.Call) -> bool:
    nm = _call_name(node)
    if nm == "fromisoformat" and isinstance(node.func, ast.Attribute):
        if isinstance(node.func.value, ast.Name) and node.func.value.id == "date":
            return False
    return nm in DT_CALLS


def _is_date_call(node: ast.Call) -> bool:
    return (
        _call_name(node) == "fromisoformat"
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "date"
    )


def _collect_functions(tree: ast.Module) -> list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    out: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []

    def walk(node: ast.AST, prefix: str) -> None:
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = f"{prefix}{ch.name}"
                out.append((q, ch))
                walk(ch, q + ".")
            elif isinstance(ch, ast.ClassDef):
                walk(ch, f"{prefix}{ch.name}.")
            else:
                walk(ch, prefix)

    walk(tree, "")
    return out


def _own_nodes(fn: ast.AST) -> list[ast.AST]:
    stack, out = list(ast.iter_child_nodes(fn)), []
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return out


def scan_module(rel: str, src: str) -> tuple[int, list[str]]:
    tree = ast.parse(src, filename=rel)
    checked = 0
    seams: list[str] = []
    for q, fn in _collect_functions(tree):
        dt_vars: set[str] = set()
        non_dt_vars: set[str] = set()
        utc_line: dict[str, int] = {}

        # Parameter annotations.
        args = fn.args
        all_args = [*args.posonlyargs, *args.args, *args.kwonlyargs]
        for a in all_args:
            if _is_dt_anno(a.annotation):
                dt_vars.add(a.arg)
            elif _is_non_dt_anno(a.annotation):
                non_dt_vars.add(a.arg)

        # Infer local variable kinds from assignments and annotations.
        own = _own_nodes(fn)
        has_window_anno = any(
            "Window" in _anno_text(a.annotation) for a in all_args
        )
        for n in own:
            if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                if _is_dt_anno(n.annotation):
                    dt_vars.add(n.target.id)
                elif _is_non_dt_anno(n.annotation):
                    non_dt_vars.add(n.target.id)
                if n.value is not None and _is_utc_expr(n.value):
                    utc_line[n.target.id] = min(utc_line.get(n.target.id, n.lineno), n.lineno)
            elif isinstance(n, ast.Assign):
                if _is_utc_expr(n.value):
                    for tg in n.targets:
                        if isinstance(tg, ast.Name):
                            utc_line[tg.id] = min(utc_line.get(tg.id, n.lineno), n.lineno)
                            dt_vars.add(tg.id)
                elif isinstance(n.value, ast.Call):
                    if _is_dt_call(n.value):
                        for tg in n.targets:
                            if isinstance(tg, ast.Name):
                                dt_vars.add(tg.id)
                    elif _is_date_call(n.value) or _call_name(n.value) in ("float", "int", "len", "str", "timestamp"):
                        for tg in n.targets:
                            if isinstance(tg, ast.Name):
                                non_dt_vars.add(tg.id)
                if has_window_anno:
                    for tg in n.targets:
                        if isinstance(tg, ast.Tuple):
                            for elt in tg.elts:
                                if isinstance(elt, ast.Name) and elt.id not in dt_vars:
                                    non_dt_vars.add(elt.id)
            elif isinstance(n, ast.For) and has_window_anno and isinstance(n.target, ast.Tuple):
                for elt in ast.walk(n.target):
                    if isinstance(elt, ast.Name) and elt.id not in dt_vars:
                        non_dt_vars.add(elt.id)

        def _is_dt(expr: ast.expr) -> bool:
            if isinstance(expr, ast.Name):
                if expr.id in non_dt_vars:
                    return False
                return expr.id in dt_vars or _is_dt_name(expr.id)
            if isinstance(expr, ast.Attribute):
                return expr.attr.lower() in DT_ATTRS
            if isinstance(expr, ast.Call):
                if _call_name(expr) == "timestamp":
                    return False
                return _is_dt_call(expr) or _is_utc_expr(expr)
            if isinstance(expr, ast.BinOp) and isinstance(expr.op, (ast.Add, ast.Sub)):
                # Only treat datetime +/- timedelta as datetime, never datetime - datetime (timedelta).
                if isinstance(expr.op, ast.Add):
                    return _is_dt(expr.left) or _is_dt(expr.right)
                return _is_dt(expr.left) and not _is_dt(expr.right)
            return False

        def _is_safe(expr: ast.expr, ln: int) -> bool:
            if _is_utc_expr(expr):
                return True
            if isinstance(expr, ast.Name):
                return expr.id in utc_line and utc_line[expr.id] <= ln
            if isinstance(expr, ast.BinOp) and isinstance(expr.op, (ast.Add, ast.Sub)):
                return _is_safe(expr.left, ln)
            return False

        for n in sorted((m for m in own if isinstance(m, ast.Compare)), key=lambda x: (x.lineno, x.col_offset)):
            cmp_has_fold = any(
                (isinstance(x, ast.Attribute) and x.attr in ("fold", "utcoffset"))
                or (isinstance(x, ast.Call) and _call_name(x) == "utc_elapsed_seconds")
                for x in ast.walk(n)
            )
            parts = [n.left, *n.comparators]
            for i, op in enumerate(n.ops):
                if not isinstance(op, ORDER_OPS):
                    continue
                left, right = parts[i], parts[i + 1]
                if not (_is_dt(left) and _is_dt(right)):
                    continue
                checked += 1
                if cmp_has_fold or (_is_safe(left, n.lineno) and _is_safe(right, n.lineno)):
                    continue
                seams.append(f"{rel}:{n.lineno} {q} {ast.unparse(n)}")
    return checked, seams


CLEAN = """\
from datetime import datetime, timezone
from homeassistant.util import dt as dt_util

def in_window(ts: datetime, start: datetime, end: datetime) -> bool:
    a = dt_util.as_utc(ts)
    b = dt_util.as_utc(start)
    c = dt_util.as_utc(end)
    return a >= b and a < c

def expired(now: datetime, until: datetime) -> bool:
    return now.astimezone(timezone.utc) >= until.astimezone(timezone.utc)
"""

PERTURBS = {
    "lt": ("return a >= b and a < c", "return a >= b and ts < end"),
    "lte": ("return a >= b and a < c", "return a >= b and ts <= end"),
    "gt": ("return a >= b and a < c", "return a >= b and ts > end"),
    "gte": ("return a >= b and a < c", "return a >= b and ts >= end"),
}


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "P7"])
    ap = argparse.ArgumentParser()
    ap.add_argument("pkg", nargs="?", default=PKG_DEFAULT)
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", nargs="?", const="lt", choices=sorted(PERTURBS))
    args = ap.parse_args(argv)
    total_checked = 0
    all_seams: list[str] = []
    if args.null or args.perturb:
        src = CLEAN
        if args.perturb:
            old, new = PERTURBS[args.perturb]
            assert old in src, args.perturb
            src = src.replace(old, new, 1)
        with tempfile.TemporaryDirectory(prefix="p7-dst-cmp-") as td:
            p = Path(td) / "fixture.py"
            p.write_text(src, encoding="utf-8")
            total_checked, all_seams = scan_module("fixture.py", src)
    else:
        pkg = Path(args.pkg)
        root = pkg.parent.parent if len(pkg.parents) >= 2 and pkg.parent.name == "custom_components" else pkg.parent
        for p in sorted(pkg.rglob("*.py")):
            rel = str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
            c, s = scan_module(rel, p.read_text(encoding="utf-8"))
            total_checked += c
            all_seams.extend(s)
    for s in all_seams:
        print(f"SEAM {s}")
    print(f"RESULT comparisons_checked={total_checked} seams={len(all_seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
