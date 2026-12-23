"""REVIEWER's: loop-side cost of whatif.job_key and stability of the digest over fresh, equal builds. Run from a tree root."""
import os, sys, re, time
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "race_steady_pair.py")
s = open(p).read()
i = s.index("    held_inputs = []"); j = s.index("def main():")
body = '''
    snap = C._capture_whatif(coord, h := coord._forecast_arrays(now))
    def build():
        c, p, st = coord._solve_hubs(len(h.prices), banded=False)
        return coord._whatif_solve({}, c, p, st, h, C.plan_step_start(now), True, snapshot=C._capture_whatif(coord, h))[:2]
    ks, ts = [], []
    for _ in range(20):
        job = build(); t = time.perf_counter(); ks.append(C.whatif.job_key(job)); ts.append((time.perf_counter() - t) * 1e3)
    print("RESULT distinct_keys", len(set(ks)), "none", ks.count(None), "bytes", len(pickle.dumps(job)), "median_ms %.3f max_ms %.3f" % (sorted(ts)[10], max(ts)))
    k0 = C.whatif.job_key(job); REAL_OIP(*job); print("RESULT key_moves_after_solving_that_job", C.whatif.job_key(job) != k0)
    pool.shutdown()

'''
s = "import time\n" + s[:i] + body + s[j:]
exec(compile(s, os.path.abspath(__file__), "exec"))
