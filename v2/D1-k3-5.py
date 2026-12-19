"""V2 (lens 2) for D1-k3-5: loud (>=WARNING) records per failed attempt, over N=96
attempts (one day at 15 min), per real production write seam, contrasted with the
log_held-latched sibling heat_curve._send under the same raising service.
Metric: loud_per_attempt = (records >= WARNING on the heatpump_optimizer logger tree
emitted during the seam's N attempts) / N.  Latched seam expectation: 1/N.
Own minimal hass (no FakeHass), own capture; no finder code reused.
"""
import asyncio, logging, os, sys, tempfile
from types import SimpleNamespace
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2k35_"))
from heatpump_optimizer import heat_curve, pump_mode, pump_arbiter, disinfection  # noqa

N = 96
LOGROOT = logging.getLogger("heatpump_optimizer")

class Cap(logging.Handler):
    def __init__(s): super().__init__(logging.DEBUG); s.r = []
    def emit(s, rec): s.r.append(rec)

class St:
    def __init__(s, state, attrs=None): s.state = state; s.attributes = attrs or {}

class Hass:
    def __init__(s, fail):
        s.fail = fail; s.calls = 0; s.data = {}
        s.states = SimpleNamespace(get=lambda e: St("heat", {"options": ["Heat", "Cool", "Auto"]}) if e.startswith("select") else St("off"))
        hass = s
        class Svc:
            async def async_call(self, *a, **k):
                hass.calls += 1
                if hass.fail: raise RuntimeError("refused by device")
        s.services = Svc()

def loud(cap): return sum(1 for r in cap.r if r.levelno >= logging.WARNING)

async def seam(name, make):
    cap = Cap(); LOGROOT.addHandler(cap); LOGROOT.setLevel(logging.DEBUG)
    hass = Hass(True)
    for _ in range(N): await make(hass)
    LOGROOT.removeHandler(cap)
    print(f"RESULT {name}: attempts={hass.calls} loud={loud(cap)} loud_per_attempt={loud(cap)/N:.3f}")

async def main():
    class Entry: pass
    entry = Entry(); entry.entry_id = "e1"; entry.runtime_data = None
    await seam("ecl110_topics(2 arms)", lambda h: heat_curve.publish_ecl110_topics(h, "a/set", "a/cmd", 0, False, 3, {}))
    opt = pump_mode.option_for(St("x", {"options": ["Heat", "Cool", "Auto"]}), "heat")
    print("INFO write_mode option for 'heat':", opt)
    key = "heat" if opt else None
    if key is None:
        from heatpump_optimizer.pump_mode import resolve
        for o in ["Heat", "Cool", "Auto"]:
            if resolve(o): key = resolve(o); break
    await seam(f"write_mode({key})", lambda h: pump_mode.write_mode(h, "select.pump_mode", key))
    await seam("switch_supply(on)", lambda h: pump_arbiter.switch_supply(h, entry, None, "switch.pump", True, "v2"))
    await seam("SIBLING heat_curve._send (log_held)", lambda h: heat_curve._send(h, entry, "number.curve", 1.0))
    # Disinfection: one owned switch reading on, release() each cycle.
    for arm in ("raise", "noreadback", "lands"):
        cap = Cap(); LOGROOT.addHandler(cap)
        state = {"v": "on"}; calls = [0]
        async def svc(domain, service, data, blocking=True):
            calls[0] += 1
            if arm == "raise": raise RuntimeError("timeout")
            if arm == "lands": state["v"] = "off"
        sw = disinfection.DisinfectionSwitch({}, svc, lambda e: state["v"])
        sw.owned = ["switch.disinfect"]
        from datetime import datetime, timezone
        for _ in range(N):
            sw._readings = {"switch.disinfect": (state["v"] == "on", None)}
            await sw.release(datetime.now(timezone.utc))
        LOGROOT.removeHandler(cap)
        print(f"RESULT disinfection_release[{arm}]: attempts={calls[0]} loud={loud(cap)} still_owned={len(sw.owned)}")

asyncio.run(main())
