import json, subprocess, sys, os
spec = json.load(open(sys.argv[1])); wt = sys.argv[2]; names=set(sys.argv[3].split(','))
env = dict(os.environ, PYTHONPATH="tests/hastub:tests:custom_components")
for m in spec:
    f,ln,_=m["name"].split(':')
    if m["name"] not in names: continue
    p=os.path.join(wt,m["file"]); src=open(p).read(); lines=src.split('\n'); i=int(ln)-1
    assert lines[i].strip()==m["old"].strip(), (m["name"], lines[i])
    lines[i]=m["new"]; open(p,'w').write('\n'.join(lines))
    res="SURVIVED"
    try:
        for c in (["python3","tests/features_model.py"],["python3","tests/features.py"]):
            r=subprocess.run(c,cwd=wt,env=env,capture_output=True,text=True,timeout=900)
            if r.returncode:
                t=(r.stdout+r.stderr).strip().splitlines()[-1:]; res=f"KILLED by {c[1]}: {t[0][:200] if t else ''}"; break
    finally: open(p,'w').write(src)
    print(m["name"],res,flush=True)
print("DONE",flush=True)
