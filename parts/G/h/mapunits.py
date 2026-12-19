import sys,json
sys.path.insert(0,'/tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partG/h')
from flat import *
s=load('strings.json'); f=load('translations/fi.json')
P='/tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partG/'
rows=[]; miss=0
for line in open(P+'units.txt'):
    uid,ln,kind,text=line.rstrip('\n').split('\t',3)
    keys=[k for k in f if isinstance(f[k],str) and text in f[k]]
    if not keys: miss+=1
    rows.append((uid,text,keys))
json.dump(rows,open(P+'h/unitmap.json','w'),ensure_ascii=False)
print('unmapped',miss,'multi',sum(1 for r in rows if len(r[2])>1))
