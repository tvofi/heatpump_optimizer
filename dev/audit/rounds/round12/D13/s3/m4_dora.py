#!/usr/bin/env python3
"""D13.M4: DORA's four keys by check-run name, over every merged pull request of the window.

Metric: share of merges with a check-run name whose latest run concluded `failure`, at the merge
commit and at the pull-request head, before and after cfr_exclusions.json's names are dropped.
Count key: the check-run `name` the API delivers and its `conclusion`; never a job id assumed.
Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py
          (reads window.json.xz beside it; --cache <dir> reads a fetch_window.py directory). --list prints the step's universe, one cell a line.
Expected: exact at baseline 3b7bae2f98 (closed window); see REPORT.md. Machine: any.

Instrumented: dev/audit/rounds/round4/D11/dora_keys.py latest_by_name, load_exclusions,
cfr_keyings, cfr_by_name (called, never copied).
Perturbations: --exclude NAME adds NAME to the loaded exclusion map: the rate of merges failing
only through listed names falls by exactly that many; --bare strips the `<unit> / ` prefix from
the delivered name before the call; --conclude delivers every cancelled `gate` run as `failure`, so
gate_unconcluded_share falls and the merge-keyed rate rises; --drop-tip withholds the runs a schedule,
a tag or a workflow_run attached to main's tip, so their count goes to zero. All are in memory.
Failure by revert: a main commit body `This reverts commit <sha>` of the merge or of a commit the
merge brought in, or a merged `Revert "..."` pull request titled after the merge's title.
"""
import argparse, collections, datetime, re, statistics, subprocess
from d13s3lib import PACKED, R, Window, blocks, footer, load, loo, ROOT, BASE

ap = argparse.ArgumentParser()
ap.add_argument("--cache", default=PACKED); ap.add_argument("--exclude", action="append", default=[])
ap.add_argument("--bare", action="store_true"); ap.add_argument("--conclude", action="store_true"); ap.add_argument("--drop-tip", action="store_true")
ap.add_argument("--list", action="store_true")
a = ap.parse_args()
D = load("dev/audit/rounds/round4/D11/dora_keys.py", "dora_keys")
W = Window(a.cache); N = len(W.prs)
git = lambda *x: subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout
ts = lambda s: datetime.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
nm = (lambda n: n.split(" / ", 1)[-1]) if a.bare else (lambda n: n)

tip = {"sweep", "selftest-absorb", "record-autofix", "slow", "mutation-nightly", "check", "refresh",
       "pages-build", "pages-deploy", "release", "Dependabot"}
at_tip = lambda k: k in tip or k.startswith(("mutation-ledger", "nightly-ha ("))
raw = W.runs
def served(sha):
    v = raw(sha)
    if v is None: return None
    if a.drop_tip: v = [r for r in v if not at_tip(r["name"])]
    if a.conclude: v = [{**r, "conclusion": "failure"} if r["name"] == "gate" and r["conclusion"] == "cancelled" else r for r in v]
    return v
W.runs = served
unread = []
mf, hf, cells, concl = {}, {}, set(), {"merge": collections.Counter(), "head": collections.Counter()}
for n, p in W.prs.items():
    for side, sha, out in (("merge", p["merge_commit_sha"], mf), ("head", p["head"], hf)):
        last = D.latest_by_name(W.runs(sha) or [])
        if W.runs(sha) is None: unread.append((n, side))
        cells |= {(side, k) for k in last}
        out[n] = {nm(k) for k, r in last.items() if r["conclusion"] == "failure"}
        g = last.get("gate"); concl[side][g["conclusion"] if g else "absent"] += 1
if a.list:
    print(*(f"{s}\t{k}" for s, k in sorted(cells)), "key\tdeployment_frequency", "key\tlead_time",
          "key\ttime_to_restore", "key\trevert_failures", sep="\n"); raise SystemExit
