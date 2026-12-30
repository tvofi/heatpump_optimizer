"""Run from the repository root: python3 run_jobs.py ROWS OUT. A job queue over the repaired harness's play(), 4 processes."""
import json, os, sys, time, importlib.util, multiprocessing as mp
spec = importlib.util.spec_from_file_location("h", os.path.join(os.path.dirname(os.path.abspath(__file__)), "r12_circulation_tank_stop.py"))
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
ROWS, OUT = sys.argv[1], sys.argv[2]
HOURS, SETTLE = 24, 0
# (index in cases(), tank C, 4-way, rules)
JOBS = [(225, 65, False, "today,stop"), (229, 65, True, "today,stop"), (233, 65, False, "today,stop"), (5, 65, False, "today,stop"),
        (0, 65, False, "today,stop,off"), (237, 65, True, "today,stop"), (105, 65, False, "today,stop"), (195, 65, True, "today,stop"),
        (238, 65, False, "today,stop"), (123, 65, True, "today,stop"), (141, 65, True, "today,stop"), (168, 65, False, "today,stop"), (220, 65, True, "today,stop"),
        (225, 50, True, "today,stop"), (229, 50, False, "today,stop"), (233, 50, True, "today,stop")]

def one(job):
    q, tank, four, rules = job
    row, w = list(h.cases(json.load(open(ROWS))))[q]
    for rule in rules.split(","):
        T = time.time()
        try:
            got = h.play(row, w, rule, four, (q + four) % 2 == 0, 1 + four, float(tank), (), HOURS, h.STEP_H, True, True, SETTLE)
        except Exception as e:
            got = dict(rule=rule, four=four, tank=tank, error=f"{type(e).__name__}: {e}"[:200])
        with open(OUT, "a") as f:
            f.write(json.dumps(dict(row=row, climate=w["climate"], seed=None, q=q, wall_s=round(time.time() - T), hours=HOURS, settle=SETTLE, **got)) + "\n")

if __name__ == "__main__":
    with mp.Pool(4) as pool:
        list(pool.imap(one, JOBS, chunksize=1))
