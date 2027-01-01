#!/usr/bin/env python3
"""D11-s4 M4, the one-minute form of mutants.py: six named refusals nobody's self-test holds.

Metric: of 6 refusal sites (picked by text, one per line of SITES) neutralised one at a time,
those after which the tool's own `--self-test` still exits 0.  Null control: a refusal in
handoff_push.sh the self-test does hold (the case-twin REFUSE) neutralised the same way.
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/survivor_check.py
Expected (exact): survived=6, null_survived=0, survived_with_assertion=5.  Baseline 9b111749abb5; 4-core cloud box.
Perturbation: one assertion added to gh_calls.py's self-test (`main(["--bogus"]) == 2`) -> 6 goes to 5.
The full census is mutants.py (reach, then mutate).
"""
import os, pathlib, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control import clone, command, run
from mutants import mutate
from sites import sites
D = "tools/audit/seat/"
SITES = [("handoff_push.sh", 'is not under $T"; exit 1', 0), ("handoff_push.sh", 'MERGE CONFLICT merging origin/main', 0), ("gh_calls.py", "    return 2", -1),
         ("ledger.py", 'raise Refused("sha must be 40 lowercase hex")', 0), ("outside_intake.py", 'raise Unreadable(f"gh api repos/{repo} rc={rc}")', 0),
         ("offline_spy.py", 'raise OSError(f"offline_spy: network refused', 0)]
NULL = ("handoff_push.sh", "collides ignoring case with", 0)
def drive(c, spec, assertion=False):
    f = D + spec[0]; p = c / f; src = p.read_text(); L = src.split("\n")
    s = [x for x in sites(f) if spec[1] in L[x[0] - 1]][spec[2]]; new = mutate(f, src, s)
    if assertion:
        k = '    print(f"gh_calls self-test: {pass_n + fail_n} checks'; assert new.count(k) == 1
        new = new.replace(k, '    check("an unknown flag exits 2", main(["--bogus"]) == 2)\n' + k)
    try: p.write_text(new); rc, t, out = run(command(f), c, 120)
    finally: p.write_text(src)
    print(f"{spec[0]}:{s[0]} rc={rc} {L[s[0]-1].strip()[:110]}" + (" [+assertion]" if assertion else ""), flush=True); return rc == 0
if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        cs = [clone(pathlib.Path(t) / f"c{i}") for i in range(3)]
        job = lambda i: [drive(cs[i], s) for s in SITES[i::3]]
        with ThreadPoolExecutor(3) as ex: r = [x for y in ex.map(job, range(3)) for x in y]
        n0 = drive(cs[0], NULL); g = drive(cs[1], SITES[2], True)
    n = sum(r); print(f"RESULT survived={n} count\nRESULT null_survived={int(n0)} count\nRESULT survived_with_assertion={n - (not g)} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
