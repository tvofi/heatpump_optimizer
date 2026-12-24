"""Shared runner of the D6-s11 probe files (audit round 12).

Metric: per claim, whether the sentence's stated fact holds when the deciding production symbol is
driven or read at the baseline. A probe returns (holds, observed): `holds` False is a false claim.
Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_<g>.py [probe ...]
Expected: one `PROBE <name> <HOLDS|FAILS> <observed>` line per probe; tolerance 0 (counts and values).
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Machine: 4-CPU Linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, traceback
for _p in ("custom_components", "tests", "tests/hastub", "."):
    if _p not in sys.path:
        sys.path.insert(0, _p)
PROBES = {}


def probe(fn):
    """Register fn under its own name; it returns (holds, observed)."""
    assert fn.__name__ not in PROBES, fn.__name__
    PROBES[fn.__name__] = fn
    return fn


def main():
    want = sys.argv[1:] or list(PROBES)
    n = bad = err = 0
    w0, c0, t0 = time.time(), time.process_time(), time.thread_time()
    for name in want:
        n += 1
        try:
            ok, seen = PROBES[name]()
            word = "HOLDS" if ok else "FAILS"
            bad += not ok
        except Exception as e:                      # an errored probe proves nothing
            word, seen, err = "ERROR", repr(e) + " " + traceback.format_exc().splitlines()[-2].strip(), err + 1
        print("PROBE", name, word, " ".join(str(seen).split())[:400])
    print(f"RESULT probes={n} count\nRESULT failing={bad} count\nRESULT errored={err} count")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-t0,1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')), 'n/a'))
    return 1 if err else 0
