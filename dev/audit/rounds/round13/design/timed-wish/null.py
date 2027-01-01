"""Every kind of house with no wish pressed: what Home Assistant shows, and what the cycle hands the pump, as one digest per cell.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/null.py OUT.json [first] [step]   (base and spike, then compare; needs the finder's D8/s1/d8common.py)
"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D8/s1")
import d8common as d  # noqa: E402

out, todo = {}, d.cells()
for topology, toggle in todo[int(sys.argv[2]) if len(sys.argv) > 2 else 0::int(sys.argv[3]) if len(sys.argv) > 3 else 1]:
    try:
        rows = [(json.loads(json.dumps({"action": data.get("current_action"), "energy": data.get("total_energy_kwh")}, default=str)), json.loads(json.dumps(v, default=str)))
                for data, v, _c in d.run_cell(topology, toggle)]
    except Exception as err:  # noqa: BLE001
        rows = repr(err)
    out[f"{topology}/{toggle}"] = rows
    print(topology, toggle, len(rows), flush=True)
json.dump(out, open(sys.argv[1], "w"))
