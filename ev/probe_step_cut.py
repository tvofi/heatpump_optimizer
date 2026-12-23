"""Reviewer's probe: tails run and re-cuts made by five minute ticks inside one step (then one in the next), a healthy tail."""
import asyncio, os, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
sys.path[:0] = [os.getcwd(), "tests", "tests/hastub"]
from custom_components.heatpump_optimizer import pump_arbiter as pa, arbiter_record as ar
pa.step_gate = lambda inp, now: True
for name, answer in (("healthy", False), ("owed", True)):
    n = {"tail": 0, "recut": 0}
    async def tail(**k): n["tail"] += 1; return answer
    held = ar.ArbiterState(); w = NS(inputs=lambda: NS(entry_released=False), tail=tail, recut=lambda: n.__setitem__("recut", n["recut"] + 1))
    t0 = datetime(2026, 12, 23, 12, 0, 5, tzinfo=timezone.utc); seen = []
    async def tick(now):
        if held.step_cut != pa.plan_step_start(now) or held.step_pending:   # supply_tick's own condition
            async with held.tail_lock: await pa._step_writes(held, w, now)
    for m in (0, 1, 2, 3, 4, 60):
        asyncio.run(tick(t0 + timedelta(minutes=m))); seen.append((n["tail"], n["recut"]))
    print("RESULT", name, seen)
