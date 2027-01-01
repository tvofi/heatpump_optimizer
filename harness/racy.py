"""Does git itself read the files a recording lists beyond the committed entry? Opens by `git status` right after a checkout, and once the index has settled.
usage: racy.py <repo> <sha> <recording.json> <scratch dir>"""
import json, re, subprocess, sys, time
from pathlib import Path
repo, sha, rec, tmp = sys.argv[1:]; w = Path(tmp) / "racywt"
def sh(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)
sh("git", "-C", repo, "worktree", "add", "-q", "--detach", str(w), sha)
def opens():
    sh("strace", "-f", "-e", "trace=open,openat", "-o", f"{tmp}/racy.tr", "git", "status", "--short", cwd=w)
    got = set()
    for l in open(f"{tmp}/racy.tr", errors="replace"):
        m = re.search(r'open(?:at)?\((?:AT_FDCWD, )?"([^"]+)".*= \d+', l)
        if m and not m[1].startswith("/") and "O_DIRECTORY" not in l and (w / m[1]).is_file(): got.add(m[1])
    return got
a = opens(); time.sleep(2); b = opens(); time.sleep(2); c = opens()
tracked = set(sh("git", "-C", repo, "ls-tree", "-r", "--name-only", sha).stdout.splitlines())
r = json.load(open(rec)); seen = set(r["files"]) | set(r["inert_reads"]); miss = set(open(rec + ".missing").read().split("\n"))
print("tracked", len(tracked), "| recording read", len(seen & tracked), "| tracked and not read", len(tracked - seen), sorted(tracked - seen)[:12])
for n, s in (("git status, first after checkout", a), ("second", b), ("third", c)): print(n, "opens", len(s & tracked), "tracked files;", len(miss & s), "of the", len(miss), "missing")
print("missing and not opened by git status:", len(miss - a), sorted(miss - a)[:40])
sh("git", "-C", repo, "worktree", "remove", "--force", str(w))
