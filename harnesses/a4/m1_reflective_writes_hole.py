#!/usr/bin/env python3
"""D7 M1 hole: structure.py's coordinator_writers reads two store spellings; the instance-dict spellings escape.

Metric: structure.py coordinator_attrs / coordinator_multiassigned_attrs (coordinator_writers on a temp copy),
and archscore vector's coordinator_multiassigned_attrs, reflective_writes, computed_attr_access, for ONE new
coordinator attribute `_refl_x` stored by two coordinator methods (_init_runtime_state, async_shutdown), each
arm spelling both stores one way:
  attr        self._refl_x = v                     (control: counted)
  setattr     setattr(self, "_refl_x", v)          (control: counted)
  obj_setattr object.__setattr__(self, "_refl_x", v)
  dict_item   self.__dict__["_refl_x"] = v
  vars_item   vars(self)["_refl_x"] = v
  dict_update self.__dict__.update(_refl_x=v)
  vars_update vars(self).update({"_refl_x": v})
Count key: the attribute names coordinator_writers returns on the planted copy.
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_reflective_writes_hole.py
Expected at 20d2f3a9e5: attr/setattr +1/+1; the other five +0/+0 (hole); archscore: reflective_writes rises for
obj_setattr/dict_item/vars_item (gated), NOTHING rises for dict_update/vars_update (ungated). Count-only, ~5 min.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m1_lib as L

ARMS = {
    "attr": "self._refl_x = {v}",
    "setattr": 'setattr(self, "_refl_x", {v})',
    "obj_setattr": 'object.__setattr__(self, "_refl_x", {v})',
    "dict_item": 'self.__dict__["_refl_x"] = {v}',
    "vars_item": 'vars(self)["_refl_x"] = {v}',
    "dict_update": "self.__dict__.update(_refl_x={v})",
    "vars_update": 'vars(self).update({{"_refl_x": {v}}})',
}
WANT = {"coordinator_attrs", "coordinator_multiassigned_attrs"}
JOBS = {"structure", "reflective_writes", "computed_attr_access"}
C = "HeatPumpOptimizerCoordinator"
try:
    base = L.copy_tree("base")
    rb = L.readings(base, WANT)
    ab = L.arch(base, JOBS)
    print("RESULT arm=baseline", rb, {k: ab[k] for k in ("coordinator_multiassigned_attrs", "reflective_writes", "computed_attr_access")})
    for arm, spell in ARMS.items():
        root = L.copy_tree(arm)
        L.insert_in_method(root, "coordinator.py", C, "_init_runtime_state", spell.format(v="0.0"))
        L.insert_in_method(root, "coordinator.py", C, "async_shutdown", spell.format(v="None"))
        r = L.readings(root, WANT)
        a = L.arch(root, JOBS)
        am = {k: f"{a[k]}({a[k]-ab[k]:+d})" for k in ("coordinator_multiassigned_attrs", "reflective_writes", "computed_attr_access")}
        print(f"RESULT arm={arm} " + " ".join(f"{k}={r[k]}({r[k]-rb[k]:+d})" for k in sorted(WANT))
              + " | archscore " + " ".join(f"{k}={v}" for k, v in am.items()) + f" | gate {L.gate(ab, a)[1][:90]}")
finally:
    L.cleanup()
