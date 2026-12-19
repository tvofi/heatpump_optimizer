"""Print the raise site (3 lines before) of every options error/abort key in c_da_01, from the worktree root."""
import json,re,glob,sys
S=sys.argv[1]; d=json.load(open(S+'/tmp_c_da_01/checks.json'))
keys=sorted(set(r['path'].split('/')[2] for r in d.values() if re.match(r'options/(error|abort)/',r['path'])))
src={f:open(f).read().splitlines() for f in glob.glob('custom_components/heatpump_optimizer/*.py')}
for k in keys:
    hit=None
    for f,L in src.items():
        for i,l in enumerate(L):
            if re.search(r'["\']'+re.escape(k)+r'["\']',l) and not l.strip().startswith('#'):
                hit=(f.split('/')[-1],i+1,' | '.join(x.strip() for x in L[max(0,i-2):i+1])); break
        if hit: break
    print(f'{k}\t{hit[0]}:{hit[1]}\t{hit[2][:230]}' if hit else f'{k}\tNONE')
