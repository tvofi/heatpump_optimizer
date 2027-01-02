"""duties.py's home 143 (a pump that turns to the other duty by itself) under other walks of chance. args: first seed, one past the last, output"""
import sys, json
LO, HI, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
sys.argv = ["duties.py", "0", "0", "/dev/null"]
import numpy as np
import duties as d
real = np.random.default_rng
class Np:
    def __getattr__(self, k): return getattr(np, k)
    class random:
        @staticmethod
        def default_rng(s): return real(810143 if 810000 <= s < 820000 else s)
d.np = Np()
with open(OUT, "w") as f:
    for s in range(LO, HI): f.write(json.dumps(d.run(3 + 7 * s)) + "\n"); f.flush()
