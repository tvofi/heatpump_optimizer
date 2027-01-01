"""D14-s1: N-stamp-claim-conflict. A claim-carrying branch forked before a claim-deleting stamp must merge.
Metric: refused = branch shapes merge_claim_file refuses after a release stamp emptied the list main held at the fork.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/claim_merge.py [--perturb] [--null]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: refused=0; --perturb: 4; --null (two releases each adding claims, must refuse): refused=1 (exact).
Hooked: tests/env_drift.py:merge_claim_file. Perturbation (in memory): _stamp_emptied_side answers False (the blanket stamp guard).
Machine: box B7. Counts only.
"""
import hdr, sys
import env_drift as E
if "--perturb" in sys.argv: E._stamp_emptied_side = lambda *a: False
T = lambda v, *c: "# Scenarios this branch deliberately moves, one name per line.\n#\n# claims-for: %s\n" % v + "".join(x + "\n" for x in c)
held = "valve_storage_small_tank # held at the fork"
shapes = {"adds one": (T("6.3.16", held), T("6.3.16", held, "away_mode # new"), T("6.3.17")),
 "adds two": (T("6.3.16", held), T("6.3.16", held, "away_mode # n", "winter_flat # m"), T("6.3.17")),
 "drops held, adds one": (T("6.3.16", held), T("6.3.16", "away_mode # new"), T("6.3.17")),
 "stamp then a new claim on main": (T("6.3.16", held), T("6.3.16", held, "away_mode # new"), T("6.3.17", "winter_flat # main's"))}
if "--null" in sys.argv: shapes = {"two releases": (T("6.3.16"), T("6.3.16", "away_mode # a"), T("6.3.17", "winter_flat # b"))}
r = 0
for k, (b, o, t) in shapes.items():
    m = E.merge_claim_file(b, o, t); r += m is None; print("SEAM", k, "refused" if m is None else sorted(E.parse_claim_map(m)))
print(f"RESULT refused={r} shapes"); hdr.tail()
