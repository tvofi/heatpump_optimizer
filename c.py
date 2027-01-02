"""Production caps: the plan's hot water at each step is the lesser of 4 kW and the cap the production code gives; the pump charges by itself in the capped steps."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
from heatpump_optimizer import quiet_windows, solve_record
import numpy as np
print("TREE", os.path.basename(os.getcwd()))
def run(name, x, base):
    r0 = H(["partial"] * 2, x=x); c = r0.coord; n = 16
    fc = solve_record.fuse_caps(c._ctx._config if hasattr(c, "_ctx") else c._config, np.array(base))
    q = quiet_windows.compose_with_silent(fc, c._ctx._config, c.hass.states.get, T0, n, 0.25, 4.0, optimizer_active=True, cap_reasons=None, reader=None)
    caps = [4.0] * n if q.caps is None else [min(4.0, float(v)) for v in q.caps]
    print(name, "caps kW", [round(v, 2) for v in caps])
    names = []
    for i, cap in enumerate(caps):  # a hot-water step at the cap at 15 min, heating at 1 kW else
        k = f"{name}{i}"; KW[k] = (0.0, min(4.0, cap)) if i == 1 else (min(1.5, cap), 0.0); names.append(k)
    for lbl, own in (("own charge 120 to 210", {15: "DHW", 30: "Heating", 120: "DHW", 210: "Heating"}), ("none", {15: "DHW", 30: "Heating"})):
        r, w, _ = measure(f"{name}: {lbl}", names, how="ignores", own=own, x=x)
        hz = [float(s[FREQ]) for _, s in r.log]
        bad = [m for m in range(len(hz)) if m >= 6 and hz[m] / 20.0 > caps[m // 15] + 0.05]
        print(f"   minutes the held frequency draws more than the cap: {len(bad)} {bad[:1]}..{bad[-1:]}; highest {max([hz[m] / 20 for m in bad], default=0):.1f} kW; freq writes {w}")
import homeassistant.util.dt as d
run("silent", {"silent_mode_windows": "13:30-16:00", "silent_mode_power_fraction": 0.5}, [0.5] * 16)
run("fuse", {"main_fuse_amperes": 16, "main_fuse_phases": 1, "fuse_guard_enabled": True}, [0.5] * 6 + [1.9] * 10)
