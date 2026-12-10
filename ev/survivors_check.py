import json,subprocess,sys
def load(ref): return json.loads(subprocess.check_output(['git','show',f'{ref}:tests/mutation_survivors.json']))
head,br,main,base=[load(r) for r in sys.argv[1:5]]
H,B,M,O=map(set,(head,br,main,base))
print('counts head/branch/main/base',len(H),len(B),len(M),len(O))
removed_by_main=O-M; added_by_main=M-O; added_by_branch=B-O; removed_by_branch=O-B
print('main removed',len(removed_by_main),'main added',len(added_by_main),'branch added',len(added_by_branch),'branch removed',len(removed_by_branch))
expect=(O-removed_by_main-removed_by_branch)|added_by_main|added_by_branch
print('head keys == expected 3-way set:',H==expect, 'missing',sorted(expect-H)[:5],'extra',sorted(H-expect)[:5])
import collections
print('main removals by file', collections.Counter(k.split(':')[0].rsplit('/',1)[-1] for k in removed_by_main))
bad=0
for k in H:
    h=head[k]
    if k in B and k in M:
        # expect: branch value, except fields main changed vs base take main's
        exp=dict(B[k] if False else br[k])
        if k in base:
            for f in set(main[k])|set(base[k]):
                if main[k].get(f)!=base[k].get(f): exp[f]=main[k].get(f)
        if h!=exp: bad+=1; print('DIFF',k,h,exp) if bad<5 else None
    elif k in M:
        if h!=main[k]: bad+=1; print('DIFF main-only',k)
    elif k in B:
        if h!=br[k]: bad+=1; print('DIFF branch-only',k)
print('value mismatches',bad)
print('unowned at head',sum(1 for k in H if not head[k].get('owner')))
