#!/usr/bin/env python3
"""Enumerator for class N-objective-as-money (#3771).

Checks that every currency-booking site in ``optimizer.py`` is priced on
``h.money_prices`` (the input's series) and never on the risk-adjusted objective
series ``h.prices`` / ``prices``:
  - ``_Horizon.money_prices`` itself: run on a stub, it returns ``raw_prices``
    where that is set and ``prices`` where it is ``None``
  - the fourth closure ``_solve_objectives`` returns (``paid_cost_of``)
  - every value booked as ``baseline_cost``, ``predicted_cost``, ``dhw_cost`` or
    handed to ``_settle_horizon`` as the space baseline: each closure it calls is
    built on ``money_prices`` or is ``_solve_objectives``' fourth
  - the cost closure handed to ``_baseline_dhw_economics``
  - ``OptimizationResult(..., prices=...)``
  - the price arguments of ``_deferred_energy_cost`` and ``_start_gap_cost``
A site it cannot find is refused (exit 1): a renamed function is not a clean read.

Usage:
  python3 tools/audit/classes/n_objective_as_money.py [--pkg DIR]
      [--null | --perturb [PLANT] | --broken FUNCTION | --controls]
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
BOOKED = {"baseline_cost", "predicted_cost", "dhw_cost"}
# callee -> index of the argument that must be a money series, or a money closure
SERIES_ARG = {"_deferred_energy_cost": 2, "_start_gap_cost": 3}
SETTLE_ARG = 5  # _settle_horizon's space_baseline_cost
ECONOMICS_ARG = 3  # _baseline_dhw_economics' cost closure
ARITHMETIC = {"float", "max", "min", "sum", "abs"}


def _name(node: ast.AST) -> str | None:
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else None


def _arg(call: ast.Call, index: int, keyword: str) -> ast.AST | None:
    if len(call.args) > index:
        return call.args[index]
    return next((k.value for k in call.keywords if k.arg == keyword), None)


def _is_money_series(node: ast.AST | None) -> bool:
    """``<x>.money_prices``, or its ``.tolist()``: nothing mixed in."""
    if isinstance(node, ast.Call) and _name(node.func) == "tolist" and not node.args:
        node = node.func.value if isinstance(node.func, ast.Attribute) else None
    return isinstance(node, ast.Attribute) and node.attr == "money_prices"


class _Function:
    """One function's parameters and what each local name is bound to."""

    def __init__(self, fn: ast.FunctionDef):
        a = fn.args
        self.params = {p.arg for p in (*a.posonlyargs, *a.args, *a.kwonlyargs)}
        self.bound: dict[str, list[tuple[ast.AST, int | None]]] = {}  # name -> (value, tuple index)
        for n in ast.walk(fn):
            pairs = [(t, n.value) for t in n.targets] if isinstance(n, ast.Assign) else (
                [(n.target, n.value)] if isinstance(n, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)) and n.value else [])
            for target, value in pairs:
                if isinstance(target, ast.Name):
                    self.bound.setdefault(target.id, []).append((value, None))
                elif isinstance(target, ast.Tuple):
                    for i, e in enumerate(target.elts):
                        if isinstance(e, ast.Name):
                            self.bound.setdefault(e.id, []).append((value, i))

    def _all(self, name: str, test) -> bool:
        """Every binding of a local name passes `test`; an unbound name does not."""
        return bool(self.bound.get(name)) and all(test(v, i) for v, i in self.bound[name])

    def money_closure(self, node: ast.AST | None) -> bool:
        if isinstance(node, ast.Name):
            return self._all(node.id, lambda v, i: self.money_closure(v) if i is None else (
                i == 3 and isinstance(v, ast.Call) and _name(v.func) == "_solve_objectives"))
        return (isinstance(node, ast.Call) and _name(node.func) == "_energy_cost_fn"
                and _is_money_series(_arg(node, 0, "prices")))

    def money_value(self, node: ast.AST | None, seen: frozenset = frozenset()) -> bool:
        """A figure built only of constants, parameters and calls of money closures."""
        if isinstance(node, ast.Constant):
            return True
        if isinstance(node, ast.BinOp):
            return self.money_value(node.left, seen) and self.money_value(node.right, seen)
        if isinstance(node, ast.Name):
            if node.id in seen or (node.id in self.params and node.id not in self.bound):
                return True
            return self._all(node.id, lambda v, i: self.money_value(v, seen | {node.id}))
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in ARITHMETIC:
                return all(self.money_value(a, seen) for a in node.args)
            # its closure argument is a site of its own
            return _name(node.func) == "_baseline_dhw_economics" or self.money_closure(node.func)
        return False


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
    seams: list[str] = []
    met = dict.fromkeys(("money_prices", "_solve_objectives", "baseline_cost", "predicted_cost", "OptimizationResult",
                         "_settle_horizon", "_baseline_dhw_economics", *SERIES_ARG), 0)

    def site(key: str, node: ast.AST, ok: bool, what: str) -> None:
        met[key] = met.get(key, 0) + 1
        if not ok:
            seams.append(f"{name}:{node.lineno} {what}")

    for fn in functions:
        scope = _Function(fn)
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
            if callee == "OptimizationResult":
                series = _arg(n, 99, "prices")
                site(callee, n, _is_money_series(series), f"OptimizationResult.prices={ast.unparse(series) if series else None}")
            elif callee in SERIES_ARG and fn.name not in SERIES_ARG:  # these two forward their own `prices` parameter
                series = _arg(n, SERIES_ARG[callee], "prices")
                site(callee, n, _is_money_series(series), f"{callee} prices={ast.unparse(series) if series else None}")
            elif callee == "_baseline_dhw_economics":
                paid = _arg(n, ECONOMICS_ARG, "energy_cost_of")
                site(callee, n, scope.money_closure(paid), f"{callee} cost_fn={ast.unparse(paid) if paid else None}")
            elif callee == "_settle_horizon":
                cost = _arg(n, SETTLE_ARG, "space_baseline_cost")
                if not (isinstance(cost, ast.Name) and cost.id in BOOKED):  # a booked name is judged where it is booked
                    site(callee, n, scope.money_value(cost), f"{callee} baseline={ast.unparse(cost) if cost else None}")
    absent = sorted(k for k, n in met.items() if not n)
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
        self._settle_horizon(h, weather, targets, b_end, o_end, float(paid_cost_of(power)))

    def _settle_horizon(self, h, weather, targets, b_end, o_end, space_baseline_cost):
        end = self._deferred_energy_cost(b_end, o_end, h.money_prices, outdoor)
        return end - self._start_gap_cost(h.initial_state, weather, targets, h.money_prices, outdoor)

    def _build_result(self, h, predicted_cost, baseline_cost):
        return OptimizationResult(prices=h.money_prices.tolist(), baseline_cost=baseline_cost)
