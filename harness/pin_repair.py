"""pin_repair.py: the feedback case of the c33 pin with a plan under the pump's maximum (3.5 kW, not 5.0), so that the loop runs. Prints what it writes. Run from a checkout."""
import sys; sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import guard_pins as g, inspect
from heatpump_optimizer import pump_arbiter as pa
s = inspect.getsource(g._r12_safety_s0_pins); ran = []
real = pa._feedback_on
def seen(*a, **k): r = real(*a, **k); ran.append(r); return r
pa._feedback_on = seen
for kw in ("5.0, 5.0", "3.5, 3.5"):
    t = s.replace("power_schedule=[5.0, 5.0], dhw", f"power_schedule=[{kw}], dhw").replace("    c33_ok = (", "    print('writes', c33_fb_52); ran_.append(1)\n    c33_ok = (", 1)
    ns = dict(vars(g)); ns["ran_"] = []; ran.clear(); exec(t, ns)
    try: r = ns["_r12_safety_s0_pins"]()
    except Exception as e: r = repr(e)
    print(f"plan {kw}: loop on in any case: {any(ran)};", [k[:16] + ('' if v else ' RED') for k, v in r.items()][:1] if isinstance(r, dict) else r)
