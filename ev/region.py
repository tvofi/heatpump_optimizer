import subprocess, sys
sys.argv=sys.argv
T="/tmp/claude-0/wt-mut/custom_components/heatpump_optimizer/"
S="/tmp/claude-0/-home-user-heatpump-optimizer/f92ed413-98f5-54e3-b929-e836dfaf741f/scratchpad"
exec(open(S+"/mutants.py").read().split("only=sys.argv")[0])
st="# --- #2261: a delivered-heat counter"; en="# --- R10-CEILING-PROBE"
FB=["python3","tools/audit/seat/features_block.py"]
env=dict(__import__("os").environ, PYTHONPATH="tests/hastub:.")
def run(tag):
    subprocess.run(FB+["--emit-prelude",S+"/rg.pre",st,en],cwd="/tmp/claude-0/wt-mut",env=env,capture_output=True,timeout=1800)
    r=subprocess.run(FB+["--prelude","exec(open('%s/rg.pre').read())"%S,st,en],cwd="/tmp/claude-0/wt-mut",env=env,capture_output=True,text=True,timeout=1800)
    out=r.stdout+r.stderr; open(S+"/rg.%s.txt"%tag,"w").write(out)
    fails=[l.strip()[:200] for l in out.splitlines() if l.strip().startswith("FAIL") or "Error" in l]
    last=[l for l in out.splitlines() if "FEATURES BLOCK" in l]
    print(tag, r.returncode, last[-1:] , fails[:5], flush=True)
run("M00")
for mid,f,old,new in M:
    if mid not in ("M02","M10","M14"): continue
    src=open(T+f).read(); assert src.count(old)==1
    open(T+f,"w").write(src.replace(old,new))
    try: run(mid)
    finally: open(T+f,"w").write(src)
