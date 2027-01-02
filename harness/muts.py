"""The reviewer's mutants, each in its own worktree copy, against the scripts that name the behaviour."""
import os, subprocess, sys, time
R = "./"
M = R + "mut/"
C = "custom_components/heatpump_optimizer/"
MUTS = [
    ("none", None, None, None, ["guard_pins", "features_surface", "worker_deadlines"]),
    ("blas", C + "optimizer.py", "        with _one_blas_thread():  # as in ``_multi_start_minimize``\n", "        if True:\n", ["guard_pins"]),
    ("rows388", C + "lockstep.py", "MAX_BATCH_ROWS = 388", "MAX_BATCH_ROWS = 97", ["guard_pins"]),
    ("old_kills", C + "work.py", "return pace._replace(kills=min(pace.kills, 1)) if old else pace", "return pace", ["guard_pins", "worker_deadlines"]),
    ("short_kept", C + "work.py", "pace._replace(short_speed=speed, row=0", "pace._replace(speed=speed, row=0", ["guard_pins", "worker_deadlines"]),
    ("gain", C + "work.py", "gain = _BESIDE_GAIN if pace.kills < 2 else 1.0", "gain = _BESIDE_GAIN", ["guard_pins", "worker_deadlines"]),
    ("budget_beside", C + "lockstep.py", "    if work.current().budget is None:\n        ran = run_together(works)", "    if True:\n        ran = run_together(works)", ["guard_pins"]),
    ("wood_ceiling", C + "zone_physics.py", "        bound |= np.array([s[2] for s in begun[1:]]) >= WOOD_TANK_MAX_TEMP", "        pass", ["features_surface"]),
    ("ask_always", C + "zone_physics.py", "self.asked, self.wait, self.free = 0, 1, _SPAN_STEPS", "self.asked, self.wait, self.free = 10**6, 1, _SPAN_STEPS", ["features_surface"]),
    ("one_call_more", C + "zone_physics.py", "    reach, all_of = plan.reach, len(flows) // plan.n_sub", "    buffer_capacity(plan.p)\n    reach, all_of = plan.reach, len(flows) // plan.n_sub", ["features_surface"]),
]
env = dict(os.environ, PYTHONPATH=f"{M}tests:{M}tests/hastub", PYTHON=sys.executable)
for name, f, a, b, scripts in MUTS:
    if f:
        t = open(M + f).read()
        assert t.count(a) == 1, (name, t.count(a))
        open(M + f, "w").write(t.replace(a, b))
    try:
        for s in scripts:
            w = time.time()
            p = subprocess.run(["nice", "-n", "5", sys.executable, f"tests/{s}.py"], cwd=M, env=env, capture_output=True, text=True)
            red = [x.strip()[:210] for x in p.stdout.splitlines() if "FAIL" in x]
            print(f"{name:14} {s:17} rc {p.returncode} {time.time() - w:.0f}s", red[:4] or (p.stderr[-300:] if p.returncode else ""), flush=True)
    finally:
        subprocess.run(["git", "checkout", "-q", "--", "."], cwd=M)
print("done")
