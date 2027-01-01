import sys
from pathlib import Path
P=Path('$PINS/u2'); sys.path.insert(0,str(P/'new/tools/audit'))
from archscore.metrics import footprint, common
OLD=sys.argv[1]=='old'
for name in sys.argv[2:]:
    for nm,ind in ((True,False),(False,False),(True,True)):
        common.reset_caches(); common.load.cache_clear(); common.NAMED_METHODS=nm
        pkg=common.load(str(P/name)); 
        r=footprint.measure(P/name)
        print(name,'named' if nm else 'unnamed',r['coord_footprint'],len(r['charged']))
