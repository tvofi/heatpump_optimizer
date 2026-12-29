#!/usr/bin/env python3
"""Enumerator for class N-objective-as-money (#3771).

Checks that every currency-booking site in ``optimizer.py`` is priced on
``h.money_prices`` (the input's series) and never on the risk-adjusted objective
series ``h.prices`` / ``prices``:
  - ``_Horizon.money_prices`` itself: run on a stub, it returns ``raw_prices``
    where that is set and ``prices`` where it is ``None``
  - the fourth closure ``_solve_objectives`` returns (``paid_cost_of``)
  - every value assigned to ``baseline_cost`` or ``predicted_cost``, handed to
    any call under either name, or handed to ``_settle_horizon`` as the
    space baseline: ``float`` of a closure built on ``money_prices`` or of
    ``_solve_objectives``' fourth
  - the cost closure handed to ``_baseline_dhw_economics``
  - ``OptimizationResult(..., prices=...)``
  - the bill the solve frame hands a path (``paid_cost_of=...``); ``<x>.paid_cost_of`` is that bill
  - the price arguments of ``_deferred_energy_cost`` and ``_start_gap_cost``
A site it cannot find is refused (exit 1): a renamed function is not a clean read.

Usage:
  python3 tools/audit/classes/n_objective_as_money.py [--pkg DIR]
      [--null | --perturb PLANT | --broken FUNCTION | --controls]
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
BOOKED = ("baseline_cost", "predicted_cost")
# callee -> index of the argument that must be a money series, or a money closure
SERIES_ARG = {"_deferred_energy_cost": 2, "_start_gap_cost": 3}
SITES = {"money_prices", "_solve_objectives", *BOOKED, "OptimizationResult", "_settle_horizon",
         "_baseline_dhw_economics", *SERIES_ARG}
SETTLE_ARG = 5  # _settle_horizon's space_baseline_cost
ECONOMICS_ARG = 3  # _baseline_dhw_economics' cost closure


def _name(node: ast.AST) -> str | None:
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else None


def _keyword(call: ast.Call, name: str) -> ast.AST | None:
    return next((k.value for k in call.keywords if k.arg == name), None)


def _arg(call: ast.Call, index: int, keyword: str) -> ast.AST | None:
    return call.args[index] if len(call.args) > index else _keyword(call, keyword)


def _is_money_series(node: ast.AST | None) -> bool:
    """``<x>.money_prices``, or its ``.tolist()``: nothing mixed in."""
    if isinstance(node, ast.Call) and _name(node.func) == "tolist" and not node.args:
        node = node.func.value if isinstance(node.func, ast.Attribute) else None
    return isinstance(node, ast.Attribute) and node.attr == "money_prices"


class _Function:
    """What each local name of one function is bound to."""

    def __init__(self, fn: ast.FunctionDef, handed: bool = False):
        self.handed = handed  # whether a frame hands a bill at all
        self.bound: dict[str, list[tuple[ast.AST, int | None]]] = {}  # name -> (value, its index in an unpacking)
        for n in ast.walk(fn):
            for target in n.targets if isinstance(n, ast.Assign) else ():
                for i, e in enumerate(target.elts) if isinstance(target, ast.Tuple) else ((None, target),):
                    self.bound.setdefault(ast.unparse(e), []).append((n.value, i))

    def money_closure(self, node: ast.AST | None) -> bool:
        """`_energy_cost_fn` on the money series, `_solve_objectives`' fourth, a name only ever bound to one, or
        ``<x>.paid_cost_of``, judged where the frame binds it (``scan_source``)."""
        if isinstance(node, ast.Attribute) and node.attr == "paid_cost_of":
            return self.handed
        if isinstance(node, ast.Name):
            return bool(self.bound.get(node.id)) and all(
                self.money_closure(v) if i is None else
                i == 3 and isinstance(v, ast.Call) and _name(v.func) == "_solve_objectives"
                for v, i in self.bound[node.id])
        return (isinstance(node, ast.Call) and _name(node.func) == "_energy_cost_fn"
                and _is_money_series(_arg(node, 0, "prices")))

    def money_value(self, node: ast.AST | None) -> bool:
        """`float(<money closure>(power))`: any other form of a booked figure is reported, never guessed at."""
        return (isinstance(node, ast.Call) and _name(node.func) == "float" and isinstance(node.args[0], ast.Call)
                and self.money_closure(node.args[0].func))

    def booked(self, node: ast.AST | None) -> bool:
        """A money value, or a name (``ref.baseline_cost`` too) judged where it is booked."""
        return _name(node) in BOOKED or self.money_value(node)


def _money_prices_holds(fn: ast.FunctionDef) -> bool:
    """The property's own body, run on a stub with and without a raw series."""
    bare = ast.FunctionDef(name=fn.name, args=ast.parse("lambda self: 0", mode="eval").body.args, body=fn.body,
                           decorator_list=[], returns=None, type_params=[])
    scope: dict = {}
    exec(compile(ast.fix_missing_locations(ast.Module([bare], [])), "money_prices", "exec"), scope)
    read = scope[fn.name]
    return (read(SimpleNamespace(prices="objective", raw_prices="raw")) == "raw"
            and read(SimpleNamespace(prices="objective", raw_prices=None)) == "objective")


