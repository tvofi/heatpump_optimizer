import subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
H=os.environ['HOME']; L='tools/audit/seat/roster_lib.py'; E='tools/audit/seat/roster_edit.py'; P='tools/audit/seat/plan_audit.py'
M=[('null',L,None,None),
('circle guard',L,'    if gid in seen:\n        return f"its moves come back to {gid}"\n',''),
('gone group',L,'    if gid not in groups:\n        return f"{gid} is not a group of this roster"\n','    if gid not in groups:\n        return None\n'),
('text match off',L,'        if text not in str(d):\n            continue\n',''),
('text match to equality (is containment pinned?)',L,'if text not in str(d):','if text != carry_text(str(d)):'),
('no holder settles',L,'    why = f"{gid} holds no carry with its text"','    why = None'),
('further move settles',L,'why = _unsettled(text, arg, groups, seen | {gid})\n        elif','why = None\n        elif'),
('blank dismissal',L,'elif kind and arg.strip() or not kind','elif kind or not kind'),
('pending needs no live group',L,'or not kind and carry_receivable(groups[gid])','or not kind'),
('pending never settles',L,' or not kind and carry_receivable(groups[gid])',''),
('mark kind',E,'if old and (old[0] != kind or old[1] == arg','if old and (old[1] == arg'),
('same destination',E,'if old and (old[0] != kind or old[1] == arg','if old and (old[0] != kind'),
('move-on arm',E,'or not (kind == "moved" or kind == "implemented" and','or not (kind == "implemented" and'),
('plan seen',P,'groups, {g["group"]}) is None','groups, set()) is None')]
def one(k):
    n,f,a,b=M[k]; w=f'{H}/m{k}'
    subprocess.run(['git','worktree','add','-q','--detach',w,'833d27396e'],check=True,cwd=os.environ.get('REPO','.'))
    s=open(f'{w}/{f}').read()
    if a is not None:
        assert s.count(a)==1,(n,s.count(a)); open(f'{w}/{f}','w').write(s.replace(a,b))
    r=subprocess.run([sys.executable,f,'--self-test'],cwd=w,capture_output=True,text=True)
    o=(r.stdout+r.stderr).splitlines(); hit=[x.strip()[:110] for x in o if x.lstrip().startswith('FAIL') or 'Error' in x][:2]
    return f"{'killed  ' if r.returncode else 'SURVIVED' if a is not None else 'null ok '} {n} rc={r.returncode} {hit if r.returncode else ''}"
with ThreadPoolExecutor(4) as x:
    for l in x.map(one,range(len(M))): print(l,flush=True)
