# Metric: drive every production writer that stores per-config-entry state under hass.data
#   (assistant_flow.stage_proposal, scenario_offer.register_backfill_runtime,
#   coordinator._bump_worker_fallback) for one entry id, then run the unload-time cleanups the
#   integration itself registers (assistant_flow.clear_staged_proposal, the entry's on_unload
#   callbacks, the coordinator release's _clear_worker_fallback). Count (a) entry_keyed_hass_data_buckets = hass.data top-level keys whose value
#   holds the entry id after the writers ran; (b) left_after_unload = such keys still holding it
#   after the cleanups. Key: membership of the entry id in the dicts hass.data delivers.
#   Also (c) hass_data_sites = AST count of hass.data access sites across the package.
# Command: PYTHONPATH=tests/hastub python3 <this file>   (repo root)
# Expected at 20d2f3a9: entry_keyed_hass_data_buckets=3, left_after_unload=0 (exact; the null control:
#   every bucket is cleaned at unload, so the defect is placement, not a leak)
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, ast, glob, re
from types import SimpleNamespace
sys.path.insert(0, ".")
from custom_components.heatpump_optimizer import assistant_flow, scenario_offer, coordinator
from custom_components.heatpump_optimizer.const import DOMAIN

EID = "entry_A1"
hass = SimpleNamespace(data={})
unloads = []
entry = SimpleNamespace(entry_id=EID, data={}, options={}, async_on_unload=unloads.append)

assistant_flow.stage_proposal(hass, EID, [], [])
scenario_offer.register_backfill_runtime(
    hass, entry, SimpleNamespace(scenario_savings_enabled=True), object(), object(),
    lambda c: None, lambda: None)
coordinator._bump_worker_fallback(hass, EID)

def holds(v, depth=0):
    if isinstance(v, dict):
        if EID in v: return True
        return depth < 2 and any(holds(x, depth + 1) for x in v.values())
    return False
def keyed():
    return sorted(k for k, v in hass.data.items() if holds(v))
before = keyed()
print("after writers:", before)
assistant_flow.clear_staged_proposal(hass, EID)
for cb in unloads: cb()
try:
    coordinator._clear_worker_fallback(hass, EID)  # what the coordinator's release runs at unload (coordinator.py:3716)
except Exception as err:  # the stub hass has no issue registry
    print('clear_worker_fallback raised', type(err).__name__); coordinator._reset_worker_fallback_streak(hass, EID)
after = keyed()
print("after unload cleanups:", after)

sites = 0
for path in sorted(glob.glob("custom_components/heatpump_optimizer/*.py")):
    src = open(path).read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Attribute) and node.attr == "data" and ast.unparse(node.value).endswith("hass"):
            sites += 1
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "getattr" and len(node.args) >= 2 \
           and isinstance(node.args[1], ast.Constant) and node.args[1].value == "data" and ast.unparse(node.args[0]).endswith("hass"):
            sites += 1
print(f"RESULT hass_data_sites={sites}")
print(f"RESULT entry_keyed_hass_data_buckets={len(before)}")
print(f"RESULT left_after_unload={len(after)}")
