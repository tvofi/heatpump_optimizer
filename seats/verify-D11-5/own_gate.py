#!/usr/bin/env python3
"""D11-s2-01, independent. Metric: UNGATED = merges (direct) with no `gate` run at the head concluding success before merged_at, whichever
run is newest. UNPROVEN = of those, no evidence ref of ANY name, committed before the merge, that names the head (8 hex) and is a
test record (ciproxy, probe/ci, or a file/message stating PASS/rc=0 for cloud CI), and no refs/prepr-receipts entry for the head's tree.
Run: python3 own_gate.py <workdir> <clone> [--perturb]   (--perturb: every gate run read as success -> UNGATED falls to 0)
"""
import json, glob, re, subprocess, sys, calendar, time, collections
W, G = sys.argv[1:3]; PERT = "--perturb" in sys.argv
git = lambda *a: subprocess.run(["git", "-C", G, *a], capture_output=True, text=True, errors="replace").stdout.strip()
ts = lambda s: calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))
ev = json.load(open(W + "/evidence.json"))
prepr = collections.defaultdict(list)
for l in open(W + "/refs.txt"):
    m = re.search(r"refs/prepr-receipts/([0-9a-f]{40})-(.*)", l)
    if m: prepr[m[1]].append(m[2])
direct = ung = 0; unp, day, after, late = [], collections.Counter(), collections.Counter(), []
for f in sorted(glob.glob(W + "/prs/*.json")):
    p = json.load(open(f)); pr = p["pr"]; h = pr["head"]
    par = git("rev-list", "--parents", "-n1", pr["merge_commit_sha"]).split()[1:]
    if len(par) != 2 or par[1] != h: continue
    direct += 1; T = pr["merged_at"]
    g = [c for c in p["checks"] if c["name"] == "gate"]
    if PERT or any(c["conclusion"] == "success" and c["done"] and c["done"] <= T for c in g): continue
    ung += 1; day[T[:10]] += 1
    after[",".join(sorted({str(c["conclusion"]) for c in g if (c["done"] or "9") > T})) or "never ran on"] += 1
    rows = [e for e in ev if h[:8] in " ".join(e["refs"]) or h[:8] in e["msg"] or any(h[:8] in t for t in e["files"].values())]
    isrec = lambda e: re.search(r"ciproxy|probe/ci-", " ".join(e["refs"])) or re.search(r"(?i)cloud.ci|ciproxy|stand-?in|ci.receipt", e["msg"] + " ".join(e["files"]))
    rec = [e for e in rows if isrec(e)]; before = [e for e in rec if e["t"] <= ts(T)]
    tr = prepr.get(git("rev-parse", h + "^{tree}"), [])
    if rec and not before: late.append(pr["number"])
    if not before:
        unp.append((pr["number"], bool(tr)))
        red = sorted({c["name"] for c in p["checks"] if c["conclusion"] == "failure" and c["done"] and c["done"] <= T})
        prod = [x for x in git("diff", "--name-only", par[0], pr["merge_commit_sha"]).split() if x.startswith("custom_components/") and not x.endswith(".md")]
        words = (pr["body"] or "") + " ".join(c["body"] or "" for c in p["comments"] + p["reviews"])
        say = re.findall(r"(?i)[^\n.]*(?:cloud ci|stand-?in|ciproxy|admin.merge)[^\n.]*", words)
        print(f"#{pr['number']} {T} prepr={tr} prod_files={len(prod)} red={red} later_gate={[c['conclusion'] for c in g if (c['done'] or '9') > T]}")
        for e in rows[-4:]: print("     names head:", e["t"] - ts(T), "s", e["refs"][0])
        for s in say[:2]: print("     says:", s.strip()[:220])
print("UNGATED/day", dict(sorted(day.items()))); print("gate at the same head finishing after the merge:", dict(after)); print("receipt only after the merge:", late)
print(f"RESULT direct={direct} count\nRESULT ungated={ung} count\nRESULT unproven={len(unp)} count\nRESULT unproven_no_prepr={sum(not t for _, t in unp)} count")
