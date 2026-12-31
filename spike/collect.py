"""Facts of the replayed merges, from origin only: pull data, own commits, claims. Writes facts.json."""
import json, subprocess, sys, re, concurrent.futures as cf
repo = sys.argv[1]
def sh(*a):
    return subprocess.run(a, cwd=repo, capture_output=True, text=True).stdout
SEVEN = [4967, 4962, 4958, 5017, 5019, 5016, 5021]
last, n = [], 0
for l in sh("git", "log", "--first-parent", "-60", "--format=%H %s", "origin/main").splitlines():
    m = re.match(r"(\w+) Merge pull request #(\d+) from (\S+)", l)
    if m and len(last) < 20:
        last.append(int(m[2]))
def pull(n):
    d = json.loads(sh("gh", "api", f"repos/tvofi/heatpump_optimizer/pulls/{n}"))
    return {k: v for k, v in dict(n=n, head=d["head"]["sha"], ref=d["head"]["ref"], user=d["user"]["login"], merged=d["merged_at"],
        merge=d["merge_commit_sha"], title=d["title"]).items()}
with cf.ThreadPoolExecutor(8) as ex:
    P = list(ex.map(pull, SEVEN + last))
sh("git", "fetch", "-q", "--no-tags", "origin", *[f"+refs/pull/{p['n']}/head:refs/y/{p['n']}" for p in P])
for p in P:
    base = sh("git", "rev-parse", p["merge"] + "^1").strip()
    own = []
    for l in sh("git", "log", "--format=%H%x09%P%x09%an%x09%cn%x09%cI%x09%s", f"{base}..{p['head']}").splitlines():
        h, par, an, cn, ci, s = l.split("\t", 5)
        own.append(dict(h=h, parents=len(par.split()), an=an, cn=cn, ci=ci, s=s))
    p["own"] = own
    p["seven"] = p["n"] in SEVEN
json.dump(P, open(sys.argv[2], "w"), indent=1)
for p in P:
    print(p["n"], p["ref"], p["user"], p["merged"], "own", len(p["own"]), "merges", sum(c["parents"] > 1 for c in p["own"]),
          sorted({c["an"] for c in p["own"]}), sep=" | ")
