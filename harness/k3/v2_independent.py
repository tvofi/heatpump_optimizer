#!/usr/bin/env python3
"""V2 independent harness for D13-k3-1..8 (verifier, lens 2). Reads the raw REST
JSON only (window.json check runs, runs/p*.json push runs, nightly_sched.json); it
imports no finder or production code. Each check run is attributed to its workflow
by the run id in its details_url (actions/runs/<id>/job/<id>) joined to the push-run
listing's `path`, not by name. Latest-per-name = max (started_at, id).
COMMAND: python3 -I v2_independent.py <cache dir> [--drop-cells=K] (drop every K-th merge, grid attack)
"""
import json, sys, glob, re, collections, datetime, statistics
C = sys.argv[1]
DROP = next((int(a.split("=")[1]) for a in sys.argv[2:] if a.startswith("--drop-cells=")), 0)
W0, W1 = "2026-12-12T14:15:42Z", "2026-12-19T14:15:42Z"
rows = json.load(open(f"{C}/window.json"))
if DROP:
    rows = [r for i, r in enumerate(rows) if i % DROP]
runs = {r["id"]: r for f in glob.glob(f"{C}/runs/p*.json") for r in json.load(open(f))["workflow_runs"]}
N = len(rows)
def ts(s): return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
def dur(c):
    if not c.get("started_at") or not c.get("completed_at"): return 0.0
    return max(0.0, (ts(c["completed_at"]) - ts(c["started_at"])).total_seconds())
def runid(c):
    m = re.search(r"/actions/runs/(\d+)", c.get("details_url") or "")
    return int(m.group(1)) if m else None
def wf_of(c):
    r = runs.get(runid(c))
    return r["path"].rsplit("/", 1)[-1] if r else None
def latest(cs):
    out = {}
    for c in cs:
        k = (c.get("started_at") or "", c["id"])
        if c["name"] not in out or k > (out[c["name"]].get("started_at") or "", out[c["name"]]["id"]):
            out[c["name"]] = c
    return out
P = lambda *a: print(*a)

# ---- k3-1: push runs keyed by name vs by path
win = [r for r in runs.values() if W0 <= r["created_at"] <= W1]
ci = [r for r in win if r["path"].endswith("/ci.yml")]
P(f"K1 push_runs_in_window={len(win)} ci_push_runs={len(ci)} distinct_ci_run_names={len({r['name'] for r in ci})} "
  f"ci_names_with_sha={sum('sha=' in r['name'] for r in ci)} paths={dict(collections.Counter(r['path'].rsplit('/',1)[-1] for r in win))}")
P(f"K1 push_runs_named_Tests_or_Governance={sum(r['name'] in ('Tests','Governance','CI') for r in win)}")
heads = collections.defaultdict(list)
for r in win: heads[r["head_sha"]].append(r)
def cfr_by(keyf, pick):
    bad = 0
    for sha, rs in heads.items():
        lt = {}
        for r in sorted(rs, key=lambda x: (x["created_at"], x["id"])): lt[keyf(r)] = r
        bad += any(pick(k) and r["conclusion"] == "failure" for k, r in lt.items())
    return round(bad / len(heads), 3), bad
P(f"K1 heads={len(heads)} cfr_ci_by_name(key in Tests/CI)={cfr_by(lambda r: r['name'], lambda k: k in ('Tests','CI'))} "
  f"cfr_ci_by_path={cfr_by(lambda r: r['path'], lambda k: k.endswith('/ci.yml'))} "
  f"null_cfr_any_by_name={cfr_by(lambda r: r['name'], lambda k: True)} null_cfr_any_by_path={cfr_by(lambda r: r['path'], lambda k: True)}")
P(f"K1 ci_push_run_conclusions={dict(collections.Counter(r['conclusion'] for r in ci))}")

# ---- k3-2: exclusion name vs delivered names
allnames = collections.Counter(c["name"] for r in rows for c in r["runs_merge"] + r["runs_head"])
P(f"K2 delivered_names_equal_record={allnames.get('record',0)} names_with_bare_record={ {n:k for n,k in allnames.items() if n.split(' / ')[-1]=='record'} }")
P(f"K2 governance/record latest conclusion at merge commits={dict(collections.Counter(str(latest(r['runs_merge']).get('governance / record',{}).get('conclusion')) for r in rows))}")
P(f"K2 governance/record latest conclusion at heads={dict(collections.Counter(str(latest(r['runs_head']).get('governance / record',{}).get('conclusion')) for r in rows))}")

