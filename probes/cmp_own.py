import json,sys
import numpy as np
r=lambda p:{x['case']:x for x in map(json.loads,open(p))}
a,b=r(sys.argv[1]),r(sys.argv[2]); k=sorted(set(a)&set(b))
d={i:b[i]['err']-a[i]['err'] for i in k}
print(len(k),'mean %.3f %.3f'%(np.mean([a[i]['err'] for i in k]),np.mean([b[i]['err'] for i in k])),'worse>.02',sum(v>.02 for v in d.values()),'better',sum(v<-.02 for v in d.values()),'held all 50 days',sum(b[i].get('held_days',0)>=50 for i in k))
for i in k:
    if d[i]>.02 or b[i].get('held_days',0)>=50: x=b[i]; print(i,{q:x[q] for q in('true','own','hot_asks','a_day','hot_day','sd','summer','restart') if q in x},'err',a[i]['err'],x['err'],'end',a[i]['end'],x['end'],'held',x.get('held_days'))
