#!/usr/bin/env python3
"""Render PLAN.json, the draft roster, the register and the plan's tables from groups.py.

    compose.py --repo <worktree> [--start ISO]
"""
import argparse
import collections
import copy
import csv
import json
import pathlib
import subprocess

import groups as D

W = pathlib.Path(__file__).parent
REG = pathlib.Path.home() / "hpo-orch/r10s6/r13/register"  # the judge's own files; without them the reduced copies here serve
LIVE = "690a3abad796acbe79a86e2936d058b1ddc286f7:dev/programme/rosters/wave-r13-groups.json"
PK = "custom_components/heatpump_optimizer/"
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--start", default="2027-01-03T06:00:00Z")
a = ap.parse_args()
repo = pathlib.Path(a.repo)
out = repo / "dev/audit/rounds/round13/PLAN"
(out / "roster").mkdir(parents=True, exist_ok=True)
(out / "holdouts").mkdir(exist_ok=True)

tsv = lambda p: list(csv.DictReader(open(p), delimiter="\t", quoting=csv.QUOTE_NONE))  # noqa: E731
table = {r["id"]: r for r in tsv(W / "TABLE-with-issues.tsv" if (W / "TABLE-with-issues.tsv").exists() else W / "TABLE.tsv")}
RERATED = {r["id"]: r["new"] for r in tsv(W / "RERATED.tsv")}  # severities rated again, 1 January
for i, sev in RERATED.items():
    table[i]["severity"] = sev
live = {g["group"]: g for g in json.loads((W / "live-roster.json").read_text() if (W / "live-roster.json").exists() else subprocess.run(["git", "-C", str(repo), "show", LIVE], capture_output=True, text=True, check=True).stdout)["groups"]}
cards = json.loads((W / "cards.json").read_text())
items = json.loads((W / "items.json").read_text())

# mech slug -> findings, and each finding's own survey row
mech, survey = collections.defaultdict(list), {}
for s in ("plant", "solver", "actuation", "surface", "cycle", "governance"):
    for r in tsv(W / f"survey/{s}.tsv"):
        survey[r["id"]] = r
        if r["verdict"] in ("keep", "merge") and r["id"] not in D.VOID:
            mech[r["mech"]].append(r["id"])
used = collections.Counter()
packs = {p.stem: [r["id"] for r in tsv(p)] for p in (W / "packs").glob("text-*.tsv")}

groups = copy.deepcopy(D.GROUPS)
for g, k in D.KEEP.items():
    L = live[g]
    groups.append(dict(group=g, wave=k["wave"], size=L.get("size") or "S", seam=k.get("seam", D.SEAM_OF_KEEP), adr=k["adr"],
                       files=list(L.get("files") or []), note=(L.get("brief") or L.get("architect_note") or "")[:900], kept=True,
                       mech=k.get("mech", []), ids=k.get("ids", []), absorbs=[g] + k.get("absorbs", []), items=k.get("items", []),
                       cards=k.get("cards", []), issues=sorted(set((L.get("issues") or []) + k.get("issues", []))), note2=k.get("note2", ""),
                       after=k["after"] if "after" in k else [x for x in (L.get("after") or []) if x != "R13-ARCHITECT-PLAN"],
                       kind=L.get("kind") or "instrument", sev=L.get("severity") or "medium", design="as on the roster"))
name = {g["group"] for g in groups}
explicit = {i for g in groups for i in g.get("ids", [])}
for g in groups:
    ids = list(g.get("ids", []))
    for m in g.get("mech", []):
        if m not in mech:
            raise SystemExit(f"{g['group']}: no survey mechanism {m}")
        ids += [i for i in mech[m] if i not in explicit]
        used[m] += 1
    for p in g.get("pack", []):
        ids += [i for i in packs[p] if i not in explicit]
    if g.get("only"):
        ids = [i for i in ids if i in g["only"]] + [i for i in g["only"] if i not in ids]
    g["findings"] = sorted({i for i in ids if i not in g.get("minus", [])} - D.VOID)
left = [m for m in mech if not used[m]]
if left:
    raise SystemExit(f"mechanisms in no group: {left}")
is_product = lambda g: any("~/" in f or f.startswith(PK) for f in g["files"])  # noqa: E731
for g in groups:
    g["files"] = [f.replace("~/", PK) for f in g["files"]]
# Symbolic edges.
prod = [g for g in groups if g["wave"] <= 3 and is_product(g) and g["seam"] != "text"]
feeds = {x for g in prod for x in (g.get("after") or [])}
tail = sorted(g["group"] for g in prod if g["group"] not in feeds)
for g in groups:
    if g.get("after") == "PRODUCT-TAIL":
        g["after"] = list(tail)
