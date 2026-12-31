"""The table of RESULT.md, from the RESULT lines the runs printed."""
import json, os, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cases import CASES
O = os.path.expanduser("~/out/"); g = lambda t, c: next((json.loads(l[7:]) for l in open(O + f"{t}-{c}.txt") if l.startswith("RESULT")), None) if os.path.exists(O + f"{t}-{c}.txt") else None
print("| Case | Needs | Tank at return, main | with the repair | Room at return, main / repair | Cost, main / repair | Starts, main / repair | Switchings |\n|---|---|---|---|---|---|---|---|")
for c in CASES:
    b, h = g("base", c), g("head", c)
    if b and h: print(f"| {c} | {b['need']} | {b['tank']} | {h['tank']} | {b['room']} / {h['room']} | {b['cost']} / {h['cost']} | {b['starts']} / {h['starts']} | {h['flips']} |")
