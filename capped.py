"""The caps as the plan carries them (dhw_room_kw), and a pump that charges by itself in the first capped steps, right after a hard charge."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from own import *
from heatpump_optimizer import quiet_windows, solve_record
import numpy as np
print("TREE", os.path.basename(os.getcwd()))
def run(name, x, base):
    c = H(["partial"] * 2, x=x).coord; n = 12
    fc = solve_record.fuse_caps(c._ctx._config, np.array(base))
    q = quiet_windows.compose_with_silent(fc, c._ctx._config, c.hass.states.get, T0, n, 0.25, 4.0, optimizer_active=True, cap_reasons=None, reader=None)
    caps = [4.0] * n if q.caps is None else [min(4.0, float(v)) for v in q.caps]
    names = []
    for i, cap in enumerate(caps):  # the last step before the cap and, in the second cell, heating over 2 kW before a capped charge
        k = f"{name}f{i}"; KW[k] = (0.0, min(4.0, cap)) if i == 5 else (min(1.5, cap), 0.0); names.append(k)
    def room(r, m, when):
        if when == "before" and m == 0: r.coord._optimization_result.dhw_room_kw = list(caps)
    for lbl, own in (("charge again 95 to 140", {75: "DHW", 90: "Heating", 95: "DHW", 140: "Heating"}), ("stays in hot water from 75", {75: "DHW"})):
        r, w, _ = measure(f"{name}: {lbl}", names, how="ignores", own=own, x=x, hook=room)
        hz = [float(s[FREQ]) for _, s in r.log]
        bad = [m for m in range(len(hz)) if m >= 6 and hz[m] / 20.0 > caps[m // 15] + 0.05]
        print(f"   minutes above the cap {len(bad)}; freq writes {w}")
run("silent", {"silent_mode_windows": "13:30-16:00", "silent_mode_power_fraction": 0.5}, [0.5] * 12)
run("fuse", {"main_fuse_amperes": 16, "main_fuse_phases": 1, "fuse_guard_enabled": True}, [0.5] * 6 + [1.9] * 6)
