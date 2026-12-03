"""Drive main's drive_pool admission on the five sites' real driver sets and
recorded costs, with a fake clock and a drive that kills on the first driver.
Arms: lane (120 min, 232 s spent before the drive), tail-free (EXCLUSIVE cost 0
at admission: the null control for the claim that the up-front tail reservation
is what refuses), and budget-wide (no deadline)."""
import sys; sys.path.insert(0, "tests")
import mutation_table as m
cl = m.load_closures(); allow = [s for s in m.DEFAULT_SCRIPTS.split(",") if s]
sec = m.recorded_seconds()
files = ["custom_components/heatpump_optimizer/heat_energy.py"]*3 + \
        ["custom_components/heatpump_optimizer/optimizer.py"]*2
def pool():
    return [{"file": f, "line": i, "drivers": m.drivers_for(f, cl, allow)}
            for i, f in enumerate(files)]
def run(name, cost, budget_s, spent=232.0):
    t = [0.0]
    clock = lambda: t[0]
    deadline = None if budget_s is None else budget_s
    t[0] = spent
    res = m.drive_pool(pool(), 3, cost, lambda w, mut, s: True,
                       deadline=deadline, clock=clock)
    print(f"{name}: " + ", ".join(v for _, v in res))
lane = m.budget_seconds(sec, [s for s in m.EXCLUSIVE])
shared = sum(lane.get(s,0) for s in pool()[0]["drivers"] if s not in m.EXCLUSIVE)
tail = sum(lane.get(s,0) for s in pool()[0]["drivers"] if s in m.EXCLUSIVE)
print(f"per-site shared sweep {shared:.0f} s, reserved EXCLUSIVE tail {tail:.0f} s, budget 7200 s, spent 232 s")
run("lane", lane, 7200)
run("tail-free", {s: (0.0 if s in m.EXCLUSIVE else v) for s, v in lane.items()}, 7200)
run("no-deadline", lane, None)
