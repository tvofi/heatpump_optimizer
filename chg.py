"""chg.py <tree> <m4|small>: a restart at minutes of a run, the meter's pace unknown until two gaps against taken as fast; starts."""
import itertools
import os
import sys

root, what = sys.argv[1:3]
os.chdir(root)
sys.path[:0] = [root, root + "/tests/hastub", root + "/tests", root + "/dev/audit/harnesses"]
import m4_rate as r  # noqa: E402
import plants  # noqa: E402
from custom_components.heatpump_optimizer import arbiter_record as ar  # noqa: E402
from custom_components.heatpump_optimizer import pump_arbiter as pa  # noqa: E402

S = {"at": None, "late": True, "t0": None}
orig = pa._feedback


def fb(held, inp, now, base, on):
    if S["at"] is not None:
        S["t0"] = S["t0"] or now
        if (now - S["t0"]).total_seconds() >= 60 * S["at"]:
            held.meter, held.feedback, held.stop_gap_k, held.sampled_gap_k, held.trim_k = ar.MeterRate(), None, None, None, 0.0
            held.meter.late, S["at"] = S["late"], None
            power = inp.measured_power_kw
            S["ran"] = power is not None and power > 0.2
    return orig(held, inp, now, base, on)


pa._feedback = fb
tally = {}


def cmp(name, f, ats):
    for at in ats:
        got = []
        for late in (True, False):
            S.update(at=at, late=late, t0=None, ran=None)
            got.append(f())
        t = tally.setdefault((name[0], "running" if S["ran"] else "off"), [0, 0, 0])
        t[0] += 1
        if got[0][0] != got[1][0]:
            t[1 if got[0][0] > got[1][0] else 2] += 1
            print("differs", name, at, "ran" if S["ran"] else "off", "waits", got[0], "at once", got[1], flush=True)


if what == "m4":
    for unit in r.UNITS:
        for c in r.arms.CELLS:
            def f(unit=unit, c=c):
                k, s = r.run(unit, "each1", c)
                return s, round(k, 2)
            cmp((unit, c), f, range(26, 60, 4))
        print({k: v for k, v in tally.items()}, flush=True)
else:
    for unit, lvl, sh in itertools.product(("flow", "return"), (0.53, 0.583, 1.0), (0.5, 1.0, 2.0)):
        def f(unit=unit, lvl=lvl, sh=sh):
            x = plants._fb_sim(unit=unit, stop_hyst=sh, plan_kw=lvl)
            return x["starts"], round(sum(t[2] for t in x["trace"]), 1)
        cmp((unit, lvl, sh), f, range(0, 60, 5))
print("(runs, more starts, fewer starts):", tally)
