"""Every kind of house with no wish pressed: what Home Assistant shows, and what the cycle hands the pump, as one digest per cell.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/null.py OUT.json [first] [step] [toggle,...]   (base and spike, then compare; needs the finder's D8/s1/d8common.py)
The solver runs on its least work budget: no solver line differs between the two trees, and the plan only has to be the same input to both.
"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D8/s1")
import d8common as d  # noqa: E402
from dataclasses import replace  # noqa: E402
from heatpump_optimizer import work  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402


async def solve(_hass, optimizer, inputs, *_a, **_k):
    return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=work.LEAST_UNITS / 4)))

d.cm._await_optimize = solve

out, todo = {}, d.cells()
only = sys.argv[4].split(",") if len(sys.argv) > 4 else None  # toggles
for topology, toggle in [c for c in todo if only is None or c[1] in only][int(sys.argv[2]) if len(sys.argv) > 2 else 0::int(sys.argv[3]) if len(sys.argv) > 3 else 1]:
    try:
        rows = [(json.loads(json.dumps({"action": data.get("current_action"), "energy": data.get("total_energy_kwh")}, default=str)), json.loads(json.dumps(v, default=str)))
                for data, v, _c in d.run_cell(topology, toggle)]
    except Exception as err:  # noqa: BLE001
        rows = repr(err)
    out[f"{topology}/{toggle}"] = rows
    print(topology, toggle, len(rows), flush=True)
json.dump(out, open(sys.argv[1], "w"))
