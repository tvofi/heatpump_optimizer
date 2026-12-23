"""How many distinct texts of fi.json state something production contradicts, or leave out what the English states.

Metric: distinct false or stale unit texts of LEDGER.tsv for which at least one named probe returns not-ok now.
The probes import production and read or call it, so the count is keyed on what production returns; the Finnish-only
rows are keyed on the words fi.json carries.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s10/recheck.py
     --fix-code  thermal_model.start_flow_min_lift_k returns the configured lift alone, as the text says: the count falls by one
     --fix-text  corrected Finnish for the nine mistranslations in memory: the count falls by nine
Expected at 3b7bae2f984dbdc4b29666e326816db30af4c2ce: see REPORT.md, exact, on Linux x86_64, Python 3.14.
"""
import os
for _k in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"): os.environ.setdefault(f"{_k}_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import logging, sys, time
from pathlib import Path
sys.path[:0] = [".", "dev/audit/rounds/round12/D6/s10"]
logging.disable(logging.CRITICAL)
import assemble, pairs
from custom_components.heatpump_optimizer import thermal_model
from probes import m

def main():
    c0, t0 = time.process_time(), time.thread_time()
    if "--fix-code" in sys.argv: thermal_model.start_flow_min_lift_k = lambda config, _h=None: thermal_model.configured_flow_min_lift_k(config)
    if "--fix-text" in sys.argv: pairs.PATCH[:] = [(w, r) for _s, w, r in m.MISTRANSLATED.values()]
    got, seen, only_fi, n = assemble.run_probes(), set(), 0, 0
    for l in Path("dev/audit/rounds/round12/D6/s10/LEDGER.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        u, _l, _k, cmd, _r, verdict, truth = l.split("\t")
        h = u.split("#")[1].split(".")[0]
        if verdict not in ("false", "stale") or h in seen: continue
        seen.add(h)
        bad = [x for x in cmd.replace("assemble.py ", "").split(",") if got.get(x, (None,))[0] is False]
        n += bool(bad); only_fi += bool(bad) and truth.startswith("TR")
        if "-v" in sys.argv: print("  ", h, verdict, "contradicted" if bad else "NOT CONTRADICTED", ",".join(bad), truth, sep="\t")
    print(f"RESULT contradicted_texts={n} texts\nRESULT contradicted_finnish_only={only_fi} texts\nRESULT ledger_false_or_stale_texts={len(seen)} texts")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(1e-9, time.thread_time()-t0):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "0"))

if __name__ == "__main__": main()
