"""hub_solve_writes hole, also open in the C2 tripwire: ``ev`` reads ``vars(x)`` as a call with no role
(``vars`` is no package function), so a container mutation of it is no hub site; and
``counters.reflective_writes`` charges ``vars(x)[k] = ..`` (a subscript store) but not a MUTATOR call on
``vars(x)``. ``vars(cfg).update(..)`` writes the live hub's fields in place -- on a frozen dataclass
too, which an attribute store would refuse at runtime -- and moves neither counter.

Control: ``ctx._opt_config.__dict__.update(comfort_weight=1.0)`` in async_run_optimization ->
hub_solve_writes +1. Respelled: ``vars(ctx._opt_config).update(comfort_weight=1.0)`` ->
hub_solve_writes 0 and reflective_writes unchanged.
"""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

ANCHOR = '        _LOGGER.info("Running heat pump optimization (predictive MPC)")\n'


def plant(call: str):
    def apply(root):
        L.edit(root, "coordinator.py", ANCHOR, ANCHOR + call)
    return apply


arms = {
    "baseline": None,
    "control_dunder_dict_update": plant("        ctx._opt_config.__dict__.update(comfort_weight=1.0)\n"),
    "vars_update": plant("        vars(ctx._opt_config).update(comfort_weight=1.0)\n"),
}

if __name__ == "__main__":
    res = {}
    with tempfile.TemporaryDirectory(prefix="m7a3-") as t:
        for name, apply in arms.items():
            root = L.fresh(Path(t), name)
            if apply:
                apply(root)
            res[name] = (L.read(root, "hub_solve_writes"), L.read(root, "reflective_writes"))
            print(f"RESULT [{name}] hub_solve_writes={res[name][0]} reflective_writes={res[name][1]}", flush=True)
    b = res["baseline"]
    ok = res["control_dunder_dict_update"][0] > b[0]
    hole = res["vars_update"] == b
    print(f"control moves hub_solve_writes: {ok}")
    print(f"respelled [vars_update]: hub {b[0]} -> {res['vars_update'][0]}, reflective {b[1]} -> {res['vars_update'][1]}"
          + (" (HOLE: neither moved)" if hole else ""))
    print("HOLE" if ok and hole else "NO-HOLE")
