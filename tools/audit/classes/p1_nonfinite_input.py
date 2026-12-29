#!/usr/bin/env python3
"""Round-11/12 class sweep P1 (D14 steps 3-4): every seam of the class's judged shapes.

Class P1: a non-finite, malformed or out-of-domain value crosses an input boundary
with no guard. Each judged finding of round 11 (plus round-12 blind spots) is one
shape of that boundary; this enumerator lists every function in the package that
carries the shape (a SEAM), and flags the seams where the guard is absent (FLAG).

Families (seam rule -> flag rule):
  num-flag          a flag computed from float(x) compared with 0 (parse_bool, D1-s3-01)
                    -> FLAG when the function never calls math.isfinite/isnan/isinf
  bool-number       isinstance(x, (int, float)) accepting a JSON/stored/payload value as a
                    number (_parse_ecl110_state, D1-s3-02)
                    -> FLAG when any such check in the function never tests isinstance(<x>, bool)
  bool-int          isinstance(x, int) without bool exclusion on a value checked as an integer
                    -> FLAG when any such check in the function never tests isinstance(<x>, bool)
  dyn-timedelta     timedelta(<unit>=<name>), the bare name assigned from .get() or ['k'] in
                    the same function (boost._restore_settle, D1-s2-06); an inline read is no seam
                    -> FLAG when no finite upper bound (a compare with a finite literal or
                       an UPPER_CASE constant, or min()) touches that name
  opt-float         float(<cfg>.get(...)) on an options/config mapping (comfort_band.effective,
                    thermal_model, D1-s2-05)
                    -> FLAG when no enclosing try catches ValueError/TypeError/Exception
  window            a function reading a *PLAUSIBLE* window (inputs.plausible_c, D1-s2-51)
                    -> FLAG unless the function holds a two-sided ordering compare of some name or
                       chain middle, related to the window or not (comparing nothing flags)
  feed-instant      datetime.fromisoformat / parse_datetime of a feed stamp inside a parser
                    (open_meteo._parse_block, D1-s3-03)
                    -> FLAG when the function never bounds the parsed instant (no .year,
                       no compare of the parsed name, no stored_instant/bounded helper)
  store-leaf        the store's leaf predicate _poisoned (D1-s2-01)
                    -> FLAG when its float branch never calls math.isfinite
  overflow-ts       datetime.fromtimestamp / utcfromtimestamp conversion
                    -> FLAG when no enclosing try catches OverflowError/ArithmeticError/Exception
  overflow-float    float(...) inside a try catching ValueError/TypeError
                    -> FLAG when that enclosing try does not also catch OverflowError/ArithmeticError/Exception
  json-envelope     json.loads / json.load outside json.loads(json.dumps(...)) deep copies
                    -> FLAG when no enclosing try catches ValueError/JSONDecodeError/Exception
  attr-plausibility numeric conversion of a live state.attributes / getattr(state, "attributes")
                    value (closes round-9 S6 blind spot)
                    -> FLAG when the function neither calls a plausibility/window guard nor
                       performs a two-sided numeric range comparison on the converted value

  python3 p1_nonfinite_input.py [--root DIR] [--null] [--perturb FAMILY] [--flagged]
--null runs on the clean fixture below (every family guarded): seams_flagged must be 0.
--perturb FAMILY re-introduces that family's shape with one line in the fixture: 1.
Prints `SEAM <family> <file>::<qualname> <FLAG|ok> <line>` then RESULT lines.
"""
from __future__ import annotations

import argparse
import ast
import sys
import tempfile
from pathlib import Path

