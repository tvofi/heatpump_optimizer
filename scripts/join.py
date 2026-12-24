#!/usr/bin/env python3
"""join.py RAW OUT.jsonl: one row per defect instance of rounds 9 to 12, linked to the pull requests that fixed it.

Sources (run at the study's PIN): dev/audit/config/bugclasses.json, rounds/round{10,11}/JUDGE.json,
rosters wave-r{9,10,11}-groups.json, both escapes_hand.tsv; RAW/reg12.json (round 12's register) and
RAW/r12g.json (round 12's roster) from their handoff branches; RAW/m9.json (merged pull requests, REST).
A link is one of, strongest first, and the row keeps which:
  escape   the hand-read escapes ledger names the fixing pull request
  body     a pull request of the round names the instance id in its body, and is of the instance's group
  body-only  as above, with no roster group to confirm it
  group    the roster group holding the instance names the pull request (fixes, resume), or the
           pull request's title or branch carries the group's id
  issue    the pull request closes the instance's own issue
A body also names a finding to say it was NOT fixed. RAW/rulings.txt (`round id pr why`) holds those, each ruled by
reading the sentence: `open`, `refused`, `refuted` or `not-reproduced` (pinned, no production edit for it). Such a pull
request is no fix of the row: it stays in prs_all and is named in `ruled_out`.
A row without a link stays, with prs = []. Instances of DX0 are dropped and only counted.
"""
import collections, json, re, sys
RAW, OUT = sys.argv[1:3]
FID = re.compile(r"\b(?:DX?\d+|ARCH\d*)-(?:[sk]\d+|arch\d+)-(?:\d+|[A-Z]+\d+)\b")
OPEN = {9: ("2026-09-27", "2026-10-15"), 10: ("2026-10-14", "2026-11-16"), 11: ("2026-11-15", "2026-12-23"), 12: ("2026-12-21", "2027")}
TAIL = 21  # days a round's fix may land after its close (stamp), carries included; reported per row as `late`
norm = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
prs = {p["number"]: p for p in json.load(open(f"{RAW}/m9.json"))}
touch = {r["pr"]: r for r in map(json.loads, open(f"{RAW}/touch.jsonl"))}
prod = lambda n: bool(touch.get(n, {}).get("touched") or touch.get(n, {}).get("new"))
rows, dropped = {}, collections.Counter()

def row(r, i, **kw):
    if i.startswith("DX0"):
        dropped[f"R{r}"] += 1
        return None
    x = rows.setdefault((r, i), {"round": r, "id": i, "class": [], "sources": [], "groups": [], "issues": [], "links": {}})
    for k, v in kw.items():
        if k in ("class", "sources", "groups", "issues"):
            x[k] += [y for y in v if y and y not in x[k]]
        elif v not in (None, ""):
            x.setdefault(k, v)
    return x

bc = json.load(open("dev/audit/config/bugclasses.json"))
for c, v in (bc.get("classes") or bc).items():
    for s in (v.get("instances", []) if isinstance(v, dict) else []):
        m = re.match(r"R(9|10|11|12) (.+)", str(s))
        if m:
            f = FID.search(m[2])
            row(int(m[1]), f[0] if f and not m[2].startswith("sw:") else m[2], **{"class": [c], "sources": ["class-register"]})
for r in (10, 11):
    for v in json.load(open(f"dev/audit/rounds/round{r}/JUDGE.json"))["verdicts"]:
        row(r, v["id"], **{"class": [v.get("class")], "sources": ["judge"]}, verdict=v["verdict"].split(" into")[0], severity=v.get("severity"), stop_rule=v.get("stop_rule_class"))
for v in json.load(open(f"{RAW}/reg12.json"))["verdicts"]:
    row(12, v["id"], **{"class": [v.get("class")], "sources": ["judge"], "issues": [v.get("issue")]}, verdict=v["verdict"], severity=v.get("severity"), stop_rule=v.get("stop_rule_class"))
groups = {}
for r in (9, 10, 11, 12):
    for g in json.load(open(f"{RAW}/r12g.json" if r == 12 else f"dev/programme/rosters/wave-r{r}-groups.json"))["groups"]:
        res = g.get("resume") or {}
        named = {int(x) for x in g.get("fixes") or [] if str(x).isdigit()}
        named |= {int(x) for x in re.findall(r"(?:MERGED|merged)[^#]{0,20}#(\d+)", str(res.get("last_step")))}
        named |= {int(x) for x in re.findall(r"\d+", str(res.get("pr") or ""))}
        groups[(r, g["group"])] = {"named": named & set(prs), "g": g}
        for f in g.get("findings") or []:
            for i in FID.findall(str(f))[:1]:
                row(r, i, **{"groups": [g["group"]], "sources": ["roster"], "class": g.get("classes") or [c for c in str(g.get("class") or "").split(",") if re.match(r"[NPI]", c)]}, severity=g.get("severity"))
