import sys, json
SP=sys.argv[1]; f=sys.argv[2]; ctx=int(sys.argv[3]) if len(sys.argv)>3 else 6
U=json.load(open(SP+'/tmp-c7/units.json'))
src=open(SP+'/wt/'+f).read().split('\n')
items=sorted([(v[1],k,v) for k,v in U.items() if v[0]==f])
for line,k,(ff,l,kind,t) in items:
    n=t.count('\n')+1
    print(f'===== {k} L{l} {kind}')
    if kind=='docstring':
        print(t)
        # show def line before
        print('  ^def:', src[l-2].strip() if l>=2 else '')
        end=l+n
    else:
        print(t)
        end=l-1+n
    for i in range(end, min(end+ctx, len(src))):
        print(f'   {i+1}: {src[i]}')
