#!/usr/bin/env python3
"""Executed checks for D5-s6-05/06/08/09 sentences. usage: python3 out/h_misc.py TREE_ROOT HISTORY_REPO"""
import sys, io, re, json, copy, contextlib, subprocess, datetime as dt, inspect
from pathlib import Path
root = Path(sys.argv[1]).resolve(); repo = sys.argv[2]; sys.dont_write_bytecode = True
sys.path[:0] = [str(root/p) for p in ("tools/audit/seat", "tools/audit", "tools/ci", "tools/merge", "tools/plan", "tools/policy", "tests")]
import plan_page as PP, plan_phases as PH, shards as S, ledger_merge as L, roster_lib as R
def norm(s): return " ".join(re.sub(r"(?m)^\s*#\s?", "", s).replace("``","").replace("`","").split())
def show(k, f, q, obs): print(f"{k} present={norm(q) in norm((root/f).read_text())} :: {obs}")
pp, ph, sh, lm = "tools/audit/seat/plan_page.py", "tools/audit/seat/plan_phases.py", "tools/ci/shards.py", "tools/merge/ledger_merge.py"
src = (root/pp).read_text()
# plan_page
m = re.search(r"return tails\.get\(tail\) or .*", src).group(0)
show("8f74-pr", pp, "(with a -pr suffix dropped)", f"code: {m}; 'ab-prune' -> {'ab-prune'.replace('-pr','')}")
done_line = re.search(r"merged = \{g for g in done .*", src).group(0)
show("8f74-done", pp, "done resume.stage in roster_lib.DONE_STAGES", done_line)
show("8f74-live", pp, "live resume.stage in replan.LIVE_STAGES", re.search(r'elif pg\.get\("live"\).*', src).group(0)[:150])
main = inspect.getsource(PP.main)
show("8a2d", pp, "The page's only network edge.", "main() runs: " + " ".join(re.search(r'subprocess\.run\(\["git".*?\]', main, re.S).group(0).split()))
tpl = PP._TEMPLATE
show("2703", pp, "The first section of the page: the open-issue count", "h2 order in template before issues: " + str(re.findall(r"<h2>([^<]*)</h2>|\{\{(\w+)\}\}", tpl[tpl.index('<body'):] if '<body' in tpl else tpl)[:8]))
show("bb22", pp, "drawn above the lanes", f"template offsets phases={tpl.index('{{phases}}')} swim={tpl.index('<h2>Swimlanes</h2>')}")
show("563b", pp, "the one owner of the alert thresholds", "literals in plan_page: " + str(re.findall(r"alert (?:below|above) [^;)\"']{1,20}", src)) + " bottleneck_check.THRESHOLDS=" + str(__import__("bottleneck_check").THRESHOLDS)[:200])
show("2d99", pp, "closed is the roster's own predicate (done stages and absorbed)", f"is_open false for CLOSED_STAGES={R.CLOSED_STAGES}")
show("a96f", pp, "the plan counts it done (absorbed)", "replan done-true rows: " + str(sorted(set(l.strip()[:90] for l in (root/"tools/plan/replan.py").read_text().splitlines() if '"done": True' in l or "held_behind" in l and '"done"' in l))))
show("19f6", pp, "orch-machinery DESIGN.md S8", "DESIGN.md files in tree: " + str([str(p.relative_to(root)) for p in root.rglob("DESIGN.md")]))
# plan_phases
T = lambda *a: dt.datetime(*a)
def doc(**kw):
    d = {"round": 9, "as_of": "2026-01-02T00:00:00Z", "phases": [kw.pop("p")] if "p" in kw else []}; d.update(kw); return d
run = {"phase": "finders", "status": "running", "started": "2026-01-01T00:00:00Z"}
d = doc(p=run, as_of="2026-01-10T00:00:00Z")
svg = PH.timeline(d, PH.rows_of(d), (T(2026,1,1), T(2026,1,3)))
vis = re.sub(r"<title>.*?</title>", "", svg)
show("bdf1/efe6-right", ph, "a phase reaching past either end is cut there and says so", "bar ends past axis end; visible texts=" + str(re.findall(r'class="(?:barlab|tick)"[^>]*>([^<]*(?:until|past|cut|since|▸|off)[^<]*)<', vis)))
show("bdf1-under", ph, "group lanes under it", "see page offsets (bb22)")
items = [{"name": "ITM", "status": "running"}]
for st in ("waiting", "not-started"):
    p = {"phase": "finders", "status": st, "items": items}
    if st == "waiting": p["waiting_on"] = "x"
    show("3ee8-items-" + st, ph, "the running phases' items under them", f"items drawn under a {st} phase: {'ITM' in PH.section(doc(p=p))}")
