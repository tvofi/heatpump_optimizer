"""Carry 1 probe: the mixing-valve write target modbus_prefill._plant suggests, over water control x two-zone, against
docs/configuration.md's row ("flow ... only where the two-zone model is configured").

    python3 -I dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py     (from a checkout root)
"""
import re, sys
sys.path[:0] = ["tests/hastub", "custom_components"]
from pathlib import Path
from heatpump_optimizer import modbus_prefill as mp, const
row = next(l for l in Path("docs/configuration.md").read_text().splitlines() if l.startswith("| What the control entity expects | read from the device"))
doc_says_two_zone_only = bool(re.search(r"only where the two-zone model is configured", row))
bad = 0
for water in (True, False):
    for two_zone in (True, False):
        snap = {"r4109": ("number.x", "0" if water else "1", 1.0)}
        cur = {const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON if two_zone else const.TWO_ZONE_MODE_OFF}
        got = mp._plant(snap, cur)[const.CONF_MIXING_VALVE_WRITE_TARGET_KIND]
        doc = "flow" if (water and (two_zone or not doc_says_two_zone_only)) else None
        ok = (got == mp.WRITE_TARGET_FLOW) == (doc == "flow")
        bad += not ok
        print(f"   water={water} two_zone={two_zone}: code {got!r}, doc {doc!r} {'ok' if ok else 'BAD'}")
print(f"RESULT doc_states_two_zone_condition={int(doc_says_two_zone_only)}")
print(f"RESULT carry1_mismatches={bad}")
