"""live_probe.py: the arbiter's live read against the cycle's own tank rule, over every store kind, probe set and reading. cwd = the joined tree.

For each case: tank_levels (the cycle) from live readings gives the levels the next cycle would publish; live_state lays the same
readings over an older state. A level the cycle takes from a sensor must be the live one; a level the cycle does not take from a sensor must stay."""
import itertools
import sys
from datetime import datetime, timezone

sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from heatpump_optimizer import arbiter_record as ar, tank_memory as tk
from heatpump_optimizer.const import CONF_BUFFER_TANK_TEMP_ENTITY as BUF, CONF_DHW_TEMP_ENTITY as DHW
from heatpump_optimizer.inputs import InputReading
from heatpump_optimizer.thermal_model import ThermalState


class Reader:
    def __init__(self, got): self.got = got
    def read(self, key): return self.got.get(key) or InputReading(key, None)


OLD = ThermalState(room_temperature=20.0, slab_temperature=21.0, outdoor_temperature=0.0, buffer_tank_temperature=41.0, dhw_temperature=42.0)
now = datetime(2026, 1, 15, 6, tzinfo=timezone.utc)
n = bad = moved = 0
for one, lower, ids in itertools.product((False, True), (False, True), ((None, None), ("s.d", None), (None, "s.b"), ("s.d", "s.b"), ("s.x", "s.x"))):
    for dv, bv in itertools.product((48.5, None), (33.0, None)):
        if ids[0] == ids[1] and ids[0] and dv is not None: bv_ = dv
        else: bv_ = bv
        def reading(key, eid, v):
            if eid is None: return InputReading(key, None)
            r = InputReading(key, eid, v)
            if v is None:
                import dataclasses
                miss = [f.name for f in dataclasses.fields(InputReading)][-1]
                r = dataclasses.replace(r, **{miss: "unavailable"})
            return r
        d, b = reading(DHW, ids[0], dv), reading(BUF, ids[1], bv_)
        got = ar.live_state(OLD, Reader({DHW: d, BUF: b}), one, lower)
        # the cycle, with fallbacks that say "not a sensor"
        rd, rb = tk.probe_readings(one, d, b, lower)
        want = (rd.ok_value if rd.ok_value is not None else 42.0, rb.ok_value if rb.ok_value is not None else 41.0)
        lev = tk.tank_levels(one, d, b, None, now, None, read_lower=lower)
        first = [getattr(lev, f) for f in list(vars(lev) if hasattr(lev, "__dict__") else lev._fields)[:2]]
        cyc = (first[0] if first[0] is not None else 42.0, first[1] if first[1] is not None else 41.0)
        n += 1; have = (got.dhw_temperature, got.buffer_tank_temperature); moved += have != (42.0, 41.0)
        if have != want or have != cyc:
            bad += 1; print("DIFF", one, lower, ids, dv, bv_, "live", have, "rule", want, "cycle", cyc)
print(f"cases {n}, live state moved in {moved}, different from the cycle's rule {bad}")
