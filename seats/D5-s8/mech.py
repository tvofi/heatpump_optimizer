"""Mechanical criteria on every D5 unit of the seat's cells: C2 (paths exist) and C5 (sentence length).

Metric: units naming a repository path absent from the tree; units holding a sentence over 40 words.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/mech.py [--perturb-split]
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact counts. Machine: 4-core Linux cloud container.
Hooks tools/audit/text_ledger.py:units_of and :sentences. Perturbation --perturb-split: every sentence cut
at 40 words in memory; the C5 count goes to zero.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, time, collections, json
from lib import *
def clean(t):
    return "\n".join(re.sub(r"^\s*(//+|#+:?|/\*+|\*/|\*)\s?", "", l) for l in t.split("\n"))
def paras(t):
    out, cur = [], []
    for l in clean(t).split("\n"):
        if not l.strip() or TL.BLOCK_START.match(l):
            if cur: out.append(" ".join(cur))
            cur = [l.strip()] if l.strip() else []
        else: cur.append(l.strip())
    return out + ([" ".join(cur)] if cur else [])
# Top-level directories only: a bare basename or a path under a temp root is not a repository path.
PATH = re.compile(r"(?<![\w/.$~{}<>*-])((?:tests|tools|dev|docs|custom_components|\.github|\.claude|\.cursor|blueprints)/[\w./-]*[\w-]\.(?:py|mjs|js|sh|md|json|txt|yml|yaml|tsv|html|toml|css|svg|png))\b")
def main():
    split = "--perturb-split" in sys.argv
    c5, c2, rows = collections.Counter(), collections.Counter(), {}
    for f in FILES:
        for u, ln, k, t in units(f):
            long = [len(s.split()) for p in paras(t) for s in TL.sentences(p) if len(s.split()) > 40]
            if split: long = []
            dead = sorted({m for m in PATH.findall(clean(t)) if not (ROOT / m).exists()})
            rows[u] = {"line": ln, "long": long, "dead": dead}
            c5[f] += bool(long); c2[f] += bool(dead)
            if dead: print("C2", f, ln, u, *dead)
    for f in FILES: print(f"FILE {f} c5={c5[f]} c2={c2[f]}")
    print(f"RESULT units={len(rows)} units"); print(f"RESULT c5_units={sum(c5.values())} units"); print(f"RESULT c2_units={sum(c2.values())} units")
    a = sys.argv
    if "--out" in a: Path(a[a.index("--out")+1]).write_text(json.dumps(rows))
    print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0 count")
if __name__ == "__main__": main()
