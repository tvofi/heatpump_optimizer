import sys, json, pathlib, subprocess, shutil, os
W=sys.argv[1]; root=pathlib.Path(sys.argv[2])
sys.path.insert(0,"tests"); import mutation_table as mt
p=pathlib.Path("custom_components/heatpump_optimizer/sysid.py")
want={json.loads(pathlib.Path(l.strip()).read_text())["anchor"] for l in open(W+"/added.txt")}
sites=[s for s in mt.inventory([p]) if s["anchor"] in want]
tgt=root/p; orig=tgt.read_text(); lines=orig.splitlines(keepends=True)
def run():
    r=subprocess.run(["python3","tests/guard_pins.py"],cwd=root,env={**os.environ,"PYTHONPATH":"tests/hastub"},capture_output=True,text=True,timeout=900)
    return r.returncode, (r.stdout+r.stderr).strip().splitlines()[-1:] 
rc,t=run(); print("NULL", "SURVIVED" if rc==0 else "KILLED", t, flush=True)
for s in sites:
    i=s["line"]-1; L=lines[i]
    assert L.rstrip("\n")==s["old"], (s, L)
    m=lines.copy(); m[i]=s["new"]+"\n"; tgt.write_text("".join(m))
    for c in root.rglob("sysid*.pyc"): c.unlink()
    rc,t=run(); print("KILLED" if rc else "SURVIVED", s["kind"], s["anchor"].split()[-1], "line", s["line"], repr(s["new"].strip()), t if rc else "", flush=True)
    tgt.write_text(orig)
