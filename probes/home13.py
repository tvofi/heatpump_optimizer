"""own_homes.py's home 13 under other walks of chance. args: first seed, one past the last, output"""
import json, sys
import numpy as np
LO, HI, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
sys.argv = ["own_homes.py", "0", "0", "/dev/null"]
import own_homes as o  # noqa: E402
real = np.random.default_rng
class Np:  # the settings of home 13, whatever the seed
    def __getattr__(self, k): return getattr(np, k)
    class random:
        @staticmethod
        def default_rng(seed): return real(600013 if seed >= 600000 else seed)
o.np = Np()
with open(OUT, "w") as out:
    for s in range(LO, HI): out.write(json.dumps(o.run(s)) + "\n")
