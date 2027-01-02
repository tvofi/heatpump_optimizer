import os,sys,shutil,subprocess,tempfile
src=open(os.environ["HOME"]+"/h/mut.py").read(); exec(src[:src.index("RUN=")])
RUN3='''
import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
s=open("tests/features_plan.py").read(); i=s.index("# A zone group's own minimum is its day's"); body=s[i:s.index("def _no_judged(",i)]
from datetime import datetime,timezone; from heatpump_optimizer import const as _no_const; from heatpump_optimizer.optimizer import OptimizationConfig as _DspCfg
bad=[]
class R:
    @staticmethod
    def check(n,ok,d=""): bad.append(n[:100]) if not ok else None
exec(compile(body,"p","exec"),dict(R=R,datetime=datetime,UTC=timezone.utc,_no_const=_no_const,_DspCfg=_DspCfg)); print("KILLED" if bad else "ALIVE",bad)
'''
for m in [("no mutant","const.py",None,None)]+[m for m in M if m[0].startswith(("day target","stored night","night floor"))]:
    d=tempfile.mkdtemp(dir=H+"/h"); [shutil.copytree(f"{T}/{x}",f"{d}/{x}",ignore=shutil.ignore_patterns("mutation_ledger","golden","__pycache__")) for x in("custom_components","tests")]
    q=f"{d}/{P}{m[1]}"; s=open(q).read(); open(q,"w").write(s if m[2] is None else s.replace(m[2],m[3]))
    r=subprocess.run([sys.executable,"-c",RUN3],cwd=d,capture_output=True,text=True); print(m[0],"|",r.stdout.strip() or r.stderr[-300:]); shutil.rmtree(d)
