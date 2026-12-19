#!/usr/bin/env python3
"""D7 M1 hole: structure.py's class rows and coordinator census read the class NODE, not its in-package MRO.

Metric: structure.py class_excess_loc, module_excess_loc, coordinator_attrs, coordinator_multiassigned_attrs,
seam_cut_total (off its own functions, re-pointed at a temp copy), and the archscore vector's
coordinator_multiassigned_attrs / coord_footprint / class-keyed metrics, for the same two coordinator methods
(60 lines, storing two new attributes from both methods) planted three ways:
  plain   -- in HeatPumpOptimizerCoordinator's body (seam map entries added, as the ratchet demands)
  mixin_same   -- in `class ExtraMixin:` in coordinator.py, which the coordinator inherits first
  mixin_module -- in `class ExtraMixin:` in a new module coordinator_extra.py, imported and inherited first
and the same 60 lines planted on HeatPumpOptimizer (optimizer.py): plain vs a mixin module.
Count key: the per-counter value structure.py's functions return on the planted copy.
Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_mixin_hole.py
Expected at 20d2f3a9e5: plain moves every coordinator row; mixin_module moves none (the hole); archscore gate
FAILs plain and mixin_same, PASSes mixin_module. Count-only; ~4 min.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m1_lib as L

BODY = '''
    def _extra_reset(self) -> None:
        """Clear the extra estimator's state."""
        self._extra_a = 0.0
        self._extra_b = []
{filler_a}
    def _extra_update(self, sample: float) -> float:
        """Fold one sample into the extra estimator."""
        history = list(getattr(self, "_extra_b", []))
        history.append(sample)
        if len(history) > 48:
            history = history[-48:]
        self._extra_b = history
        self._extra_a = sum(history) / len(history)
{filler_b}
        return self._extra_a
'''
FILLER_A = "".join(f"        _w{i} = len(str(self.config_entry)) * {i}\n" for i in range(25))
FILLER_B = "".join(f"        _v{i} = sample * {i} + len(history)\n" for i in range(25))
METHODS = BODY.format(filler_a=FILLER_A, filler_b=FILLER_B)
# live: an existing coordinator method calls both (else dead_methods / dead_members would price the plant)
CALL = "self._extra_reset()\nself._extra_update(0.0)"
WANT = {"class_excess_loc", "module_excess_loc", "coordinator_attrs", "coordinator_multiassigned_attrs",
        "seam_cut_total", "dead_methods"}
HDR = "class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):\n    \"\"\"Coordinator for Heat Pump Cost Optimizer.\"\"\"\n"


def seam_add(root, names):
    import json
    p = root / "tests" / "seam_map.json"
    d = json.loads(p.read_text())
    for n in names:
        d["seams"][n] = "core"
    p.write_text(json.dumps(d, indent=1))


def plant(kind):
    root = L.copy_tree(kind)
    if kind == "plain":
        L.edit(root, "coordinator.py", HDR, HDR + METHODS)
        seam_add(root, ["_extra_reset", "_extra_update"])
    elif kind == "mixin_same":
        L.edit(root, "coordinator.py", HDR,
               "class ExtraMixin:\n    \"\"\"The extra estimator.\"\"\"\n" + METHODS + "\n\n"
               + HDR.replace("(DataUpdateCoordinator", "(ExtraMixin, DataUpdateCoordinator"))
    elif kind == "mixin_module":
        (root / L.PKG / "coordinator_extra.py").write_text(
            '"""The extra estimator, a coordinator mixin."""\nfrom __future__ import annotations\n\n\n'
            "class ExtraMixin:\n    \"\"\"The extra estimator.\"\"\"\n" + METHODS)
        L.edit(root, "coordinator.py", HDR,
               "from .coordinator_extra import ExtraMixin\n\n\n"
               + HDR.replace("(DataUpdateCoordinator", "(ExtraMixin, DataUpdateCoordinator"))
    L.insert_in_method(root, "coordinator.py", "HeatPumpOptimizerCoordinator", "_init_runtime_state", CALL)
    return root


def opt_plant(kind):
    import ast
    root = L.copy_tree("opt_" + kind)
    p = root / L.PKG / "optimizer.py"
    src = p.read_text()
    cls = next(n for n in ast.parse(src).body if isinstance(n, ast.ClassDef) and n.name == "HeatPumpOptimizer")
    lines = src.splitlines(keepends=True)
    header = "".join(lines[cls.lineno - 1:cls.body[0].lineno - 1])
    meth = METHODS.replace("self.config_entry", "self.config").replace("_extra_", "_opt_extra_")
    if kind == "plain":
        lines.insert(cls.body[0].end_lineno, meth)
    else:
        (root / L.PKG / "optimizer_extra.py").write_text(
            '"""An optimizer mixin."""\nfrom __future__ import annotations\n\n\nclass OptExtraMixin:\n'
            '    """The extra estimator."""\n' + meth)
        first = lines[cls.lineno - 1]
        lines[cls.lineno - 1] = first.replace("class HeatPumpOptimizer(", "class HeatPumpOptimizer(OptExtraMixin, ") \
            if "class HeatPumpOptimizer(" in first else first.replace("class HeatPumpOptimizer:", "class HeatPumpOptimizer(OptExtraMixin):")
        lines.insert(cls.lineno - 1, "from .optimizer_extra import OptExtraMixin\n\n\n")
    p.write_text("".join(lines))
    return root


ARCH_JOBS = {"structure", "footprint", "layering", "reflective_writes", "computed_attr_access", "public_surface"}
try:
    base = L.copy_tree("base")
    rb = L.readings(base, WANT)
    print("RESULT arm=baseline", " ".join(f"{k}={v}" for k, v in rb.items()))
    ab = L.arch(base, ARCH_JOBS)
    for kind in ("plain", "mixin_same", "mixin_module"):
        root = plant(kind)
        r = L.readings(root, WANT)
        d = {k: r[k] - rb[k] for k in r}
        print(f"RESULT arm={kind}", " ".join(f"{k}={v}({d[k]:+d})" for k, v in r.items()))
        a = L.arch(root, ARCH_JOBS)
        rises = {k: (ab[k], a[k]) for k in a if isinstance(a.get(k), int) and isinstance(ab.get(k), int) and a[k] != ab[k]}
        ok, why = L.gate(ab, a)
        print(f"ARCH arm={kind} moved={rises} gate={why[:160]}")
    ob = L.readings(L.copy_tree("opt_base"), {"class_excess_loc", "module_excess_loc"})
    for kind in ("plain", "mixin_module"):
        r = L.readings(opt_plant(kind), {"class_excess_loc", "module_excess_loc"})
        print(f"RESULT optimizer arm={kind}", " ".join(f"{k}={v}({r[k]-ob[k]:+d})" for k, v in r.items()))
finally:
    L.cleanup()
