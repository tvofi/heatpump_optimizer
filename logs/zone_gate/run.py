"""run.py <tool.py|zone|zone2|hard> : run from inside a tree; at most 2 worker processes.
OUT=sep,neigh,unknown : on the heldback tree, the gates named in GATES are restored."""
import os, sys, runpy, multiprocessing.context as mc
from dataclasses import replace
sys.dont_write_bytecode = True
_P = mc.BaseContext.Pool
def Pool(self, processes=None, *a, **k):
    return _P(self, min(processes or 2, 2), *a, **k)
mc.BaseContext.Pool = Pool
os.cpu_count = lambda: 2
TOOLS = "<parts>/a6/tools"

def composite(e, gates):
    orig, np = e.zone_learning.held_back, e.np
    def held_back(params, calls, read, report):
        held = dict(orig(params, calls, read, report))
        groups = params.zone_groups
        joined = e.zone_learning.zone_arrays(groups).conductance > 0.0
        for i, group in enumerate(groups[1:], 1):
            own = group.group_id
            verdict = ({} if report is None else report["groups"]).get(own, {}).get("verdict", "short_history")
            if "neigh" in gates and any(not read[j] for j in np.flatnonzero(joined[i]).tolist()):
                held.setdefault(own, "neighbour_unread")
            if "unknown" in gates and None in calls:
                held.setdefault(own, "calling_unknown")
            if "sep" in gates and group.emitter_share and verdict != "separable":
                held.setdefault(own, "separability")
        return held
    return held_back

what = sys.argv[1]
if what in ("zone", "zone2", "hard", "heldout"):
    sys.path.insert(0, TOOLS); sys.path.insert(0, "<box>/wf")
    import eff_zone as e
    gates = [g for g in os.environ.get("GATES", "").split(",") if g]
    if gates:
        e.zone_learning.held_back = composite(e, gates)
    if what == "zone":
        e.main()
    elif what == "zone2":
        import eff_zone2; eff_zone2.main()
    else:
        import importlib; importlib.import_module(what).main()
else:
    sys.argv = [what]
    sys.path.insert(0, os.path.dirname(what))
    runpy.run_path(what, run_name="__main__")