def scan_source(src: str, name: str) -> list[str]:
    functions = [n for n in ast.walk(ast.parse(src, name)) if isinstance(n, ast.FunctionDef)]
    handed = any(_keyword(n, "paid_cost_of") for fn in functions for n in ast.walk(fn) if isinstance(n, ast.Call))
    seams: list[str] = []
    met: set[str] = set()

    def site(key: str, node: ast.AST, ok: bool, what: str) -> None:
        met.add(key)
        if not ok:
            seams.append(f"{name}:{node.lineno} {what}")

    for fn in functions:
        scope = _Function(fn, handed)
        if fn.name == "money_prices":
            site("money_prices", fn, _money_prices_holds(fn), "money_prices does not return the raw series")
        for n in ast.walk(fn):
            if fn.name == "_solve_objectives" and isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple) \
                    and len(n.value.elts) == 4:
                paid = n.value.elts[3]
                site("_solve_objectives", n, scope.money_closure(paid), f"_solve_objectives paid closure={ast.unparse(paid)}")
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name) and t.id in BOOKED:
                        site(t.id, n, scope.money_value(n.value), f"{t.id}={ast.unparse(n.value)}")
            if not isinstance(n, ast.Call):
                continue
            callee = _name(n.func)
            if (paid := _keyword(n, "paid_cost_of")) is not None:
                site("paid_cost_of", n, scope.money_closure(paid), f"{callee} paid_cost_of={ast.unparse(paid)}")
            for key in BOOKED:  # a bill handed on inline is booked nowhere else
                if (bill := _keyword(n, key)) is not None:
                    site("handed on", n, scope.booked(bill), f"{callee} {key}={ast.unparse(bill)}")
            if callee == "OptimizationResult":
                series = _keyword(n, "prices")
                site(callee, n, _is_money_series(series), f"OptimizationResult.prices={ast.unparse(series) if series else None}")
            elif callee in SERIES_ARG and fn.name not in SERIES_ARG:  # these two forward their own `prices` parameter
                series = _arg(n, SERIES_ARG[callee], "prices")
                site(callee, n, _is_money_series(series), f"{callee} prices={ast.unparse(series) if series else None}")
            elif callee == "_baseline_dhw_economics":
                paid = _arg(n, ECONOMICS_ARG, "energy_cost_of")
                site(callee, n, scope.money_closure(paid), f"{callee} cost_fn={ast.unparse(paid) if paid else None}")
            elif callee == "_settle_horizon":
                cost = _arg(n, SETTLE_ARG, "space_baseline_cost")
                site(callee, n, scope.booked(cost), f"{callee} baseline={ast.unparse(cost) if cost else None}")
    absent = sorted(SITES - met)
    if absent:
        raise SystemExit(f"REFUSE {name}: no booking site found for {', '.join(absent)}")
    return seams


