import json, sys, subprocess, shutil, os, tempfile
WT="/root/wt4133"; F="custom_components/heatpump_optimizer/battery.py"
src=open(f"{WT}/tests/features_plan.py").read()
a=src.index('R.section("R11-MUTPIN-battery'); b=src.index('sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))')
sect=src[a:b]
driver='''
import sys; sys.path[:0]=[TESTS]
import harness
class _R:
    def section(self,n): pass
    def check(self,name,ok,detail=""):
        print(("ok   " if ok else "FAIL ")+name[:90]+("" if ok else "  :: "+str(detail)[:160]))
R=_R()
'''
spec=[m for i in range(4) for m in json.load(open(f"/root/rv/spec{i}.json"))]
spec=[{"name":"NULL","old":"","new":""}]+spec
for m in spec:
    d=tempfile.mkdtemp(dir="/root/rv/sc")
    shutil.copytree(f"{WT}/custom_components",f"{d}/custom_components"); shutil.copytree(f"{WT}/tests",f"{d}/tests")
    p=f"{d}/{F}"; s=open(p).read()
    if m["old"]: assert s.count(m["old"])==1; s=s.replace(m["old"],m["new"])
    open(p,"w").write(s)
    open(f"{d}/t.py","w").write(driver.replace("TESTS",repr(f"{d}/tests"))+sect)
    r=subprocess.run([sys.executable,f"{d}/t.py"],capture_output=True,text=True,env={**os.environ,"PYTHONPATH":f"{d}/tests/hastub"},cwd=d)
    print("=====",m["name"],"rc",r.returncode); print(r.stdout.strip()); print(r.stderr.strip()[-400:])
    shutil.rmtree(d)
