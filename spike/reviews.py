"""Approvals and verdict texts on GitHub for the 27 merges -> reviews.json"""
import json, subprocess, sys, concurrent.futures as cf
repo, facts, out = sys.argv[1:]
def g(u):
    return json.loads(subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/{u}"], cwd=repo, capture_output=True, text=True).stdout or "[]")
P = json.load(open(facts))
def one(p):
    rv = [dict(u=r["user"]["login"], st=r["state"], at=r["submitted_at"], c=r["commit_id"], b=r["body"]) for r in g(f"pulls/{p['n']}/reviews?per_page=100")]
    cm = [dict(u=c["user"]["login"], at=c["created_at"], b=c["body"]) for c in g(f"issues/{p['n']}/comments?per_page=100")]
    return p["n"], dict(reviews=rv, comments=cm)
with cf.ThreadPoolExecutor(6) as ex: R = dict(ex.map(one, P))
json.dump(R, open(out, "w"), indent=1)
for n, r in R.items():
    print("==", n)
    for x in r["reviews"]: print("  R", x["u"], x["st"], x["at"], x["c"][:8], "|", x["b"][:420].replace("\n", " / "))
    for x in r["comments"]:
        if "review" in x["b"].lower(): print("  C", x["u"], x["at"], "|", x["b"][:200].replace("\n", " / "))
