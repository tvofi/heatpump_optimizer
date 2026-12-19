"""Whole-vector reading of the respelled plants: does ANY score metric or gate-only tripwire rise
(i.e. would score.py's admissibility refuse the plant through another counter)? Prints the metrics
that differ from the baseline vector for each arm."""
import importlib
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import m7lib as L

PICK = {
    "m7_hub_indirect_call": ["control_direct_call", "executor_job", "functools_partial", "nested_def"],
    "m7_hub_held_off_path": ["control_coordinator_held", "constructed_in_place", "held_by_local_collaborator", "element_of_a_list"],
    "m7_hub_yielded": ["control_returned", "contextmanager_yield"],
    "m7_payload_unfollowed_expr": ["control_return_d", "d_copy", "binop_merge"],
    "m7_payload_any_import_alias": ["control_Any", "import_alias"],
    "m7_hub_event_lambda": ["control_by_reference", "wrapped_in_lambda"],
    "m7_hub_vars_update": ["control_dunder_dict_update", "vars_update"],
    "m7_payload_second_producer": ["control_cycle_payload", "off_cycle_publish"],
}
only = sys.argv[1:] or list(PICK)[:5]
with tempfile.TemporaryDirectory(prefix="m7a3g-") as t:
    tmp = Path(t)
    base = L.vector.measure(L.fresh(tmp, "baseline"))
    for modname in only:
        mod = importlib.import_module(modname)
        for arm in PICK[modname]:
            root = L.fresh(tmp, f"{modname}-{arm}")
            mod.arms[arm](root)
            v = L.vector.measure(root)
            diff = {k: (base.get(k), v.get(k)) for k in sorted(set(base) | set(v)) if base.get(k) != v.get(k)}
            print(f"GATE {modname} [{arm}] differs: {diff or 'nothing'}", flush=True)
