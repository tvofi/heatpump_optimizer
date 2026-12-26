import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/tools/audit")
from archscore.metrics import literal_clones as l
print(sys.argv[1], [(t, l.measure(Path(t))["value"]) for t in ("p0", "p58", "p73", "p58x", "tmain", "td2")], flush=True)
