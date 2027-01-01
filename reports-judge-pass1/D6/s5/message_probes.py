#!/usr/bin/env python3
"""Two log sentences of this seat's modules, driven through production.

metric 1 flow_units_denied: flow units for which inputs.InputReader.read_flow_kg_s logs "which no reader
  converts; adopting the raw state value" and the same call returns the value converted to kg/s
metric 2 budget_overstatement: writes a day the persistent heat-curve refusal says were reached, less the
  writes the day's record holds when heat_curve._write_persistent_target first refuses
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s5/message_probes.py [--perturb]
expected: flow_units_denied=8 (null control 0), budget_overstatement=1 at each budget, exact; --perturb: 0 and 0
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
machine: cloud container, 4 cores, linux x86_64
--perturb edits production in memory: the log's unit test also knows FLOW_UNIT_TO_KG_S; the refusal's "+ 2" becomes "+ 1".
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, inspect, logging, sys, time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[6]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
from harness import FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const as C, heat_curve as HC, inputs as I  # noqa: E402

PERTURB = "--perturb" in sys.argv
NOW = datetime(2027, 1, 1, tzinfo=timezone.utc)


class Entry:
    """A weak-referenceable stand-in for the config entry (log_held keys a WeakKeyDictionary on it)."""


class Tap(logging.Handler):
    def __init__(self): super().__init__(logging.DEBUG); self.rows = []
    def emit(self, r): self.rows.append(r.getMessage())


def tapped(mod):
    t, log = Tap(), logging.getLogger(mod.__name__)
    log.handlers[:] = [t]; log.setLevel(logging.DEBUG); log.propagate = False
    return t


def flow():
    denied = 0
    tap = tapped(I)
    table = {**I.POWER_UNIT_TO_KW, **(C.FLOW_UNIT_TO_KG_S if PERTURB else {})}
    with mock.patch.object(I, "POWER_UNIT_TO_KW", table):
        for unit, per in C.FLOW_UNIT_TO_KG_S.items():
            tap.rows.clear()
            hass = FakeHass({"sensor.flow": FakeState("2", last_updated=NOW, unit=unit)})
            rd = I.InputReader(hass, {C.CONF_FLOW_METER_ENTITY: "sensor.flow"}, now=lambda: NOW).read_flow_kg_s(C.CONF_FLOW_METER_ENTITY)
            said = any("no reader converts" in m for m in tap.rows)
            conv = rd.value is not None and abs(rd.value - 2 * per) < 1e-9
            denied += said and conv
            print(f"  flow unit {unit!r}: logged={said} returned={rd.value} expected kg/s={2 * per:.6g}")
        tap.rows.clear()
        I._value_in_model_units(FakeState("2", unit="°C"), 2.0, I.InputReading("k", "sensor.x"))
        print(f"RESULT flow_units_denied={denied} units")
        print(f"RESULT null_control_celsius_logs={sum('no reader converts' in m for m in tap.rows)} logs")


def budget():
    if PERTURB:
        src = inspect.getsource(HC._write_persistent_target)
        assert src.count("+ 2 > budget") == 1
        exec(compile(src.replace("+ 2 > budget", "+ 1 > budget"), HC.__file__, "exec"), HC.__dict__)
    tap = tapped(HC)
    eid = "number.curve"
    for n in (4, 8, 12):
        hass = FakeHass({eid: FakeState("0", unit="°C")})
        cfg = SimpleNamespace(heat_curve_displace_entity=eid, heat_curve_persistent_min_dwell_minutes=0,
                              heat_curve_persistent_writes_per_day=n)
        now = HC.dt_util.utcnow()
        for count in range(0, n + 2):
            tap.rows.clear()
            state = {"day": HC._local_day(now), "count": count}
            class Reached(Exception): pass
            def go(*a, **k): raise Reached
            try:
                with mock.patch.object(HC.off_restore, "writing", go):
                    asyncio.run(HC._write_persistent_target(hass, Entry(), cfg, state, 0.0, 5.0, "ours"))
            except Reached:
                continue
            hit = [m for m in tap.rows if "writes a day reached" in m]
            if hit:
                print(f"  budget {n}: record holds {HC.writes_today(state, now)} writes; log: {hit[0]}")
                print(f"RESULT budget_overstatement[{n}]={n - count} writes")
                break
        else:
            print(f"RESULT budget_overstatement[{n}]=none")


flow(); budget()
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
