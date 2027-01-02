"""The four cases of the second finders, by function: a store holding a number that is none, a record without a date,
money in another currency than the home's, a background task the replay drops. One line each; run at both trees."""
import asyncio, inspect, json, math, sys, tempfile
from pathlib import Path
import replay
from heatpump_optimizer import debugger, diagnosis
with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "k").write_text('{"version": 1, "data": {"a": NaN, "b": [Infinity, 1.5]}}')
    print("RESULT 5266 store read", debugger._read_stores(Path(tmp), ["k"]))
for record in ({}, {"when": None}, {"kind": "thermal"}, {"when": "2026-01-15"}):
    try: got = diagnosis.diagnose_record(record)
    except Exception as err: got = type(err).__name__
    print("RESULT 5335", record, "->", got)
print("RESULT 5476 inv_unit", inspect.signature(replay.inv_unit))
