#!/usr/bin/env python3
"""Enumerator for class N-objective-as-money (#3771).

Checks that every currency-booking site in ``optimizer.py`` (swept in round 11,
``sweep-N-objective-as-money.md``) reads ``h.money_prices`` (the raw series) and
never the risk-adjusted objective series ``h.prices`` / ``prices``:
  - ``OptimizationResult(..., prices=...)``
  - ``_energy_cost_fn(h.money_prices, ...)`` returned as the money closure
  - ``_baseline_dhw_economics(...)`` cost closure argument (not ``energy_cost_of``)
  - ``_deferred_energy_cost(...)`` and ``_start_gap_cost(...)`` price arguments

Usage:
  python3 tools/audit/classes/n_objective_as_money.py [--pkg DIR] [--null | --perturb | --controls]
"""
from __future__ import annotations

import ast
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _attr_name(node: ast.AST) -> str | None:
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else None


def _uses_money_prices(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Attribute) and n.attr == "money_prices" for n in ast.walk(node))


def scan_source(src: str, name: str) -> list[str]:
    tree = ast.parse(src, name)
    seams: list[str] = []
    forwarding = {"_deferred_energy_cost", "_start_gap_cost"}

    def walk(node: ast.AST, fn_name: str | None) -> None:
        is_fn = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        cur = node.name if is_fn else fn_name
        if isinstance(node, ast.Call):
            callee = _attr_name(node.func)
            if callee == "OptimizationResult":
                for kw in node.keywords:
                    if kw.arg == "prices" and not _uses_money_prices(kw.value):
                        seams.append(f"{name}:{node.lineno} OptimizationResult.prices={ast.unparse(kw.value)}")
            elif callee == "_deferred_energy_cost" and len(node.args) >= 3 and cur not in forwarding:
                if not _uses_money_prices(node.args[2]):
                    seams.append(f"{name}:{node.lineno} _deferred_energy_cost prices={ast.unparse(node.args[2])}")
            elif callee == "_start_gap_cost" and len(node.args) >= 4 and cur not in forwarding:
                if not _uses_money_prices(node.args[3]):
                    seams.append(f"{name}:{node.lineno} _start_gap_cost prices={ast.unparse(node.args[3])}")
            elif callee == "_baseline_dhw_economics" and len(node.args) >= 4:
                arg = node.args[3]
                if _attr_name(arg) == "energy_cost_of" or (isinstance(arg, ast.Call) and not _uses_money_prices(arg)):
                    seams.append(f"{name}:{node.lineno} _baseline_dhw_economics cost_fn={ast.unparse(arg)}")
        elif isinstance(node, ast.Return) and isinstance(node.value, ast.Tuple) and len(node.value.elts) == 4:
            fourth = node.value.elts[3]
            if isinstance(fourth, ast.Call) and _attr_name(fourth.func) == "_energy_cost_fn":
                if not (fourth.args and _uses_money_prices(fourth.args[0])):
                    seams.append(f"{name}:{node.lineno} space_closures money_fn={ast.unparse(fourth)}")
        for child in ast.iter_child_nodes(node):
            walk(child, cur)

    walk(tree, None)
    return seams


CLEAN = (
    "def build(self, h, dt):\n"
    "    return a, b, c, self._energy_cost_fn(h.money_prices, dt)\n"
    "def book(self, h, planner, paid_cost_of, be, oe, weather, rt, sbc):\n"
    "    planner._baseline_dhw_economics(ot, n, sp, paid_cost_of, bp, hs, od)\n"
    "    self._deferred_energy_cost(be, oe, h.money_prices, ot)\n"
    "    self._start_gap_cost(h.initial_state, weather, rt, h.money_prices, ot)\n"
    "    return OptimizationResult(prices=h.money_prices.tolist())\n"
)
PERTURB = CLEAN.replace("prices=h.money_prices.tolist()", "prices=h.prices.tolist()")


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-objective-as-money"])
    if "--null" in argv:
        seams = scan_source(CLEAN, "fixture.py")
    elif "--perturb" in argv:
        seams = scan_source(PERTURB, "fixture.py")
    else:
        pkg = Path(argv[argv.index("--pkg") + 1] if "--pkg" in argv else "custom_components/heatpump_optimizer")
        opt = pkg / "optimizer.py"
        seams = scan_source(opt.read_text(encoding="utf-8"), str(opt))
    for s in seams:
        print(f"SEAM {s}")
    print(f"RESULT seams={len(seams)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