CLEAN = '''\
class _Horizon:
    @property
    def money_prices(self) -> np.ndarray:
        return self.prices if self.raw_prices is None else self.raw_prices

class Optimizer:
    def _solve_objectives(self, h, dt):
        energy_cost_of = self._energy_cost_fn(h.prices, dt)
        return traj, objective, batch, self._energy_cost_fn(h.money_prices, dt)

    def _optimize_space_only(self, h):
        traj, objective, batch, paid_cost_of = self._solve_objectives(h)
        baseline_cost = float(paid_cost_of(baseline_power))
        predicted_cost = float(paid_cost_of(heat_space))
        self._settle_horizon(h, weather, targets, b_end, o_end, baseline_cost)

    def _optimize_with_dhw(self, h):
        _, objective, batch, paid_cost_of = self._solve_objectives(h)
        baseline_dhw, baseline_cost, predicted_cost, dhw_cost = planner._baseline_dhw_economics(
            outdoor, n, setpoint, paid_cost_of, power, heat, dhw, humidity)
        self._settle_horizon(h, weather, targets, b_end, o_end, space_baseline_cost=float(paid_cost_of(power)))

    def _settle_horizon(self, h, weather, targets, b_end, o_end, space_baseline_cost):
        end = self._deferred_energy_cost(b_end, o_end, h.money_prices, outdoor)
        return end - self._start_gap_cost(h.initial_state, weather, targets, h.money_prices, outdoor)

    def _build_result(self, h, predicted_cost, baseline_cost):
        return OptimizationResult(prices=h.money_prices.tolist(), baseline_cost=baseline_cost)

    def _solve_space_only(self, h, ref):
        return _Solved(baseline_cost=ref.baseline_cost, predicted_cost=float(ref.paid_cost_of(heat_space)))

    def _solve_with_dhw(self, h, ref):
        baseline_dhw, baseline_cost, predicted_cost, dhw_cost = planner._baseline_dhw_economics(
            outdoor, n, setpoint, ref.paid_cost_of, power, heat, dhw, humidity)
        return _Solved(baseline_cost=baseline_cost, predicted_cost=predicted_cost)

def _framed(opt, h, solve):
    traj, objective, batch, bill_of = opt._solve_objectives(h)
    baseline_cost = float(bill_of(baseline_power))
    plan = solve(_Reference(objective=objective, paid_cost_of=bill_of, baseline_cost=baseline_cost))
    opt._settle_horizon(h, weather, targets, plan.reference_end, plan.end, baseline_cost)
'''
# One plant per booking site #3771 lists, and per hand-over between the solve frame and its paths: each
# puts the objective's series back into one figure.
PLANTS = {
    "result-prices": ("prices=h.money_prices.tolist()", "prices=h.prices.tolist()"),
    "space-baseline": ("baseline_cost = float(paid_cost_of(", "baseline_cost = float(objective("),
    "space-predicted": ("predicted_cost = float(paid_cost_of(", "predicted_cost = float(objective("),
    "combined-settle": ("space_baseline_cost=float(paid_cost_of(", "space_baseline_cost=float(objective("),
    "dhw-economics": ("setpoint, paid_cost_of,", "setpoint, objective,"),
    "closure-series": ("batch, self._energy_cost_fn(h.money_prices, dt)", "batch, self._energy_cost_fn(h.prices, dt)"),
    "closure-name": ("batch, self._energy_cost_fn(h.money_prices, dt)", "batch, energy_cost_of"),
    "money-property": ("self.prices if self.raw_prices is None else self.raw_prices", "self.prices"),
    "deferred": ("_deferred_energy_cost(b_end, o_end, h.money_prices", "_deferred_energy_cost(b_end, o_end, h.prices"),
    "start-gap": ("weather, targets, h.money_prices", "weather, targets, h.prices"),
    "frame-hands-on": ("paid_cost_of=bill_of", "paid_cost_of=objective"),
    "frame-books": ("float(bill_of(", "float(objective("),
    "path-economics": ("setpoint, ref.paid_cost_of,", "setpoint, ref.objective,"),
    "path-inline-predicted": ("predicted_cost=float(ref.paid_cost_of(", "predicted_cost=float(ref.objective("),
    "path-inline-baseline": ("baseline_cost=ref.baseline_cost", "baseline_cost=float(ref.objective(baseline_power))"),
}


def _replace_once(text: str, old: str, new: str) -> str:
    before, after = text.split(old)  # raises unless `old` occurs exactly once
    return before + new + after


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-objective-as-money"])
    if "--null" in argv:
        seams = scan_source(CLEAN, "fixture.py")
    elif "--perturb" in argv:
        seams = scan_source(_replace_once(CLEAN, *PLANTS[argv[argv.index("--perturb") + 1]]), "fixture.py")
    elif "--broken" in argv:
        gone = argv[argv.index("--broken") + 1]
        seams = scan_source(CLEAN.replace(gone, "renamed"), "fixture.py")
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