PKG = "custom_components/heatpump_optimizer"
FAMILIES = (
    "num-flag",
    "bool-number",
    "bool-int",
    "dyn-timedelta",
    "opt-float",
    "window",
    "feed-instant",
    "store-leaf",
    "overflow-ts",
    "overflow-float",
    "json-envelope",
    "attr-plausibility",
)
CFG_NAMES = ("config", "candidate", "options", "opts", "merged", "entry_options", "data_in")
TIME_PARSERS = ("fromisoformat", "parse_datetime")
BOUNDED_HELPERS = ("stored_instant", "bounded_instant", "_plausible_instant", "parse_feed_instant")
TS_EPOCH_PARSERS = ("fromtimestamp", "utcfromtimestamp")
ATTR_TEXT_KEYS = frozenset({
    "unit_of_measurement", "temperature_unit", "wind_speed_unit",
    "precipitation_unit", "device_class", "hvac_action", "friendly_name",
    "state_class", "currency",
})
PLAUSIBILITY_HELPERS = frozenset({
    "plausible", "plausible_c", "_plausible_forecast_rows", "_within_window",
    "in_range", "clamp",
})
NUMERIC_ATTR_CONVERTERS = frozenset({"float", "int", "finite_float", "temperature_c"})


def _name(node):
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None


def _calls(fn, names):
    return any(isinstance(n, ast.Call) and _name(n.func) in names for n in ast.walk(fn))


def _const_like(e):
    if isinstance(e, ast.Constant):
        return True
    if isinstance(e, ast.Name):
        return e.id.isupper() or e.id.lstrip("_").isupper()
    if isinstance(e, ast.Attribute):
        return e.attr.lstrip("_").isupper()
    if isinstance(e, ast.UnaryOp):
        return _const_like(e.operand)
    if isinstance(e, ast.BinOp):
        return _const_like(e.left) and _const_like(e.right)
    return False


def _finite_bound(e):
    if isinstance(e, ast.Constant) and isinstance(e.value, (int, float)) and not isinstance(e.value, bool):
        return e.value not in (float("inf"),)
    return _const_like(e) and not (isinstance(e, ast.Attribute) and e.attr == "inf")


def _functions(tree):
    out = []

    def walk(node, prefix):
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


def _own_nodes(fn):
    """Nodes of fn, not of functions nested in it."""
    stack, out = list(ast.iter_child_nodes(fn)), []
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return out


def _mapping_read_names(nodes):
    names = set()
    for n in nodes:
        if isinstance(n, ast.Assign) and isinstance(n.value, (ast.Call, ast.Subscript)):
            v = n.value
            src = v.func if isinstance(v, ast.Call) else v
            if (isinstance(v, ast.Subscript) and isinstance(v.slice, ast.Constant) and isinstance(v.slice.value, str)) or \
               (isinstance(v, ast.Call) and isinstance(src, ast.Attribute) and src.attr == "get"):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        names.add(t.id)
    return names


def _is_float_call(e):
    return isinstance(e, ast.Call) and _name(e.func) == "float"


def _try_guarded(parents, node, caught=None, *, stop_at_fn=True):
    wanted = caught or {"ValueError", "TypeError", "Exception", "*"}
    p = parents.get(node)
    while p is not None:
        if isinstance(p, ast.Try):
            for h in p.handlers:
                t = h.type
                names = [_name(x) for x in (t.elts if isinstance(t, ast.Tuple) else [t])] if t is not None else ["*"]
                if set(names) & wanted:
                    return True
        if stop_at_fn and isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return False
        p = parents.get(p)
    return False


def _has_two_sided_bound(nodes):
    others = {}
    for m in nodes:
        if isinstance(m, ast.Compare) and all(isinstance(o, (ast.Lt, ast.LtE, ast.Gt, ast.GtE)) for o in m.ops):
            parts = [m.left, *m.comparators]
            if len(m.ops) >= 2:
                others.setdefault(ast.dump(parts[1]), set()).update({ast.dump(parts[0]), ast.dump(parts[2])})
            for a_, b_ in ((parts[0], parts[1]), (parts[1], parts[0])):
                if isinstance(a_, ast.Name):
                    others.setdefault(ast.dump(a_), set()).add(ast.dump(b_))
    return any(len(v) >= 2 for v in others.values())


def _is_attr_source(node):
    return (isinstance(node, ast.Attribute) and node.attr == "attributes") or (
        isinstance(node, ast.Call)
        and _name(node.func) == "getattr"
        and len(node.args) >= 2
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value == "attributes"
    )