# ---- k3-3 / k3-4: merge-commit failures attributed by workflow run path
mfail = {}
for r in rows:
    mfail[r["merge"]] = [c for c in latest(r["runs_merge"]).values() if c["conclusion"] == "failure"]
anyf = [m for m, f in mfail.items() if f]
cif = [m for m, f in mfail.items() if any(wf_of(c) == "ci.yml" for c in f)]
foreign_only = [m for m, f in mfail.items() if f and not any(wf_of(c) == "ci.yml" for c in f)]
P(f"K3 merges={N} merges_with_failing_latest={len(anyf)} ({round(len(anyf)/N,3)}) with_ci.yml_failure={len(cif)} ({round(len(cif)/N,3)}) foreign_only={len(foreign_only)}")
P(f"K3 foreign_only_workflows={dict(collections.Counter(str(wf_of(c))+':'+c['name'] for m in foreign_only for c in mfail[m]))}")
P(f"K3 unattributed_failing_runs={sum(1 for f in mfail.values() for c in f if wf_of(c) is None)}")
# k3-4: CI push-run conclusion at merge sha (workflow-run level, independent of the `gate` check run)
cimerge = collections.Counter()
measured_fail = measured = 0
for r in rows:
    rs = sorted([x for x in runs.values() if x["head_sha"] == r["merge"] and x["path"].endswith("/ci.yml")], key=lambda x: (x["created_at"], x["id"]))
    concl = rs[-1]["conclusion"] if rs else None
    cimerge[str(concl)] += 1
    if concl in ("success", "failure"):
        measured += 1; measured_fail += bool(mfail[r["merge"]])
gate = collections.Counter(str(latest(r["runs_merge"]).get("gate", {}).get("conclusion")) for r in rows)
P(f"K4 merge_ci_push_run_conclusion={dict(cimerge)} merge_gate_check_latest={dict(gate)} "
  f"rate_all={round(len(anyf)/N,3)} rate_over_measured_ci_runs={measured_fail}/{measured}={round(measured_fail/measured,3) if measured else None}")

# ---- k3-5: nightly-status at heads
hlatest = [latest(r["runs_head"]) for r in rows]
ns = [h.get("tests / nightly-status") for h in hlatest]
P(f"K5 heads_with_ns_latest_failure={sum(1 for c in ns if c and c['conclusion']=='failure')} of {N}; ns_concl={dict(collections.Counter(str(c and c['conclusion']) for c in ns))}")
hf = [{n for n, c in h.items() if c["conclusion"] == "failure"} for h in hlatest]
P(f"K5 head_cfr_all={round(sum(bool(s) for s in hf)/N,3)} head_cfr_without_ns={round(sum(bool(s - {'tests / nightly-status'}) for s in hf)/N,3)} "
  f"heads_failing_only_ns={sum(s == {'tests / nightly-status'} for s in hf)}")
# every nightly-status run (all attempts) vs prediction from scheduled Nightly runs
sched = sorted([r for r in json.load(open(f"{C}/nightly_sched.json"))["workflow_runs"] if r["status"] == "completed"], key=lambda r: r["updated_at"])
allns = sorted([c for r in rows for c in r["runs_head"] if c["name"] == "tests / nightly-status" and c["conclusion"] in ("success", "failure")], key=lambda c: c["started_at"])
uniq = {c["id"]: c for c in allns}.values()
agree = tot = 0; dis = []
for c in sorted(uniq, key=lambda c: c["started_at"]):
    prev = [s for s in sched if s["updated_at"] <= c["started_at"]]
    if not prev: continue
    pred = "success" if prev[-1]["conclusion"] == "success" else "failure"
    tot += 1; agree += pred == c["conclusion"]
    if pred != c["conclusion"]: dis.append((c["started_at"], c["conclusion"], pred))
seq = [c["conclusion"] for c in sorted(uniq, key=lambda c: c["started_at"])]
P(f"K5 unique_ns_runs={len(seq)} switches={sum(a!=b for a,b in zip(seq,seq[1:]))} predicted_by_last_scheduled_nightly={agree}/{tot} disagreements={dis[:5]}")
P(f"K5 scheduled_nightly={[(s['created_at'][:10], s['conclusion']) for s in sched]}")

