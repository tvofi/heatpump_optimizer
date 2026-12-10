"""Reviewer's probe (not the finder's): a learner with samples stored, then note_pass with a combi store active; what latch does _fields serve?"""
import asyncio, sys, types
from datetime import datetime, timezone, timedelta
from heatpump_optimizer import duty_switch as ds, dhw_approach as ap
class _St:
    async def async_load(self): return None
    async def async_save(self, data): pass
    def async_delay_save(self, *a, **k): pass
rec = ds._Record(None, _St())
rec.loaded = True
rec.learner.approach = ap.Approach((ap.Sample(14.5, True, False), ap.Sample(15.5, True, False), ap.Sample(1.5, True, False), ap.Sample(7.0, True, False)), True)
t = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
async def go():
    rec.loaded = True
    try:
        await ds.note_pass(rec, t, ds.SwitchContext(combi=True))
    except Exception as e:
        print("note_pass raised", type(e).__name__, e)
asyncio.run(go())
cfg = types.SimpleNamespace(mode_leg_heat_min_minutes=10.0, mode_leg_dhw_min_minutes=10.0)
f = ds._fields(rec, cfg)
print("learned", round(rec.learner.approach.minutes, 4), "rec.combi", rec.combi, "latched dhw_approach_minutes", f["dhw_approach_minutes"], "arbiter dhw_min", ds.leg_rule(rec, cfg).dhw_min)