ids = sorted(groups, key=lambda k: -len(k[1]))
for n, p in prs.items():  # the longest group id the title or branch carries, once
    t = "-" + norm(p["title"].split(":")[0]) + "-" + norm(p["ref"]) + "-"
    hit = next((k for k in ids if f"-{norm(k[1])}-" in t), None)
    p["group"] = hit
    if hit:
        groups[hit]["named"].add(n)
bybody, closes = collections.defaultdict(set), collections.defaultdict(set)
for n, p in prs.items():
    for i in set(FID.findall(p["body"] or "")):
        bybody[i].add(n)
    for i in re.findall(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?):? +#(\d+)", p["body"] or "", re.I):
        closes[int(i)].add(n)
def day(s): return int(s[:4]) * 372 + int(s[5:7]) * 31 + int(s[8:10])
for (r, i), x in rows.items():
    a, b = OPEN[r]
    within = lambda n: a <= prs[n]["merged_at"][:10] and day(prs[n]["merged_at"]) <= day(b + "-01-01" if len(b) == 4 else b) + TAIL
    gs = {n for g in x["groups"] for n in groups[(r, g)]["named"]}
    for n in bybody.get(i, ()):
        if n in gs:
            x["links"][n] = "body"
        elif within(n) and (prs[n]["group"] or (r,))[0] == r and not x["groups"]:
            x["links"][n] = "body-only"
    for n in gs:
        x["links"].setdefault(n, "group")
    for k in x["issues"]:
        for n in closes.get(k, ()):
            x["links"].setdefault(n, "issue")
esc = {}
for r, f in ((10, "dev/audit/rounds/round10/objective/escapes_hand.tsv"), (10, "dev/audit/rounds/round11/evaluation/escapes_hand.tsv")):
    L = [l.split("\t") for l in open(f).read().split("\n") if l and not l.startswith("#")]
    for l in L[1:]:
        esc.setdefault(l[0], {})[f.split("/")[3]] = dict(zip(L[0], l))
for g, e in esc.items():
    d = e.get("round11") or e["round10"]
    x = row(10, "report:" + g, **{"groups": [g], "sources": ["escapes-hand"], "class": []}, escape_window=d.get("window"), reporter=d.get("reporter"), owner=d.get("owner"))
    x["cause_prs"] = sorted({int(n) for n in re.findall(r"\d+", " ".join(q.get("cause_pr", "") or "" for q in e.values()))})
    for q in e.values():
        for n in re.findall(r"\d+", q.get("pr", "") or ""):
            if int(n) in prs: x["links"][int(n)] = "escape"
ruled = {(int(r), i, int(n)): w for r, i, n, w in (l.split() for l in open(f"{RAW}/rulings.txt"))}
RANK = ["escape", "body", "body-only", "group", "issue"]
out = []
for x in rows.values():
    best = min(x["links"].values(), key=RANK.index, default=None)
    x["link"] = best
    x["prs_all"] = sorted(x["links"])
    x["ruled_out"] = {str(n): ruled[(x["round"], x["id"], n)] for n in x["links"] if (x["round"], x["id"], n) in ruled}
    keep = [n for n, k in x["links"].items() if prod(n) and str(n) not in x["ruled_out"]]
    if set(x["ruled_out"].values()) - {"open"}:  # refused, refuted or not reproduced: the row is closed without a fix
        keep = []
    top = min((x["links"][n] for n in keep), key=RANK.index, default=None)
    x["prs"] = sorted(n for n in keep if x["links"][n] == top)
    x["link_production"] = top
    del x["links"]
    out.append(x)
out.sort(key=lambda x: (x["round"], x["id"]))
with open(OUT, "w") as f:
    for x in out: f.write(json.dumps(x, sort_keys=True) + "\n")
print("rows", len(out), "DX0 dropped (count only)", dict(dropped))
for r in (9, 10, 11, 12):
    R = [x for x in out if x["round"] == r]
    print(f"R{r}: {len(R)} rows, linked {sum(bool(x['prs_all']) for x in R)}, to production {sum(bool(x['prs']) for x in R)}", collections.Counter(x["link_production"] for x in R).most_common())
