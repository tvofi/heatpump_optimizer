"""Mutants over the delta's conditions, on a copy of roster_lib.py inside the tree given; its own --self-test must go red."""
import subprocess,sys,os,shutil,tempfile
from concurrent.futures import ThreadPoolExecutor
src=os.path.abspath(sys.argv[1]); L='tools/audit/seat/roster_lib.py'
C='if held != text and not held.endswith(": " + text):'
M=[('null',None,None),('containment again',C,'if text not in str(d):'),('no boundary',C,'if not held.endswith(text):'),('colon without space',C,'if held != text and not held.endswith(":" + text) and not held.endswith(" " + text):'),
('equality only',C,'if held != text:'),('suffix only',C,'if not held.endswith(": " + text):'),('marks kept','held = carry_text(str(d))','held = str(d)'),
('implemented does not answer','        if kind == "implemented":\n            return None\n        if kind == "moved":\n            whys','        if kind == "moved":\n            whys'),
('any copy settles','return next((w for w in whys if w), None)','return None if None in whys else whys[0]'),('last copy decides','return next((w for w in whys if w), None)','return whys[-1]'),
('no copy settles','    if not whys:\n        return f"{gid} holds no carry with its text"\n',''),
('pending settles anywhere','or not kind and carry_receivable(groups[gid])','or not kind'),('move settles','whys.append(_unsettled(text, arg, groups, seen | {gid}))','whys.append(None)'),
('blank dismissal','elif kind and arg.strip() or not kind','elif kind or not kind')]
def one(k):
    n,a,b=k; w=tempfile.mkdtemp(); shutil.rmtree(w); subprocess.run(['git','-C',src,'worktree','add','-q','--detach',w,'e5a548d3ad'],check=True)
    s=open(f'{w}/{L}').read()
    if a:
        assert s.count(a)==1,(n,s.count(a)); open(f'{w}/{L}','w').write(s.replace(a,b))
    r=subprocess.run([sys.executable,L,'--self-test'],cwd=w,capture_output=True,text=True); o=(r.stdout+r.stderr).splitlines()
    subprocess.run(['git','-C',src,'worktree','remove','--force',w])
    f=[x.strip()[:120] for x in o if x.lstrip().startswith('FAIL') or 'Error' in x]
    return f"{'null ok ' if not a and not r.returncode else 'killed  ' if r.returncode else 'SURVIVED'} {n} rc={r.returncode} red={len(f)} {f[:2]}"
with ThreadPoolExecutor(3) as x:
    for l in x.map(one,M): print(l,flush=True)
