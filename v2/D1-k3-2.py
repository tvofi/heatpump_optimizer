#!/usr/bin/env python3
"""V2 D1-k3-2: parser-level sweep of edge-of-range instants / inf over the named seams.

Metric (V2): for each production parser seam and each hostile input
(E1='0001-01-01T00:00:00+05:00', E2='9999-12-31T23:00:00-05:00'; 'inf'/'-inf' for the
night number), classify the outcome:
  refused = returns None or raises the seam's own refusal error (ManualPlanError)
  escape  = OverflowError leaves the parser call itself
  poison  = the parser ACCEPTS (returns a datetime) and drift.utc_instant on it raises OverflowError
defects = escape + poison. Null arm: in-range inputs with the same offsets.
Drives the real symbols; no production formula re-implemented.
"""
import os, sys, math, logging
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from heatpump_optimizer import drift, away, boost, coordinator, replay_doc, wood_fuel, slab_seed, manual_plan, pump_arbiter
from heatpump_optimizer.thermal_model import ThermalParameters

NOW = datetime(2026, 12, 19, 12, tzinfo=timezone.utc)
def judge(fn):
    try:
        v = fn()
    except OverflowError:
        return "escape"
    except manual_plan.ManualPlanError:
        return "refused"
    except Exception as e:
        return f"other:{type(e).__name__}"
    if isinstance(v, datetime):
        try:
            drift.utc_instant(v); return "accepted_ok"
        except OverflowError:
            return "poison"
    return "refused" if v is None else "accepted_ok"

# night number: patch only the entity lookup so _observed reads our state
pump_arbiter._slot_entity = lambda config, slot: "number.night"
night_slot = next(iter(pump_arbiter._NIGHT_KEYS))
def night(raw):
    hass = SimpleNamespace(states=SimpleNamespace(get=lambda e: SimpleNamespace(state=raw)))
    return pump_arbiter._observed(SimpleNamespace(config={}, hass=hass), night_slot)
def slab(raw):
    return slab_seed.kept({"slab_c": 25.0, "at": raw}, False, NOW, None, ThermalParameters())

SEAMS = {
 "drift.stored_instant": lambda r: drift.stored_instant(r),
 "away.parse_return_time": lambda r: away.parse_return_time(r),
 "boost._parse_until": lambda r: boost._parse_until(r),
 "coordinator._stored_isoformat": lambda r: coordinator._stored_isoformat(r, None),
 "replay_doc._pv_time": lambda r: replay_doc._pv_time(r),
 "wood_fuel._as_dt(aware stamps)": lambda r: wood_fuel._as_dt(r, [NOW]),
 "slab_seed.kept": slab,
 "manual_plan._parse_dt(naive ref)": lambda r: manual_plan._parse_dt(r, NOW.replace(tzinfo=None)),
}
HOST = ["0001-01-01T00:00:00+05:00", "9999-12-31T23:00:00-05:00"]
NULL = ["0001-01-02T00:00:00+05:00", "9999-12-30T23:00:00-05:00"]
tot = {"host": 0, "null": 0}
for name, fn in SEAMS.items():
    for arm, vals in (("host", HOST), ("null", NULL)):
        res = [judge(lambda v=v: fn(v)) for v in vals]
        # slab.kept returns a float not a datetime: escape is the only defect class
        d = sum(r in ("escape", "poison") for r in res); tot[arm] += d
        print(f"# {arm} {name}: {res}")
for arm, vals in (("host", ["inf", "-inf"]), ("null", ["22", "nan"])):
    res = [judge(lambda v=v: night(v)) for v in vals]
    tot[arm] += sum(r in ("escape", "poison") for r in res)
    print(f"# {arm} pump_arbiter._observed(night): {res}")
print(f"RESULT v2_defects_hostile={tot['host']} of {2*len(SEAMS)+2} probes")
print(f"RESULT v2_defects_null={tot['null']} of {2*len(SEAMS)+2} probes")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
