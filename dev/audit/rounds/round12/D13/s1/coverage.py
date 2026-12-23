#!/usr/bin/env python3
"""D13.M2: merges with no parsable verdict, by lane, and what each carried instead.

Metric: merged pull requests with no comment or review whose FIRST line is a
verdict (`statsHistogram`'s rule), split into those that quote a full verdict
(`Fix review: merge|blocked <40hex>`) on a later line and those that quote none.
Lanes by head branch and author: record (record/, records/), absorb
(handoff/selftest-absorb), dependabot, other (fix and feature work).
`reported` = lines the shipped reader lists as outside its grammar for them
(tools/policy/policy_lint.mjs:statsHistogram, run through node on the same bodies).
Run from the export root: python3 dev/audit/rounds/round12/D13/s1/coverage.py [--perturb]
--perturb moves each quoted verdict to its comment's first line, as the posting
rule asks: `embedded_only` must go to 0 and the shipped coverage up by it.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; counts only, exact.
"""
import collections, json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
W = json.loads((HERE / "window.json").read_text()); P = W["prs"]
B = re.compile(r"^Fix review:\s*(merge|blocked)")
PERT = "--perturb" in sys.argv
R = lambda k, v, u="count": print(f"RESULT {k}={v} {u}")


def lane(p):
    if p["branch"].startswith(("record/", "records/")): return "record"
    if p["branch"] == "handoff/selftest-absorb": return "absorb"
    return "dependabot" if p["author"].startswith("dependabot") else "other"


def full(l): return next((x for x in l["inner"] if x[1]), None)


if PERT:
    for p in P.values():
        if not any(l["line"] and B.match(l["line"]) for l in p["lines"]):
            for l in p["lines"]:
                if full(l): l["line"] = "Fix review: %s %s" % tuple(full(l)) + ("" if full(l)[0] == "merge" else " other: x")
JS = """import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url'
const L=await import(pathToFileURL(path.resolve('tools/policy/policy_lint.mjs')));const P=JSON.parse(fs.readFileSync(0,'utf8'))
const body=l=>[l.line??'(prose)',...l.inner.map(([w,h])=>`Fix review: ${w} ${h??''}`)].join('\\n')
const f=new Map(Object.entries(P).map(([n,p])=>[n,{title:p.title,body:'',comments:p.lines.filter(l=>l.origin!=='review').map(l=>({body:body(l),created_at:l.at})),reviews:p.lines.filter(l=>l.origin==='review').map(l=>({body:body(l),submitted_at:l.at}))}]))
const h=L.statsHistogram(Object.keys(P).map(pr=>({pr})),f,['blocked','merge'])
console.log(JSON.stringify({none:h.coverage.noVerdict,out:h.unclassified,cov:h.coverage.verdictPrs.size,first:h.rounds.firstMerge}))"""
S = json.loads(subprocess.run(["node", "--input-type=module", "-e", JS], input=json.dumps(P), capture_output=True, text=True, check=True).stdout)
R("merged_prs", len(P)); R("shipped_covered", S["cov"]); R("shipped_first_merge", S["first"]); R("shipped_no_verdict", len(S["none"])); R("shipped_outside_grammar", len(S["out"]))
total = collections.Counter(lane(p) for p in P.values())
by = collections.defaultdict(list)
for n in S["none"]: by[lane(P[n])].append(n)
emb = [n for n in S["none"] if any(full(l) for l in P[n]["lines"])]
R("embedded_only", len(emb))
for k in ("other", "record", "absorb", "dependabot"):
    e = [n for n in by[k] if n in emb]
    R(f"lane[{k}]", f"{len(by[k])} of {total[k]} uncovered, {len(e)} quote a verdict, {len(by[k]) - len(e)} quote none", "")
    print("   embedded:", " ".join("#" + n for n in e)); print("   none:", " ".join("#" + n for n in by[k] if n not in e)[:900])
R("load1", round(os.getloadavg()[0], 2)); R("thread_factor", 1.0, "(standard library only, counts)")
