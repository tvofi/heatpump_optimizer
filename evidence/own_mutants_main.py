import sys,subprocess,os,tempfile
H="19a1d2835fed10690e9dc59e99a2942c702c9fb9"
d=tempfile.mkdtemp(dir=sys.argv[2]); subprocess.run(f"git archive {H} | tar -x -C {d}",shell=True,check=True)
if sys.argv[1]=="mut":
    p=os.path.join(d,"custom_components/heatpump_optimizer/coordinator.py"); t=open(p).read()
    a=" and last_on == bool(heat_pump_on):"; assert t.count(a)==1; open(p,"w").write(t.replace(a,":"))
for drv in ["tests/features_plan.py","tests/features.py"]:
    r=subprocess.run([sys.executable,drv],cwd=d,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True)
    print(sys.argv[1],drv,"exit",r.returncode); print("\n".join(l for l in r.stdout.splitlines() if l.strip().startswith("FAIL"))[:800]); print((r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1])
