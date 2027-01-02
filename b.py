import os, sys, json; sys.path.insert(0, os.path.dirname(__file__))
from own import *
print("TREE", os.path.basename(os.getcwd()))
D = ["partial", "dhw-only", "partial", "dhw-only", "dhw-only", "partial"]
def restart(at):
    def hook(r, m, when):
        if when == "before" and m == at:
            old = r.coord; c = Coord(r.hass, r.entry); r.entry.runtime_data = r.coord = c
            c._mode = "auto"; c._optimization_result, c._last_optimization = old._optimization_result, old._last_optimization
            r.learn(c)
    return hook
print("-- restarts (commanded and last-due lost)")
for at in (16, 19, 22, 31, 47): measure(f"takes, restart at {at}", D, hook=restart(at), every=5)
for at in (16, 31): measure(f"own duty 15-40 DHW, restart at {at}", ["partial", "chg", "low", "low", "low", "low"], how="ignores", own={15: "DHW", 40: "Heating", 50: "DHW"}, hook=restart(at), every=5)
def limit(at, hi):
    def hook(r, m, when):
        if when == "before" and m == at:
            s = r.hass.states.get(FREQ); r.hass.states.set(FREQ, FakeState(s.state, last_updated=s.last_updated, attributes={"min": 20, "max": hi, "step": 1}))
    return hook
print("-- the number's maximum lowered to 50 at minute 35: highest value written after")
for nm, k in (("takes", {}), ("own charge 60", dict(how="ignores", own={15: "DHW", 30: "Heating", 60: "DHW"}))):
    r, w, _ = measure(nm, ["partial", "chg", "partial", "chg", "low", "low"], hook=limit(35, 50), **k); print("   after 35:", [x for x in w if x[0] >= 35])
print("-- cooling and no hot water: writes")
r, w, _ = measure("a person's Cool from 20", D, how="ignores", own={20: "Cool"}); print("   ", w)
r, w, _ = measure("a person's Cool from 20 to 50", D, how="ignores", own={20: "Cool", 50: "Heating"}); print("   ", w)
H1 = ["partial", "full", "low", "idle", "partial", "full"]
for nm, k in (("no hot water, heating-only select", dict(opts=["Heating", "Off"], x={"dhw_temp_entity": None, "dhw_setpoint_entity": None, "dhw_enabled": False})),
              ("no mode entity", dict(x={"heat_pump_mode_entity": None}, _p=D)), ("combined mode only", dict(opts=["Off", "Heat + DHW"], _p=D)), ("duty observe", dict(x={"pump_duty_mode": "observe"}, _p=D)), ("duty off", dict(x={"pump_duty_mode": "off"}, _p=D)),
              ("frequency observe", dict(x={"freq_control_mode": "observe"}, _p=D)), ("no frequency entity", dict(x={"compressor_freq_entity": None}, _p=D)), ("takes at once", dict(_p=D)), ("ignores", dict(how="ignores", _p=D)), ("raises", dict(how="raises", _p=D)), ("late 3", dict(how="late", late=3, _p=D))):
    import hashlib
    r, w, n = measure(nm, k.pop("_p", H1), **k)
    calls = [(int((t - r.t0).total_seconds() // 60), e, str(v)) for t, e, v, _ in r.sent]
    h = lambda x: hashlib.sha1(json.dumps(x).encode()).hexdigest()[:10]
    print(f"   KEY {nm}: all {h(calls)} sorted-in-minute {h(sorted(calls))} non-freq {h(sorted(n))} freq {w}")
