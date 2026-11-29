import subprocess, sys, os, re
sys.path.insert(0, os.path.expanduser("~")); from mutants import M
W=os.path.expanduser("~/wt-mut"); only=sys.argv[1:]
for mid,f,old,new in M:
    if only and mid not in only: continue
    p=os.path.join(W,f); src=open(p).read(); n=src.count(old)
    if n!=1: print(f"{mid}: SKIP occurrences={n}", flush=True); continue
    open(p,"w").write(src.replace(old,new))
    try:
        out=subprocess.run(["bash",os.path.expanduser("~/blocks.sh"),W],capture_output=True,text=True,timeout=3000).stdout
    finally:
        open(p,"w").write(src)
    fails=[l.strip() for l in out.splitlines() if l.strip().startswith("FAIL") or "Traceback" in l or "Error:" in l]
    summ=[l.strip() for l in out.splitlines() if "PASSED" in l or "FAILED" in l]
    print(f"{mid}: {'KILLED' if fails else 'SURVIVED'} | {' / '.join(summ)}", flush=True)
    for l in fails[:6]: print("    "+l[:260], flush=True)
r=subprocess.run(["git","-C",W,"status","--porcelain","custom_components"],capture_output=True,text=True).stdout
print("restore check:", "clean" if not r.strip() else r, flush=True)
