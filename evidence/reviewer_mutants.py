import subprocess, shutil, sys, os, pathlib
S=pathlib.Path(sys.argv[1]); wt=S/"wt"
muts=[
 ("flue threshold 30.0->29.95", "return probe.value > 30.0", "return probe.value > 29.95"),
 ("open-loop horizon 900->899", "starts[0] - now_s <= 900.0", "starts[0] - now_s <= 899.0"),
 ("drive_pumps idx floor removed via ceil", "idx = int(max(0.0, since0 / 3600.0 / dt_hours))", "idx = int(max(0.0, since0 / 3600.0 / dt_hours)) + 1"),
]
f="custom_components/heatpump_optimizer/coordinator.py"
for name, old, new in muts:
    d=S/"mm"; shutil.rmtree(d, ignore_errors=True)
    subprocess.run(f"git -C {wt} archive HEAD | (mkdir -p {d} && tar -x -C {d})", shell=True, check=True)
    p=d/f; t=p.read_text(); n=t.count(old)
    if n!=1: print("SKIP",name,"count",n); continue
    p.write_text(t.replace(old,new))
    r=subprocess.run("PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub python3 tests/guard_pins.py", shell=True, cwd=d, capture_output=True, text=True)
    fails=[l for l in r.stdout.splitlines() if "FAIL" in l]
    print(("KILLED" if r.returncode else "SURVIVED"), name, "rc", r.returncode, *fails[:4], sep="\n  ")
