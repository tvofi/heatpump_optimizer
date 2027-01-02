"""Commits 1, 3 and 4 of the prototype on SOLVE-RECORD's head: same plan to the bit, and what the reference's own walk saves. set.py OUT"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
SET = "clip,refill,surv,ref,refd,anc"
J = [("2z 500 l set valve dhw", "moderate"), ("2z direct slab", "cold"), ("1z 500 l dhw", "moderate"), ("3 groups dhw", "cold"),
     ("2z wood tank dhw", "cold"), ("2z small pump valve dhw", "cold"), ("2z no tank dhw", "flat"), ("2z combi dhw", "flat"), ("1z small pump", "flat"), ("1z no tank", "negative")]
def go(j):
    arm, c = j
    os.environ["DOB"] = arm
    import lived, equal
    kept, one = {}, lived.one
    def keep(job): kept["r"] = one(job); return kept["r"]
    lived.one = keep
    try: r = equal.one((*c, 0, dict(mode="plan", step=15, every=30, hours=24, day_temp=21.0, by_target=False, label="equal")))
    finally: lived.one = one
    return dict(arm=arm, hash=kept["r"]["hash"], saving=kept["r"]["saving"], **r)
if __name__ == "__main__":
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex, open(sys.argv[1], "w") as f:
        for r in ex.map(go, [(a, c) for c in J for a in ("", SET)]): f.write(json.dumps(r) + "\n"); f.flush()
    print("finished", flush=True)
