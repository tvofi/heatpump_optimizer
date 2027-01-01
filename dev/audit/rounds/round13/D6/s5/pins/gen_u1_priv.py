import sys,ast
from pathlib import Path
A=Path('$PINS/u1/code/9b111749ab/tools/audit/archscore'); sys.path.insert(0,str(A.parent))
from archscore.metrics import layering as L, common as C
root=sys.argv[1]
pkg=C.load(root); edges,ext,cr=L.graph(pkg)
m=L.measure(Path(root))
print('layer_violations',m['details']['violations'])
print('crossings',len(cr)); 
for c in sorted(cr): print(c)
