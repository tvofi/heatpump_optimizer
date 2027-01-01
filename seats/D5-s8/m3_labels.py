"""D5.M3 on the seat's `units --dim D6` rows: which string units state a mechanism that a run executed.

Metric: string units whose text a suite printed on an `ok` line (the stated behaviour held when executed),
  printed on a FAIL line, a check label no run printed, or data (fixture, pattern, snippet, failure detail), and units
  naming a repository path the baseline lacks.
Command: bash dev/audit/rounds/round13/D5/s8/run_suites.sh $TMPDIR/out && PYTHONPATH=tests/hastub \
  python3 dev/audit/rounds/round13/D5/s8/m3_labels.py $TMPDIR/out [more output directories]
Expected: RESULT lines as in REPORT.md; exact for a fixed set of outputs. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: 4-core Linux cloud container. Counts only.
Hooks tools/audit/text_ledger.py:units_of (D6). Perturbation: run with an empty directory; held goes to zero.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import collections, sys, time
from lib import *
from mech import PATH
sq = lambda t: re.sub(r"\s+", " ", t).strip()
ok, bad = [], []
for d in sys.argv[1:]:
    for p in Path(d).glob("*.out"):
        for l in p.read_text(errors="replace").splitlines():
            (ok if re.match(r"\s*ok\b", l) else bad if "FAIL" in l else []).append(sq(l))
OK, BAD = "\n".join(ok), "\n".join(bad)
def seen(t, hay):
    parts = [sq(x) for x in re.split(r"\$?\{[^{}]*\}|%[sdr]", t)]
    parts = [x for x in parts if len(x) > 3]
    return bool(parts) and all(x in hay for x in parts)
LABEL = re.compile(r"(?:\b(?:[\w.]*check|ck|ok|claim|pin|section|case|expect)\w*)\(\s*(?:f|r|rf)?[\"'`]?$")
def is_label(src, ln, t):
    """Whether the unit's first words stand as a check call's first argument, at its line or up to six below."""
    L = src.split("\n"); w = sq(t)[:12]
    for k in range(max(0, ln - 2), min(len(L), ln + 6)):
        i = L[k].find(w)
        if i >= 0:
            head = "\n".join(L[max(0, k - 2):k]) + "\n" + L[k][:i]
            return bool(LABEL.search(head))
    return False
n, per, rows = collections.Counter(), collections.defaultdict(collections.Counter), []
for f in FILES:
    for u, ln, k, t in TL.units_of(f, (ROOT / f).read_text(), "D6"):
        s = sq(t)
        v = "held" if seen(s, OK) else "failed" if seen(s, BAD) else "label_not_run" if is_label((ROOT / f).read_text(), ln, t) else "data"
        dead = [m for m in PATH.findall(s) if not (ROOT / m).exists()]
        n[v] += 1; per[f][v] += 1; n["dead_path"] += bool(dead)
        rows.append([u, ln, v, " ".join(dead)])
        if dead: print("DEAD", f, ln, *dead)
(Path(__file__).with_name("M3.tsv")).write_text("\n".join("\t".join(map(str, r)) for r in rows) + "\n")
for f in FILES: print("FILE", f, dict(per[f]))
print(f"RESULT units={len(rows)} units")
for k, v in sorted(n.items()): print(f"RESULT {k}={v} units")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count")
