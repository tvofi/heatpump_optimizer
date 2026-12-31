"""heads.py ROWS OUT: {head: test scripts at tests/ it edits}; a merged head is compared with main just before the merge that brought it in."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True)
R = json.load(open(sys.argv[1])); FP = g("rev-list", "--first-parent", "--reverse", "--since=2026-11-20", "origin/main").stdout.split()
anc = lambda a, b: g("merge-base", "--is-ancestor", a, b).returncode == 0
def one(x):
    h = x["head"]
    if x["event"] == "push": b = h + "^"
    else:
        m = "origin/main"
        if anc(h, m):
            lo, hi = 0, len(FP) - 1
            while lo < hi:
                k = (lo + hi) // 2
                if anc(h, FP[k]): hi = k
                else: lo = k + 1
            m = FP[lo] + "^"
        b = g("merge-base", m, h).stdout.strip()
    r = g("diff", "--name-only", b, h)
    return h, [f for f in r.stdout.split() if f.startswith("tests/") and f.count("/") == 1] if r.returncode == 0 and b else None
with ThreadPoolExecutor(4) as e: out = dict(e.map(one, R))
json.dump({k: v for k, v in out.items() if v is not None}, open(sys.argv[2], "w")); print(len(out), "heads,", sum(v is None for v in out.values()), "unknown")
