#!/usr/bin/env python3
"""D11.M3 conformance: one fraction per obligation over every merged pull request of the window.

Reads the cache fetch_window.py writes (GitHub's own records). Metric per obligation = pulls satisfying it / pulls owing it.
 gate_ever_green a `gate` check-run at the merged head concluded success and completed before merged_at (any, not the latest)
 gate_latest     the latest `gate` run completed before merged_at concluded success
 verdict         a `Fix review: merge <head>` line, by .claude/workflows/web-fix-wave.js:VERDICT_RE (read from the tree,
                 never copied), first line of an issue comment or review, posted before merged_at by a login != author
 approval        an APPROVED review by a login != author; _at_head when its commit_id is the merged head
 verdict_carried as verdict, or on an earlier head from which only merges of main and bot commits lead to the merged head
 verdict_or_approval  verdict_carried, or any earlier `merge` verdict with an approval at the merged head (app_approve.sh --carry)
 contract_first  the first (by started_at) `pr-contract / pr-contract` run at the merged head concluded success
 red_answered    of pulls with a failed check of gate.py:REQUIRED (its own verdicts `gate`/`pr-contract` apart) at the head before
                 the merge: `## Red checks` names every one (policy_lint.mjs:checkPrBody's substring rule)
 record_line     the pull's number appears in a #3394 comment
Perturbation: --mangle-verdict N (one verdict comment moved outside the grammar): verdict falls by exactly 1 per N;
 --drop-check NAME (records without that check): gate_ever_green falls to 0 for `gate`.
Run (export root): python3 dev/audit/rounds/round12/D11/s2/conformance.py --cache DIR [--list OBLIGATION]
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; window v10.0.0..baseline; counts, contention-immune.
"""
import envtail  # thread pin and the contract's tail lines
import argparse, collections, json, pathlib, re, subprocess, sys
sys.path.insert(0, "tools/ci"); import gate as GATE  # tools/ci/gate.py:REQUIRED, the required set at the baseline
p = argparse.ArgumentParser(); p.add_argument("--cache", required=True); p.add_argument("--list"); p.add_argument("--mangle-verdict", type=int, default=0); p.add_argument("--drop-check"); p.add_argument("--by-class", action="store_true")
a = p.parse_args(); C = pathlib.Path(a.cache); W = json.loads((C / "window.json").read_text())
src = pathlib.Path(".claude/workflows/web-fix-wave.js").read_text()
m = re.search(r"const VERDICT_RE = new RegExp\((.*?)\n\)", src, re.S)
VR = re.compile("".join(re.findall(r"`([^`]*)`", m.group(1))).replace("\\\\", "\\"))
REQ = set(GATE.REQUIRED["pr"]) | set(GATE.REQUIRED["pr-cc"])
J = lambda n, k: json.loads((C / f"{n}.{k}.json").read_text())
rec = C / "3394.comments.json"
recs = " ".join(c["body"] or "" for c in json.loads(rec.read_text())) if rec.exists() else ""
def carried(n, s, h):
    f = C / f"{n}.cmp.{s[:12]}.json"
    if not f.exists():
        r = subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/compare/{s}...{h}", "--jq", "{status,commits:[.commits[]|{p:(.parents|length),m:.commit.message[:60],a:.commit.author.name}]}"], capture_output=True, text=True)
        f.write_text(r.stdout if r.returncode == 0 else '{"status":"gone","commits":[]}')
    d = json.loads(f.read_text())
    return d["status"] == "ahead" and all(c["p"] > 1 or "bot" in c["a"] or c["m"].startswith("ci: ") for c in d["commits"])
