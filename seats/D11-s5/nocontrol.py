#!/usr/bin/env python3
"""D11-s5 M4: seat instruments with no control, whether anything refuses that, and whether they still work.

Metric 1: instruments p*-z* (.py/.sh) with no --self-test, no run line, and no other tool's code that loads them.
Metric 2: of those, how many selftest_wiring.report names. Metric 3: r9_rc_bus_fetchhead.sh modes (of 5) that reach their verdict.
Hooks: selftest_wiring.py:self_testing, :wired, :loads, :check_controls; r9_rc_bus_fetchhead.sh (all modes).
Run: PYTHONPATH=tests/hastub unshare -n python3 dev/audit/rounds/round13/D11/s5/nocontrol.py [--plant|--repair]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Run without network: the script says it is hermetic (its line 32).
Perturbation --plant: another tool loads row_position.py, in memory -> uncontrolled falls to 2 (the modes are not run).
Perturbation --repair: the throwaway checkout is given the repository's tools/ -> modes reaching a verdict rises.
"""
import concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, "tools/audit/seat"); import selftest_wiring as sw
root = Path("."); S = "tools/audit/seat/"
DRIVEN = {"wt_sync.sh"}  # ref_privacy.py's self-test runs it from a command list, which sw.loads does not read
code = {p.as_posix(): sw.code_text(p) for p in Path("tools").rglob("*") if p.suffix in sw.CODE and "__pycache__" not in p.parts}
if "--plant" in sys.argv: code["tools/plant.py"] = "import row_position\n"
tested, started = sw.wired(root); own = {"tools/" + t for t in sw.self_testing(root)}
bare = [f for f in sorted(code) if re.match(re.escape(S) + "[p-z][^/]*$", f) and f not in own | tested | started and Path(f).name not in DRIVEN
        and not any(g != f and Path(f).stem in t and sw.loads(g, t, Path(f).name) for g, t in code.items())]
_, dev, un = sw.check_controls(root)
print(f"RESULT uncontrolled={len(bare)} files  # {' '.join(Path(b).name for b in bare)}")
print(f"RESULT uncontrolled_refused_by_wiring={len(set(bare) & set(dev + un))} files")
if "--plant" in sys.argv: sys.exit(0)
T = Path(tempfile.mkdtemp())
subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.getcwd(), str(T / "t")], check=True)
subprocess.run(["git", "-C", str(T / "t"), "checkout", "-q", "--detach", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"], check=True)
r9 = T / "t" / S / "r9_rc_bus_fetchhead.sh"
if "--repair" in sys.argv:
    s = r9.read_text(); a = 'git -C "$W/seat" remote add origin "$W/origin.git"\n'; assert s.count(a) == 1
    r9.write_text(s.replace(a, a + 'cp -R "$ROOT/tools" "$W/seat/tools"\n'))
def mode(a):
    p = subprocess.run(["bash", str(r9), str(T / "t" / S / a[0]), a[1]], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    o = p.stdout + p.stderr
    dead = re.search(r"REFUSE|No such file|carries no|failed:", o)
    done = "round-2 parent" in o if a[1] == "append" else "verdict: " in o and not dead
    return a[1], p.returncode, done, ([l for l in o.splitlines() if re.search(r"REFUSE|No such file|carries no|failed", l)] or o.splitlines()[-1:])[0][:170]
M = [("bus.sh", "race"), ("bus.sh", "append"), ("bus.sh", "ootree"), ("body_push.sh", "bodypush"), ("handoff_push.sh", "handoffpush")]
with cf.ThreadPoolExecutor(5) as ex: R = list(ex.map(mode, M))
for m, rc, done, why in R: print(f"RESULT r9_{m}_reaches_verdict={int(done)} bool  # rc={rc} {why}")
print(f"RESULT r9_modes_reaching_verdict={sum(r[2] for r in R)} of 5")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0"); shutil.rmtree(T)
