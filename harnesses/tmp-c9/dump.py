import sys, json
sys.path.insert(0,'wt/tools/audit')
import text_ledger as tl
from pathlib import Path
p='tests/entities.py'
text=Path('wt/'+p).read_text()
us=tl.units_of(p,text,'D5')
mine=[l.split('\t')[0] for l in open('chunks/c9_units.tsv')]
d={u[0]:u for u in us}
out=[d[i] for i in mine]
print(len(out), sum(1 for i in mine if i not in d), us.index(d[mine[0]]))
json.dump(out,open('tmp-c9/units.json','w'))
