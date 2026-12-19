# A page's "CI runs it in <wf>.yml's <job> job" / "`<wf> / <job>` runs" claim: does that job's block invoke the tool?
import re,sys
page,tool=sys.argv[1],sys.argv[2]
d=' '.join(open(page).read().split())
m=re.search(r"`(\w[\w-]*)\.yml`'s `([\w-]+)` job",d) or re.search(r"`(\w[\w-]*) / ([\w-]+)`",d)
wf,job=m.group(1),m.group(2)
lines=open(f'.github/workflows/{wf}.yml').read().split('\n')
i=next(n for n,l in enumerate(lines) if l==f'  {job}:')
j=next((n for n in range(i+1,len(lines)) if re.match(r'^  [a-z][\w-]*:$',lines[n])),len(lines))
hit=any(tool in l for l in lines[i:j] if not l.strip().startswith('#'))
print(f"CLAIM={wf}.yml:{job} RUNS_TOOL={int(hit)} MISMATCH={int(not hit)}")
