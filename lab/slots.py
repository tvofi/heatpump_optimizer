"""Every step's Assign must find a slot the card's picker opens: the kinds of house against describe_setup's own slots."""
import sys
sys.argv = [sys.argv[0], sys.argv[1]]
src = open(__file__.replace("slots.py", "steps.py")).read().split("keys = sorted(RANKED)")[0]
exec(src)
from heatpump_optimizer import setup_slots
for name, extra in H.items():
    d = topology.describe_setup({**B, **extra}, "en", timedelta(0)); slots = {s["key"] for s in d["slots"]}
    gaps = [g["key"] for g in d["sensor_gaps"]]
    print(f"{name:22} steps without a slot {[s['key'] for s in d['first_steps'] if s['key'] not in slots]} | ranked gaps without a slot {[g for g in gaps if g not in slots]}")
