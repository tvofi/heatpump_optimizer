#!/usr/bin/env python3
"""D7 M1 probe: seam_cut_total's _OneSpelling folds getattr/vars/__dict__ spellings; does it fold the dunder calls?

Metric: structure.py seam_cut_total (seam_metrics on a temp copy) when the dhw-seam method
HeatPumpOptimizerCoordinator._dhw_view gains ONE read of the grid-owned attribute `_ledger` (stored in
_init_grid, seam grid), spelled:
  attr            self._ledger                                  (control)
  getattr         getattr(self, "_ledger")                      (control: _OneSpelling folds it)
  dict_get        self.__dict__.get("_ledger")                  (control: folded)
  obj_getattr     object.__getattribute__(self, "_ledger")
  dunder_getattr  self.__getattribute__("_ledger")
  attrgetter      operator.attrgetter("_ledger")(self)          (function-scope `import operator`)
Count key: seam_cut_total off seam_metrics(coordinator class, helpers).
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_seam_spelling_hole.py
Expected at 20d2f3a9e5: see RESULT lines (controls must move +1).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m1_lib as L

ARMS = {
    "attr": "_probe = self._ledger",
    "getattr": '_probe = getattr(self, "_ledger")',
    "dict_get": '_probe = self.__dict__.get("_ledger")',
    "obj_getattr": '_probe = object.__getattribute__(self, "_ledger")',
    "dunder_getattr": '_probe = self.__getattribute__("_ledger")',
    "attrgetter": 'import operator\n_probe = operator.attrgetter("_ledger")(self)',
}
WANT = {"seam_cut_total"}
try:
    base = L.copy_tree("base")
    rb = L.readings(base, WANT)["seam_cut_total"]
    print(f"RESULT arm=baseline seam_cut_total={rb}")
    for arm, stmt in ARMS.items():
        root = L.copy_tree(arm)
        L.insert_in_method(root, "coordinator.py", "HeatPumpOptimizerCoordinator", "_dhw_view", stmt)
        r = L.readings(root, WANT)["seam_cut_total"]
        print(f"RESULT arm={arm} seam_cut_total={r}({r - rb:+d})")
finally:
    L.cleanup()
