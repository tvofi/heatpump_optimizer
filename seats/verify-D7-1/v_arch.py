"""Are the gaps covered by the other ratchet? tools/audit/archscore's vector (tests/ci_ratchet.py) on a mutated copy: rows that move.
Run: python3 $HOME/verify-D7-1/v_arch.py <clean copy> <scratch dir> <mutant name of v_mutants.py>   Null: the mutant named null."""
import os, runpy, shutil, subprocess, sys, json
from pathlib import Path
B,W,n=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3]
a=sys.argv; sys.argv=["x",str(B),str(W)]
g={}
try: exec(compile(open(Path(__file__).with_name("v_mutants.py")).read(),"m","exec"),g)
except SystemExit: pass
d=W/("arch_"+n); shutil.rmtree(d,ignore_errors=True); subprocess.run(["cp","-al",str(B),str(d)],check=True)
f,ch=g["M"][n]; p=d/(g["K"]+f); s=p.read_text(); t=ch(s); p.unlink(); p.write_text(t)
r=subprocess.run([sys.executable,"-c","import sys,json;sys.path[:0]=['tests','tools/audit'];import ci_ratchet as c;print('@'+json.dumps(c.archscore_metrics()))"],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True)
v=[l for l in r.stdout.splitlines() if l[:1]=="@"]
if not v: print(f"RESULT arch_{n}=error"); print(r.stderr[-900:])
else:
    v=json.loads(v[0][1:]); b=json.load(open(B/"tests/ci_budgets.json"))
    print(f"RESULT arch_{n}_rows={len(v)} | above budget:",{k:(b.get(k),x) for k,x in v.items() if isinstance(x,(int,float)) and x>b.get(k,1e9)}); (W/f"arch_{n}.json").write_text(json.dumps(v))
shutil.rmtree(d)
