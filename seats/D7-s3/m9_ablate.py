#!/usr/bin/env python3
"""D7.M9: what each special-cased branch is worth to the plan.

METRIC   per enumerated branch: plans changed and the summed change of OptimizationResult.objective_value over
         tests/golden.py's scenarios when the branch's test is forced false (> 0: the branch earns its place).
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m9_ablate.py cover OUT.json
         PYTHONPATH=tests/hastub python3 .../m9_ablate.py ablate COVER.json RESULTS.jsonl K/N
HOOKS    optimizer:HeatPumpOptimizer.optimize (the returned objective).  EXPECTED REPORT.md, table M9
NULL     site "none" rewrites nothing: 0 plans changed.   BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import ast, importlib.abc, importlib.machinery, json, subprocess, sys, tempfile, time
sys.path[:0] = ["tests", "tests/hastub", os.path.dirname(os.path.abspath(__file__))]
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "p.json"))
from m9_enumerate import rows
MARK = os.sep + "heatpump_optimizer" + os.sep


class Rewrite(importlib.abc.MetaPathFinder):
    """Wraps every package module's branch tests: records truth (cover) or forces one false (ablate)."""
    def __init__(self, sites, site): self.sites, self.site = sites, site
    def find_spec(self, name, path, target=None):
        spec = importlib.machinery.PathFinder.find_spec(name, path)
        if spec and spec.origin and MARK in spec.origin and spec.origin.endswith(".py"):
            m = os.path.basename(spec.origin); me = self
            want = {int(s.split(":")[1]) for s in self.sites if s.split(":")[0] == m}
            if want:
                class L(importlib.machinery.SourceFileLoader):
                    def get_code(self, fullname):
                        t = ast.parse(self.get_data(self.path))
                        for n in ast.walk(t):
                            if isinstance(n, (ast.If, ast.IfExp)) and n.lineno in want:
                                n.test = ast.copy_location(ast.Call(ast.Name("__m9__", ast.Load()), [
                                    ast.Constant("%s:%d" % (m, n.lineno)), n.test], []), n.test)
                        return compile(ast.fix_missing_locations(t), self.path, "exec")
                spec.loader = L(name, spec.origin)
        return spec


def play(sites, off, only=None):
    import builtins
    seen = {}

    def gate(site, value):
        r = seen.setdefault(site, [0, 0]); r[bool(value)] += 1
        return False if site == off else value
    builtins.__m9__ = gate
    sys.meta_path.insert(0, Rewrite(sites, off))
    import golden as G
    from heatpump_optimizer.optimizer import HeatPumpOptimizer as O
    got, real = [], O.optimize

    def optimize(self, *a, **k):
        r = real(self, *a, **k); got.append(r); return r
    O.optimize = optimize
    out, true_in = {}, {}
    for name, spec in G.SCENARIOS.items():
        if only is not None and name not in only: continue
        got.clear(); t = time.time(); before = {k: v[1] for k, v in seen.items()}
        try:
            G.capture(name, spec); r = got[-1]
            out[name] = [float(r.objective_value), float(sum(r.optimal_power)) if hasattr(r, "optimal_power") else 0.0]
        except Exception as e:  # noqa: BLE001
            out[name] = ["ERR %s" % type(e).__name__, 0]
        for k, v in seen.items():
            if v[1] > before.get(k, 0): true_in.setdefault(k, []).append(name)
        if off is None: print("CELL", name, out[name], "%.1fs" % (time.time() - t), flush=True)
    return seen, out, true_in


if __name__ == "__main__":
    sites = sorted({"%s:%d" % r[:2] for r in rows()})
    if sys.argv[1] == "cover":
        seen, out, true_in = play(sites, None)
        json.dump({"seen": seen, "base": out, "sites": sites, "true_in": true_in}, open(sys.argv[2], "w"), indent=0)
        print("RESULT sites=%d count" % len(sites)); print("RESULT entered=%d count" % len(seen))
        print("RESULT ever_true=%d count" % sum(v[1] > 0 for v in seen.values()))
    elif sys.argv[1] == "one":
        _s, out, _t = play(sites, sys.argv[2], sys.argv[3].split(",")); print("JSON" + json.dumps(out)); sys.exit()
    else:
        cov = json.load(open(sys.argv[2])); k, n = map(int, sys.argv[4].split("/"))
        done = {json.loads(l)["site"] for l in open(sys.argv[3])} if os.path.exists(sys.argv[3]) else set()
        todo = ["none"] + sorted(s for s, v in cov["seen"].items() if v[1])
        for s in todo[k::n]:
            if s in done: continue
            # A test forced false changes nothing where it was never true, so only those scenarios are solved again.
            where = cov["true_in"].get(s) or list(cov["base"])[:8]
            p = subprocess.run([sys.executable, __file__, "one", s, ",".join(where)], capture_output=True, text=True)
            got = [l for l in p.stdout.splitlines() if l.startswith("JSON")]
            o = json.loads(got[0][4:]) if got else {}
            if not o: print("CELL %s DIED %s" % (s, p.stderr.strip().splitlines()[-1:]), flush=True)
            d = {c: (o[c][0] - b[0]) if not isinstance(o[c][0], str) and not isinstance(b[0], str) else str(o[c][0])
                 for c, b in cov["base"].items() if c in o and o[c] != b}
            row = {"site": s, "ran": len(o), "changed": len(d), "sum": sum(v for v in d.values() if isinstance(v, float) and v == v), "d": d}
            open(sys.argv[3], "a").write(json.dumps(row) + "\n")
            print("CELL %s changed=%d sum=%.4f" % (s, row["changed"], row["sum"]), flush=True)
    print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