def _reads_attr_key(call, attr_vars):
    """True if call reads a non-metadata value from an entity attributes source."""
    for sub in ast.walk(call):
        if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute) and sub.func.attr == "get" and sub.args:
            key = sub.args[0]
            if isinstance(key, ast.Constant) and key.value in ATTR_TEXT_KEYS:
                continue
            target = sub.func.value
            if _is_attr_source(target) or (isinstance(target, ast.Name) and target.id in attr_vars):
                return True
        if isinstance(sub, ast.Subscript):
            key = sub.slice
            if isinstance(key, ast.Constant) and key.value in ATTR_TEXT_KEYS:
                continue
            target = sub.value
            if _is_attr_source(target) or (isinstance(target, ast.Name) and target.id in attr_vars):
                return True
    return False


def _is_json_loads(node):
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in ("loads", "load")
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "json"
    )


def _is_json_deepcopy(node):
    return (
        len(node.args) == 1
        and isinstance(node.args[0], ast.Call)
        and isinstance(node.args[0].func, ast.Attribute)
        and node.args[0].func.attr == "dumps"
        and isinstance(node.args[0].func.value, ast.Name)
        and node.args[0].func.value.id == "json"
    )


def _bool_excluded(own, subj):
    return any(
        isinstance(m, ast.Call) and _name(m.func) == "isinstance" and len(m.args) == 2
        and ast.dump(m.args[0]) == subj and _name(m.args[1]) == "bool"
        for m in own
    )


