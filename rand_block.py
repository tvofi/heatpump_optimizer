"""rand_block.py <first seed> <count>: random plans heavy in shared steps, with a space or a hot-water block pressed and run out.

One JSON line per seed; ``forced`` is the block in force in each minute, as the boost state says it. Run in a tree that holds the finder's rig:
PYTHONPATH=tests/hastub python3 rand_block.py 0 150 > out.jsonl
"""
import json, os, random, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
import rand_leg as L
from rand_leg import *  # noqa: F401,F403
P = {}


class B(L.R):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.forced = P["forced"] = []

    async def minute(self, m):
        chan, at, n = P["block"]
        now = T0 + m * MIN
        if m == at:
            boost.held_for(self.coord).set(chan, True, now, block=True, duration=n * MIN)
            self.pressed = (*self.pressed, at)  # a press starts a cycle
        await super().minute(m)
        self.forced.append([c for c in ("dhw", "space") if boost.held_for(self.coord).block_in_force(c, self.now)])


L.R = B


def draw(seed):
    g = random.Random(70_000 + seed)
    states = ["both"] * 5 + ["partial"] * 2 + ["dhw-only"] * 2 + ["idle"]
    p = {"seed": seed, "before": g.choices(states, k=4), "at": g.randrange(1, 40), "every": g.choice([5, 10, 15, 30, 60]), "phase": g.randrange(0, 15),
         "moving": g.random() < 0.5, "tank": g.choice([40, 44]), "minutes": 58, "legs": None if g.random() < 0.5 else [g.choice([0, 5, 10, 15]), g.choice([0, 5, 10, 15])],
         "seen": g.choice([1, 4]) if g.random() < 0.2 else None, "cycle_duty": None, "sweep": None, "boost": None, "first": g.random() < 0.5}
    p["after"] = g.choices(states, k=4) if g.random() < 0.5 else p["before"]
    p["block"] = [g.choice(["dhw", "space"]), g.randrange(1, 35), g.randrange(4, 25)]
    return p


if __name__ == "__main__":
    for s in range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])):
        p = draw(s); P["block"] = p["block"]
        row = L.trial(p); row["forced"] = P["forced"]
        print(json.dumps(row), flush=True)
