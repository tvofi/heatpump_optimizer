"""rst.py <tree> <minute> <meter ...>: starts per cell with a new arbiter state at <minute> (trim, stop gap, pace lost), 'none' for no restart."""
import os
import sys

root, at, meters = sys.argv[1], sys.argv[2], sys.argv[3:]
os.chdir(root)
sys.path[:0] = [root, root + "/tests/hastub", root + "/tests", root + "/dev/audit/harnesses"]
import m4_rate as r  # noqa: E402
pa = r.arms.pa

S = {}
orig = pa._feedback


def fb(held, inp, now, base, on):
    S.setdefault("t0", now)
    if at != "none" and not S.get("done") and (now - S["t0"]).total_seconds() >= 60 * int(at):
        S["done"] = True
        new = type(held)()
        for k in ("feedback", "stop_gap_k", "sampled_gap_k", "trim_k", "meter"):
            if hasattr(new, k):
                setattr(held, k, getattr(new, k))
    out = orig(held, inp, now, base, on)
    rule = type(held.feedback).__name__[:4]
    if rule != S.get("rule"):
        S["rule"] = rule
        S.setdefault("at", []).append((round((now - S["t0"]).total_seconds() / 60), "->" + rule))
    return out


pa._feedback = fb
sub = r.arms.Pump._sub


def seen(self, dt):
    was = self.starts
    sub(self, dt)
    if self.starts > was:
        S.setdefault("at", []).append((round(self.t), S.get("rule")))


r.arms.Pump._sub = seen
for meter in meters:
    for unit in r.UNITS:
        row = []
        for c in r.arms.CELLS:
            S.clear()
            if c[1] < 1:
                r.run(unit, meter, c)
                row.append(S.get("at"))
        print(at, meter, unit, *row, flush=True)
