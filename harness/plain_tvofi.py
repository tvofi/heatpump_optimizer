"""What the plain `tvofi` commits of merged pull requests are. usage: plain_tvofi.py <dir holding seats.py> <pr>..."""
import sys, collections, concurrent.futures as cf
sys.path.insert(0, sys.argv[1]); import seats
def one(n):
    p = seats.gh(f"repos/{seats.REPO}/pulls/{n}"); base = seats.gh(f"repos/{seats.REPO}/commits/{p['merge_commit_sha']}")["parents"][0]["sha"]
    return n, [(len(c["parents"]) > 1, c["commit"]["message"].split("\n")[0][:80]) for c in seats.pages(f"compare/{base}...{p['head']['sha']}", "commits") if c["commit"]["committer"]["name"] == "tvofi"]
with cf.ThreadPoolExecutor(4) as ex:
    for n, l in ex.map(one, sys.argv[2:]):
        c = collections.Counter("merge" if m else "drop claims" if "claims main already" in s else "row" if "delivery row" in s else "other" for m, s in l)
        print(n, len(l), dict(c), [s for m, s in l if not m][:2])
