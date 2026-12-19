#!/usr/bin/env python3
"""N-period-rollover detector (D14, R12 slice 1).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-period-rollover/detect.py --repo .

Property: where a period boundary is detected (the stored period key differs from the current one), the
open window/accumulator must be folded into the ending period's aggregate BEFORE any accumulator is reset.
Seam  = every ``if``/``elif`` in custom_components/heatpump_optimizer whose test holds a ``!=`` comparison
        naming a period (month|day|date|week|year|period) where one side reads stored state (an attribute,
        a subscript or a ``.get(...)``) -- a period-change branch -- and every guard ``if <period> == <stored>:
        return`` whose change branch is the rest of its block. (A loop ``break`` on two locals is not one.)
Count key: in the branch body, statement order:
  (both counted over the branch's top-level statements only)
  reset = an assignment of a zero/empty value (0, 0.0, "", None, False, [], {}, set(), a dict literal of only
          such values) to an attribute/subscript, or a ``.clear()``/``.update(<zero dict>)`` call, other than
          rebinding the period key itself;
  fold  = a call whose name contains close|fold|record|flush|settle|commit|book|finish|finali[sz]e|emit.
  instance = a reset with no fold before it; guarded = a fold before the first reset (or a fold and no
  reset: the fold owns the reset); counter = neither (the branch only re-keys or counts days).
Expected at baseline 20d2f3a9e5: see result.json. Tolerance 0 (a count).
"""
import argparse
import ast
import re
from pathlib import Path

PER = re.compile(r"(month|day|date|week|year|period)", re.I)
FOLD = re.compile(r"(close|fold|record|flush|settle|commit|book|finish|finali[sz]e|emit)", re.I)


def zeroish(v):
    if isinstance(v, ast.Constant):
        return v.value in (0, 0.0, "", None, False) and not (v.value is True)
    if isinstance(v, (ast.List, ast.Set, ast.Tuple)):
        return not v.elts
    if isinstance(v, ast.Dict):
        return all(zeroish(x) for x in v.values)
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id in ("dict", "list", "set") \
            and not v.args and not v.keywords:
        return True
    return False


def stored(side):
    if isinstance(side, (ast.Attribute, ast.Subscript)):
        return True
    if isinstance(side, ast.Call) and isinstance(side.func, ast.Attribute) and side.func.attr == "get":
        return True
    if isinstance(side, ast.Tuple):
        return any(stored(e) for e in side.elts)
    return False


def period_change(test, ops=(ast.NotEq,)):
    for c in ast.walk(test):
        if isinstance(c, ast.Compare) and any(isinstance(o, ops) for o in c.ops):
            sides = [c.left] + c.comparators
            if PER.search(ast.unparse(c)) and any(stored(s) for s in sides):
                return c
    return None


def call_name(call):
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""


def events(stmts, key_src):
    """('reset'|'fold', lineno) in source order over the branch body's TOP-LEVEL statements: a reset under a
    nested condition is a verdict on the period's value (a streak zeroed by an in-band day), not the
    rollover's unconditional reset."""
    out = []
    for s in stmts:
        if isinstance(s, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)):
            continue
        for n in ast.walk(s):
            if isinstance(n, ast.Call):
                nm = call_name(n)
                if FOLD.search(nm):
                    out.append(("fold", n.lineno, n.col_offset, nm))
                elif nm == "clear" or (nm == "update" and n.args and zeroish(n.args[0])):
                    out.append(("reset", n.lineno, n.col_offset, ast.unparse(n)[:60]))
            elif isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
                tgts = n.targets if isinstance(n, ast.Assign) else [n.target]
                vals = [n.value]
                if len(tgts) == 1 and isinstance(tgts[0], ast.Tuple) and isinstance(n.value, ast.Tuple):
                    pairs = list(zip(tgts[0].elts, n.value.elts))
                else:
                    pairs = [(t, n.value) for t in tgts]
                for t, v in pairs:
                    if isinstance(t, (ast.Attribute, ast.Subscript)) and zeroish(v) and ast.unparse(v) not in key_src:
                        out.append(("reset", n.lineno, n.col_offset, ast.unparse(t)[:60]))
    return sorted(out, key=lambda e: (e[1], e[2]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    pdir = Path(a.repo).resolve() / "custom_components" / "heatpump_optimizer"
    seams = inst = 0
    for p in sorted(pdir.glob("*.py")):
        tree = ast.parse(p.read_text(), str(p))
        branches = []
        for blk in ast.walk(tree):
            for field in ("body", "orelse", "finalbody"):
                stmts = getattr(blk, field, None)
                if not isinstance(stmts, list):
                    continue
                for i, n in enumerate(stmts):
                    if not isinstance(n, ast.If):
                        continue
                    c = period_change(n.test)
                    if c is not None:
                        branches.append((n, c, n.body))
                        continue
                    # the guard form: ``if day == self._last_day: return`` -- the change branch is the rest of the block
                    c = period_change(n.test, (ast.Eq,))
                    if c is not None and len(n.body) == 1 and isinstance(n.body[0], ast.Return) and not n.orelse:
                        branches.append((n, c, stmts[i + 1:]))
        for n, c, body in sorted(branches, key=lambda b: b[0].lineno):
            seams += 1
            ev = events(body, {ast.unparse(x) for x in [c.left] + c.comparators})
            first_reset = next((e for e in ev if e[0] == "reset"), None)
            first_fold = next((e for e in ev if e[0] == "fold"), None)
            rel = f"custom_components/heatpump_optimizer/{p.name}:{n.lineno}"
            test = ast.unparse(c)[:70]
            if first_reset and (first_fold is None or (first_fold[1], first_fold[2]) > (first_reset[1], first_reset[2])):
                inst += 1
                print(f"instance {rel} [{test}] resets {first_reset[3]} at :{first_reset[1]} before any fold")
            elif first_fold:
                print(f"guarded  {rel} [{test}] folds {first_fold[3]} at :{first_fold[1]} first")
            else:
                print(f"counter  {rel} [{test}] no accumulator reset")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
