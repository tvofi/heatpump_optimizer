"""fetch_cache.py <repo-root> <since> <main-ref> <cache.json>: fill a policy_lint --window-cache
file's prReads in parallel (the three endpoints fetchWindow reads), keeping its pullsBySha."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

root, since, main, out = sys.argv[1:5]


def rev(r):
    return subprocess.run(["git", "-C", root, "rev-parse", "--verify", r + "^{commit}"],
                          capture_output=True, text=True).stdout.strip()


key = f"{rev(since)}..{rev(main)}"
cache = json.load(open(out))
if cache["key"] != key:
    raise SystemExit(f"key mismatch {cache['key']} vs {key}")
prs = set()
for _, ps in cache["pullsBySha"]["map"]:
    for p in (ps if isinstance(ps, list) else [ps]):
        prs.add(str(p))
R = "repos/tvofi/heatpump_optimizer"


def api(path, paged):
    last = ""
    for _ in range(4):
        cmd = ["gh", "api", "--paginate", "--slurp", path] if paged else ["gh", "api", path]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0:
            d = json.loads(r.stdout)
            return [x for page in d for x in page] if paged else d
        last = r.stderr[:200]
    raise SystemExit(f"fetch failed {path}: {last}")


def one(pr):
    p = api(f"{R}/pulls/{pr}", False)
    return pr, {"body": p.get("body") or "", "title": p.get("title") or "",
                "comments": api(f"{R}/issues/{pr}/comments?per_page=100", True),
                "reviews": api(f"{R}/pulls/{pr}/reviews?per_page=100", True)}


with ThreadPoolExecutor(8) as ex:
    reads = dict(ex.map(one, sorted(prs)))
cache["prReads"] = reads
json.dump(cache, open(out, "w"))
print(len(reads), "PRs fetched into", out)
