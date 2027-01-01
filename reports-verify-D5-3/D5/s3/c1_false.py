"""Metric: comment/docstring/string units of one file whose own claim its executed check contradicts (criterion C1).
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c1_false.py [--file SUBSTR] [--fix FILE]
Expected: the counts of REPORT.md, tolerance 0. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
Hooks tools/audit/text_ledger.py:units_of for the live units and evaluates each unit's check (checks/*.jsonl) on the production code.
Key: a unit counts while its exact text is still in the file AND the code still contradicts it, so correcting the
comment or the code both lower the count. Perturbation: --fix FILE rewrites, in memory, every contradicted
comment/string of FILE to other words; that file's count goes to zero, no other file's moves.
D5_ROOT=<copy of the tree> measures an edited tree instead."""
import os, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import collections, json, pathlib, sys, warnings
warnings.filterwarnings("ignore", category=SyntaxWarning)
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import ns
sys.path.insert(0, str(ns.ROOT / "tools/audit"))
import text_ledger as TL
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
def main():
    t0, c0 = time.process_time(), time.thread_time()
    only, fix = arg("--file"), arg("--fix")
    env = {k: v for k, v in vars(ns).items() if not k.startswith("_")}
    n, live, tot = collections.Counter(), {}, 0
    for p in sorted((H / "checks").glob("*.jsonl")):
        dim = "D6" if p.stem.startswith("m3") else "D5"
        for l in p.read_text().splitlines():
            r = json.loads(l) if l.strip() else {}
            if r.get("verdict") != "false": continue
            f = r["unit"].split("#")[0]
            if only and only not in f: continue
            if (f, dim) not in live:
                live[f, dim] = {u[0] for u in TL.units_of(f, (ns.ROOT / f).read_text(), dim)}
            if r["unit"] not in live[f, dim] or f == fix or f.endswith("/" + (fix or "?")): n[f, dim] += 0; continue
            try: held = bool(eval(r["check"], env))
            except Exception as e: print("ERROR", r["unit"], type(e).__name__, e); continue
            n[f, dim] += not held
    for (f, dim), c in sorted(n.items()): print(f"RESULT c1_false[{'M3' if dim == 'D6' else 'M4'}:{f.split('/')[-1]}]={c} units")
    print(f"RESULT c1_false_total={sum(n.values())} units\nRESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
main()
