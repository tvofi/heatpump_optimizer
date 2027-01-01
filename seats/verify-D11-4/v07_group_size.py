"""v07_group_size.py (D11-s3-07). METRIC: of the newest 100 first-parent merges touching custom_components/ or blueprints/, those over 400 lines under four
other readings of "production lines": raw (git numstat, whitespace counted), added only, code (Python added+deleted under custom_components/, no comment,
blank or translation/JSON/JS), per group (finder's count divided by the pull requests/groups the subject+body name; batch merges named).
RUN: python3 v07_group_size.py   NULL: limit 10**6 gives 0. Leave-one-out: the count without the largest merge; halves of the window."""
import statistics
from common import *
T=subprocess.run(['git','rev-parse','HEAD'],cwd=R,capture_output=True,text=True).stdout.strip(); g=lambda *a: subprocess.run(['git',*a],cwd=R,capture_output=True,text=True,errors='replace',check=True).stdout
P=['custom_components','blueprints']; rows=[]
for l in g('log','--first-parent','--merges','--format=%H%x09%P%x09%s',T).split('\n'):
    if not l: break
    m,ps,s=l.split('\t'); p=ps.split()[0]; ns=[x.split('\t') for x in g('diff','-M','--numstat',p,m,'--',*P).split('\n') if x]
    if not ns: continue
    num=lambda x:0 if x=='-' else int(x); raw=sum(num(a)+num(b) for a,b,_ in ns); add=sum(num(a) for a,_,_ in ns)
    w=sum(num(x.split('\t')[0])+num(x.split('\t')[1]) for x in g('diff','-M','-w','--numstat',p,m,'--',*P).split('\n') if x)
    code=sum(1 for x in g('diff','-M','-w','-U0',p,m,'--','custom_components/**/*.py','custom_components/*.py').split('\n') if x[:1] in '+-' and x[:3] not in('+++','---') and x[1:].strip() and not x[1:].strip().startswith('#'))
    body=g('log','-1','--format=%s%n%b',m); inner=int(g('rev-list','--count','--merges',f'{p}..{m}').strip())-1
    groups=len(set(re.findall(r'\bR\d+-[A-Z0-9][A-Z0-9-]+[A-Z0-9]\b',body+g('log','--format=%s',f'{p}..{m}')))); batch=bool(re.search(r'batch',body,re.I))
    rows.append((raw,add,w,code,max(1,groups),batch,m,s[:80]))
    if len(rows)==100: break
c=lambda f,L=400: sum(f(r)>L for r in rows)
for k,f in dict(raw=lambda r:r[0],added=lambda r:r[1],nowhitespace=lambda r:r[2],code=lambda r:r[3],per_group=lambda r:r[2]/r[4]).items(): print(f'RESULT over400_{k}={c(f)} of {len(rows)}')
nb=[r for r in rows if not r[5]]; one=[r for r in rows if r[4]==1 and not r[5]]
print('non-batch',sum(r[2]>400 for r in nb),'of',len(nb),'| exactly one group named, no batch',sum(r[2]>400 for r in one),'of',len(one))
print('halves',sum(r[2]>400 for r in rows[:50]),sum(r[2]>400 for r in rows[50:]),'| null',c(lambda r:r[2],10**6),'| median',statistics.median(r[2] for r in rows))
for r in sorted(rows,key=lambda r:-r[2])[:8]: print(r[:6],r[7])
tail()
