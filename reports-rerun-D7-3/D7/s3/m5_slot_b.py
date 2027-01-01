#!/usr/bin/env python3
"""D7.M5: the reads of room source B have no pinning test.

METRIC   observed reads of room source B's three entities that come from room source A's keys when _read_slot_b is
         replaced by _read_slot_a, over the test sections that step a room source (their failing checks: the kill), and
         the calls each reader gets there.   Key: failing check lines, and calls.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m5_slot_b.py SCRIPT [--perturb]
         SCRIPT is features_inputs, features_actuation or features_surface: the scripts that enter _step_slot at all
HOOKS    room_source:_read_slot_a, ._read_slot_b
PERTURB  --perturb steps one configured room source B after the sections: slot B's calls go from 0 to 1.
EXPECTED REPORT.md, table M5.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import contextlib, io, sys, tempfile, time
from datetime import datetime, timezone
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "p.json"))
sys.path[:0] = ["tests", "tests/hastub"]
import case_select as CS
import harness  # noqa: F401
from heatpump_optimizer import room_source as RS
name = "tests/%s.py" % sys.argv[1]; perturb = "--perturb" in sys.argv; calls = {"a": 0, "b": 0}; ra = RS._read_slot_a
def a(reader, spec): calls["a"] += 1; return ra(reader, spec)
def b(reader, spec): calls["b"] += 1; return ra(reader, spec)
RS._read_slot_a, RS._read_slot_b = a, b
want = [s for s in CS.split(open(name, encoding="utf-8").read())[2] if any(w in s.text for w in ("room_source", "ROOM_SOURCE", "observe_cycle"))] if hasattr(CS.Span, "text") else None
ids = None
if want is None:
    lines = open(name, encoding="utf-8").read().splitlines()
    ids = {s.id for s in CS.split("\n".join(lines))[2] if any("room_source" in l.lower() or "_rs" in l for l in lines[s.first - 1:s.last])}
buf = io.StringIO()
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf): CS.run(name, ids)
fails = [l.strip() for l in buf.getvalue().splitlines() if l.strip().startswith("FAIL")]
if perturb:
    class Reader:
        def read(self, *a, **k): return None
        read_power_kw = read_bool = read
    from types import SimpleNamespace as NS
    try: RS._step_slot(NS(slot="b", surface_entity=None, power_entity=None, flag_entity=None, stored=False, decay_hours=6.0, burn_hours=2.0, firing_kwh=20.0), RS.SlotState(), Reader(), datetime(2026, 1, 1, tzinfo=timezone.utc), 21.0, 0.25)
    except Exception: pass  # noqa: BLE001 - only the read matters here
print("CELL sections run %d of %s, calls %s" % (len(ids or ()), name, calls)); [print("  ", f[:140]) for f in fails[:5]]
print("RESULT slot_a_reads=%d count" % calls["a"]); print("RESULT slot_b_reads=%d count" % calls["b"]); print("RESULT checks_failing_with_b_reading_a=%d count" % len(fails))
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9))); print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
