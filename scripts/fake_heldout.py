"""fake_heldout.py EVIDENCE DIR SEED: a planted test of heldout.py. A quarter of the OPEN fixing pull requests is moved to DIR/held, the rest to DIR/open."""
import json, os, random, sys
ev, d, s = sys.argv[1:4]; R = [json.loads(l) for l in open(ev + "/data/defects.jsonl")]; q = sorted({min(r["prs"]) for r in R if r["prs"]}); h = set(random.Random(int(s)).sample(q, len(q) // 4))
for n, f in (("held", lambda r: r["prs"] and min(r["prs"]) in h), ("open", lambda r: not (r["prs"] and min(r["prs"]) in h))):
    os.makedirs(f"{d}/{n}/data", exist_ok=True); open(f"{d}/{n}/data/defects.jsonl", "w").writelines(json.dumps(r) + "\n" for r in R if f(r))
    for x in os.listdir(ev + "/data"):
        if x.startswith("panel") and not os.path.exists(f"{d}/{n}/data/{x}"): os.symlink(os.path.abspath(f"{ev}/data/{x}"), f"{d}/{n}/data/{x}")
