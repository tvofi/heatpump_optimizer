"""D16.M2, states restart / upgrade / unavailable / observe / off over `partial`.
Metric: violations of the brief's rows, counted. Key: delivered calls and entity values against the plan arrays.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/lifecycle.py [store.json written by the previous tag]
The store is made by the same script with --write-store FILE, run from an export of the previous tag (v12.0.0).
Expected: every violation count 0. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.pump_arbiter:apply on the real coordinator."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *  # noqa: F401,F403
from homeassistant.helpers import storage
c0, t0 = time.process_time(), time.thread_time()
EID = "d16s1_upgrade"
UNITS = ("indoor", "flow", "return")
if "--write-store" in sys.argv:
    out = {}
    for u in UNITS:
        c = coordinator("partial", unit=u, options=MODBUS, mode="Heat + DHW", entry_id=EID + u)
        w = run(c, at(1)); settle(c, w); w = run(c, at(2)); settle(c, w)
    json.dump({"disk": storage._DISK, "versions": {k: v for k, v in getattr(storage, "_VERSIONS", {}).items()}}, open(sys.argv[-1], "w"))
    raise SystemExit
res = {}


def put(name, bad):
    v, n = res.get(name, (0, 0))
    res[name] = (v + len(bad), n + 1)
    if bad:
        print("VIOLATION", name, bad)


for unit in UNITS:
    for opts, mode in ((TUYA, "Heating + DHW"), (MODBUS, "Heat + DHW")):
        for reset in (False, True):
            a = coordinator("partial", unit=unit, options=opts, mode=mode)
            w = run(a, at(2, 1)); settle(a, w)
            b = coordinator("partial", unit=unit, options=opts, mode=mode, entry_id=a.entry.entry_id)
            if not reset:
                settle(b, w)
            w2 = run(b, at(2, 5)); settle(b, w2)
            w2 = run(b, at(2, 7)); settle(b, w2)
            put("restart", grade(b, "partial", 2, w2, unit=unit))
        for gone in ("select.mode", "number.dhw", "number.water"):
            c = coordinator("partial", unit=unit, options=opts, mode=mode)
            was = c.hass.states.get(gone).state
            c.hass.states.get(gone).state = "unavailable"
            n = len(c.hass.services.calls)
            w = run(c, at(2, 1))
            slot = {"select.mode": "mode", "number.dhw": "dhw_setpoint", "number.water": "space_setpoint"}[gone]
            put("unavailable_recorded", ["sent"] * any(e == gone for e, _v in w) + ["recorded"] * (slot in pump_arbiter.state_for(c).written))
            settle(c, w); c.hass.states.get(gone).state = was
            w = run(c, at(2, 3)); settle(c, w)
            put("unavailable_back", grade(c, "partial", 2, w, unit=unit))
        c = coordinator("partial", unit=unit, options=opts, mode=mode, duty="observe")
        put("observe", [str(x) for x in run(c, at(2))])
        c = coordinator("partial", unit=unit, options=opts, mode=mode, duty="off")
        put("off", [str(x) for x in run(c, at(2))])
        c = coordinator("partial", unit=unit, options=opts, mode=mode)
        c._mode = "off"
        put("optimizer_off", [str(x) for x in run(c, at(2))])
files = [a for a in sys.argv[1:] if a.endswith(".json")]
if files:
    d = json.load(open(files[0]))
    storage._DISK.update(d["disk"])
    if hasattr(storage, "_VERSIONS"):
        storage._VERSIONS.update({k: tuple(v) if isinstance(v, list) else v for k, v in d["versions"].items()})
    for u in UNITS:
        for reset in (False, True):
            storage._DISK.update(d["disk"])
            c = coordinator("partial", unit=u, options=MODBUS, mode="Heat + DHW", entry_id=EID + u)
            if not reset:
                rec = next(json.loads(v) for k, v in d["disk"].items() if k.endswith(EID + u + "_pump_duty"))
                rec = rec.get("data", rec)
                for slot, ent in (("dhw_setpoint", "number.dhw"), ("space_setpoint", "number.water")):
                    c.hass.states.get(ent).state = str(rec["written"][slot][0])
            for m in (5, 7):
                w = run(c, at(2, m)); settle(c, w)
            put("upgrade", (["store-not-read"] if not pump_arbiter.state_for(c).loaded else []) + grade(c, "partial", 2, w, unit=u))
for k, (v, n) in res.items():
    print(f"RESULT violations_{k}={v} of {n} runs")
footer(c0, t0)
