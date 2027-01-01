#!/usr/bin/env python3
"""verify-D6-3, V1+V2 for D6-s7-14, from the tree alone (no git history is read).

Metric A (V1 part): of the finder's 144 contradicted units, those whose checks need no git repository, re-run with the finder's own engine.
Metric B (V2): units my own rules (sentence pattern -> tree predicate, written here) find contradicted, and how many are in the finder's 144.
Metric C: distinct stated truths behind the 144 (one fact repeated in several sentences counts once).
Command: cd <tree> && PYTHONPATH=tests/hastub python3 v2_plan.py [--perturb]   (--perturb: every predicate's tree side reads empty -> B falls to 0)
"""
import json,os,re,sys,importlib.util
from pathlib import Path
P="--perturb" in sys.argv; H=Path(os.environ["HOME"])/"audit-r13-baseline"; D=H/"dev/audit/rounds/round13/D6/s7"; F="dev/programme/plan-2026-09-open-issues.md"
sys.path.insert(0,"tools/audit"); import text_ledger as T
src=T.read(".",F); us=T.units_of(F,src,"D6") if T.units_of.__code__.co_varnames[0]=="path" else T.units_of(src,F,"D6")
rows={r["unit"]:r for r in map(json.loads,open(D/"checks.jsonl"))}
bad=[u for u in us if rows[u[0]]["kind"]=="claim" and rows[u[0]]["verdict"] in("false","stale")]
sp=importlib.util.spec_from_file_location("cc",D/"claimcheck.py"); cc=importlib.util.module_from_spec(sp); sp.loader.exec_module(cc); cc.ROOT=Path.cwd(); cc.REPO="/nonexistent"
free=lambda r: bool(r["checks"]) and all(c["t"] in("re","nore","count","path","nopath","json") or c["t"]=="sh" and not re.search(r"git|REPO|BASE|curl|http|PAST_|PACKAGE_",c["cmd"]) for c in r["checks"])
fr=[u for u in bad if free(rows[u[0]])]; ok=err=0; conf=set(); notc=[]
for u in fr:
    v,w=cc.run(rows[u[0]]["checks"])
    if v is False: conf.add(u[0])
    elif v is None: err+=1
    else: notc.append((u[1],w[:80]))
print(f"RESULT finder_contradicted={len(bad)} units\nRESULT history_free={len(fr)} units\nRESULT history_free_confirmed={len(conf)} units (errors {err}, not confirmed {notc})")
rd=lambda p: "" if P or not Path(p).is_file() else Path(p).read_text(errors="replace")
notes=rd("RELEASE_NOTES.md")+"".join(rd(p) for p in Path("dev/archive").rglob("RELEASE*")); dele=Path("dev/programme/delivery")
def merged(n):
    if P: return False
    return bool(re.search(rf"#{n}\b",notes)) or any(f'"merged_pr": {n}' in rd(p) for p in Path("dev/archive/rosters").glob("*.json"))
S=lambda u:" ".join(str(u[-1]).split())
def review(s):
    m=re.search(r"(?:in review|open, policy|awaiting)[^#]{0,40}\[?#(\d+)",s); return bool(m) and merged(m[1])
lint=rd("tools/policy/policy_lint.mjs"); st=rd("tools/release/stamp.py"); bud=rd("tests/structure_budgets.json"); clos=rd("tests/closure.py")
nocap=bool(lint) and "HANDOVER" not in rd("tools/policy/policy_budgets.json")+rd("tests/policy_budgets.json")
RULES={
 "in-review row, PR named in the release notes":review,
 "34 UX items vs lane table 12+9+6+4+2":lambda s: not P and bool(re.search(r"(?i)34 items|thirty-four graphics",s)) and sum(map(int,re.findall(r"^\| \*{0,2}[BCDEF]\b.*?\| *\*{0,2}(\d+)\b",src,re.M)) or [33])!=34,
 "Cursor Task agent vs Model routing":lambda s: "every seat is a Cursor Task agent" in s and "Claude Code subagent" in ("" if P else src),
 "handover cap, and the lint holds none":lambda s: nocap and bool(re.search(r"(file is at its cap|at its cap it can take|can take nothing new|either the cap rises|cannot accept a new fact|while the cap is one-sided|findings land here|real constraint on the living handover)",s)),
 "coordinator_loc budget":lambda s: bool(bud) and "`coordinator_loc`" in s and "budget" in s and "coordinator_loc" not in json.loads(bud),
 "hacs.json render_readme":lambda s: "sets `render_readme: true`" in s and bool(rd("hacs.json")) and "render_readme" not in rd("hacs.json"),
 "docs-examples todo":lambda s: bool(re.search(r"docs-examples row stays todo|row's flip waits",s)) and bool(re.search(r"docs-examples:\s*\n?\s*(status: )?done",rd("custom_components/heatpump_optimizer/quality_scale.yaml"))),
 "stamp.py not first-parent":lambda s: bool(re.search(r"stamp\.(py|merged_prs)",s)) and bool(re.search(r"NOT fixed here|--format=%s`, compared",s)) and "--first-parent" in st,
 "path cited as live is gone":lambda s: not P and any(not Path(p).exists() for p in re.findall(r"(docs/(?:plan-2026-09-open-issues|HANDOVER|decisions/0010-merge-commits-on-main)\.md|\.claude/workflows/figure_census\.mjs|tools/audit/round4/)",s)) and bool(re.search(r"grep -q|the enumerator is|Its evidence is|since 2026-09-14",s)),
 "Fable routed nowhere":lambda s: "routed nowhere" in s and "fable" in rd("dev/programme/RULINGS.md").lower(),
 "licence badge still unfixed":lambda s: "badge is live and still unfixed" in s and bool(re.search(r"\]\(https://github\.com/[^)]*LICENSE",rd("README.md"))),
 "W4-G10 next":lambda s: "Next is W4-G10" in s and "### Wave 4 — #193 decomposition, S0–S13 (closed" in ("" if P else src),
 "nine rules, seven contracts":lambda s: not P and "nine rules and seven contracts" in s and (len(list(Path("dev/governance/rules").glob("*.md"))),len(list(Path("dev/governance/roles").glob("*.md"))))!=(9,7),
 "subagents of one session":lambda s: bool(re.search(r"Every seat in this programme — orch|Workers are Claude Code subagents",s)) and "--role" in rd("tools/audit/seat/cloud_dispatch.py"),
 "records on #201":lambda s: bool(re.search(r"`Part of #201`",s)) and "#3394" in rd(".claude/workflows/web-fix-wave.js"),
}
mine={}; B={u[0] for u in bad}
for u in us:
    for k,f in RULES.items():
        if f(S(u)): mine.setdefault(u[0],[]).append(k)
import collections
c=collections.Counter(k for v in mine.values() for k in v)
for k,n in c.items(): print(f"  {n:3d} {k}")
print(f"RESULT own_rules_contradicted={len(mine)} units\nRESULT own_in_finder_list={len(set(mine)&B)} units")
for u in us:
    if u[0] in mine and u[0] not in B: print("  not in finder's list: L",u[1],mine[u[0]],rows[u[0]].get("verdict"),S(u)[:160])
print(f"RESULT confirmed_either={len(conf|(set(mine)&B))} units")
ts={re.sub(r"merged as \w+.*","",re.sub(r"\(.*?\)","",rows[u[0]].get("truth","")))[:70] for u in bad}; print(f"RESULT distinct_truths={len(ts)} facts")
print("RESULT load1=%.2f"%os.getloadavg()[0])
