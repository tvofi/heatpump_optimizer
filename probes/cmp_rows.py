"""Rows of two p_table files that differ in more than the name of the reader. Args: old.json new.json."""
import json
import sys

a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])


def norm(row, key):
    """A row's part, without the reader's name, the slot the frequency is aged under, and the solve's own time."""
    v = row.get(key)
    if key in ("reads",):
        v = sorted(json.dumps([c for i, c in enumerate(r) if not (isinstance(c, str) and "." in c and c.split(".")[0] in MODS)]) for r in (v or []))
    if key in ("data",) and isinstance(v, dict):
        v = {k: w for k, w in v.items() if k not in ("solve_time_ms",)}
    return json.dumps(v, sort_keys=True, default=str)


MODS = ("coordinator", "room_source", "freq_control", "inputs", "pump_signals", "flow_meter", "pv_forecast", "fault_hold", "hybrid_source", "valve_target",
        "pump_arbiter", "quiet_windows", "grid_fee", "price_model", "duty_switch", "heat_energy", "cycle_draw", "silent_mode", "thermal_learning", "emitters", "battery")
rows = [k for k in a if k in b]
parts = sorted({p for k in rows for p in a[k]})
print("rows", len(rows), "parts", parts)
out = {}
for k in rows:
    d = [p for p in parts if norm(a[k], p) not in (norm(b[k], p),)]
    if d:
        slot, _, mode = k.partition("|")
        out.setdefault((slot, ",".join(d)), []).append(mode or "-")
n = sum(len(v) for v in out.values())
print("rows that differ in more than a reader's name:", n, "the same:", len(rows) - n)
for (slot, d), modes in sorted(out.items()):
    print(f"  {slot} [{d}]: {' '.join(modes)}")
