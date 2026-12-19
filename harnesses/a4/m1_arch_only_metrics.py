#!/usr/bin/env python3
"""D7 M1 "a metric it lacks": archscore metrics tests/structure.py does not budget -- is their growth gated?

Metric: per plant, (a) tests/structure.py measure() on the planted copy vs tests/structure_budgets.json (PASSED =
no metric above its budget: the ratchet stays green), (b) the archscore vector metric the plant targets, and
(c) tools/audit/archscore/gate.py decide() over score.delta(base, head) with an EMPTY body (what the required
arch-score check does to a pull request that does not explain the rise).
Plants (each live, no new dead symbol, no import cycle):
  params_over_10        an 11-parameter function in name_match.py, called at module level
  private_cross_module  name_match.py reads currency._SYMBOL_CODES (from .currency import _SYMBOL_CODES)
  layer_violations      name_match.py (pure) imports frontend (glue) and reads frontend.DOMAIN
  shared_inplace_writes boost.py held_for(coord) (a collaborator handed the coordinator):
                        coord.hass.data.setdefault("_probe", 0)
                        (a first attempt in climate.py HeatPumpOptimizerClimate.async_turn_on through
                        self.coordinator read 1->1: recorded as a lead, not this step's counter)
  reflective_writes     name_match.py: a function calling object.__setattr__(o, "a", 1), called at module level
  computed_attr_access  name_match.py: a function returning getattr(o, "probe_" + n, None), called at module level
Plants sit outside the coordinator and in modules/classes under the line limits, so a structure row that moves
moves for the property, not for a line count.
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_arch_only_metrics.py
Expected at 20d2f3a9e5: structure PASSED on the combined plant; each targeted metric +>=1; gate FAIL for each
(gated, so a non-finding). Count-only, ~6 min.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m1_lib as L

PLANTS = {
    "params_over_10": (["footprint"], lambda r: (r / L.PKG / "name_match.py").write_text(
        (r / L.PKG / "name_match.py").read_text()
        + "\n\ndef probe_params(a, b, c, d, e, f, g, h, i, j, k):\n    return a + b + c + d + e + f + g + h + i + j + k\n\n\n"
          "probe_params(*range(11))\n")),
    "private_cross_module": (["layering"], lambda r: (r / L.PKG / "name_match.py").write_text(
        (r / L.PKG / "name_match.py").read_text() + "\nfrom .currency import _SYMBOL_CODES  # noqa: E402\n\nassert _SYMBOL_CODES\n")),
    "layer_violations": (["layering"], lambda r: (r / L.PKG / "name_match.py").write_text(
        (r / L.PKG / "name_match.py").read_text() + "\nfrom . import frontend  # noqa: E402\n\nassert frontend.DOMAIN\n")),
    "shared_inplace_writes": (["shared_inplace_writes"], lambda r: L.insert_in_method(
        r, "boost.py", None, "held_for", 'coord.hass.data.setdefault("_probe", 0)')),
    "reflective_writes": (["reflective_writes"], lambda r: (r / L.PKG / "name_match.py").write_text(
        (r / L.PKG / "name_match.py").read_text()
        + "\n\ndef probe_reflect(o):\n    object.__setattr__(o, \"a\", 1)\n\n\nprobe_reflect(type(\"T\", (), {})())\n")),
    "computed_attr_access": (["computed_attr_access"], lambda r: (r / L.PKG / "name_match.py").write_text(
        (r / L.PKG / "name_match.py").read_text()
        + "\n\ndef probe_computed(o, n):\n    return getattr(o, \"probe_\" + n, None)\n\n\nprobe_computed(object(), \"c\")\n")),
}
try:
    budgets = json.loads((L.WT / "tests" / "structure_budgets.json").read_text())
    base = L.copy_tree("base")
    jobs = {j for js, _ in PLANTS.values() for j in js}
    ab = L.arch(base, jobs)
    combined = L.copy_tree("combined")
    for metric, (js, apply) in PLANTS.items():
        apply(combined)
        root = L.copy_tree(metric)
        apply(root)
        a = L.arch(root, set(js))
        sub = {k: ab[k] for k in a}
        ok, why = L.gate(sub, a)
        print(f"RESULT plant={metric} archscore {metric}={ab[metric]}->{a[metric]} gate={why[:120]}")
    S = L.structure(combined)
    m = S.measure()["metrics"]
    over = {k: (m[k], budgets[k]) for k in m if k in budgets and m[k] > budgets[k]}
    moved = {k: (budgets[k], m[k]) for k in m if k in budgets and m[k] != budgets[k]}
    print(f"RESULT structure on combined plant: {'PASSED' if not over else 'FAILED'} over_budget={over} moved={moved}")
finally:
    L.cleanup()
