"""drop.py <tree> <minute> <length ...>: one-minute meter, the return sensor unavailable from <minute> for <length> minutes; minutes of the starts after it."""
import os, sys
root, at, lengths = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3:]]
os.chdir(root)
sys.path[:0] = [root, root + "/tests/hastub", root + "/tests", root + "/dev/audit/harnesses"]
import m4_rate as r
arms, m4 = r.arms, r.m4
S = {}
was_minute, was_inputs, was_sub = arms.Pump.minute, m4.Coord.arbiter_inputs, arms.Pump._sub

def minute(self, m):
    S["m"] = m
    was_minute(self, m)

def inputs(self):
    if at <= S["m"] < at + S["n"]:
        self.hass.states.get(m4.RET).state = "unavailable"
        S["hit"] = S.get("hit", 0) + 1
    return was_inputs(self)

def sub(self, dt):
    n = self.starts
    was_sub(self, dt)
    if self.starts > n and S["m"] > at:
        S["starts"].append(S["m"])

arms.Pump.minute, m4.Coord.arbiter_inputs, arms.Pump._sub = minute, inputs, sub
for n in lengths:
    for unit in ("ret_warm", "ret_cold"):
        row = []
        for c in arms.CELLS:
            if c[1] < 1:
                S.update(n=n, starts=[], m=0, hit=0)
                r.run(unit, "each1", c)
                row.append((len(S["starts"]), *S["starts"]))
        print(at, n, unit, "hit", S["hit"], *row, flush=True)
