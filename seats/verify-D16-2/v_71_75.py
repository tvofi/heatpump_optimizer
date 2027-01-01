"""V2 for D16-s2-71 and -75: the feedback loop on a water loop that warms and cools, with full cycles. Provisional on the plant, exact on a run.
Run from the seat worktree: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-2/v_71_75.py
Plant: dW/dt = (4 P - UA (W - 21)) / C, UA so that the booked 2.0 kW holds the starting water, C = 0.5 or 2.0 kWh/K; compressor: integrating
    speed loop 0.4 kW/K/min in 0.8..3.2 kW, starts at set-point >= W + h, stops at W >= set-point + h, h = 0.5 or 2 K.
-71 err_kw: mean |20-min mean draw - 2.0| over hours 2-4, by entity step x loop on/off x finder's lo=None, starting waters 33.0..33.9; starts.
-75 after an outage of the set-point entity of 15 min: offset_k at its end, and extra kWh of |draw - 2.0| over the next hour against the fault-free run."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
BOUND, NOTE = arb._bounded, arb._note_sent
def free(inp, slot, value, floor=-1e9, *, rounding="nearest", lo=None, hi=None):
    return BOUND(inp, slot, value, floor, rounding=rounding, lo=None if slot == "space_setpoint" and rounding == "nearest" and FREE[0] else lo, hi=hi)
FREE = [False]


def sim(step, fb, lo_free, w0, h, cap, unit="flow", down=None, minutes=240, skip=False):
    FREE[0] = lo_free
    arb._bounded = free if lo_free else BOUND
    if skip:
        def note(held, rec, out, base):
            if CW[0].val(SP) == "unavailable":
                rec.ask_k = 0.0
                return
            NOTE(held, rec, out, base)
        arb._note_sent = note
    else:
        arb._note_sent = NOTE
    w = World([(2.0, 0.0)] * (minutes // 15 + 2), unit=unit, step=step, water=w0, shyst=h, hyst=5.0, extra={"space_setpoint_power_feedback": fb, "dhw_enabled": False, "flow_heat_c": 55.0}, space0=round(w0))
    CW[0] = w
    if down:
        w.down = {SP: down}
    ua = 8.0 / (w0 - 21.0)
    z = {"W": w0, "P": 2.0, "on": True, "starts": 0}
    w.P, w.W, w.off = [], [], []
    def plant(w, m):
        if w.val(SP) != "unavailable":
            z["sp"] = float(w.val(SP))
        sp, on = z.get("sp", round(w0)), w.val(SW) == "on"
        e = 0.0
        if m:
            for _ in range(6):
                if z["on"] and (z["W"] >= sp + h or not on):
                    z["on"], z["P"] = False, 0.0
                elif not z["on"] and on and sp >= z["W"] + h:
                    z["on"], z["P"] = True, 0.8; z["starts"] += 1
                if z["on"]:
                    z["P"] = min(3.2, max(0.8, z["P"] + 0.4 * (sp - z["W"]) / 6))
                z["W"] += (4 * z["P"] - ua * (z["W"] - 21)) / cap / 360
                e += z["P"] / 6
        else:
            e = 2.0
        w.P.append(e); w.W.append(z["W"])
        w.sense(pow=z["P"] if z["on"] else 0.02, sup=z["W"] + (5 if unit == "return" else 0), ret=z["W"] - (5 if unit == "flow" else 0))
        w.off.append(arb.state_for(w.c).offset_k)
    w.plant = plant
    w.run(minutes)
    arb._bounded, arb._note_sent = BOUND, NOTE
    w.starts = z["starts"]
    return w
CW = [None]


def err(P):
    b = [sum(P[i:i + 20]) / 20 for i in range(0, len(P) - 19, 20)]
    return sum(abs(x - 2) for x in b) / len(b), sum(b) / len(b) - 2


part = sys.argv[1]
if part.startswith("71"):
    h, cap = {"71a": (0.5, 0.5), "71b": (2.0, 0.5), "71c": (0.5, 2.0), "71d": (2.0, 2.0)}[part]
    for unit in ("flow", "return"):
        for nm, step, fb, lf in (("loop_s0.1", .1, True, False), ("loop_s0.5", .5, True, False), ("loop_s1.0", 1.0, True, False), ("free_s1.0", 1.0, True, True), ("free_s0.5", .5, True, True), ("open_s1.0", 1.0, False, False)):
            r = [sim(step, fb, lf, 33.0 + k / 10, h, cap, unit) for k in range(0, 10, 2)]
            e = [err(x.P[60:]) for x in r]
            a = [x[0] for x in e]
            print(f"RESULT {part}_h{h}_C{cap}_{unit}_{nm}: abs_err={sum(a) / len(a):.3f} kW bias={sum(x[1] for x in e) / len(e):+.3f} drop_worst={(sum(a) - max(a)) / (len(a) - 1):.3f} starts={sum(x.starts for x in r)} endW={[round(x.W[-1], 1) for x in r]}", flush=True)
else:
    for step in (.1, .5):
        for h, cap in ((.5, .5), (2.0, 2.0)):
            acc = {}
            for at in (60, 67, 73, 80):
                base = sim(step, True, False, 33.3, h, cap, minutes=at + 75)
                for nm, skip in (("", False), ("_fix", True)):
                    w = sim(step, True, False, 33.3, h, cap, minutes=at + 75, down=(at, at + 15), skip=skip)
                    acc.setdefault("offset" + nm, []).append(w.off[at + 15]); acc.setdefault("base_offset" + nm, []).append(base.off[at + 15])
                    acc.setdefault("extra_kwh" + nm, []).append((sum(abs(p - 2) for p in w.P[at + 15:at + 75]) - sum(abs(p - 2) for p in base.P[at + 15:at + 75])) / 60)
            print(f"RESULT 75_s{step}_h{h}_C{cap} " + " ".join(f"{k}={[round(x, 3) for x in v]}" for k, v in acc.items()), flush=True)
tail()
