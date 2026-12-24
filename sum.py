import json,sys,collections,numpy as np
g=collections.defaultdict(list)
for f in sys.argv[1:]:
    for r in json.load(open(f)): g[r['l'],r['arm']].append(r)
for k,v in sorted(g.items()):
    e=[r['e'] for r in v]; o=[r['v'] for r in v]; w=[100*(r['v']/r['theirs']-1) for r in v if 'theirs' in r]
    print('%-24s %-6s n=%d evals %5.0f max %5d | price mean %.4f min %.4f max %.4f'%(*k,len(v),np.mean(e),max(e),np.mean(o),min(o),max(o)), '| vs main plan %% mean %+.2f worst %+.2f over0.1: %d'%(np.mean(w),max(w),sum(x>.1 for x in w)) if w else '')
