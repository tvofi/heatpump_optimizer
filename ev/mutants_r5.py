"""Reviewer's targeted mutants of the round-5 delta: argv = <head tree> <index>. One edit in a private copy of the tools and tests, arch_score.py --stored."""
import subprocess,sys,os
from pathlib import Path
H=Path(sys.argv[1]); f='tools/audit/archscore/metrics/common.py'
ms=[('NULL',None,None),
('copies_empty','new = dotted(e.func, self._imports(mod)) in _COPIES or','new = False or'),
('partial_bound','or any(r[0] == "part" for r in self.ev(e, env, mod, cls))','or False'),
('receiver_dropped','*([f.value] if isinstance(f, ast.Attribute) else []), *call.args','*call.args'),
('package_call_descended','                    continue\n                # a copy','                    pass\n                # a copy'),
('attr_descended','elif not isinstance(e, (ast.Attribute, ast.Lambda)):','elif not isinstance(e, ast.Lambda):'),
('lambda_descended','elif not isinstance(e, (ast.Attribute, ast.Lambda)):','elif not isinstance(e, ast.Attribute):'),
('no_items','        got |= items(got)\n',''),
('hubs_no_items','for r in (*roles, *items(roles)) if _reaches_hub','for r in roles if _reaches_hub'),
('number_off','r[0] == "obj" and r[1][0] in HUBS and not self._number(r[1])','r[0] == "obj" and r[1][0] in HUBS'),
('in_order_off','== "partial"  # Python','== "\\0"  # Python'),
('feedback_off','hubs |= self._hubs(back)','pass'),
('rest_off','for p, r in rest.get((role, off), {}).items():','for p, r in ():'),
('vararg_unfilled','| {p: boxed(roles) for p in (vararg, kwarg) if p}',''),
('takes_self_off','return kind == "classmethod" or (kind == "method" and role[2] is not None)','return False')]
n,o,r=ms[int(sys.argv[2])]; D=Path.home()/f'mt{sys.argv[2]}'
subprocess.run(['git','-C',str(H),'worktree','add','-q','--detach',str(D),'HEAD'],check=True)
try:
    p=D/f; s=p.read_text(); assert o is None or s.count(o)==1,(n,s.count(o))
    p.write_text(s+'\n' if o is None else s.replace(o,r))
    q=subprocess.run(['python3','tests/arch_score.py','--stored'],cwd=D,env={**os.environ,'PYTHONPATH':'tests/hastub','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True)
    w=[l.strip()[:140] for l in (q.stdout+q.stderr).splitlines() if l.strip().startswith('FAIL') or 'Error:' in l][:1]
    print('SURVIVED' if q.returncode==0 else 'KILLED',n,w,flush=True)
finally: subprocess.run(['git','-C',str(H),'worktree','remove','--force',str(D)])
