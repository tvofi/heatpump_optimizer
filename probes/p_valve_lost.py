"""Mine: a house behind a read valve, target 21 from its entity, nothing typed: the schedule at 21 and at 0 (after six hours lost). Real solves."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p_solves as s, p_off as o
c = o.c
for zones, two in (("one zone", "off"), ("two zones", "on")):
    for mode in ("smart_read", "manual"):
        h = s.given({c.CONF_TWO_ZONE_MODE: two, c.CONF_MIXING_VALVE_MODE: mode}, ())
        p = h[0].model.params
        print(zones, mode, "given", p.mixing_valve_target, {t: s.solved(*h, mixing_valve_target=t) for t in (21.0, 22.0, 0.0)}, flush=True)
