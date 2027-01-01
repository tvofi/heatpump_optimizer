"""Leave-one-out for D17-s1-01: runs the harness's own 'on' arm, drops the largest 15-min slot of the 24 h DHW plan."""
import os, sys
sys.path.insert(0, os.path.abspath("dev/audit/rounds/round13/D17/s1"))
import k_hybrid_dhw as k
rig = k.rig
seen, real = [], rig.run_cycles
def rc(*a, **kw):
    d = real(*a, **kw); seen.append(d); return d
rig.run_cycles = rc
if __name__ == "__main__":
    total = k.arm(*k.J["on"])[0]
    p = [x or 0 for x in seen[1]["horizon"]["dhw_power"]]
    print(f"RESULT pump_dhw_kwh_on={total} kWh")
    print(f"RESULT leave_one_out_kwh={round((sum(p) - max(p)) / 4, 2)} kWh")
    print(f"RESULT dropped_slot_kwh={round(max(p) / 4, 2)} kWh")
