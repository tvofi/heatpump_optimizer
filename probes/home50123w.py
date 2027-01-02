"""Random home 50123's own settings under thirty other walks of chance: how often is this head worse than main? args: first seed, one past the last, output"""
import json, sys
LO, HI, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
sys.argv = ["random_homes.py", "0", "0", "/dev/null", "real"]
import random_homes as rh  # noqa: E402
from real_house import RealHouse  # noqa: E402
home = rh.draw_case(50123); home["seasons"] = [("winter", 60)]
rh.draw_case = lambda case: dict(home)
with open(OUT, "w", encoding="utf-8") as out:
    for seed in range(LO, HI):
        out.write(json.dumps(rh.run(seed, RealHouse)) + "\n"); out.flush()