excl = set(D.load_exclusions(root=str(ROOT))) | set(a.exclude)
R("merges", N, "count"); R("merges_without_head_runs", sum(1 for p in W.prs.values() if not W.runs(p["head"])))
R("cells", len(cells) + 4, "count")
R("exclusions", sorted(excl)); R("merge_sides_unread", len(set(unread)), "count")
delivered = {nm(k) for _, k in cells}
R("exclusions_naming_a_delivered_check", len(excl & delivered), "count")
for k, v in D.cfr_keyings(mf, hf, excl, N).items(): R(f"cfr_{k}", v, "ratio")
drop = [n for n in mf if mf[n] and not mf[n] - excl]
R("merges_the_exclusion_clears", len(drop), "count")
by = D.cfr_by_name(mf, hf, N)
cm = collections.Counter(x for v in mf.values() for x in v); ch = collections.Counter(x for v in hf.values() for x in v)
for k in by: print(f"  {k:46} merge {cm[k]:4} {by[k][0]:.3f}   head {ch[k]:4} {by[k][1]:.3f}")
for s in concl: R(f"gate_conclusion_at_{s}", dict(concl[s]))
c = concl["merge"]; done = c["failure"] + c["success"]
R("gate_failure_rate_over_all_merges", round(c["failure"] / N, 3), "ratio")
R("gate_failure_rate_over_concluded", round(c["failure"] / done, 3) if done else "n/a", "ratio")
R("gate_unconcluded_share", round((N - done) / N, 3), "ratio")
R("merges_whose_gate_never_concluded", N - done, "count")
# failures by the workflow event class: a scheduled or workflow_run job lands on whatever main's tip is
R("merges_failed_only_by_tip_attached_jobs", sum(1 for v in mf.values() if v and all(at_tip(k) for k in v)), "count")
R("cfr_merge_keyed_without_tip_attached_jobs", round(sum(1 for v in mf.values() if any(not at_tip(k) for k in v)) / N, 3), "ratio")
gm = {n: (D.latest_by_name(W.runs(p["merge_commit_sha"]) or []).get("gate") or {}).get("conclusion") for n, p in W.prs.items()}
B = blocks(W)
loo("gate_unconcluded_share", [(sum(gm[n] not in ("success", "failure") for n in b), len(b)) for b in B])
NS = "tests / nightly-status"
read = [n for n, p in W.prs.items() if W.runs(p["head"]) is not None]
R("head_failing_merges", sum(1 for n in read if hf[n]), "count"); R("heads_read", len(read), "count")
R("head_failing_only_by_nightly_status", sum(1 for n in read if hf[n] == {nm(NS)}), "count")
loo("nightly_status_red_share", [(sum(nm(NS) in hf[n] for n in b if n in set(read)), sum(n in set(read) for n in b)) for b in B])
loo("tip_attached_only_share", [(sum(bool(mf[n]) and all(at_tip(k) for k in mf[n]) for n in b), len(b)) for b in B])
# what stood at the head when the merge was made (runs started by merged_at)
pre = collections.Counter()
for n in read:
    p = W.prs[n]; g = D.latest_by_name([r for r in W.runs(p["head"]) if (r["started_at"] or "") <= p["merged_at"]]).get("gate")
    pre[g["conclusion"] if g else "absent"] += 1
R("gate_at_head_latest_started_before_merge", dict(pre))
# reverts
log = git("log", "--format=%H%x00%s%x00%b%x01", f"--since={W.since}", BASE).split("\x01")
rev = {m for e in log for m in re.findall(r"This reverts commit ([0-9a-f]{7,40})", e)}
rt = {re.sub(r'^Revert "(.*)"$', r"\1", p["title"]) for p in W.prs.values() if p["title"].startswith('Revert "')}
bad = []
for n, p in W.prs.items():
    own = {p["merge_commit_sha"]} | {x["sha"] for x in W.j(f"pc-{n}.json") or []}
    if p["title"] in rt or any(o.startswith(r) for r in rev for o in own): bad.append(n)
R("revert_commits_named", len(rev), "count"); R("merges_reverted", len(bad), "count"); R("reverted", bad)
for lab, src in (("merge", mf), ("head", hf)):
    R(f"cfr_{lab}_with_reverts", round(len({n for n, v in src.items() if v - excl} | set(bad)) / N, 3), "ratio")
# frequency and lead time
days = (W.until - W.since) / 86400
tags = []
for l in git("for-each-ref", "refs/tags/v*", "--merged", BASE, "--format=%(refname:short)").split():
    if re.fullmatch(r"v\d+\.\d+\.\d+", l):
        t = int(git("log", "-1", "--format=%ct", l))
        if t >= W.since - 86400: tags.append((t, l))
tags.sort(); inw = [x for x in tags if x[0] >= W.since]
R("releases_per_day", round(len(inw) / days, 2), "per_day"); R("merges_per_day", round(N / days, 2), "per_day")
own = {l: set(git("rev-list", l, f"--since={W.since - 86400}").split()) for _, l in tags}
lead, first, un = [], [], 0
for n, p in W.prs.items():
    f = next((t for t, l in tags if p["merge_commit_sha"] in own[l]), None)
    first.append((ts(p["merged_at"]) - ts(p["created_at"])) / 3600)
    if f is None: un += 1
    else: lead.append((f - ts(p["merged_at"])) / 3600)
q = lambda v, f: round(sorted(v)[min(len(v) - 1, int(f * len(v)))], 2) if v else "n/a"
R("lead_merge_to_tag_median_h", q(lead, .5), "h"); R("lead_merge_to_tag_p90_h", q(lead, .9), "h"); R("unreleased", un)
R("lead_open_to_merge_median_h", q(first, .5), "h"); R("lead_open_to_merge_p90_h", q(first, .9), "h")
# time to restore, per name, along main's first-parent order
print("  time to restore per check-run name on main: episodes, median h, max h, still open")
ep = collections.defaultdict(list)
for s in W.shas:
    for r in W.runs(s) or []:
        if r["conclusion"] in ("failure", "success") and r["completed_at"]: ep[r["name"]].append(r)
for k in sorted(ep):
    red, d = None, []
    for r in sorted(ep[k], key=lambda r: r["completed_at"]):
        if r["conclusion"] == "failure": red = red or r
        elif red: d.append((ts(r["completed_at"]) - ts(red["completed_at"])) / 3600); red = None
    if d or red: print(f"  {k:46} {len(d):3} {q(d,.5)} {max(d) if d else 0:.2f} {bool(red)}")
    if k == "gate": R("ttr_gate_episodes", len(d)); R("ttr_gate_median_h", q(d, .5), "h"); R("ttr_gate_max_h", round(max(d), 2) if d else 0, "h")
footer(W)