g_all = next(g for g in groups if g["group"] == "R13-CLOSEOUT-CLEANUP")
waited = {x for g in groups if isinstance(g.get("after"), list) for x in g["after"]} if g_all else set()
g_all["after"] = sorted(g["group"] for g in groups if g["group"] not in waited and g["group"] not in ("R13-CLOSEOUT-CLEANUP", "R13-STAMP-ROUND-MAJOR"))
for g in groups:
    owner_of = {x: q["group"] for q in groups for x in q.get("absorbs", [])}
    g["after"] = sorted({owner_of.get(x, x) for x in (g.get("after") or [])} - {g["group"]} - set(D.DONE_GROUPS))
    bad = [x for x in g["after"] if x not in name]
    if bad:
        raise SystemExit(f"{g['group']}: after {bad}")

# ---- triage
judge = json.loads((REG / "JUDGE.json" if REG.exists() else out / "REGISTER.json").read_text())["verdicts"]
for v in judge:
    v["severity"] = RERATED.get(v["id"], v["severity"])
kind = {v["id"]: v for v in judge}
triage, where = [], {}
for g in groups:
    for i in g["findings"]:
        where.setdefault(i, []).append(g["group"])
DONE = {"D15-s2-78": "#5081", "D15-s2-79": "#5075", "D7-s3-01": "#5063", "D11-s4-01": "#5040", "D11-s5-07": "#5038"}
for i in sorted(table):
    homes = where.get(i, [])
    if len(homes) != 1:
        raise SystemExit(f"{i}: homes {homes}")
    s = survey.get(i, {})
    row = {"id": i, "dimension": i.split("-")[0], "severity": table[i]["severity"], "kind": table[i]["kind"], "class": table[i]["class"],
           "issue": int(table[i]["issue"]) if table[i]["issue"].strip().isdigit() else None, "group": homes[0]}
    if s.get("verdict") == "merge" and i not in D.NOT_MERGED:
        row.update(verdict="merge", into=s["into"], reason=f"same root at one place as {s['into']}; one repair in {homes[0]}" if i not in D.REASON else D.REASON[i])
    else:
        row.update(verdict="keep", into=homes[0], reason=(f"cured on main by {DONE[i]}; the group runs the harness and closes it" if i in DONE else f"run again first: {D.RERUN[i]}; back to the judge if it does not show" if i in D.RERUN
                                                          else s.get("mech") or "text of this surface"))
    triage.append(row)

# ---- carries: the survey's intake, each live one to a group
HOME = {"plant": "R13-SEAM-LEARN-EVIDENCE", "solver": "R13-SEAM-OBJECTIVE", "actuation": "R13-SEAM-STEP-PASS", "surface": "R13-SETTINGS-TABLE",
        "card": "R13-CARD-HOUSE", "cycle": "R13-SEAM-LIFECYCLE", "gov-tests": "R13-CHECKS-SAY-RED", "gov-tools": "R12-CLASS-CLOSE-GOV",
        "gov-policy": "R13-POLICY-standin", "ci": "R13-OWNER-CI-TIME", "text-strings": "R12-TEXT-product-strings",
        "text-package": "R12-TEXT-comments-production", "text-docs": "R13-TEXT-DOCS", "text-card": "R12-TEXT-comments-production",
        "text-tests": "R12-TEXT-comments-tests", "text-tools": "R12-TEXT-comments-tooling", "text-dev": "R12-TEXT-dev-docs",
        "nzone": "R13-ONE-ENGINE-END", "combi": "R13-HOT-WATER-STEP", "help-page": "R13-HELP-PAGE", "closeout": "R13-CLOSEOUT-CLEANUP"}
absorbed = {x: g["group"] for g in groups for x in g.get("absorbs", [])}
NOT_BY_ORIGIN = {"R13-INTAKE-R12-RESIDUE", "R12-CLASS-CLOSE-PRODUCT", "R12-CLASS-CLOSE-GOV", "R12-NZONE-CONFIG-FLOW", "R13-NZONE-FULL-MODEL"}
routes, carry = [], collections.defaultdict(list)
issue_home = {n: g["group"] for g in groups for n in g.get("issues", []) if not g.get("kept")}
for r in tsv(W / "survey/intake.tsv"):
    origin = r["key"].split("#")[0] if r["kind"] == "carry" else ""
    to = ""
    if r["state"] == "live":
        if r["kind"] == "issue" and int(r["key"]) in issue_home:
            to = issue_home[int(r["key"])]
        elif origin in absorbed and origin not in NOT_BY_ORIGIN:
            to = absorbed[origin]
        else:
            to = HOME[r["home"]]
        if r["kind"] != "issue":
            carry[to].append(f"{r['key']}: {r['reason']}")
    routes.append([r["kind"], r["key"], r["home"], r["state"], to, r["reason"]])
