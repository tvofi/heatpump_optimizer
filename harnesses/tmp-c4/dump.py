import json, sys
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
U=json.load(open(SP+'/tmp-c4/full.json'))
f=sys.argv[1]; ctx=int(sys.argv[2]) if len(sys.argv)>2 else 4
src=open(SP+'/wt/'+f).read().split('\n')
for uid,(ff,line,kind,t) in U.items():
    if ff!=f: continue
    n=t.count('\n')+1
    if kind=='docstring': n=t.count('\n')+1
    print('=== %s L%d %s'%(uid.split('#')[1],line,kind))
    print(t if kind=='comment' else '"""'+t+'"""')
    end=line-1+n+(0 if kind=='comment' else 0)
    for i in range(end, min(end+ctx,len(src))): print('   |%d %s'%(i+1,src[i]))
