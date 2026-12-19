import json, collections, sys
S='/tmp/claude-0/-home-user-heatpump-optimizer/7b7341bd-1348-5ed1-9bd0-694b8d49db42/scratchpad'
status=sys.argv[1]
latest={}
for l in open(S+'/out/results.jsonl'):
    r=json.loads(l); latest[(r['file'],r['line'],r['kind'],r['new'])]=r
U=[l.split() for l in open(S+'/universe.txt') if l.strip()]
driven={(f"{r['file']}:{r['line']}",r['kind']) for r in latest.values()}
notr=[" ".join(u[:2])+(" "+u[3] if len(u)>3 else "") for u in U if (u[0],u[1]) not in driven]
kill=collections.Counter(r['killed_by'] for r in latest.values() if r['killed_by'])
lives=[r for r in latest.values() if not r['killed_by']]
ver=collections.defaultdict(list)
for vf in ('verify.jsonl','verify2.jsonl'):
    try:
        for l in open(S+'/out/'+vf):
            r=json.loads(l); ver[r['key']].append(r)
    except FileNotFoundError: pass
fnd=[json.loads(l) for l in open(S+'/pub/findings.jsonl')]
B={}
import glob
for p in glob.glob(S+'/out/baselines/*.json'):
    r=json.load(open(p)); B[r['script']]=r
rec=json.load(open(S+'/wt/tests/closures.json'))['recorded']
o=[]
o.append(f"STATUS: {status}\n")
o.append("# R12 pre-intake D3 slice 3 of 3 (seat D3-s3, \"rest\") at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674\n")
o.append("## Slice and universe\n")
o.append("- Slice: scopes.json gives D3 a `seats` list (s1, s2, s3); slice 3 owns index 2 = `s3` (files: \"rest\").")
o.append("- Cells: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e5 --seat D3-s3` -> 182 files, steps M1-M5.")
o.append("- Universe (D3.md step 1): `python3 tools/audit/enumerate.py d3-sites`, rows whose file is one of those cells and whose state is `unrecorded` or `debt:*`.")
o.append(f"  universe={len(U)} (329 unrecorded, 128 debt:D3-s3) across 30 production files; the other 152 cells (tests/, www/, fixtures, other modules) hold no unpinned site. List: universe.txt.")
o.append(f"- examined={len(latest)} (driven through tier 1 or further), not_reached={len(notr)} (listed at the end).\n")
o.append("## Method\n")
o.append("Harnesses: harness/prescreen.py (baselines / drive / verify), harness/probe.py, harness/envmut.sh. Run from a checkout at the baseline with PYTHONPATH=tests/hastub; the harness files must sit OUTSIDE the tree (see the trap below).\n")
o.append("1. Traced baseline of every closure driver of the 30 files (31 scripts; stress/edge/backtest/golden/env_drift/node excluded), all rc=0 failed=0 (out/baselines, mutation_table.traced_baseline).")
o.append("2. Tier 1: each mutant (tests/mutation_table.py candidates, same operator and line) on a clone_tree copy, drivers with measured baseline <=50 s, cheapest first, reach-skip only where the traced baseline is clean (mutation_table.never_reaches), ledger rows the mutant itself makes stale hidden (mutation_table.invalidated_rows -- R10's vacuous-kill trap), kill = mutation_table.killed against that driver's own baseline. Order: unrecorded before debt, GUARD_OFF, CONST, RETURN_DEL, CLAMP_DROP, BOOLOP, CMP_BOUND.")
o.append("3. Candidates: tier-1 survivors weighted by consequence; harness/probe.py shows each is not equivalent (baseline module vs mutated module return value; null arm = comment-only rewrite).")
o.append("4. Verify: every remaining closure driver (>50 s) on the mutant, one (mutant, driver) pair per job, plus `tests/env_drift.py --all 20d2f3a9e5` on the mutant committed on top of the baseline (envmut.sh; env_drift refuses ref==HEAD).\n")
o.append(f"Tier-1 kills by driver: {dict(kill)}. Tier-1 survivors: {len(lives)}.\n")
o.append("## Findings\n")
o.append(f"{len(fnd)} findings in findings.jsonl:")
for f in fnd:
    k=f['evidence'].split(' at ')[0].split('/')[-1]
    o.append(f"- {f['id']} [{f['severity']}] {k}: {f['claim'][:160]}")
o.append("")
o.append("Per-candidate driver verdicts (verify.jsonl, verify2.jsonl; LIVES = green on the mutant):")
for k,v in sorted(ver.items()):
    o.append(f"- {k}: " + ", ".join(f"{x['driver'][6:-3]}={'KILLED' if x['killed'] else 'LIVES'}" for x in v))