# ---- k3-6: pr-contract rows at heads
pc = [[c for c in r["runs_head"] if c["name"].split(" / ")[-1] == "pr-contract"] for r in rows]
P(f"K6 pr-contract rows: total={sum(map(len,pc))} skipped={sum(c['conclusion']=='skipped' for p in pc for c in p)} "
  f"executed={sum(c['conclusion']!='skipped' for p in pc for c in p)} by_name_concl={dict(collections.Counter(c['name']+':'+str(c['conclusion']) for p in pc for c in p))}")
P(f"K6 mean_all={round(statistics.mean(map(len,pc)),2)} mean_executed={round(statistics.mean([sum(c['conclusion']!='skipped' for c in p) for p in pc]),2)} "
  f"heads_with_zero_executed={sum(1 for p in pc if not any(c['conclusion']!='skipped' for c in p))}")

# ---- k3-7: merge-commit ci.yml seconds vs head seconds (non-skipped)
GOV = {"policy-docs", "env-matrix", "wave-script", "pr-contract", "record", "briefs", "instrument-self-tests", "budget-raise-gate", "sweep"}
inw = [r for r in rows if r["merged_at"] and W0 <= r["merged_at"] <= W1]
def secs(cs, gov):
    return sum(dur(c) for c in cs if c["conclusion"] != "skipped" and ((c["name"].split(" / ")[-1] in GOV) == gov))
hg = [secs(r["runs_head"], True) for r in inw]; ht = [secs(r["runs_head"], False) for r in inw]
mci = [[c for c in r["runs_merge"] if wf_of(c) == "ci.yml"] for r in inw]
mg = [secs(m, True) for m in mci]; mt = [secs(m, False) for m in mci]
P(f"K7 merges={len(inw)} head_s_per_merge={round(statistics.mean(hg)+statistics.mean(ht))} merge_ci_s_per_merge={round(statistics.mean(mg)+statistics.mean(mt))} "
  f"total={round(statistics.mean(hg)+statistics.mean(ht)+statistics.mean(mg)+statistics.mean(mt))} share_head={round(sum(hg)/(sum(hg)+sum(ht)),3)} "
  f"share_both={round((sum(hg)+sum(mg))/(sum(hg)+sum(ht)+sum(mg)+sum(mt)),3)} merges_with_merge_ci_runs={sum(1 for m in mci if m)} "
  f"merge_ci_s_median={round(statistics.median([a+b for a,b in zip(mg,mt)]))}")
# what is counted at the merge by name vs by run-path attribution
nm = [[c for c in r["runs_merge"] if c["name"].split(" / ")[0] in {"prelude","cancel-superseded","tests","codeql","governance","hassfest","validate","kernel-points","arch-score","budget-raise-gate","pr-contract","gate","sweep-self"}] for r in inw]
P(f"K7 name_filter_vs_path_filter rows={sum(map(len,nm))} vs {sum(map(len,mci))}; path-attributed but name-excluded={sum(1 for m,n in zip(mci,nm) for c in m if c not in n)}")

# ---- k3-8: twin seconds at heads
for job in ("sweep-self", "arch-score", "sweep", "budget-raise-gate"):
    v = [sum(dur(c) for c in r["runs_head"] if c["name"].split(" / ")[-1] == job and c["conclusion"] != "skipped") for r in inw]
    ex = sum(1 for r in inw for c in r["runs_head"] if c["name"].split(" / ")[-1] == job and c["conclusion"] != "skipped")
    P(f"K8 {job}: s_per_merge={round(statistics.mean(v),1)} executed_rows={ex}")
tw = [sum(dur(c) for c in r["runs_head"] if c["name"].split(" / ")[-1] in ("sweep-self","arch-score") and c["conclusion"] != "skipped") for r in inw]
P(f"K8 share_with_twins={round((sum(hg)+sum(tw))/(sum(hg)+sum(ht)),3)} share_with_sweep_self_only="
  f"{round((sum(hg)+sum(sum(dur(c) for c in r['runs_head'] if c['name'].split(' / ')[-1]=='sweep-self' and c['conclusion']!='skipped') for r in inw))/(sum(hg)+sum(ht)),3)}")
