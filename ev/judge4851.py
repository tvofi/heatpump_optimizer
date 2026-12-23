"""Judges the captured fixtures of three trees with env_drift.py's own functions.

usage: judge4851.py <tree of #4851> <tree of #4852> <capture #4808> <capture #4852> <capture #4851>
"""
import json, os, sys
top, below, c0, c1, c2 = sys.argv[1:]
sys.path[:0] = [top + "/tests"]
import env_drift as e
cap = [json.load(open(p)) for p in (c0, c1, c2)]
text = open(os.path.join(top, e.CLAIM_FILE)).read()
claims = e.parse_claim_map(text)
under = e.parse_claim_map(open(os.path.join(below, e.CLAIM_FILE)).read())
print("claims at #4851:", sorted(claims))
print("# A. #4851 against #4808 (main without either claim): both reasons")
n, hit, _ = e.judge_drift(cap[2], cap[0], claims, {}, "#4808")
print("RESULT A unclaimed", n, "claimed", len(hit))
own = e.authored_claims(claims, under)
print("# B. #4851 against #4852 (main once #4852 has merged): only the claims this branch wrote:", sorted(own))
n, hit, _ = e.judge_drift(cap[2], cap[1], own, {}, "#4852")
print("RESULT B unclaimed", n, "claimed", len(hit), "authored but unmoved", sorted(set(own) - set(hit)))
print("# C. control: B with coord_dhw's claim removed")
n, hit, _ = e.judge_drift(cap[2], cap[1], {k: v for k, v in own.items() if k != "coord_dhw"}, {}, "#4852")
print("RESULT C unclaimed", n, "claimed", len(hit))
