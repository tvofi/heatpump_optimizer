#!/usr/bin/env python3
"""D11-s2-02, independent. Metric: a merge is UNREVIEWED when its own range (commits of head not in merge_commit^1) holds no commit
named by a `Fix review: merge <sha>` recorded BEFORE the merge, in any PR comment/review or in any origin ref whatever its name
(evidence.json). Batch members lie in the range, so a member's verdict counts. PARTIAL: some verdict, but authored (non-merge)
commits remain that no verdicted commit contains. BLOCKED: newest verdict on a range commit before the merge is `blocked`.
Needs every window pull request's head: git fetch origin '+refs/pull/<n>/head:refs/prh/<n>' in <clone>.
Run: python3 own_verdict.py <workdir> <clone> [--perturb]   (--perturb: one hex digit of every verdict SHA changed -> UNREVIEWED rises to all)
"""
import json, glob, re, subprocess, sys, calendar, time, importlib.util
W, G = sys.argv[1:3]; PERT = "--perturb" in sys.argv
git = lambda *a: subprocess.run(["git", "-C", G, *a], capture_output=True, text=True, errors="replace").stdout
ts = lambda s: calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))
V = re.compile(r"Fix review:\W{0,6}(merge|blocked)\W{1,6}([0-9a-f]{8,40})\b", re.I)
fix = lambda s: (("0" if s[0] != "0" else "1") + s[1:]) if PERT else s
ev = []
for e in json.load(open(W + "/evidence.json")):
    for src in [e["msg"], *e["files"].values()]:
        m = re.search(r"^\W*" + V.pattern, src, re.I | re.M)          # the first verdict line of a document is its verdict
        if m: ev.append((e["t"], m[1].lower(), fix(m[2].lower()), e["refs"][0]))
def exempt(p):
    r, t = p["pr"]["head_ref"], p["pr"]["title"]
    return p["pr"]["author"] == "dependabot[bot]" or "selftest-absorb" in r or "ha-typing" in r or r.startswith(("record/", "records/")) or t.startswith("record:")
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
n = 0; un, part, blk, late, word = [], [], [], [], []
for f in sorted(glob.glob(W + "/prs/*.json")):
    p = json.load(open(f)); pr = p["pr"]
    if exempt(p): continue
    n += 1; T = ts(pr["merged_at"])
    if subprocess.run(["git", "-C", G, "cat-file", "-e", pr["head"] + "^{commit}"]).returncode: sys.exit(f"missing head of #{n}: fetch refs/pull/*/head first")
    rng = git("rev-list", pr["head"], "--not", pr["merge_commit_sha"] + "^1").split()
    base = pr["merge_commit_sha"] + "^1"
    if not rng:   # batched: main already holds the head; take main as it stood when the pull request was opened
        base = git("rev-list", "--first-parent", "-n1", "--before=" + pr["created_at"], BASE).strip()
        rng = git("rev-list", pr["head"], "--not", base).split()
    own = [(ts(c["at"]), m[1].lower(), fix(m[2].lower()), "PR:" + c["user"]) for c in p["comments"] + p["reviews"] if c["at"] and c["user"] != pr["author"] for m in V.finditer(c["body"] or "")]
    hits = sorted((t, k, next(r for r in rng if r.startswith(s)), ref) for t, k, s, ref in ev + own if any(r.startswith(s) for r in rng))
    pre = [h for h in hits if h[0] <= T]; good = [h for h in pre if h[1] == "merge"]
    if good and all(h[3] == "PR:tvofi" for h in good): word.append(pr["number"])
    if not good:
        un.append(pr["number"])
        if any(h[1] == "merge" for h in hits): late.append(pr["number"])
    else:
        left = git("rev-list", "--no-merges", pr["head"], "--not", base, *{h[2] for h in good}).split()
        if left: part.append((pr["number"], len(left)))
    if pre and pre[-1][1] == "blocked": blk.append(pr["number"])
    if not good or pr["number"] in (4801, 4954, 4957, 4959, 4965, 4968, 4971, 4973, 4974, 4977):
        print(f"#{pr['number']} range={len(rng)} merged={T} {'UNREVIEWED' if not good else 'left=' + str(len(left))}")
        for h in hits[-6:]: print("    ", h[0] - T, "s", h[1], h[2][:10], h[3][:90])
        if good:
            for c in left[:12]: print("       LEFT", git("log", "-1", "--format=%h %an %s", c).strip()[:130], "|", git("show", "--shortstat", "--format=", c).strip())
print("ONLY-IN-TVOFI-TEXT", word); print("PARTIAL", part); print("UNREVIEWED", un, "verdict only after the merge:", late); print("NEWEST-BLOCKED", blk)
print(f"RESULT nonexempt={n} count\nRESULT unreviewed={len(un)} count\nRESULT partial={len(part)} count\nRESULT newest_blocked={len(blk)} count\nRESULT verdict_rows={len(ev)} count")
