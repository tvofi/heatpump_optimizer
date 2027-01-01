"""My own mutants, one after the other, each against the whole actuation suite.
usage: mutants.py <tree> <part 0|1> [--check]   the tree is mine and clean; each file is put back after its run"""
import os, pathlib, subprocess, sys, time
tree, part = pathlib.Path(sys.argv[1]), int(sys.argv[2])
P = tree / "custom_components/heatpump_optimizer"
M = [
    ("no-cap", "write_record.py", "if len(self.resent) >= RESENDS_PER_DAY:", "if len(self.resent) >= 100 * RESENDS_PER_DAY:"),
    ("unheard-never", "early_cutoff.py", 'held.unheard = await switch_supply(inp.hass, inp.entry, inp.config, switch, False, "early_cutoff") is Sent.OWED',
     'await switch_supply(inp.hass, inp.entry, inp.config, switch, False, "early_cutoff")'),
    ("person-any-touch", "off_restore.py", "by_person(new) and shown(new) != shown(old):", "by_person(new):"),
    ("valve-drift", "mixing_valve.py", "target_c = standing_c  #", "pass  #"),
    ("night-in-c", "pump_slots.py", "(write_setpoint if slot in NIGHT_KEYS else write_setpoint_c)", "(write_setpoint_c)"),
    ("supply-not-owed", "pump_arbiter.py", "state_for(coord).supply_owed = sent is Sent.OWED", "state_for(coord).supply_owed = False"),
    ("pump-owed-lost", "coordinator.py", "_space_facts(self, now)) is Sent.OWED or owed", "_space_facts(self, now)) is Sent.OWED"),
    ("curve-resend-miss", "heat_curve.py", "            held.unsent()  # no miss", "            pass  # no miss"),
]
env = dict(os.environ, PYTHONPATH="tests/hastub", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
for n, (name, file, a, b) in enumerate(M):
    src = (P / file).read_text()
    if src.count(a) != 1:
        print(name, "NOT APPLIED, found", src.count(a), flush=True)
        continue
    if n % 2 != part or "--check" in sys.argv:
        continue
    while os.getloadavg()[0] > 30:
        time.sleep(10)
    t = time.time()
    try:
        (P / file).write_text(src.replace(a, b))
        r = subprocess.run(["nice", "-n", "12", sys.executable, "tests/features_actuation.py"], cwd=tree, env=env, capture_output=True, text=True, timeout=3600)
        bad = [x.strip()[:170] for x in r.stdout.splitlines() if "FAIL" in x]
        print(name, "KILLED" if bad else f"SURVIVED rc {r.returncode}", round(time.time() - t), "s", bad[:2], flush=True)
    except subprocess.TimeoutExpired:
        print(name, "TIMEOUT", flush=True)
    finally:
        (P / file).write_text(src)
print("MUTDONE", flush=True)
