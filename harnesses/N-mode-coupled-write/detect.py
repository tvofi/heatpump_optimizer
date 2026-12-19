#!/usr/bin/env python3
"""D14 detector, class N-mode-coupled-write (production).

Command (from a tree root):
    PYTHONPATH=tests/hastub python3 harnesses/N-mode-coupled-write/detect.py --repo .

Property: when the pump serves one heat target in a mode that also serves the
other (no single-duty mode offered: ``mode != MODE_<duty>``), the other target's
set-point is gated so it cannot start that target, and the gate follows the live
case (it is not a fixed floor that can sit above the reading).

Seams, in every function of ``custom_components/heatpump_optimizer`` that takes a
``duty`` and returns ``PumpCommand(mode, dhw, space, ...)``:
  (a) each ``if duty == "<d>" and mode != <MODE_X> ...: return PumpCommand(...)``
      row; its OFF-TARGET argument (dhw for a space row, space for a dhw row) is
      GUARDED when it is ``None``, or ``_bounded(..., G, ...)`` with ``G`` a call
      to a function that reads live state (``.state`` attribute in its body) or a
      numeric literal <= 10 (below any heat case: a room/frost floor). A fixed
      module constant or literal above 10, or an ungated value, is an INSTANCE
      (the R11 D16-s1-02 shape: ``DHW_GATE_C`` floored above a cold tank).
  (b) each extra conjunct in that row's test (e.g. ``not _flow_unit(...)``):
      the cases it excludes fall through to the function's final return, so the
      off-target value there is GUARDED only when its assignment passes ``duty``
      into its producer (a duty-aware value); otherwise an INSTANCE.

Count key: the AST shape of the off-target argument per row, not a name; putting
the fixed ``DHW_GATE_C`` back in place of ``_dhw_gate_c(inp)`` moves the count up.

Prints one line per seam, then ``RESULT seams=<N> instances=<M>``.
"""
from __future__ import annotations

import argparse
import ast
import os
import sys

PKG = "custom_components/heatpump_optimizer"


def duty_compare(test):
    """(duty literal, mode-compare node, extra conjuncts) of a row test, or None."""
    parts = test.values if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.And) else [test]
    duty, mode, extra = None, None, []
    for p in parts:
        if isinstance(p, ast.Compare) and isinstance(p.left, ast.Name) and p.left.id == "duty" \
                and isinstance(p.ops[0], ast.Eq) and isinstance(p.comparators[0], ast.Constant):
            duty = p.comparators[0].value
        elif isinstance(p, ast.Compare) and isinstance(p.left, ast.Name) and p.left.id == "mode" \
                and isinstance(p.ops[0], ast.NotEq):
            mode = p
        else:
            extra.append(p)
    return (duty, mode, extra) if duty in ("space", "dhw") and mode is not None else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    args = ap.parse_args()
    root = os.path.join(args.repo, PKG)
    seams = []
    for fname in sorted(os.listdir(root)):
        if not fname.endswith(".py"):
            continue
        with open(os.path.join(root, fname), encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), filename=fname)
        defs = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}

        def reads_state(name):
            node = defs.get(name)
            return node is not None and any(isinstance(x, ast.Attribute) and x.attr == "state" for x in ast.walk(node))

        for fn in defs.values():
            if "duty" not in [a.arg for a in fn.args.args + fn.args.kwonlyargs]:
                continue
            assigns = {}
            for n in ast.walk(fn):
                if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                    assigns.setdefault(n.targets[0].id, []).append(n.value)
            for n in ast.walk(fn):
                if not isinstance(n, ast.If):
                    continue
                row = duty_compare(n.test)
                ret = next((b for b in n.body if isinstance(b, ast.Return) and isinstance(b.value, ast.Call)
                            and getattr(b.value.func, "id", None) == "PumpCommand"), None)
                if row is None or ret is None:
                    continue
                duty, _mode, extra = row
                idx = 1 if duty == "space" else 2
                arg = ret.value.args[idx] if len(ret.value.args) > idx else None
                loc = f"{PKG}/{fname}:{ret.lineno} {fn.name} duty={duty} off-target={ast.unparse(arg) if arg else None}"
                st = "INSTANCE:ungated"
                if arg is None or (isinstance(arg, ast.Constant) and arg.value is None):
                    st = "guarded:none"
                elif isinstance(arg, ast.IfExp):
                    st = "guarded:conditional" if any(isinstance(x, ast.Constant) and x.value is None for x in (arg.body, arg.orelse)) \
                        else st
                    inner = arg.orelse if isinstance(arg.body, ast.Constant) else arg.body
                    arg = inner
                if st.startswith("INSTANCE") or st == "guarded:conditional":
                    if isinstance(arg, ast.Call) and getattr(arg.func, "id", None) == "_bounded" and len(arg.args) >= 3:
                        g = arg.args[2]
                        if isinstance(g, ast.Call) and isinstance(g.func, ast.Name) and reads_state(g.func.id):
                            st = f"guarded:live-gate({g.func.id})"
                        elif isinstance(g, ast.Constant) and isinstance(g.value, (int, float)) and g.value <= 10:
                            st = f"guarded:literal-floor({g.value})"
                        else:
                            st = f"INSTANCE:fixed-gate({ast.unparse(g)})"
                seams.append((loc, st))
                # (b) excluded cases fall through to the final return
                final = [b for b in fn.body if isinstance(b, ast.Return) and isinstance(b.value, ast.Call)
                         and getattr(b.value.func, "id", None) == "PumpCommand"]
                for cj in extra:
                    if not final:
                        continue
                    farg = final[-1].value.args[idx] if len(final[-1].value.args) > idx else None
                    name = farg.id if isinstance(farg, ast.Name) else None
                    aware = name is not None and any(
                        any(isinstance(x, ast.Name) and x.id == "duty" for c in ast.walk(v) if isinstance(c, ast.Call)
                            for x in list(c.args) + [k.value for k in c.keywords])
                        for v in assigns.get(name, []))
                    loc2 = (f"{PKG}/{fname}:{final[-1].lineno} {fn.name} duty={duty} fall-through when not "
                            f"({ast.unparse(cj)}) off-target={ast.unparse(farg) if farg else None}")
                    seams.append((loc2, "guarded:duty-aware-value" if aware else "INSTANCE:ungated-fall-through"))
    inst = 0
    for loc, st in seams:
        inst += st.startswith("INSTANCE")
        print(f"{loc} {st}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    sys.exit(main())
