import subprocess, sys, os
from pathlib import Path
H=os.environ["HOME"]; W=Path(H)/"pl-mut"
CY="tests/features_cycle.py"; NF="tools/audit/classes/n_finally_return.py"
M=[
 ("cycle: n-ary max", CY, 'and len(n.args) >= 2 and not n.keywords)', 'and len(n.args) == 2 and not n.keywords)'),
 ("cycle: np.maximum", CY, '_r9p3_np_call(n.func, "maximum")', '_r9p3_np_call(n.func, "zz")'),
 ("cycle: np.clip", CY, '_r9p3_np_call(n.func, "clip")', '_r9p3_np_call(n.func, "zz")'),
 ("cycle: IfExp gt", CY, 'isinstance(op, (_r9p3_ast.Gt, _r9p3_ast.GtE))', 'isinstance(op, ())'),
 ("cycle: IfExp lt", CY, 'isinstance(op, (_r9p3_ast.Lt, _r9p3_ast.LtE))', 'isinstance(op, ())'),
 ("cycle: IfExp constant-left gt", CY, 'if is_pos(lc) and rc is None and bu == lu and ou == ru:', 'if False:'),
 ("cycle: IfExp constant-left lt", CY, 'if is_pos(lc) and rc is None and bu == ru and ou == lu:', 'if False:'),
 ("cycle: module const", CY, 'mod_consts[k] = cv', 'pass'),
 ("cycle: local const", CY, 'consts[k] = vals[0]', 'consts.pop(k, None)'),
]
for name,f,o,n in M:
    p=W/f; s=p.read_text(); assert s.count(o)==1,(name,s.count(o)); p.write_text(s.replace(o,n))
    r=subprocess.run([sys.executable,f],cwd=W,capture_output=True,text=True,env={**os.environ,"PYTHONPATH":"tests/hastub"},timeout=60)
    p.write_text(s)
    print("MUTANT",name,"->","KILLED" if r.returncode else "SURVIVED",flush=True)
