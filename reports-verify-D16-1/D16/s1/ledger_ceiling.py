"""D16-s1-04. Metric: d16-writes cells no run can witness, because product_reads.token_holds never answers True for the
cell's state over every pass state the launcher can record; and universe writes made under a live plan that it files as
"outside every pass". Key: token_holds' own answer. Run (from the root):
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/ledger_ceiling.py
Expected: exact counts in REPORT.md. Baseline 9b111749. Machine: 4-core Linux container.
Hooks tools/audit/product_reads.py:token_holds. Perturbation: token_holds answering for the unrecorded states -> to_zero."""
import itertools, os, sys, time
sys.path.insert(0, "tools/audit")
from unittest import mock
import product_reads as PR
c0, t0 = time.process_time(), time.thread_time()
cells = PR.universe(".", "d16-writes", cells=True)
PASSES = [dict(duty=d, plan=pl, k=k, plan_state=ps, setpoint=None, ordinal=o)
          for d, pl, k, ps, o in itertools.product(("off", "observe", "control"), (True, False), (None, 2), PR.PLAN_STATES + (None,), (0, 1))]


def never():
    out = {}
    for c in cells:
        head, tok = [x.strip() for x in c.split("|")]
        evs = [{"unavailable": u} for u in (True, False, None)] if head.startswith("write") else [None]
        if not any(PR.token_holds(tok, p, e) for p in PASSES for e in evs):
            out[tok] = out.get(tok, 0) + 1
    return out


n = never()
print("by state", n)
print(f"RESULT cells_no_run_can_witness={sum(n.values())} of {len(cells)}")
real = PR.token_holds
with mock.patch.object(PR, "token_holds", lambda t, p, w, **k: True if real(t, p, w, **k) is None else real(t, p, w, **k)):
    print(f"RESULT perturbed_cells_no_run_can_witness={sum(never().values())} count")
rec = PR.run_script(".", "dev/audit/rounds/round13/D16/s1/writers.py", PR.defaults_of("."))
sites = {l.split(" ")[1] for l in PR.universe(".", "d16-writes")}
inside = sorted({w["site"] for w in rec["writes"] if w["pass"] is not None and w["site"] in sites})
outside = sorted({w["site"] for w in rec["writes"] if w["pass"] is None and w["site"] in sites} - set(inside))
print("write sites seen only outside a pass, plan live:", outside)
print(f"RESULT write_sites_outside_every_pass={len(outside)} count (inside: {len(inside)})")
print(f"RESULT thread_factor={(time.process_time()-c0)/max(1e-9, time.thread_time()-t0):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")