def scan_module(rel, src):
    tree = ast.parse(src)
    parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    seams = []
    # Module-level json-envelope calls (e.g. eager json.loads at import).
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for n in ast.walk(stmt):
            if _is_json_loads(n) and not _is_json_deepcopy(n):
                guarded = _try_guarded(parents, n, {"ValueError", "JSONDecodeError", "Exception", "*"}, stop_at_fn=False)
                seams.append(("json-envelope", "<module>", not guarded, n.lineno))
                break
    for q, fn in _functions(tree):
        own = _own_nodes(fn)
        finite = _calls(fn, {"isfinite", "isnan", "isinf"})
        # num-flag
        floats = {t.id for n in own if isinstance(n, ast.Assign) and _is_float_call(n.value)
                  for t in n.targets if isinstance(t, ast.Name)}
        fl = lambda e: _is_float_call(e) or (isinstance(e, ast.Name) and e.id in floats)
        for n in own:
            if isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], (ast.NotEq, ast.Eq)):
                l, r = n.left, n.comparators[0]
                if (fl(l) and isinstance(r, ast.Constant) and r.value == 0) or \
                   (fl(r) and isinstance(l, ast.Constant) and l.value == 0):
                    seams.append(("num-flag", q, not finite, n.lineno)); break
        # bool-number (inspect all checks in fn so an unguarded second site cannot hide behind a guarded first)
        bn_first, bn_flag = None, None
        for n in own:
            if isinstance(n, ast.Call) and _name(n.func) == "isinstance" and len(n.args) == 2:
                t = n.args[1]
                kinds = {_name(x) for x in t.elts} if isinstance(t, ast.Tuple) else {_name(t)}
                if {"int", "float"} <= kinds and "bool" not in kinds:
                    subj = ast.dump(n.args[0])
                    if bn_first is None:
                        bn_first = n.lineno
                    if not _bool_excluded(own, subj):
                        bn_flag = n.lineno
                        break
        if bn_first is not None:
            seams.append(("bool-number", q, bn_flag is not None, bn_flag if bn_flag is not None else bn_first))
        # bool-int
        bi_first, bi_flag = None, None
        for n in own:
            if isinstance(n, ast.Call) and _name(n.func) == "isinstance" and len(n.args) == 2:
                t = n.args[1]
                kinds = {_name(x) for x in t.elts} if isinstance(t, ast.Tuple) else {_name(t)}
                if kinds == {"int"}:
                    subj = ast.dump(n.args[0])
                    if bi_first is None:
                        bi_first = n.lineno
                    if not _bool_excluded(own, subj):
                        bi_flag = n.lineno
                        break
        if bi_first is not None:
            seams.append(("bool-int", q, bi_flag is not None, bi_flag if bi_flag is not None else bi_first))
        # dyn-timedelta
        reads = _mapping_read_names(own)
        for n in own:
            if isinstance(n, ast.Call) and _name(n.func) == "timedelta":
                for kw in n.keywords:
                    v = kw.value
                    if isinstance(v, ast.Name) and v.id in reads:
                        bounded = False
                        for m in own:
                            if isinstance(m, ast.Compare):
                                parts = [m.left, *m.comparators]
                                for i, op in enumerate(m.ops):
                                    a, b = parts[i], parts[i + 1]
                                    if isinstance(op, (ast.Lt, ast.LtE)) and isinstance(a, ast.Name) and a.id == v.id and _finite_bound(b):
                                        bounded = True
                                    if isinstance(op, (ast.Gt, ast.GtE)) and isinstance(b, ast.Name) and b.id == v.id and _finite_bound(a):
                                        bounded = True
                            if isinstance(m, ast.Call) and _name(m.func) == "min" and any(isinstance(a, ast.Name) and a.id == v.id for a in m.args):
                                bounded = True
                        seams.append(("dyn-timedelta", q, not bounded, n.lineno))
                        break
        # opt-float
        for n in own:
            if _is_float_call(n) and n.args:
                if any(isinstance(g, ast.Call) and isinstance(g.func, ast.Attribute) and g.func.attr == "get"
                       and isinstance(g.func.value, ast.Name) and g.func.value.id in CFG_NAMES
                       for g in ast.walk(n.args[0])):
                    seams.append(("opt-float", q, not _try_guarded(parents, n), n.lineno)); break
        # window
        logged = {id(x) for c in own if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                  and isinstance(c.func.value, ast.Name) and c.func.value.id.lstrip("_").upper() in ("LOGGER", "LOG")
                  for x in ast.walk(c)}
        wnames = [n for n in own if isinstance(n, (ast.Name, ast.Attribute)) and "PLAUSIBLE" in (_name(n) or "")
                  and id(n) not in logged]
        if wnames:
            seams.append(("window", q, not _has_two_sided_bound(own), wnames[0].lineno))
        # feed-instant
        for n in own:
            if isinstance(n, ast.Call) and _name(n.func) in TIME_PARSERS:
                parsed = None
                p = parents.get(n)
                if isinstance(p, ast.Assign) and isinstance(p.targets[0], ast.Name):
                    parsed = p.targets[0].id
                bounded = _calls(fn, set(BOUNDED_HELPERS)) or any(
                    isinstance(m, ast.Attribute) and m.attr == "year" for m in own) or (parsed is not None and any(
                    isinstance(m, ast.Compare) and not all(isinstance(o, (ast.Is, ast.IsNot)) for o in m.ops)
                    and any(isinstance(x, ast.Name) and x.id == parsed for x in ast.walk(m))
                    for m in own))
                seams.append(("feed-instant", q, not bounded, n.lineno)); break
        # store-leaf
        if q == "_poisoned":
            seams.append(("store-leaf", q, not finite, fn.lineno))
        # overflow-ts
        ots_first, ots_flag = None, None
        for n in own:
            if isinstance(n, ast.Call) and _name(n.func) in TS_EPOCH_PARSERS:
                if ots_first is None:
                    ots_first = n.lineno
                if not _try_guarded(parents, n, {"OverflowError", "ArithmeticError", "Exception", "*"}):
                    ots_flag = n.lineno
                    break
        if ots_first is not None:
            seams.append(("overflow-ts", q, ots_flag is not None, ots_flag if ots_flag is not None else ots_first))
        # overflow-float
        ofl_first, ofl_flag = None, None
        for n in own:
            if _is_float_call(n) and n.args and _try_guarded(parents, n, {"ValueError", "TypeError"}):
                if ofl_first is None:
                    ofl_first = n.lineno
                if not _try_guarded(parents, n, {"OverflowError", "ArithmeticError", "Exception", "*"}):
                    ofl_flag = n.lineno
                    break
        if ofl_first is not None:
            seams.append(("overflow-float", q, ofl_flag is not None, ofl_flag if ofl_flag is not None else ofl_first))
        # json-envelope
        je_first, je_flag = None, None
        for n in own:
            if _is_json_loads(n) and not _is_json_deepcopy(n):
                if je_first is None:
                    je_first = n.lineno
                if not _try_guarded(parents, n, {"ValueError", "JSONDecodeError", "Exception", "*"}):
                    je_flag = n.lineno
                    break
        if je_first is not None:
            seams.append(("json-envelope", q, je_flag is not None, je_flag if je_flag is not None else je_first))
        # attr-plausibility (S6 blind spot: numeric reads from state.attributes / getattr(state, "attributes"))
        attr_vars = set()
        for n in own:
            if isinstance(n, ast.Assign) and any(_is_attr_source(m) for m in ast.walk(n.value)):
                for tg in n.targets:
                    if isinstance(tg, ast.Name):
                        attr_vars.add(tg.id)
        attr_hits = [
            n.lineno for n in own
            if isinstance(n, ast.Call) and _name(n.func) in NUMERIC_ATTR_CONVERTERS and _reads_attr_key(n, attr_vars)
        ]
        if attr_hits:
            guarded = _calls(fn, PLAUSIBILITY_HELPERS) or _has_two_sided_bound(own)
            seams.append(("attr-plausibility", q, not guarded, min(attr_hits)))
    return [(f, rel, q, flag, ln) for f, q, flag, ln in seams]


