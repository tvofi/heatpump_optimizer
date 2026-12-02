import sys; sys.path[:0]=["tests","tests/hastub"]
import guard_pins as g
from types import SimpleNamespace
class Raising:
    def __init__(s, inner): s.inner, s.falsy = inner, 0
    def get(s, eid):
        if not eid: s.falsy += 1; raise AttributeError("falsy id")
        return s.inner.get(eid)
    def __getattr__(s, n): return getattr(s.inner, n)
for pe in (None, ""):
    cfg = {"pv_enabled": True, "pv_peak_kw": 6.0}
    if pe is not None: cfg["pv_production_entity"] = pe
    c = g._inp_coord({}, **cfg)
    c.hass.states = Raising(c.hass.states)
    try:
        s, summ = c._pv_forecast(g._INP_SOLAR, len(g._INP_SOLAR)); r = (round(float(sum(s)),4), "measured_production_kw" in summ)
    except Exception as e: r = repr(e)
    print("production_entity=%r ->" % pe, r, "falsy_lookups=", c.hass.states.falsy)
