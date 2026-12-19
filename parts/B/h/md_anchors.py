"""Every relative link and #anchor in docs/configuration.md resolves (GitHub slug rules).
Run from worktree root: python3 <this>   RESULT links=N unresolved=M"""
import re,os,collections
def slugs(path):
    out=set(); cnt=collections.Counter(); fence=False
    for l in open(path,encoding='utf-8'):
        if l.startswith('```'): fence=not fence
        if fence: continue
        m=re.match(r'#{1,6} (.*)',l)
        if not m: continue
        t=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',m.group(1).strip()).lower()
        s=re.sub(r'[^\w\- ]','',t).replace(' ','-')
        n=cnt[s]; cnt[s]+=1
        out.add(s if n==0 else f'{s}-{n}')
    return out
src='docs/configuration.md'; text=open(src,encoding='utf-8').read()
links=re.findall(r'\]\(([^)\s]+)\)',text); bad=0;n=0
for L in links:
    if L.startswith('http'): continue
    n+=1; f,_,a=L.partition('#')
    tgt=os.path.normpath(os.path.join('docs',f)) if f else src
    if not os.path.exists(tgt): bad+=1; print('MISSING FILE',L); continue
    if a and tgt.endswith('.md') and a not in slugs(tgt): bad+=1; print('MISSING ANCHOR',L)
print(f'RESULT links={n} unresolved={bad}')
