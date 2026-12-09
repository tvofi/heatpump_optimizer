import subprocess, sys, pathlib
mb, W = sys.argv[1], sys.argv[2]
files = ["custom_components/heatpump_optimizer/strings.json"] + [f"custom_components/heatpump_optimizer/translations/{l}.json" for l in ("en","sv","de")]
out=[]
for f in files:
    head = pathlib.Path(f).read_text("utf-8")
    base = subprocess.run(["git","show",f"{mb}:{f}"],capture_output=True,text=True).stdout
    hl, bl = head.split("\n"), base.split("\n")
    assert len(hl)==len(bl)
    diffs=[i for i,(a,b) in enumerate(zip(hl,bl)) if a!=b]
    for i in diffs:
        for kind in ("REVERT","DROP-COMBI"):
            m=list(hl)
            if kind=="REVERT": m[i]=bl[i]
            else:
                # truncate the new clause at its ':' (drop the combi exception and no-credit clause)
                a=hl[i]; j=a.rfind(":"); 
                if j<0: continue
                m[i]=a[:j]+'.",' if a.rstrip().endswith('",') else a[:j]+'."'
            pathlib.Path(f).write_text("\n".join(m),"utf-8")
            r=subprocess.run([sys.executable,f"{W}/run_check.py"],capture_output=True,text=True,env={"PYTHONPATH":"tests/hastub","PATH":"/opt/hpo/venv-ci/bin:/usr/bin:/bin"})
            out.append(f"{'KILLED' if r.returncode else 'SURVIVED'} {kind} {f}:{i+1}")
            pathlib.Path(f).write_text(head,"utf-8")
print("\n".join(out))