(out / "CARRY-ROUTES.tsv").write_text("kind\tkey\thome\tstate\tinto\treason\n" + "\n".join("\t".join(map(str, r)) for r in routes) + "\n")
owned = {n for g in groups for n in g.get("issues", [])}
for r in routes:
    if r[0] == "issue" and r[3] == "live" and int(r[1]) not in owned:
        next(g for g in groups if g["group"] == r[4]).setdefault("issues", []).append(int(r[1]))

# ---- plan
catalog = {k for k in json.loads((repo / "dev/audit/config/bugclasses.json").read_text()) if not k.startswith("_")}
bugs = {v["id"] for v in judge if v.get("stop_rule_class") == "bug" and v["verdict"] in ("verified", "weakened")}
pg, moves, obj, order = [], [], {}, {}
for g in groups:
    iss = sorted({n for n in g.get("issues", [])} | {t["issue"] for t in triage if t["group"] == g["group"] and t["issue"]})
    g["iss"] = iss
    pg.append({"group": g["group"], "wave": g["wave"], "size": g["size"], "seam": g["seam"], "adr": g["adr"], "design": g["design"],
               "findings": g["findings"], "issues": iss, "absorbs": g.get("absorbs", []), "files": g["files"], "after": g["after"],
               "live_carries": len(carry[g["group"]]), "architect_note": (g["note"] + " " + g.get("note2", "")).strip()})
    m = g.get("metrics", {})
    moves.append({"group": g["group"], "adr": g["adr"], "metrics": m, "dS": round(sum(m.values()), 4),
                  **({"fitness": D.BASE + g["fitness"]} if g.get("fitness") else {}),
                  **({"basis": "measured on a prototype" if g["group"] != "R13-ONE-FACT-ONE-OWNER" else "estimated from the clusters left, no prototype"} if m else {})})
    cls = sorted({table[i]["class"] for i in g["findings"] if i in bugs} & catalog)
    entry = {"removes": g["findings"], "classes": cls if g["seam"] != "text" else [], "cards": g.get("cards", [])}
    entry = {k: v for k, v in entry.items() if v}
    rank = 1 if (set(g["findings"]) & bugs) or entry.get("classes") or entry.get("cards") else 2
    obj[g["group"]] = {"rank": rank, **entry, **({} if rank == 1 else {"examined_by": "round 14's finders, whole dimension, at a baseline after this group's merge"})}
after = {g["group"]: g["after"] for g in groups}


def closure(x, seen=None):
    seen = set() if seen is None else seen
    for y in after[x]:
        if y not in seen:
            seen.add(y)
            closure(y, seen)
    return seen


edges = [{"from": x, "to": y, "adr": "ADR-R13-018"} for x in sorted(after) if obj[x]["rank"] == 1 for y in sorted(closure(x)) if obj[y]["rank"] == 2]
placed = lambda key: [{"id": x, "into": g["group"], "verdict": "keep"} for g in groups for x in g.get(key, [])]  # noqa: E731
open_rows = [{"id": x, "into": g["group"], "verdict": "keep" if x == g["group"] else "joined"} for g in groups for x in g.get("absorbs", []) if x in live]
open_rows += [{"id": x, "into": None, "verdict": "done", "reason": r} for x, r in D.DONE_GROUPS.items()]
extra = json.loads((W / "prose.json").read_text())
facts = [dict(r, id=x, into=g["group"]) for g in groups for x in g.get("facts", []) for r in [extra["facts"][x]]]
total = round(sum(m["dS"] for m in moves), 2)
roster_path = "dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json"
plan = {"round": 13, "revision": extra["revision"], "fork": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "base": extra["base"], "target_dS": 22.2,
        "projected_dS": total, "short_of_target": extra["short_of_target"], "spread_note": extra["spread_note"],
        "previous_plan": {"ref": "refs/heads/plan/r12", "sha": "4dccbbd14a6e7af431a4ed9a3665581a4874bacf", "settlement": "HELD 639, MISSED 226, of which 221 in three text groups that moved to round 13"},
        "components": extra["components"], "scenarios": extra["scenarios"], "seam_search": extra["seam_search"],
        "groups": pg, "triage": triage, "moves": moves, "cards": placed("cards"), "open_groups": open_rows, "owner_items": placed("items"),
        "one_source": facts, "late_lanes": extra["late_lanes"], "risks": extra["risks"], "release_cuts": extra["release_cuts"], "closing": extra.get("closing"),
        "holdouts": "dev/audit/rounds/round13/PLAN/holdouts/fork.json", "draft": roster_path,
        "objective": {"baseline": {"record": "dev/audit/yardstick/round12/OBJECTIVE.json"}, "pin": {}, "terms": extra["terms"], "groups": obj, "edges": edges,
                      "dispositions": {}}}