'''
# One plant per booking site #3771 lists: each puts the objective's series back into one figure.
PLANTS = {
    "result-prices": ("prices=h.money_prices.tolist()", "prices=h.prices.tolist()"),
    "space-baseline": ("baseline_cost = float(paid_cost_of(", "baseline_cost = float(objective("),
    "space-predicted": ("predicted_cost = float(paid_cost_of(", "predicted_cost = float(objective("),
    "combined-settle": ("o_end, float(paid_cost_of(", "o_end, float(objective("),
    "dhw-economics": ("setpoint, paid_cost_of,", "setpoint, objective,"),
    "closure-series": ("batch, self._energy_cost_fn(h.money_prices, dt)", "batch, self._energy_cost_fn(h.prices, dt)"),
    "closure-name": ("batch, self._energy_cost_fn(h.money_prices, dt)", "batch, energy_cost_of"),
    "money-property": ("self.prices if self.raw_prices is None else self.raw_prices", "self.prices"),
    "deferred": ("_deferred_energy_cost(b_end, o_end, h.money_prices", "_deferred_energy_cost(b_end, o_end, h.prices"),
    "start-gap": ("weather, targets, h.money_prices", "weather, targets, h.prices"),
}


def _replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise SystemExit(f"REFUSE fixture: {old!r} occurs {text.count(old)} times, want 1")
    return text.replace(old, new)


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-objective-as-money"])
    if "--null" in argv:
        seams = scan_source(CLEAN, "fixture.py")
    elif "--perturb" in argv:
        named = argv[argv.index("--perturb") + 1:]
        seams = scan_source(_replace_once(CLEAN, *PLANTS[named[0] if named else "result-prices"]), "fixture.py")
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
