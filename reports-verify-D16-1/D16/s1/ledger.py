"""D16.M1/M2 operation-ledger witness: one asserting check per (scenario, state), its detail the delivered calls, so
tools/audit/product_reads.py can move it. Oracle: rig.grade against the plan arrays.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/ledger.py ; graded by
python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round13/D16/s1/operation.tsv --repo . --jobs 1
Expected: all checks pass. Baseline 9b111749. Hooks heatpump_optimizer.pump_arbiter:apply."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
import json, logging
from homeassistant.helpers import storage
from heatpump_optimizer import pump_arbiter as PA
logging.disable(logging.CRITICAL)
R = Results("D16-s1 ledger witness")
STATES = list(KW) + ["baseline", "restart", "observe", "off"]
SILENT = {"quiet_silent_windows": "22:00-23:00", "heat_pump_capacity_limited_entity": "switch.silent"}
FAULT = {"heat_pump_fault_entity": "binary_sensor.fault", "staleness_watchdog_enabled": True,
         "heat_pump_supply_temp_entity": "sensor.supply"}


def build(st, unit, eid=None, tr=MODBUS, extra=None):
    duty = st if st in ("observe", "off") else "control"
    base = st if st in KW else "partial"
    c = coordinator(base, options=tr, mode="Heat + DHW" if tr is MODBUS else "Heating + DHW", unit=unit, switch="on", duty=duty,
                    tank=20.0 if st == "min-cold-tank" else 45.0, entry_id=eid, extra={**SILENT, **FAULT, **(extra or {})})
    c.hass.states.set("switch.silent", FakeState("on"))
    c.hass.states.set("binary_sensor.fault", FakeState("off", last_updated=T0 + timedelta(hours=9)))
    c.hass.states.set("sensor.supply", FakeState("28", last_updated=when(st) + timedelta(minutes=30), unit="°C"))
    return c


def when(st):
    return T0 + timedelta(hours=5) if st == "baseline" else at(2, 1 if st == "both" else 7)


def state_pass(st, unit, **kw):
    """(coordinator, calls) of the pass of ``st``; restart is a second coordinator on the same entry."""
    c = build(st, unit, **kw)
    if st == "restart":
        w = run(c, at(2, 1))
        c2 = build(st, unit, **{**kw, "eid": c.entry.entry_id})
        c2.entry = c.entry
        c2.entry.runtime_data = c2
        c = c2
    return c, run(c, when(st))


def judge(name, st, unit, c, w):
    settle(c, w)
    k = None if st == "baseline" else 2
    bad = [str(x) for x in w] if st in ("observe", "off") else grade(c, "partial" if st == "restart" else st, k, w, unit=unit, offset=1 if st == "both" else 7)
    R.check(f"{name} {st}", not bad, repr((w, bad)))


for st in STATES:
    for unit in ("indoor", "flow"):
        for tr, opts in (("modbus", MODBUS), ("tuya", TUYA)):
            c, w = state_pass(st, unit, tr=opts)
            judge(f"{unit}/{tr}", st, unit, c, w)
    # every write refused by the device: nothing is recorded as made
    c = build(st, "flow")
    async def refuse(*a, **k):
        raise RuntimeError("refused")
    if st == "restart":
        run(c, at(2, 1)); e = c.entry
        c = build(st, "flow", eid=e.entry_id); c.entry = e; e.runtime_data = c
        c._refused = True
    kept = c.hass.services.async_call
    c.hass.services.async_call = refuse
    if st == "restart":
        c.hass.states.get("select.mode").state = "Off"
        PA.state_for(c)
    run(c, when(st))
    before = dict(PA.state_for(c).written) if st != "restart" else {}
    c.hass.services.async_call = kept
    R.check(f"refused {st}", not before, repr(sorted(before)))
    # the store: unreadable, newer, armed on another entity, armed unusable; a save that fails
    probe = build(st, "flow")
    run(probe, at(1))
    keys = {t: f"heatpump_optimizer_{{}}_{t}" for t in ("pump_duty", "off_restore")}
    real_load, real_save = storage.Store.async_load, storage.Store.async_save
    for case in ("unread", "newer", "armed-other", "armed-bad", "save-fails"):
        eid = f"d16s1_{case}_{st}"
        c = build(st, "flow", eid=eid)
        duty_key, off_key = keys["pump_duty"].format(eid), keys["off_restore"].format(eid)
        if case == "newer":
            storage._DISK[duty_key] = json.dumps({"written": {}}); storage._VERSIONS[duty_key] = 99
        elif case == "armed-other":
            c.hass.states.set("number.old", FakeState("33", attributes={"min": 20, "max": 60, "step": 1}, unit="°C"))
            storage._DISK[off_key] = json.dumps({"armed": {"pump_arbiter_space": {"entity_id": "number.old", "value": 41.0}}}); storage._VERSIONS[off_key] = 1
        elif case == "armed-bad":
            storage._DISK[off_key] = json.dumps({"armed": {"pump_arbiter_space": {"entity_id": 5, "value": "x"}}}); storage._VERSIONS[off_key] = 1
        async def load(self, _k=duty_key):
            if self._key == _k:
                raise OSError("disk")
            return await real_load(self)
        async def save(self, data):
            raise OSError("full")
        if case == "unread":
            storage.Store.async_load = load
        if case == "save-fails":
            storage.Store.async_save = save
        try:
            if st == "restart":
                if not case.startswith("armed"):  # an armed record is read once per entry: left to the second coordinator
                    run(c, at(2, 1))
                e, old = c.entry, c.hass.states.get("number.old")
                c = build(st, "flow", eid=eid); c.entry = e; e.runtime_data = c
                if old is not None:
                    c.hass.states.set("number.old", old)
                if case == "newer":
                    storage._DISK[duty_key] = json.dumps({"written": {}}); storage._VERSIONS[duty_key] = 99
            w = run(c, when(st))
        finally:
            storage.Store.async_load, storage.Store.async_save = real_load, real_save
        judge(f"store-{case}", st, "flow", c, [x for x in w if x[0] != "number.old"])
sys.exit(R.summary() if hasattr(R, "summary") else 0)
