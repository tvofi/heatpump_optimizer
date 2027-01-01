"""Behaviour-equal twins of the mutants only tests/structure.py kills.

metric: twins alive after every reaching section: the branch is switched off but every symbol stays referenced, so only a behaviour check can object
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/twins.py   (rewrites ~/s4work/inv.json and plans.bin, idempotent)
expected: 13 twins, all swappable; baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import ast, json, marshal, os, re, sys
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]
import forkdrive as fd
W = os.path.expanduser("~/s4work/"); inv = [s for s in json.load(open(W + "inv.json")) if not s.get("twin")]; plans = marshal.load(open(W + "plans.bin", "rb"))
by = {s["key"]: s for s in inv}; made = []
for l in open(W + "tdisk/a.jsonl"):
    r = json.loads(l)
    if r["res"] != "killed" or r["script"] != "tests/structure.py" or "TYPE_CHECKING" in by[r["key"]]["old"]: continue
    s = dict(by[r["key"]]); o = s["old"]; pad = o[: len(o) - len(o.lstrip())]
    if s["kind"] == "GUARD_OFF": s["new"] = pad + re.sub(r"^(if|elif) (.*):\s*$", r"\1 (\2) and False:", o.strip())
    else: s["new"] = pad + "return (" + o.strip()[7:] + ") and None"
    s.update(key=s["key"] + " twin", twin=True, killer=None, triage=None)
    p = fd.swap_plan(s); plans[s["key"]] = marshal.dumps(p if p is None or p == "same" else list(p.items())); made.append(s)
json.dump(inv + made, open(W + "inv.json", "w")); marshal.dump(plans, open(W + "plans.bin", "wb"))
for s in made: print(s["key"].split("/")[-1], s["new"].strip(), type(marshal.loads(plans[s["key"]])).__name__)
print("RESULT twins", len(made))
