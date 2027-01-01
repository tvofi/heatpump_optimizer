import sys
from pathlib import Path
P=Path('$PINS/u2'); sys.path.insert(0,str(P/'new/tools/audit'))
from archscore.metrics import footprint, common
for t in sys.argv[1:]:
    common.reset_caches(); common.load.cache_clear()
    r=footprint.measure(P/t); print(t,r['coord_footprint'],len(r['charged']),flush=True)
