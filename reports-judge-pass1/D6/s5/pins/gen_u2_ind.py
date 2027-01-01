import sys
from pathlib import Path
P=Path('$PINS/u2'); sys.path.insert(0,str(P/sys.argv[1]/'tools/audit'))
from archscore.metrics import footprint, common
def run(named,indirect):
    common.reset_caches(); common.load.cache_clear(); common.NAMED_METHODS=named
    pkg=common.load(str(P/'t29')); eng=common.engine(pkg,indirect=indirect)
    n,ch=footprint.coord_footprint(pkg,eng); return n,set(ch)
for nm in (True,False):
    a,b=run(nm,False),run(nm,True)
    print(sys.argv[1],'named' if nm else 'unnamed',a[0],b[0],'added',len(b[1]-a[1]),'dropped',len(a[1]-b[1]),sorted(x.split(':')[0] for x in b[1]-a[1]))