CLEAN = '''
import math, json
from datetime import datetime, timedelta, timezone
CAP_H = 48.0
PLAUSIBLE = {"t": (-40.0, 60.0)}
def parse_bool(raw):
    try:
        v = float(raw)
    except (ValueError, OverflowError):
        return None
    return v != 0.0 if math.isfinite(v) else None
def parse_payload(p):
    try:
        d = json.loads(p)
    except (ValueError, TypeError):
        return None
    if isinstance(d, bool) or not isinstance(d, (int, float)):
        return None
    return float(d)
def parse_count(raw):
    if isinstance(raw, bool) or not isinstance(raw, int):
        return None
    return raw
def restore(raw):
    hours = raw.get("boosted_h")
    if isinstance(hours, (int, float)) and not isinstance(hours, bool) and 0.0 <= hours <= CAP_H:
        return timedelta(hours=hours)
    return None
def effective(candidate, key):
    try:
        return float(candidate.get(key))
    except (TypeError, ValueError, OverflowError):
        return None
def plausible(key, v):
    lo, hi = PLAUSIBLE[key]
    return lo <= v <= hi
def _parse_block(rows, now):
    out = []
    for r in rows:
        t = datetime.fromisoformat(r)
        if abs((t - now).days) > 30:
            continue
        out.append(t)
    return out
def _poisoned(value):
    if isinstance(value, float):
        return not math.isfinite(value) or abs(value) >= 1e15
    return False
def parse_epoch(ts):
    try:
        return datetime.fromtimestamp(ts, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None
def attr_temp(state):
    attrs = getattr(state, "attributes", None) or {}
    t = float(attrs.get("temperature"))
    return t if -40.0 <= t <= 60.0 else None
'''

PERTURB = {
    "num-flag": ("    return v != 0.0 if math.isfinite(v) else None", "    return v != 0.0"),
    "bool-number": ("    if isinstance(d, bool) or not isinstance(d, (int, float)):", "    if not isinstance(d, (int, float)):"),
    "bool-int": ("    if isinstance(raw, bool) or not isinstance(raw, int):", "    if not isinstance(raw, int):"),
    "dyn-timedelta": ("0.0 <= hours <= CAP_H", "0.0 <= hours < math.inf"),
    "opt-float": ("    try:\n        return float(candidate.get(key))\n    except (TypeError, ValueError, OverflowError):\n        return None",
                  "    return float(candidate.get(key))"),
    "window": ("    return lo <= v <= hi", "    return lo <= v"),
    "feed-instant": ("        if abs((t - now).days) > 30:\n            continue\n", ""),
    "store-leaf": ("        return not math.isfinite(value) or abs(value) >= 1e15", "        return abs(value) >= 1e15"),
    "overflow-ts": ("    except (TypeError, ValueError, OverflowError):\n        return None\ndef attr_temp",
                    "    except (TypeError, ValueError):\n        return None\ndef attr_temp"),
    "overflow-float": ("    except (ValueError, OverflowError):\n        return None\n    return v != 0.0",
                       "    except ValueError:\n        return None\n    return v != 0.0"),
    "json-envelope": ("    try:\n        d = json.loads(p)\n    except (ValueError, TypeError):\n        return None\n",
                      "    d = json.loads(p)\n"),
    "attr-plausibility": ("    return t if -40.0 <= t <= 60.0 else None", "    return t"),
}