prev = json.loads((W / "PREVIOUS-SETTLEMENT.json").read_text())
SETTLE = {"R12-TEXT-comments-tests": "R12-TEXT-comments-tests", "R12-TEXT-comments-tooling": "R12-TEXT-comments-tooling", "R12-TEXT-tests-readme": "R12-TEXT-comments-tests"}
for r in prev:
    if r["status"] == "MISSED":
        plan["objective"]["dispositions"][r["key"]] = SETTLE.get(r["key"].split(":")[0]) or ("R13-AUDIT-UNIVERSE" if "generality" in r["key"] else "R13-RECORDS-ONE-READER")

# ---- roster draft
rows = []
for g in groups:
    L = copy.deepcopy(live.get(g["group"])) if g.get("kept") else {}
    e = L or {"group": g["group"], "lane": {"card": "CARD", "text": "TEXT"}.get(g["seam"], "CORE" if is_product(dict(files=g["files"])) else "C"),
              "kind": g["kind"], "class": "production" if is_product(dict(files=g["files"])) else "instrument", "fixes": [], "source": "audit",
              "merged": {}, "fixture": False, "owner_gate": None, "rca": [], "effort": "medium",
              "model": {"fixer": "opus", "reviewer": "opus", "rca": None, "runner": "haiku", "record": "sonnet"}, "fixerModel": "opus", "reviewerModel": "opus",
              "gates_finders": False, "resume": {"stage": "not-started", "branch": "", "commit": None, "last_step": "", "next_step": "after the owner approves the plan: " + ("the design" if "owed" in g["design"] else "the fixer"), "note": "P3 draft, plan/r13", "pr": None}}
    e.update(severity=g.get("sev") or ("high" if any(table[i]["severity"] == "high" for i in g["findings"]) else "medium" if any(table[i]["severity"] == "medium" for i in g["findings"]) else "low"),
             size=g["size"], wave=g["wave"] + 1, issues=g["iss"], findings=g["findings"], after=g["after"], files=g["files"], seam=g["seam"],
             hot_files=[f for f in g["files"] if f.endswith(("coordinator.py", "optimizer.py", "config_flow.py", "heatpump-optimizer-card.js", "pump_arbiter.py", "strings.json", "tests/entities.py"))],
             classes=sorted({table[i]["class"] for i in g["findings"]}), adr=g["adr"], design=g["design"], carry=carry[g["group"]],
             architect_note=(g["note"] + " " + g.get("note2", "")).strip(), brief=((L.get("brief") or g["note"]) + " " + g.get("note2", "") + (" Checks of this group: " + "; ".join(D.BASE + g["fitness"]) + "." if g.get("fitness") else "")).strip(),
             **({"fitness": D.BASE + g["fitness"]} if g.get("fitness") else {}))
    rows.append(e)
draft = {"_comment": ["Round 13 draft roster of the P3 plan (plan/r13). Generated; the live roster is on handoff/audit-r13-roster and is the orchestrator's."],
         "session": "P3", "repo": "tvofi/heatpump_optimizer", "serial": False, "groups": rows}
(repo / roster_path).write_text(json.dumps(draft, indent=1, ensure_ascii=False) + "\n")
git = lambda *x: subprocess.run(["git", "-C", str(repo), *x], capture_output=True, text=True, check=True).stdout.strip()  # noqa: E731
plan["objective"]["pin"] = {"roster_path": roster_path, "roster_blob": git("hash-object", roster_path), "start": a.start,
                            "durations_blob": git("rev-parse", "HEAD:tools/plan/durations.json")}
