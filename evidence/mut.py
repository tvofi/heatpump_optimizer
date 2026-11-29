import sys,subprocess
# usage: mut.py NAME FILE OLD NEW
name,f,old,new=sys.argv[1:5]
W="/home/user/wtm"; p=f"{W}/custom_components/heatpump_optimizer/{f}"
src=open(p).read(); n=src.count(old)
if n!=1: print(f"{name}: SKIP old occurs {n} times"); sys.exit(0)
open(p,"w").write(src.replace(old,new))
try:
    out=subprocess.run(["bash",__import__("os").environ.get("RUNNER","/tmp/claude-0/-home-user-heatpump-optimizer/165aca88-ae4f-5654-b1b1-db030647a477/scratchpad/run_blocks.sh"),W],capture_output=True,text=True).stdout
finally:
    subprocess.run(["git","-C",W,"checkout","--",p])
killed = any(("rc=0" not in l) for l in out.splitlines()[:3])
print(f"=== {name} ({f}): {'KILLED' if killed else 'SURVIVED'}\n{out}")