PLANT = (
    ("store.py", "return not math.isfinite(value) or abs(value) >= ABSURD", "return abs(value) >= ABSURD"),
    ("inputs.py", "return window is None or window[0] <= value_c <= window[1]", "return window is None or window[0] <= value_c"),
)
JUDGED = {  # finding id -> (family, file::qualname)
    "D1-s2-01": ("store-leaf", PKG + "/store.py::_poisoned"),
    "D1-s2-05": ("opt-float", PKG + "/thermal_model.py::ThermalParameters.from_config"),
    "D1-s2-06": ("dyn-timedelta", PKG + "/boost.py::_restore_settle"),
    "D1-s2-51": ("window", PKG + "/inputs.py::plausible_c"),
    "D1-s3-01": ("num-flag", PKG + "/inputs.py::parse_bool"),
    "D1-s3-02": ("bool-number", PKG + "/coordinator.py::_parse_ecl110_state"),
    "D1-s3-03": ("feed-instant", PKG + "/open_meteo.py::_parse_block"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--perturb", choices=FAMILIES)
    ap.add_argument("--flagged", action="store_true", help="print flagged seams only")
    ap.add_argument("--plant", action="store_true",
                    help="positive control: a copy of the package with the two judged sites the register "
                         "head already guards put back in their pre-fix shape (D1-s2-01, D1-s2-51)")
    a = ap.parse_args()
    if a.null or a.perturb:
        src = CLEAN
        if a.perturb:
            old, new = PERTURB[a.perturb]
            assert old in src, a.perturb
            src = src.replace(old, new)
        d = Path(tempfile.mkdtemp()) / PKG
        d.mkdir(parents=True)
        (d / "fixture.py").write_text(src)
        root = d.parent.parent
    else:
        root = Path(a.root)
    if a.plant:
        import shutil
        tmp = Path(tempfile.mkdtemp())
        shutil.copytree(root / PKG, tmp / PKG)
        for f, old, new in PLANT:
            t = (tmp / PKG / f).read_text()
            assert old in t, (f, old)
            (tmp / PKG / f).write_text(t.replace(old, new, 1))
        root = tmp
    seams = []
    for p in sorted((root / PKG).rglob("*.py")):
        rel = str(p.relative_to(root))
        seams += scan_module(rel, p.read_text())
    seams.sort(key=lambda s: (s[0], s[1], s[2]))
    for fam, rel, q, flag, ln in seams:
        if a.flagged and not flag:
            continue
        print(f"SEAM {fam} {rel}::{q} {'FLAG' if flag else 'ok'} {ln}")
    for fam in FAMILIES:
        fs = [s for s in seams if s[0] == fam]
        print(f"RESULT {fam} seams={len(fs)} flagged={sum(1 for s in fs if s[3])}")
    if not (a.null or a.perturb):
        flagged = {(f, f"{r}::{q}") for f, r, q, fl, _ in seams if fl}
        listed = {(f, f"{r}::{q}") for f, r, q, fl, _ in seams}
        print(f"RESULT judged_sites_listed={sum(1 for v in JUDGED.values() if v in listed)} of {len(JUDGED)}")
        print(f"RESULT judged_sites_flagged={sum(1 for v in JUDGED.values() if v in flagged)} of {len(JUDGED)} "
              f"({','.join(k for k, v in JUDGED.items() if v in flagged)})")
    print(f"RESULT seams_total={len(seams)}")
    print(f"RESULT seams_flagged={sum(1 for s in seams if s[3])}")


if __name__ == "__main__":
    if "--controls" in sys.argv:  # the class's null control and perturbation (ratchet.py)
        sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "P1"]))
    sys.exit(main())
