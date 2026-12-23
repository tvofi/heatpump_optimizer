# reviewer's targeted mutants of the round-4 delta: argv[1] = index. One edit in a private copy, arch_score.py --stored
import subprocess,sys,os,shutil
from pathlib import Path
S=Path(__file__).parent; f='tools/audit/archscore/metrics/common.py'
ms=[('NULL',None,None),
('dunder_call_and_func','if role[0] in _CALLABLE and attr in ("__call__", "__func__"):','if False:'),
('dunder_call_only','attr in ("__call__", "__func__")','attr in ("__func__",)'),
('func_keeps_self','if attr == "__func__" and role[0] == "fn" else role','if False else role'),
('splat_off','splat = isinstance(given, ast.Starred) or getattr(given, "arg", "") is None','splat = False'),
('splat_star_only','isinstance(given, ast.Starred) or getattr(given, "arg", "") is None','isinstance(given, ast.Starred)'),
('after_offset','call.args[at + (not splat):]','call.args[at + 1:]'),
('after_all','call.args[at + (not splat):]','call.args'),
('others_none','others = [k for k in call.keywords if k is not given or splat]','others = []'),
('key_arm','1 if getattr(given, "arg", None) == "key" else _DRAWN.get(name)','_DRAWN.get(name)'),
('fold_feedback','if n == 2:','if False:'),
('zipped_kw','for x in (*after, *others)], []))\n                else:','for x in after], []))\n                else:'),
('zipped_off','elif name in _ZIPPED:','elif False:'),
('as_it_is','out.append((role, off, after, others))','pass'),
('spread_kw','for x in (*after, *others)]\n                    out','for x in after]\n                    out'),
('spread_off','out.append((role, off, [ast.Starred(value=ast.List(elts=spread, ctx=ast.Load()), ctx=ast.Load())], []))','pass'),
('drawn_kw','*map(bare, call.keywords)','*()')]
n,o,r=ms[int(sys.argv[1])]; D=S/f'mt{sys.argv[1]}'
subprocess.run(['git','-C',str(S/'head'),'worktree','add','-q','--detach',str(D),'HEAD'],check=True); p=D/f; s=p.read_text()
assert o is None or s.count(o)==1,(n,s.count(o))
p.write_text(s+'\n' if o is None else s.replace(o,r))
q=subprocess.run(['python3','tests/arch_score.py','--stored'],cwd=D,env={**os.environ,'PYTHONPATH':'tests/hastub','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True)
w=[l.strip()[:160] for l in (q.stdout+q.stderr).splitlines() if l.strip().startswith('FAIL') or 'Error:' in l][:1]
print('SURVIVED' if q.returncode==0 else 'KILLED',n,w); subprocess.run(['git','-C',str(S/'head'),'worktree','remove','--force',str(D)])
