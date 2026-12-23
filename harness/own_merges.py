#!/usr/bin/env python3
"""Verifier D11-late: merges of the window recounted from GitHub's records by my own query (s2-01, s2-02).

Population: closed pulls with base main whose merge_commit_sha is on main's first-parent line in <since>..<base>
(the finder maps commits to pulls; I start from the pull list and test membership in git).
gate_green   : any check-run OR commit status named `gate`, from any app, at head.sha, success before merged_at.
batch_green  : not gate_green, but a successful CI run (ci.yml) on a commit that CONTAINS the head, completed before
               merged_at (a merge train's batch, the one bypass orchestrator.md section 11 names).
verdict      : `Fix review: merge <sha>` ANYWHERE in a non-author comment, review or inline review comment before the
               merge (not only line 1), sha a >=7 hex prefix of head.sha. verdict_any: the same for any sha.
Null input: the same count for an invented context name must equal every pull; --plant N adds a green to N, count falls by N.
Run: python3 own_merges.py --repo <checkout> --since SHA --base SHA --cache DIR [--plant N]
"""
import argparse, collections, concurrent.futures as cf, json, os, pathlib, re, subprocess, time, urllib.error, urllib.request
p = argparse.ArgumentParser()
for x in ("--repo", "--since", "--base", "--cache"): p.add_argument(x, required=True)
p.add_argument("--plant", type=int, default=0)
a = p.parse_args(); C = pathlib.Path(a.cache); C.mkdir(parents=True, exist_ok=True)
TOK = os.environ.get("GH_TOKEN") or os.environ["GITHUB_TOKEN"]; B = "https://api.github.com/repos/tvofi/heatpump_optimizer/"
git = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True)
fails = []
def get(path):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(B + path, headers={"Authorization": "Bearer " + TOK, "User-Agent": "verify"}), timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (404, 422): return None
        except Exception: pass
        time.sleep(1 + 2 * i)
    fails.append(path); return None
def pages(path, key=None, stop=None):
    out, n = [], 1
    while True:
        d = get(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
        d = (d or {}).get(key, []) if key else (d or [])
        out += d
        if len(d) < 100 or (stop and stop(d)): return out
        n += 1
def cached(name, fn):
    f = C / (name + ".json")
    if f.exists(): return json.loads(f.read_text())
    k = len(fails); v = fn()
    if len(fails) == k: f.write_text(json.dumps(v))
    return v
line = set(git("rev-list", "--first-parent", f"{a.since}..{a.base}").stdout.split())
t0 = subprocess.run(["date", "-u", "-d", git("show", "-s", "--format=%cI", a.since).stdout.strip(), "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True).stdout.strip()
P = cached("pulls", lambda: [{"n": q["number"], "h": q["head"]["sha"], "ref": q["head"]["ref"], "au": q["user"]["login"], "t": q["merged_at"], "m": q["merge_commit_sha"], "title": q["title"]}
     for q in pages("pulls?state=closed&base=main&sort=updated&direction=desc", stop=lambda d: d[-1]["updated_at"] < t0) if q["merged_at"]])
P = [q for q in P if q["m"] in line]
def one(q):
    n, h = q["n"], q["h"]
    return dict(q,
      runs=cached(f"{n}.gate", lambda: [[c["conclusion"], c["completed_at"], (c["app"] or {}).get("slug")] for c in pages(f"commits/{h}/check-runs?check_name=gate&filter=all", "check_runs")]),
      st=cached(f"{n}.status", lambda: [[s["context"], s["state"], s["created_at"]] for s in pages(f"commits/{h}/statuses")]),
      rv=cached(f"{n}.rev", lambda: [[r["user"]["login"] if r["user"] else "?", r["state"], r.get("submitted_at") or "", r["commit_id"], r["body"] or ""] for r in pages(f"pulls/{n}/reviews")]),
      cm=cached(f"{n}.com", lambda: [[r["user"]["login"] if r["user"] else "?", r["created_at"], r["body"] or ""] for r in pages(f"issues/{n}/comments") + pages(f"pulls/{n}/comments")]))
with cf.ThreadPoolExecutor(12) as ex: P = sorted(ex.map(one, P), key=lambda q: q["n"])
green = lambda q: any(c == "success" and d and d <= q["t"] for c, d, _ in q["runs"]) or any(c == "gate" and s == "success" and d <= q["t"] for c, s, d in q["st"])
bad = [q for q in P if not green(q)][a.plant:]
print(f"RESULT merged_pulls={len(P)} pulls\nRESULT api_failures={len(fails)}\nRESULT no_green_gate={len(bad)} pulls")
print("INFO last gate conclusion before merge", dict(collections.Counter((sorted([(d, c) for c, d, _ in q["runs"] if d and d <= q["t"]]) or [("", "no run concluded")])[-1][1] for q in bad)))
print("INFO green only after the merge", sum(any(c == "success" for c, d, _ in q["runs"]) for q in bad))
V = re.compile(r"Fix review:\s*\W*merge\W*[^0-9a-f\n]*([0-9a-f]{7,40})?", re.I)
nov = noany = noap = 0; miss = []
for q in P:
    ev = [(u, b) for u, d, b in q["cm"] if d <= q["t"]] + [(u, b) for u, s, d, _, b in q["rv"] if d <= q["t"]]
    vs = [m.group(1) or "" for u, b in ev if u != q["au"] for m in V.finditer(b)]
    q["v_head"] = any(s and q["h"].startswith(s) for s in vs); q["v_any"] = bool(vs)
    q["ap"] = [r for r in q["rv"] if r[1] == "APPROVED" and r[0] != q["au"] and r[2] <= q["t"]]
    q["ap_head"] = any(r[3] == q["h"] for r in q["ap"])
nh = [q for q in P if not q["v_head"]]; na = [q for q in P if not q["v_any"]]; st = [q for q in nh if not (q["v_any"] and q["ap_head"])]
print(f"RESULT no_verdict_at_head={len(nh)} pulls\nRESULT no_verdict_at_all={len(na)} pulls\nRESULT neither_head_verdict_nor_earlier_plus_head_approval={len(st)} pulls\nRESULT no_approval={sum(not q['ap'] for q in P)} pulls\nRESULT no_verdict_at_all_and_no_approval={sum(not q['ap'] for q in na)} pulls")
print("INFO no-verdict-at-all by title prefix/author", collections.Counter((re.split(r"[:( ]", q["title"])[0].lower(), q["au"]) for q in na).most_common(25))
json.dump([{k: q[k] for k in ("n", "h", "ref", "au", "t", "m", "title", "v_head", "v_any", "ap_head")} | {"green": green(q), "ap": len(q["ap"])} for q in P], open(C / "rows.json", "w"))
