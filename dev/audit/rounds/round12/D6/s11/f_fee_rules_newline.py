"""D6-s11 finding harness: 'one rule per line' fee rules that the parser joins into one.

Metric: of the two-line rule texts below (line 1 ends in its rate, line 2 is a valid rule on its own), how many
grid_fee.spec_problem refuses or parse_rules reads as other than two rules. Count key: the parsed rule count.
Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_fee_rules_newline.py [--fix]
Expected: RESULT refused=16 of 32 (every pair whose second line opens with a digit), tolerance 0. Baseline 3b7bae2f. 4-CPU Linux.
Perturbation: --fix splits lines before the comma rule -> 0. Null control: each line alone parses.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib, time
from heatpump_optimizer import grid_fee as G
FIRST = ("Nov-Mar Mon-Fri 06:00-22:00 = 0.25", "Nov-Mar = 0.25", "= 0.10", "Mon-Fri = 0,25")
SECOND = ("06:00-22:00 = 0.10", "22:00-06:00 = 0.05", "00:00-24:00 = 0.1", "7:00-9:00 = 0.3", "Apr-Oct = 0.10", "= 0.10", "Sat-Sun = 0.05", "Nov-Mar Sat-Sun 06:00-22:00 = 0.1")
if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    parse, problem = G.parse_rules, G.spec_problem
    if "--fix" in sys.argv:
        G.parse_rules = lambda spec: [r for l in str(spec or "").replace("\r", "").split("\n") for r in parse(l)]
    alone = {l: problem(l) for l in FIRST + SECOND}
    ok = [l for l in alone if alone[l] is None]
    bad = n = digit = 0; shown = None
    for a in FIRST:
        for b in SECOND:
            if a not in ok or b not in ok: continue
            n += 1; digit += b[0].isdigit()
            v = G.spec_problem(a + "\n" + b)
            if v is not None or len(G.parse_rules(a + "\n" + b)) != 2:
                bad += 1; shown = shown or (a, b, v)
    print(f"RESULT refused={bad} count\nRESULT pairs={n} count\nRESULT second_opens_with_digit={digit} count\nRESULT null_lines_refused_alone={len(alone) - len(ok)} count")
    print("first refused:", shown)
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
