#!/usr/bin/env python3
"""Harness (climate.py:318): does 'Target temperature set to' get logged when the write is refused?
Run from a tree root: PYTHONPATH=tests/hastub:. python3 <this> ; prints RESULT false_rows=<n>.
Arm 1 (claim under test): coordinator refuses -> a 'set to' log is a false statement.
Arm 2 (null control): coordinator accepts -> a 'set to' log is true."""
import asyncio, logging, types
from custom_components.heatpump_optimizer import climate


class Refuse(Exception):
    pass


def arm(refuse):
    records = []
    h = logging.Handler(); h.emit = lambda r: records.append(r.getMessage())
    lg = logging.getLogger(climate.__name__); lg.addHandler(h); lg.setLevel(logging.INFO)

    async def set_t(t):
        if refuse:
            raise Refuse("comfort band")
    coord = types.SimpleNamespace(async_set_target_temperature=set_t, record_setpoint_override=lambda t: None)
    me = types.SimpleNamespace(coordinator=coord)
    refused = False
    try:
        asyncio.run(climate.HeatPumpOptimizerClimate.async_set_temperature(me, temperature=30.0))
    except Refuse:
        refused = True
    lg.removeHandler(h)
    said = any(m.startswith("Target temperature set to") for m in records)
    return said, refused


said_r, refused_r = arm(True)
said_a, refused_a = arm(False)
false_rows = int(said_r and refused_r)
null_false = int(said_a and refused_a)
print(f"refused arm: logged_set={said_r} refused={refused_r}")
print(f"null control (accepted): logged_set={said_a} refused={refused_a} false={null_false}")
print(f"RESULT false_rows={false_rows}")