o.append("\nenv_drift --all on the mutant (env_drift_runs.txt): every candidate rc=0, NO UNCLAIMED DRIFT over 57 scenarios.\n")
o.append("## Non-findings (checked, held)\n")
o.append("- dhw_schedule.py:439 GUARD_OFF (per-weekday override ignored): probe differs (21-22 -> 06-07) but tests/features.py KILLS it (census grid check). Not a gap.")
o.append("- away.py:219 RETURN_DEL: tests/typing_ruler.py kills it (return-type census); also the trailing `return None` is equivalent at run time.")
o.append("- away.py:195 GUARD_OFF (calendar branch): equivalent by reading -- a calendar state is on/off and the toggle branch below returns the same value.")
o.append("- dhw_learning.py:584 GUARD_OFF: equivalent -- w==0 blends to the pooled profile unchanged.")
o.append("- dhw_learning.py:328 GUARD_OFF: masked -- a rise gives a negative rate, refused by the range guard at :341.")
kl=[r for r in latest.values() if r['killed_by']]
o.append(f"- Tier-1 kills ({len(kl)}; each names the failing check in prescreened.jsonl `detail`; typing_ruler and structure kills are static -- a type or dead-symbol count grew -- the rest behavioural): " + "; ".join(f"{r['file'].split('/')[-1]}:{r['line']} {r['kind']} by {r['killed_by'][6:-3]}" for r in sorted(kl,key=lambda r:(r['file'],r['line']))))
o.append("- Probe-differs but not verified past tier 1 (prescreened candidates, not findings): away.py:217 GUARD_OFF (textual 'home' -> None; no driver's traced run executes the line), away.py:207 RETURN_DEL, dhw_learning.py:339 GUARD_OFF (NaN tank reading -> rate nan; env_drift green; upstream sample refusal likely shields it).")
o.append("- pump_signals.py:335 RETURN_DEL: `PumpSignals.dhw` has no caller in production (grep) -- dead property, a D7 lead, not a test gap.\n")
o.append("## Trap recorded\n")
o.append("An untracked harness file inside the tree is copied into every clone_tree worktree; tests/entities.py then went red (rc=1 failed=2) on three unrelated mutants alike. Those runs are voided (verify_tainted_probe_py_in_tree.jsonl) and re-run with the harnesses outside the tree: entities.py green on all of them. A finder whose harness lives in its own round directory of the mutated checkout gets false kills from tests/entities.py.\n")
o.append("## Resource use (step 5; provisional, load 4-7 on 4 cores, traced)\n")
o.append("driver | measured s (traced baseline) | closures.json recorded s")
for s in ('tests/entities.py','tests/features.py','tests/features_plan.py','tests/boost_drift_replay.py','tests/optimality.py','tests/doc_claims.py','tests/harness_headers.py','tests/finite_boundary.py'):
    o.append(f"{s} | {B[s]['seconds']} | {rec[s]['seconds']}")
o.append("\nTraced reach vs closure membership over the 30 universe files (overapprox.txt): a scoped diff to any of them forces tests/boost_drift_replay.py (342 s), whose clean trace executes a function body in 22 of the 30; tests/finite_boundary.py 21/30; tests/optimality.py 5/10. Counts are contention-immune. Not a finding: closures are measured by file open/import, which is the gate's documented rule (tests/README.md); listed as resource data.")
fast=sum(1 for r in kl if r['ran'] and B[r['killed_by']]['seconds']<25)
o.append(f"Kill cost: {fast} of {len(kl)} tier-1 kills came from drivers whose baseline is under 25 s; the slow suites (entities 1250-2200 s, features 1130-1920 s, features_plan 1350-1480 s per mutant under load) killed 1 of the 8 verified candidates (dhw_schedule.py:439, by features.py).\n")
o.append("## Coverage gaps\n")
o.append(f"- not_reached={len(notr)} sites (tier 1 not run; reason: CPU window -- a survivor costs ~140 s of tier 1 and ~1 h of slow drivers on a shared 4-core box). Listed below for rotation.json to carry.")
o.append("- Tier 1 skipped drivers >50 s for every examined mutant except the verified candidates; a tier-1 LIVES is therefore 'survives the fast closure', not 'survives the gate'.")
o.append("- tests/stress.py, edge.py, backtest.py not run (brief: quiet window only).")
o.append("- The 152 non-production cells (tests/*, www/*.js, fixtures, replay, pwlane) hold no mutation_table site; 'tests/ checks that cannot fail' were examined only where a candidate led to one (pv.py:67 -> tests/features.py 'a disabled array produces nothing').")
o.append("- DX0 items: 0.\n")
o.append("## not_reached\n")
o.extend(notr)
open(S+'/pub/SUMMARY.md','w').write("\n".join(o)+"\n")
print(len(latest), len(notr))
