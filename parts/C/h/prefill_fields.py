"""D6-s1 harness: docs/setup.md 'The device pre-fill' field table vs what the
setup wizard's pre-fill can suggest.
Run from a worktree root: PYTHONPATH=tests/hastub python3 <this>
Drives modbus_prefill.snapshot/infer over every role the resolver knows (one
plausible state each) and keeps what config_flow._prefill_fits accepts -- the
exact filter async_step_device_prefill applies. Key: the suggested config keys.
Counts keys the wizard can suggest that the doc's table (backticked first
column under '### The device pre-fill') does not list.
"""
import os, re, sys
root = os.getcwd()
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, os.path.join(root, "custom_components"))
import harness  # noqa: F401  (sets up the HA stub paths)
from heatpump_optimizer import modbus_prefill, config_flow
doc = open(os.path.join(root, "docs/setup.md")).read()
sec = re.search(r"### The device pre-fill\n(.*?)\n## ", doc, re.S).group(1)
doc_keys = set(re.findall(r"^\| `([a-z_]+)` \|", sec, re.M))
states = {"r404": "500", "r405": "650", "r406": "450", "r711": "1", "r712": str(6 * 256), "r713": str(8 * 256),
          "r714": "2", "r518": str(22 * 256), "r519": str(6 * 256), "r601": "7", "r4109": "0", "unit_capacity": "8"}
class S:  # a state object
    def __init__(self, s): self.state = s
roles = modbus_prefill.candidates("p")
snap = {}
for role, rr in roles.items():
    snap[role] = (rr.entity_ids[0], states.get(role, "on"), rr.scale)
suggested = {k: v for k, v in modbus_prefill.infer(snap, {**config_flow._ABSENT_FALLBACKS}).items() if config_flow._prefill_fits(k, v)}
missing = sorted(set(suggested) - doc_keys)
print(f"doc_table_keys={len(doc_keys)} suggestable_keys={len(suggested)}")
print("not_in_doc=", missing)
# null control: every key the doc lists is one the wizard can suggest
print(f"NULL doc_keys_not_suggestable={len(doc_keys - set(suggested))}")
print(f"RESULT undocumented_prefill_fields={len(missing)}")
