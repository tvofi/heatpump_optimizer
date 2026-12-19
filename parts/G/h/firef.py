"""fi strings naming an entity as 'X -anturi/-kytkin/-painike/-valitsin/-numero':
X must be the fi name of some entity of that platform. Prints RESULT unresolved=N."""
import sys,re,json
sys.path.insert(0,'/tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partG/h')
from flat import *
fn=sys.argv[1] if len(sys.argv)>1 else 'translations/fi.json'
f=load(fn)
names={}
for k,v in f.items():
    m=re.match(r'/entity/([a-z_]+)/[^/]+/name$',k)
    if m: names.setdefault(m.group(1),set()).add(v.lower())
allnames=set().union(*names.values())
# also option/setting labels
labels={v.lower() for k,v in f.items() if isinstance(v,str) and ('/data/' in k or k.endswith('/title') or '/options/' in k)}
suf={'anturi':'sensor','kytkin':'switch','painike':'button','valitsin':'select','numero':'number','binäärianturi':'binary_sensor'}
bad=[];n=0
for k,v in f.items():
    if not isinstance(v,str): continue
    for m in re.finditer(r'((?:[A-ZÅÄÖ][\w\-–+/()%]*)(?: [\w\-–+/()%:]+){0,7}?) -(anturi|kytkin|painike|valitsin|binäärianturi)\w*',v):
        x=m.group(1); n+=1
        # try trailing suffixes of the phrase
        words=x.split(' ')
        ok=any(' '.join(words[i:]).lower() in allnames|labels for i in range(len(words)))
        if not ok: bad.append((k,x,m.group(2)))
for b in bad: print(*b,sep=' | ')
print(f'RESULT refs={n} unresolved={len(bad)}')