plan["first"] = D.FIRST
plan["delta"] = D.DELTA
(out / "PLAN.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
# The register on the plan's ref holds ids, verdicts and classes; the findings themselves are the orchestrator's to publish.
(out / "REGISTER.json").write_text(json.dumps({"round": 13, "verdicts": [{k: v.get(k) for k in ("id", "verdict", "severity", "stop_rule_class", "class")} for v in judge]}, indent=0) + "\n")
if (W / "fork.json").exists():
    (out / "holdouts/fork.json").write_text((W / "fork.json").read_text())

# ---- tables for PLAN.md
short = lambda f: f.replace(PK, "")  # noqa: E731
lvl = {}


def level(x):
    if x not in lvl:
        lvl[x] = 1 + max((level(y) for y in after[x]), default=0)
    return lvl[x]


t = ["# Groups", "", "Generated from PLAN.json. Findings: all, then bugs, then those of medium or high severity. `(d)` a design note comes first.", ""]
for w, title in enumerate(["Wave 0: starts at once", "Wave 1: first minor release", "Wave 2: second minor release", "Wave 3: third minor release", "Wave 4: text and classes", "Wave 5: close"]):
    t += [f"## {title}", "", "| group | size | seam | findings | bugs | med+ | after | ADR |", "|---|---|---|---|---|---|---|---|"]
    for g in sorted((x for x in groups if x["wave"] == w), key=lambda x: (level(x["group"]), x["group"])):
        f = g["findings"]
        aft = ", ".join(g["after"]) if len(g["after"]) <= 6 else f"{len(g['after'])} groups (PLAN.json)"
        t.append(f"| {g['group']}{' (d)' if 'owed' in g['design'] else ''} | {g['size']} | {g['seam']} | {len(f)} | {len(set(f) & bugs)} | {sum(table[i]['severity'] != 'low' for i in f)} | {aft} | {g['adr'][-3:]} |")
    t.append("")
t += ["## What each group does", ""]
for g in groups:
    if not g.get("kept"):
        joins = [x for x in g.get("absorbs", []) if x != g["group"]]
        t += [f"**{g['group']}.** {g['note']}" + (f" Takes over {', '.join(joins)}." if joins else ""), ""]
(out / "GROUPS.md").write_text("\n".join(t))
hot = collections.defaultdict(list)
for g in groups:
    for f in g["files"]:
        if not f.endswith("/") and g["wave"] <= 3:
            hot[f].append(g["group"])
h = ["# Hot-file order", "", "Files that three or more groups edit, in the order the groups take them. An order, not an edge: a group that is ready early takes the file, and the next one rebases.", "", "| file | order |", "|---|---|"]
for f, gs in sorted(hot.items(), key=lambda x: -len(x[1])):
    if len(gs) >= 3:
        h.append(f"| {short(f)} | {' > '.join(sorted(gs, key=lambda x: (next(q['wave'] for q in groups if q['group'] == x), level(x), x)))} |")
(out / "HOT-FILES.md").write_text("\n".join(h) + "\n")
v = ["# Views", "", "Generated from PLAN.json. Drawn from the code at main `080843615d9`: 160 Python modules, 107,800 lines, no import cycle, and one card file of 24,129 lines.", "",
     "## Components: 18 seams, each module once", "", "| seam | owns | modules |", "|---|---|---|"]
v += [f"| {c['name']} | {c['owns']} | {c['modules']} |" for c in extra["components"]]
v += ["", "## Calls that go the wrong way", "", "Imports between seams were counted in the code; calls through an untyped object are not seen, so the list is a lower bound.", "", "| call | who ends it |", "|---|---|"]
v += [f"| {a} | {b} |" for a, b in extra["wrong_way"]]
v += ["", "## Quality scenarios", "", "| id | quality | scenario | sensitive to | trades against |", "|---|---|---|---|---|"]
v += [f"| {s['id']} | {s['quality']} | {s['scenario']} | {s['sensitivity']} | {s['tradeoff']} |" for s in extra["scenarios"]]
v += ["", "## Facts that stand in two places", "", "One owner each, and a test that compares the other side or a reader that takes the published value.", "", "| fact | owner | disagrees today | how it stays one | group |", "|---|---|---|---|---|"]
v += [f"| {f['id']} | {f['owner']} | {f['disagrees_today']} | {f.get('how') or f.get('check')} | {f['into']} |" for f in facts]
v += ["", "## The best move left in each seam", "", "| seam | best move | made in | left, and why |", "|---|---|---|---|"]
v += [f"| {s['seam']} | {s['best_move']} | {s['made_in'] or '-'} | {s['left']} |" for s in extra["seam_search"]]
(out / "VIEWS.md").write_text("\n".join(v) + "\n")
for f in ("closing_mc.py", "convergence.py"):
    if (W / f).exists():
        (out / f).write_text((W / f).read_text())
print(f"{len(groups)} groups, {len(triage)} findings, dS {total}, tail {len(tail)}, depth {max(level(x) for x in after)}, edges {len(edges)}, carries {sum(map(len, carry.values()))}")
print("rank 1:", sum(v["rank"] == 1 for v in obj.values()), "sizes", collections.Counter(g["size"] for g in groups))
print("tail:", tail)
