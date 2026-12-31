import subprocess,os,sys,time
h=os.path.expanduser("~"); k=sys.argv[1]; hits=[]; n=0
p=subprocess.Popen(["python3","-u","tests/entities.py"],cwd=f"{h}/me-{k}",env={**os.environ,"PYTHONPATH":"tests/hastub"},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
for l in p.stdout:
    n+=l.startswith("  ok")
    if "setpoint" in l and "manual" in l and l.strip()[:4] in ("ok  ","FAIL"): hits.append(l.strip()[:330])
    if "that persisted number as the valve target" in l: hits.append(l.strip()[:200]); break
p.kill(); open(f"{h}/me-{k}.res","w").write(f"{k}: {n} ok lines before the stop\n"+"\n".join(hits)+"\n"); open(f"{h}/done-me-{k}","w").close()