rows = []; mang = a.mangle_verdict
for n in sorted({c["pr"] for c in W["commits"] if c["pr"]}):
    q = J(n, "pull"); h = q["head"]["sha"]; au = q["user"]["login"]; t = q["merged_at"]
    ck = [c for c in J(n, "checks") if c["name"] != a.drop_check]
    ev = [(c["created_at"], c["user"]["login"], c["body"] or "") for c in J(n, "comments")] + [(r["submitted_at"], r["user"]["login"], r["body"] or "") for r in J(n, "reviews") if r.get("submitted_at") and r["user"]]
    V = []
    for d, u, b in sorted(ev):
        g = VR.match(b.split("\n")[0].strip()) if b else None
        if g and g.group(1):
            if mang and g.group(2) == h and u != au: mang -= 1; continue
            V.append((d, u, g.group(2)))
    ap = [r for r in J(n, "reviews") if r["state"] == "APPROVED" and r["user"] and r["user"]["login"] != au and r["submitted_at"] <= t]
    by = collections.defaultdict(list)
    for c in ck:
        if c["started_at"]: by[c["name"]].append(c)
    for v in by.values(): v.sort(key=lambda c: (c["started_at"], c["id"]))
    g = [c for c in by.get("gate", []) if c["completed_at"] and c["completed_at"] <= t]
    pc = by.get("pr-contract / pr-contract") or []
    red = sorted({c["name"] for c in ck if c["conclusion"] in ("failure", "timed_out") and c["completed_at"] <= t and c["name"] in REQ and not c["name"].startswith("pr-contract")})
    sec = re.search(r"^## Red checks\s*\n(.*?)(?=^## |\Z)", q["body"] or "", re.S | re.M); sec = sec.group(1) if sec else ""
    f = J(n, "files")
    rows.append(dict(n=n, author=au, title=q["title"], merged_by=(q["merged_by"] or {}).get("login"), head=h[:9], merged_at=t,
        verdict_or_approval=None, prod=any(x.startswith("custom_components/") for x in f), nfiles=len(f), red=red,
        gate_latest=bool(g) and g[-1]["conclusion"] == "success", gate_ever_green=any(c["conclusion"] == "success" for c in g), gate_state=[c["conclusion"] for c in by.get("gate", [])],
        verdict=any(s == h and u != au and d <= t for d, u, s in V), verdict_carried=any(u != au and d <= t and (s == h or carried(n, s, h)) for d, u, s in V), verdict_any=bool(V), verdict_by=sorted({u for _, u, _ in V}),
        approval=bool(ap), approval_at_head=any(r["commit_id"] == h for r in ap), approvers=sorted({r["user"]["login"] for r in ap}),
        contract_first=bool(pc) and pc[0]["conclusion"] == "success", contract_ran=bool(pc),
        red_answered=(all((x in sec or x.split(" / ")[-1] in sec) for x in red) if red else None),
        record_line=bool(re.search(rf"(?:#|pull/){n}\b", recs))))
for r in rows: r["verdict_or_approval"] = r["verdict_carried"] or (r["verdict_any"] and r["approval_at_head"])
N = len(rows); print(f"RESULT merged_pulls={N} pulls")
for k in ("gate_ever_green", "gate_latest", "verdict", "verdict_carried", "verdict_or_approval", "verdict_any", "approval", "approval_at_head", "contract_ran", "contract_first", "red_answered", "record_line"):
    own = [r for r in rows if r[k] is not None]; print(f"RESULT {k}={sum(r[k] for r in own)}/{len(own)} pulls")
m = [r for r in rows if not r["verdict_or_approval"]]
print(f"RESULT no_verdict={len(m)} pulls\nRESULT no_verdict_touching_production={sum(r['prod'] for r in m)} pulls\nRESULT no_verdict_no_approval={sum(not r['approval'] for r in m)} pulls")
for k in ("author", "merged_by"): print(f"INFO {k} {dict(collections.Counter(r[k] for r in rows))}")
print("INFO approvers", dict(collections.Counter(x for r in rows for x in r["approvers"])), "verdict_by", dict(collections.Counter(x for r in rows for x in r["verdict_by"])))
if a.by_class:
    K = collections.Counter(((re.match(r"[a-z]+", r["title"].lower()) or [""])[0], r["author"], r["verdict"], r["approval"]) for r in rows)
    for k, v in K.most_common(60): print("CLASS", *k, v)
if a.list:
    for r in rows:
        if r[a.list] is False: print(r["n"], r["merged_at"], r["author"], r["merged_by"], r["title"][:70], "| gate", r["gate_state"], "| red", r["red"][:5], "| appr", r["approvers"], "| prod", r["prod"])