d = doc(p=run)
a, b = PH.section(d, axis=(T(2026,1,1), T(2026,1,3))), PH.section(d)
fw = lambda s: re.search(r'<tr data-phase="fix-waves".*?</tr>', s, re.S).group(0)
show("3ee8-fixrow", ph, "the fix-waves row points at the group lanes", f"fix-waves row identical with/without axis: {fw(a)==fw(b)}; 'group lanes' only in note: {a.count('group lanes')}")
show("78de-dash", ph, "A phase the file does not list is drawn \"not started\" with dashes", "unlisted finders row: " + re.sub(r"<[^>]+>", "|", re.search(r'<tr data-phase="finders".*?</tr>', PH.section(doc(), phase_hours={"finders": 7.5}), re.S).group(0)))
show("78de-count", ph, "the page prints no date or count the file does not carry", "model hours printed: " + str("7.5 h (plan model)" in PH.section(doc(), phase_hours={"finders": 7.5})))
show("78de-iff", ph, "(iff status waiting)", "violations for done phase with waiting_on: " + str(PH.violations(doc(p={"phase":"finders","status":"done","waiting_on":"x","started":"2026-01-01T00:00:00Z","finished":"2026-01-01T01:00:00Z"}))))
show("78de-iso", ph, "a date that is not ISO-8601 UTC", "violations for as_of 2026-1-2T0:0:0Z: " + str(PH.violations(doc(as_of="2026-1-2T0:0:0Z"))))
d = doc(as_of="9999-12-31T23:59:59Z")
try: PH.section(d); r = "drew"
except Exception as e: r = type(e).__name__
show("78de-9999", ph, "a file --check accepts is a file section draws", f"violations={PH.violations(d)} section={r}")
# shards
scripts, always = S.suite_scripts(S.RUN_SH.read_text())
secs = {s: 1.0 for s in scripts}; heavy = next(s for s in scripts if s not in S.FAST_SKIPS and s not in always); secs[heavy] = 4000.0
p = S.plan(scripts, set(), secs, [heavy])
show("38db", sh, "Count: ceil(estimated seconds / TARGET_S), clamped to [MIN_SHARDS, MAX_SHARDS]", f"one selected {heavy} 4000 s: formula={S.shard_count(4000.0)} plan n={p['n']}")
show("2e82", sh, "fixture  self-test data or recorded API shapes only", f"READERS[durations.json]={S.READERS['tools/plan/durations.json']}; replan reads: " + str([l.strip()[:100] for l in (root/'tools/plan/replan.py').read_text().splitlines() if 'fast (3.14)' in l or 'S.FAST' in l or 'shards.FAST' in l][:4]))
# ledger_merge
mb = json.loads((root/"tests/mutation_budgets.json").read_text())
show("a27d-maps", lm, "the top level and the maps under it: survivor_triage, killed_by, closures, recorded", f"mutation_budgets keys={list(mb)}; closures.json keys={list(json.loads((root/'tests/closures.json').read_text()))}")
c = (root/"tests/closures.json").read_text(); cj = json.loads(c)
legacy = json.dumps(dict(cj, inert_reads=list(reversed(cj.get("inert_reads", [])))) if isinstance(cj.get("inert_reads"), list) else cj, indent=1) + "\n"
k = next(k for k, v in cj["closures"].items() if len(v) > 1)
lj = copy.deepcopy(cj); lj["closures"][k] = list(reversed(lj["closures"][k])); base = json.dumps(lj, indent=1) + "\n"
th = copy.deepcopy(lj); th["closures"]["zz/new.py"] = ["a"]; theirs = json.dumps(th, indent=1) + "\n"
merged = L.merge_text(base, base, theirs, "max", layout=L.LAYOUT["tests/closures.json"])
show("a27d-bytes", lm, "Where the plain text merge resolved cleanly the driver writes the same JSON value, and the same bytes", f"one-sided change, legacy layout: driver bytes==text merge result: {merged==theirs}; same JSON value: {json.loads(merged)==th}")
rp = inspect.getsource(L.replay)
show("9c63", lm, "count ledger conflicts", f"replay loops LEDGERS only; LEDGER_DIRS referenced: {'LEDGER_DIRS' in rp}")
import budget_raise_gate as B
print("2655 rule:", [r for r in inspect.getsource(B).splitlines() if "max_survivor_fraction" in r][:2])
show("2655", lm, "and no gate compares a cap with its base", "budget_raise_gate has MAX rule for max_survivor_fraction: " + str('(("max_survivor_fraction", "*"), MAX)' in inspect.getsource(B)))
sb = {"coordinator_loc": 1, "dead_methods": 0}
show("bd0b", lm, "so every count and recorded_at differ", "fixture keeps dead_methods=0 on all sides")
n = []
row = {"old": "return None"}
got = L._rekey({"a.py:10 G": row}, {"a.py:12 G": row}, {"a.py:10 G": row}, n, "survivor_triage")
show("8ab5", lm, "Only a change of key form is a re-key", f"line->line: base key a.py:10 -> {list(got[0])}")
g = lambda *a: subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True).stdout
tip = "3b7bae2f" if root.name == "base" else "d61fb33c"
p1s = [l.split()[1] for l in g("log", "--merges", "-40", "--format=%H %P", tip).splitlines()]
show("821e", lm, "(its first parent's, which route no ledger here)", f"first parents of last 40 merges routing ledgermerge: {sum('merge=ledgermerge' in g('show', p+':.gitattributes') for p in p1s)}/{len(p1s)}")
