"""race.py: a minimum leg that ends between the two questions one frequency command asks (``barred`` inside ``served_kw``, and again for
what it owes). The clock moves one millisecond at each reading; the tick's phase in the minute is scanned around the leg's end."""
import collections, os, sys, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
from rig import *  # noqa
REAL_NOW, REAL_UTC, N = dt_util.now, dt_util.utcnow, [0]


def step():
    N[0] += 1
    return timedelta(milliseconds=N[0])


dt_util.now = lambda *a: REAL_NOW(*a) + step()
dt_util.utcnow = lambda: REAL_UTC() + step()
GAPS, ASKED = [], []
real = arb.barred


def barred(c, split):
    ASKED.append((time.perf_counter(), None)); out = real(c, split); ASKED[-1] = (ASKED[-1][0], out)
    return out


arb.barred = barred


class R(Rig):
    first, end, shift = True, 18, 0.0

    async def minute(self, m):
        N[0] = 0
        self.offset = self.shift if m == self.end else 0
        held = arb.state_for(self.coord)
        if self.first and held.wiring is not None:
            self.now = self.t0 + m * MIN + timedelta(seconds=self.offset)
            dt_util.freeze(self.now)
            ASKED.clear()
            await arb.supply_tick(held, held.wiring)
            if m == self.end and len(ASKED) >= 2:
                GAPS.append((ASKED[1][0] - ASKED[0][0], ASKED[0][1], ASKED[1][1]))
        await super().minute(m)


def one(ms, first):
    r = R(["partial"] * 4, unit="flow", tank=40, phase=8, cycle_every=60, extra={"compressor_freq_entity": FREQ, "freq_control_mode": "control"})
    r.first, r.shift = first, ms / 1000.0
    for hz in range(20, 101, 2):
        for _ in range(40):
            r.coord._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    r.run(45, after=lambda rig, m, when: rig.set_plan(plan(["dhw-only"] + ["partial"] * 3, T0)) if when == "before" and m == 8 else None)
    return next((int((t - T0).total_seconds() // 60 + (1 if (t - T0).total_seconds() % 60 > 59 else 0)) for t, e, v, _ in r.sent if e == FREQ and t >= T0 + 14 * MIN), None)


for first in (True, False):
    got = {ms: one(ms, first) for ms in range(-60, 61, 2)}
    print("the step tick", "ahead of" if first else "behind", "the arbiter's pass: minute of the step's write ->", "phases (ms from the minute) :", {k: [ms for ms, v in got.items() if v == k] for k in sorted(set(got.values()), key=str)})
same = [g for g, a, b in GAPS if a and b]
print(f"pairs of questions both answered yes: {len(same)}; time between the two: median {sorted(same)[len(same) // 2] * 1e3:.3f} ms" if same else "no pair")
print("pairs answered yes then no:", sum(1 for _, a, b in GAPS if a and not b))
