#!/usr/bin/env python3
"""D11 / round 4 -- DORA's four keys, measured from `main`'s history and the API.

METRIC, over the window D11_WINDOW_START .. D11_WINDOW_END. A rate over nothing,
or over a reading that was not taken, prints `n/a`, never 0:

  deployment frequency   releases per day = the count of `vN.N.N` tags whose
                         tagged commit date falls in the window, over the window
                         in days. A release here is a GitHub Release created by
                         `.github/workflows/release.yml` from a version tag.
  lead time for changes  hours from a pull request's merged_at to the committer
                         date of the FIRST `vN.N.N` tag whose history contains
                         its merge commit. Median and p90.
  change failure rate    distinct `main` head SHAs for which the LATEST
                         push-event workflow run of some workflow concluded
                         `failure`, over all distinct `main` head SHAs with a
                         push-event run in the window. A run's workflow is its
                         FILE, never its display name, which carries the sha
                         (#4513). Reported four ways -- any workflow, `ci.yml`,
                         and its two units apart: `cfr_tests` and
                         `cfr_governance` read a failed CI run's failing jobs
                         (`tests / x`, `governance / x`), and `tests.yml` and
                         `governance.yml` themselves before the layout cut-over
                         -- because a single figure hides which loop is failing.
  time to restore        per workflow, hours from the first failing push-event
                         run to the `updated_at` of the next succeeding one.
                         Median and max.

HOW FAR BACK A WINDOW REACHES. `actions/runs` caps at 1000 results, about eleven
days of push-event runs on `main` at the pace of the EXPECTED week. When the oldest run listed
is newer than the window's start, `window_cut=true` and every rate the listing
feeds is `n/a`; `d13_window_cut` says the same of the D13 window, whose merges
are then all unmeasured.

THE D13 RE-TAKE: THE CHANGE-FAILURE RATE IS REPORTED AT BOTH KEYINGS. The
D13 brief (#4) re-takes the rate PER CHECK-RUN NAME, "then without the jobs on
an exclusion list of by-design reds" (`.claude/workflows/cfr_exclusions.json`).
A merge is judged at two surfaces and they are not the same population: a check
that is `if: github.event_name != 'pull_request'` is SKIPPED at the pull-request
head and RUNS at the merge commit, and vice versa. D13-03 (#1407) established
that the exclusion list is keyed at the SURFACE THAT CANNOT GATE A MERGE --
`record` fails at 58 of the window's 67 merge commits but is skipped at all 67
pull-request heads -- so dropping it moves the merge-keyed rate and leaves the
head-keyed rate, the surface a merge is actually gated on, exactly where it was.
Reporting one number hides that; the block below prints both. `cfr_merge_keyed` is the excluded rate at the
merge commit, `cfr_head_keyed` the excluded rate at the pull-request head, and
`cfr_merge_unexcluded` / `cfr_head_unexcluded` the same two before the
exclusion, so the delta the exclusion buys is visible on each keying. An entry
is a job id, matched with the delivered name's unit stripped; one that no merge
of the window delivered prints `cfr_exclusions_unmatched` and exits 1 (#4514).

WHAT THE MERGE KEYING COUNTS (#4515). Only the check runs of the merge commit's
own `ci.yml` push run, never a Nightly that ran at the same commit. A merge is
`failed` (a red job, its run cancelled or not), `passed` (`gate` succeeded) or
unmeasured, and the rate is failed over failed plus passed;
`cfr_merge_unmeasured` and `cfr_merge_unexcluded_unmeasured` print the rest, and
`cfr_head_unmeasured` the heads that were not read. The artifact's
`diff_independent` names the checks whose verdict no diff moves (#4516):
`cfr_head_diff_dependent` is `cfr_head_keyed` without them, printed beside it.

The next two paragraphs quote rounds 6 and 7, whose merge keying took every
check run at the merge commit, over every merge.

   D13 window `v6.6.0..e336cc2c` (67 merges): cfr_merge_keyed=0.09
   cfr_head_keyed=0.134 cfr_merge_unexcluded=0.925 cfr_head_unexcluded=0.134.
   The head keying does not move because neither `nightly-status` (7 of 67
   heads) nor `delivery-status` (2 of 67) is excluded, and must not be.

THE D13 RE-TAKE REPORTS THE RATE PER CHECK-RUN NAME AT BOTH KEYINGS (#1476,
D13-06). Two aggregate rates say the surfaces differ; they do not say which
name separates them, and over the round-7 window the whole difference is one
name: `cfr_by_name` puts every name failing at either surface beside its rate
at BOTH, and its first row is `mutation` -- 4 of the window's 31 merge commits
(0.129) and 0 of its 31 pull-request heads (0.0), so the merge-keyed rate
reads 0.226 against the head-keyed 0.129 while the lane that separates them
passed at every head. The lane is `tests/mutation_table.py`, whose count is an
inventory of THE TREE (its `unpinned_sites`); on a push to `main` its scoping
base IS `HEAD`, so it measures the merged tree and two batch merges 4-5 s apart
can fail it where neither pull request's own head did. `mutation` is therefore
NOT on the exclusion list, and this block does not put it there: whether a
merge-surface red on a batch-merged tree is a change failure or a by-design
protocol beat is the exclusion list owner's judgement, and the pair is what
that judgement needs. `.claude/workflows/cfr_exclusions.json` records the
refusal in its `not_excluded` map, and tests/entities.py pins it.

COMMAND (from the repository root):
  D11_WINDOW_START=2026-12-12T14:15:42Z D11_WINDOW_END=2026-12-19T14:15:42Z \
  D13_SINCE=dc0facbae733e874449a7733d8f349964c8c68a0 D13_HEAD=20d2f3a9e5 \
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D11/dora_keys.py
All four are required: without one the command exits 2. The defaults it had were
2026-09-08T00:00:00Z, 2026-09-12T10:44:12Z, v6.6.0 and
e336cc2c530882a142ef298de6420706d96a6300, whose push-event runs are now past the
listing's cap. An importer sets its own window, or none.
Self-test, over a stub `gh`: python3 -I dev/audit/rounds/round4/D11/dora_keys.py --self-test

EXPECTED over that week (tolerance: exact; counts and date arithmetic), taken on
2026-12-25 with the pull requests and the push-run listing served over REST for
the closed week, since the live listing's cap moves past it:
  main_heads=151  releases_per_day=3.14  cfr_any=0.026  cfr_ci=0.026
  cfr_tests=0.02  cfr_governance=0.007  ttr_median_h_ci.yml=20.48
  d13_window_merges=116  cfr_merge_keyed=0.389  cfr_merge_unmeasured=80
  cfr_head_keyed=0.681  cfr_head_diff_dependent=0.293  api_failures=0
MACHINE: any; network-bound, no CPU claim.

PERTURBATION. Move D11_WINDOW_START one day later and `main_heads` must fall; if
it does not, the harness is reading a constant rather than the run history.
"""

import collections
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# WHERE THE LIBRARY AND THE EXCLUSION LIST LIVE IS THE MOVE MAP'S ANSWER (#2227).
# R9-RO-8 moved this file under dev/audit/rounds/ and left d11lib.py live under
# tools/audit/round4/D11/; bc0f17ddb moved cfr_exclusions.json out of
# .claude/workflows/. A sibling import and a literal path each broke in silence,
# so both resolve through tests/layout.py: the library beside this file while it
# is there, else at the path layout.json moved it from (`canon`), and the list
# at wherever layout.json moved it to (`locate`). tests/entities.py loads every
# program live policy cites under a historical prefix, this one included.
_ROOT = next(p for p in Path(__file__).resolve().parents
             if (p / "tests/layout.py").is_file())
sys.path.append(str(_ROOT / "tests"))
from layout import canon, locate  # noqa: E402

_LIB = Path(__file__).resolve().with_name("d11lib.py").relative_to(_ROOT).as_posix()
sys.path.insert(0, str((_ROOT / (_LIB if (_ROOT / _LIB).is_file() else canon(_LIB))).parent))
import d11lib as L  # noqa: E402

WINDOW_VARS = ("D11_WINDOW_START", "D11_WINDOW_END", "D13_SINCE", "D13_HEAD")
W0, W1 = os.environ.get("D11_WINDOW_START"), os.environ.get("D11_WINDOW_END")

# The D13 re-take's window and its registered exclusion artifact. No window has
# a default: the one this file carried had fallen out of reach, and a run that
# set none printed 0.0 over no merge (D13-s3-01). The command asks for all four.
D13_SINCE, D13_HEAD = os.environ.get("D13_SINCE"), os.environ.get("D13_HEAD")
CFR_EXCLUSIONS = locate(".claude/workflows/cfr_exclusions.json")


CONCLUDED = ("success", "failure")


def latest_by_name(runs, until=None):
    """{name: run} keeping the LATEST run (by started_at) per check-run name,
    optionally bounded to runs with started_at <= until (#5498)."""
    bound = t(until) if until else None
    out = {}
    for r in runs:
        sa = r.get("started_at")
        if bound is not None:
            if not sa:
                continue
            try:
                if t(sa) > bound:
                    continue
            except ValueError:
                continue
        n = r["name"]
        if n not in out or (sa or "") > (out[n].get("started_at") or ""):
            out[n] = r
    return out


def load_exclusions(root=None, key="excluded_jobs"):
    """The `excluded_jobs` map (or the artifact's map under `key`), FAILING CLOSED when the artifact is unreadable.

    A rate reported "minus the by-design reds" must not silently exclude
    nothing when the list it names is missing: that would publish the
    un-excluded rate under the excluded rate's name. A missing, malformed or
    empty artifact raises rather than degrading to `exclude nobody` (the same
    fail-closed read `.claude/workflows/cfr_exclusions.json`'s owning
    instrument, tools/audit/round5/D13/seat-a/dora_cfr.py, performs)."""
    base = root if root is not None else L.git(
        "rev-parse", "--show-toplevel").strip()
    with open(os.path.join(base, CFR_EXCLUSIONS)) as fh:
        payload = json.load(fh)
    excl = payload.get(key)
    if not isinstance(excl, dict) or not excl:
        raise SystemExit(
            f"{os.path.join(base, CFR_EXCLUSIONS)}: no `{key}` map")
    return excl


def rate(k, n):
    """k over n; over nothing there is no rate."""
    return round(k / n, 3) if n else "n/a"


def cfr_keyings(merge_fail, head_fail, excluded, n, n_head=None):
    """The change-failure rate at BOTH keyings, and both before the exclusion.

    `merge_fail` / `head_fail` map a pull-request number to the set of
    check-run names whose LATEST run at, respectively, its merge commit and
    its pull-request head concluded `failure`. Both are reported because
    `.claude/workflows/cfr_exclusions.json` narrows ONE of them: the merge
    keying is where the list acts, and the head keying is the surface the
    merge is actually gated on, so a reader can see the narrowing move one
    number and leave the other where it was. `n` is the merges measured, `n_head`
    the heads read when that is another number. `excluded` holds job ids, matched
    on the delivered name's job id: `record` drops `governance / record` (#4514).

    Returns {merge_keyed, head_keyed, merge_unexcluded, head_unexcluded}."""
    n_head = n if n_head is None else n_head

    def failing(m, drop):
        return sum(1 for names in m.values() if kept(names, drop))
    return {
        "merge_keyed": rate(failing(merge_fail, excluded), n),
        "head_keyed": rate(failing(head_fail, excluded), n_head),
        "merge_unexcluded": rate(failing(merge_fail, ()), n),
        "head_unexcluded": rate(failing(head_fail, ()), n_head),
    }


def kept(names, drop):
    """The delivered names whose job id is not in `drop`."""
    return {name for name in names if L.bare(name) not in drop}


def cfr_by_name(merge_fail, head_fail, n, n_head=None):
    """PER CHECK-RUN NAME, the rate at BOTH keyings: {name: [merge, head]}.

    `cfr_keyings` reports two AGGREGATE rates and hides which name separates
    them, which is the D13-06 finding (#1476). Over the round-7 window the
    merge-keyed rate is 0.226 and the head-keyed one 0.129, and the whole
    0.129 between them is ONE name: `mutation`, failing at 4 of the window's
    31 merge commits and at 0 of the 31 pull-request heads. The lane's own
    log at the first of those merges reads "MUTATION TABLE REFUSED --
    <n> unpinned site(s) against a recorded <m>", and `tests/mutation_table.py`
    computes that count from an inventory of THE TREE (`unpinned_sites`); on a
    push to `main` the scoping base IS `HEAD`, so the lane measures the MERGED
    tree, which is why two batch merges 4-5 s apart can fail it while each
    pull request's own head passed it.

    Whether that is a change failure or a by-design protocol beat is the
    exclusion list owner's judgement, and this is what puts the pair in front
    of them: the rate at BOTH surfaces for every name failing at EITHER, so
    the asymmetry of a name like `mutation` is published rather than
    invisible. A name failing at neither keying is ABSENT rather than a zero
    row -- the D13 brief's rule is to compare the SET of names, never a total
    -- and the rounding is `cfr_keyings`'s, so the two are read together.
    This widens no exclusion: the values are the UN-excluded rates, and the
    list stays `.claude/workflows/cfr_exclusions.json`'s."""
    names = sorted({name for names in merge_fail.values() for name in names}
                   | {name for names in head_fail.values() for name in names})
    n_head = n if n_head is None else n_head
    failing = lambda m, name: sum(1 for names in m.values() if name in names)
    return {name: [rate(failing(merge_fail, name), n), rate(failing(head_fail, name), n_head)]
            for name in names}


# The units whose rate is reported apart: a workflow of its own before the
# cut-over, the `<unit> / ` jobs of the CI workflow after it.
UNITS = {"tests": "tests.yml", "governance": "governance.yml"}


def workflow(run):
    """A run's key: its workflow file. Its `name` is a run-name that carries the sha (#4513)."""
    return run["path"].split("@")[0].rsplit("/", 1)[-1]


def red(run):
    return bool(run) and run["conclusion"] == "failure"


def is_cut(runs, start):
    """True when the listing's 1000-result cap hides runs after `start`."""
    return len(runs) >= 1000 and min(r["created_at"] for r in runs) > start


def unit_reds(latest):
    """({unit: heads red in it}, failing governance jobs, runs read) over
    {head: {workflow: latest run}}; None when a failed run's jobs were not read."""
    reds, jobs, read = {u: set() for u in UNITS}, collections.Counter(), 0
    for sha, by_wf in latest.items():
        for wf in ("ci.yml", UNITS["governance"]):
            if not red(by_wf.get(wf)):
                continue
            pages = L.api(f"repos/{L.REPO}/actions/runs/{by_wf[wf]['id']}/jobs?per_page=100", paginate=True)
            if pages is None:
                return None
            read += 1
            for job in (j for page in pages for j in page["jobs"] if j["conclusion"] == "failure"):
                unit = job["name"].split(" / ")[0] if wf == "ci.yml" else "governance"
                if unit in reds:
                    reds[unit].add(sha)
                if unit == "governance":
                    jobs[L.bare(job["name"])] += 1
        for unit, wf in UNITS.items():
            if red(by_wf.get(wf)):
                reds[unit].add(sha)
    return reds, jobs, read


def merge_state(names, gate, drop=(), run_conclusion=None):
    """One merge at its commit: `unmeasured` when its ci.yml run did not conclude
    success or failure (e.g. cancelled), `failed` (a red job), `passed` (`gate`
    succeeded) or `unmeasured`, which no rate counts (#4515, #5426)."""
    if run_conclusion is not None and run_conclusion not in CONCLUDED:
        return "unmeasured"
    if kept(names, drop):
        return "failed"
    return "passed" if gate == "success" else "unmeasured"


def t(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))


def main():
    pages = L.api(
        f"repos/{L.REPO}/actions/runs?branch=main&event=push&per_page=100",
        paginate=True,
    )
    if pages is None:
        raise RuntimeError("the push-run listing was not read")
    runs = [r for p in pages for r in p.get("workflow_runs", [])]
    window_cut = is_cut(runs, W0)
    since13 = L.utc(L.git("log", "-1", "--format=%cI", D13_SINCE).strip())
    cut13 = is_cut(runs, since13)
    # The merge commit's own ci.yml push run; none is known where the listing is cut.
    ci_runs = {} if cut13 else {
        r["head_sha"]: r
        for r in sorted(runs, key=lambda x: x["created_at"]) if workflow(r) == "ci.yml"}
    ci_suite = {sha: r["check_suite_id"] for sha, r in ci_runs.items()}
    ci_concl = {sha: r.get("conclusion") for sha, r in ci_runs.items()}
    span = [r["created_at"] for r in runs] or ["n/a"]
    print(f"push-event runs on main returned: {len(runs)}  span {min(span)} .. {max(span)}")
    runs = [r for r in runs if W0 <= r["created_at"] <= W1]

    heads = collections.OrderedDict()
    for r in sorted(runs, key=lambda x: x["created_at"]):
        heads.setdefault(r["head_sha"], {})[workflow(r)] = r
    failed_by_wf = collections.Counter(wf for by_wf in heads.values() for wf, r in by_wf.items() if red(r))
    any_failed = sum(any(map(red, by_wf.values())) for by_wf in heads.values())
    concl_any = sum(any(r.get("conclusion") in CONCLUDED for r in by_wf.values()) for by_wf in heads.values())
    concl_ci = sum((by_wf.get("ci.yml") or {}).get("conclusion") in CONCLUDED for by_wf in heads.values())
    main_cancelled = sum(bool(by_wf) and all(r.get("conclusion") == "cancelled" for r in by_wf.values())
                         for by_wf in heads.values())
    cfr_ci_cancelled = sum((by_wf.get("ci.yml") or {}).get("conclusion") == "cancelled" for by_wf in heads.values())
    nheads_any = 0 if window_cut else concl_any
    nheads_ci = 0 if window_cut else concl_ci
    print(f"distinct main heads with a push-event run in window: {len(heads)} (concluded: {concl_any}, cancelled: {main_cancelled})")
    print(f"heads whose latest run of a workflow failed, by workflow: {dict(failed_by_wf)}")
    units = None if window_cut else unit_reds(heads)
    if units:
        print(f"Governance failures, failing job ({units[2]} failed runs read): {dict(units[1])}")

    # time to restore
    ttr = {}
    for wf in sorted({workflow(r) for r in runs}):
        seq = [r for r in sorted(runs, key=lambda x: x["created_at"]) if workflow(r) == wf]
        durs = []
        open_red = None
        for r in seq:
            if r["conclusion"] == "failure" and open_red is None:
                open_red = r
            elif r["conclusion"] == "success" and open_red is not None:
                durs.append((t(r["updated_at"]) - t(open_red["created_at"])).total_seconds() / 3600)
                open_red = None
        durs.sort()
        ttr[wf] = durs
        if durs:
            print(f"  {wf:<11} red episodes={len(durs)} median={durs[len(durs)//2]:.2f} h "
                  f"max={durs[-1]:.2f} h still_open={open_red is not None}")
        else:
            print(f"  {wf:<11} red episodes=0 still_open={open_red is not None}")

    # releases and lead time
    root = L.git("rev-parse", "--show-toplevel").strip()
    tags = [
        x for x in L.git("tag", "--list", "v*", root=root).split()
        if re.fullmatch(r"v\d+\.\d+\.\d+", x)
    ]
    tags.sort(key=lambda x: [int(v) for v in x[1:].split(".")])
    tagtime = {x: L.git("log", "-1", "--format=%cI", x, root=root).strip() for x in tags}
    inwin = [x for x in tags if W0 <= L.utc(tagtime[x]) <= W1]
    days = (t(W1) - t(W0)).total_seconds() / 86400
    print(f"version tags in window: {len(inwin)} {inwin}")

    tagcommits = {x: set(L.git("rev-list", x, root=root).split()) for x in tags}
    prs = L.merged_prs(min(W0, since13))
    lead = []
    unreleased = 0
    for n, p in prs.items():
        mc = (p["mergeCommit"] or {}).get("oid")
        if not mc or not (W0 <= p["mergedAt"] <= W1):
            continue
        first = next((x for x in tags if mc in tagcommits[x]), None)
        if first is None:
            unreleased += 1
            continue
        lead.append((t(tagtime[first]) - t(p["mergedAt"])).total_seconds() / 3600)
    lead.sort()

    print()
    L.result("window_start", W0)
    L.result("window_end", W1)
    L.result("window_days", round(days, 2), "d")
    L.result("releases_in_window", len(inwin))
    L.result("releases_per_day", round(len(inwin) / days, 2), "releases/day")
    if lead:
        L.result("lead_time_median_h", round(lead[len(lead) // 2], 2), "h")
        L.result("lead_time_p90_h", round(lead[int(0.9 * len(lead))], 2), "h")
        L.result("lead_time_n", len(lead))
    L.result("unreleased_merges_at_baseline", unreleased)
    L.result("window_cut", str(window_cut).lower())
    L.result("main_heads", "n/a" if window_cut else len(heads))
    L.result("main_cancelled", "n/a" if window_cut else main_cancelled)
    L.result("cfr_ci_cancelled", "n/a" if window_cut else cfr_ci_cancelled)
    L.result("cfr_any", rate(any_failed, nheads_any))
    L.result("cfr_ci", rate(failed_by_wf["ci.yml"], nheads_ci))
    for unit in UNITS:
        L.result(f"cfr_{unit}", rate(len(units[0][unit]), nheads_any) if units else "n/a")
    for wf, durs in ttr.items():
        if durs:
            L.result(f"ttr_median_h_{wf}", "n/a" if window_cut else round(durs[len(durs) // 2], 2), "h")
            L.result(f"ttr_max_h_{wf}", "n/a" if window_cut else round(durs[-1], 2), "h")
    L.result("governance_failing_job_record", units[1]["record"] if units else "n/a")
    L.result("governance_failing_job_runs", units[2] if units else "n/a")

    # ---- D13 re-take: change failure PER CHECK-RUN NAME, both keyings -------
    # See the header. The exclusion artifact is READ (fail-closed), never
    # edited: an excluded name is a narrowing of the metric and this block
    # reports what the narrowing does at each surface rather than widening it.
    root = L.git("rev-parse", "--show-toplevel").strip()
    excl = load_exclusions(root=root)
    independent = load_exclusions(root=root, key="diff_independent")
    landed = L.landing_commits(D13_HEAD, root=root, since=D13_SINCE)
    reds, gates, concls, head_fail, delivered, n13, carried13 = {}, {}, {}, {}, set(), 0, 0
    for num, p in prs.items():
        mc = (p.get("mergeCommit") or {}).get("oid")
        land = landed.get(mc)
        if land is None:
            continue
        n13 += 1
        if land != mc:
            carried13 += 1
        suite = ci_suite.get(land)
        concls[num] = ci_concl.get(land)
        own = latest_by_name(r for r in (L.check_runs(land) if suite else None) or []
                             if r["check_suite"]["id"] == suite)
        reds[num] = {n for n, r in own.items() if red(r)}
        gates[num] = (own.get("gate") or {}).get("conclusion")
        head = p.get("headRefOid")
        at_head = L.check_runs(head) if head else None
        if at_head is not None:
            head_fail[num] = {n for n, r in latest_by_name(at_head, until=p.get("mergedAt")).items() if red(r)}
        delivered |= {L.bare(n) for n in own} | {L.bare(r["name"]) for r in at_head or []}

    def measured(drop):
        return {num: names for num, names in reds.items()
                if merge_state(names, gates[num], drop, run_conclusion=concls[num]) != "unmeasured"}
    merge_fail = measured(())
    merge_cancelled = sum(1 for c in concls.values() if c == "cancelled")
    unmatched = sorted({*excl, *independent} - delivered)
    merge_names = collections.Counter(
        name for names in merge_fail.values() for name in names)
    head_names = collections.Counter(
        name for names in head_fail.values() for name in names)
    print(f"\nD13 window {D13_SINCE}..{D13_HEAD[:10]}: {n13} window merges ({carried13} carried, {merge_cancelled} cancelled); "
          f"exclusion list {sorted(excl)}")
    print(f"  failing AT THE MERGE COMMIT: {dict(merge_names)}")
    print(f"  failing AT THE PR HEAD:      {dict(head_names)}")
    L.result("d13_window_merges", n13)
    L.result("d13_window_carried", carried13)
    L.result("cfr_merge_cancelled", merge_cancelled)
    L.result("d13_window_cut", str(cut13).lower())
    L.result("d13_window", f"{D13_SINCE}..{D13_HEAD[:10]}")
    L.result("cfr_exclusions", json.dumps(sorted(excl)))
    keyings = cfr_keyings(merge_fail, head_fail, set(excl), len(merge_fail), len(head_fail))
    # A merge whose only red is excluded and whose gate did not succeed is no pass:
    # the excluded rate has its own measured merges.
    judged = measured(set(excl))
    keyings["merge_keyed"] = cfr_keyings(judged, {}, set(excl), len(judged))["merge_keyed"]
    for key, value in keyings.items():
        L.result(f"cfr_{key}", value)
    L.result("cfr_merge_unmeasured", n13 - len(judged))
    L.result("cfr_merge_unexcluded_unmeasured", n13 - len(merge_fail))
    L.result("cfr_head_unmeasured", n13 - len(head_fail))
    # Beside cfr_head_keyed: the same without the checks whose verdict no diff moves (#4516).
    L.result("cfr_head_diff_dependent", cfr_keyings(
        {}, head_fail, {*excl, *independent}, 0, len(head_fail))["head_keyed"])
    L.result("cfr_exclusions_unmatched", json.dumps(unmatched) if delivered else "n/a")
    # THE PER-NAME PAIR (#1476, D13-06). The two aggregate rates above say the
    # two keyings differ; they do not say WHICH check-run name separates them,
    # and that name is the whole difference. Compact JSON (no spaces) so the
    # value stays a single whitespace-delimited token for any RESULT reader.
    by_name = cfr_by_name(merge_fail, head_fail, len(merge_fail), len(head_fail))
    L.result("cfr_by_name", json.dumps(by_name, separators=(",", ":")))
    for name, (mrate, hrate) in by_name.items():
        print(f"  per name {name!r}: merge_keyed={mrate} head_keyed={hrate}")
    L.footer()
    return 1 if delivered and unmatched else 0


def self_test():
    """The command over a throwaway repository and a stub `gh`, one planted defect at a time."""
    import tempfile
    from throwaway_git import throwaway_git_env, throwaway_git_init
    check = L.Checks("dora_keys")

    def command(answers, cwd=None, **window):
        """The command itself in a fresh process, its `gh` a stub."""
        env = {k: v for k, v in os.environ.items() if k not in WINDOW_VARS}
        with L.stubbed(answers):
            return subprocess.run([sys.executable, "-I", __file__], capture_output=True, text=True, cwd=cwd,
                                  env={**env, "PATH": os.environ["PATH"], "D11_CACHE": str(L.CACHE), **window})
    three = {k: "2026-01-01T00:00:00Z" for k in WINDOW_VARS[:3]}
    check("the command without its window exits 2", lambda: command([]).returncode == 2)
    check("and names the one that is missing",
          lambda: ((p := command([], **three)).returncode, WINDOW_VARS[3] in p.stderr) == (2, True))

    day = lambda n, h=0: f"2026-01-{n:02d}T{h:02d}:00:00Z"
    with tempfile.TemporaryDirectory() as d:
        throwaway_git_init(d, "-q", "-b", "main")

        def commit(parent, t):
            tree = L.git("hash-object", "-t", "tree", "-w", "/dev/null", root=d).strip()
            return subprocess.run(
                ["git", "-C", d, "commit-tree", tree, *(["-p", parent] if parent else []), "-m", "c"],
                env={**throwaway_git_env(), "GIT_COMMITTER_DATE": t, "GIT_AUTHOR_DATE": t},
                capture_output=True, text=True, check=True).stdout.strip()
        base = commit(None, day(1))
        m, parent = {}, base
        for n in range(1, 7):
            m[n] = parent = commit(parent, day(n + 2))
        L.git("tag", "v0.0.1", base, root=d)
        L.git("tag", "v0.1.0", m[6], root=d)
        artifact = Path(d, CFR_EXCLUSIONS)
        artifact.parent.mkdir(parents=True)

        def lists(excluded="record", independent="nightly-status"):
            artifact.write_text(json.dumps({"excluded_jobs": {excluded: {}},
                                            "diff_independent": {independent: {}}}))
        lists()
        push = lambda n, sha, conclusion, wf="ci.yml": dict(
            id=n, name=f"CI code sha={sha}", path=f".github/workflows/{wf}", head_sha=sha,
            conclusion=conclusion, check_suite_id=100 + n, created_at=day(n + 2, 1), updated_at=day(n + 2, 2))
        runs = [push(0, base, "failure", "tests.yml"), push(1, m[1], "success"), push(2, m[2], "failure"),
                push(3, m[3], "cancelled"), push(4, m[4], "success"), push(5, m[5], "cancelled"),
                push(7, m[1], "success", "nightly.yml"), push(8, m[2], "success", "nightly.yml")]
        listing = lambda rs: ["actions/runs[?]", [{"workflow_runs": rs}]]
        job = lambda name, conclusion, suite=0: dict(
            name=name, conclusion=conclusion, started_at=day(1), check_suite={"id": suite})
        jobs = ["actions/runs/2/jobs", [{"jobs": [job("tests / fast (3.14)", "failure"), job("gate", "failure"),
                                                  job("governance / policy-docs", "success")]}]]
        rows = {  # what each merge commit's own ci.yml suite reports; #6 has no such run
            1: [job("gate", "success", 101), job("governance / record", "success", 101),
                job("Nightly leg", "failure", 999)],
            2: [job("gate", "cancelled", 102), job("tests / fast (3.14)", "failure", 102)],
            3: [job("gate", "cancelled", 103)],
            4: [job("gate", "success", 104), job("governance / record", "failure", 104)],
            5: [job("gate", "cancelled", 105), job("governance / record", "failure", 105)],
            6: [job("gate", "success", 999), job("tests / fast (3.14)", "failure", 999)]}
        heads = {1: [job("tests / nightly-status", "failure")], 2: [job("tests / fast (3.14)", "failure")],
                 3: [job("gate", "success")], 4: [job("gate", "success")], 5: [job("gate", "success")]}
        checks = [[f"commits/{sha}/check-runs", [{"check_runs": runs_}]] for sha, runs_ in
                  [(m[n], r) for n, r in rows.items()] + [(f"head{n}", r) for n, r in heads.items()]]
        prs = ["graphql", {"data": {"repository": {"pullRequests": {
            "pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [
                {"number": n, "mergedAt": day(n + 2), "updatedAt": day(n + 2), "headRefOid": f"head{n}",
                 "mergeCommit": {"oid": sha}} for n, sha in m.items()]}}}}]

        def run(answers, start=day(1), since=base, until=m[6]):
            """({result: value}, exit code) of the command over these answers."""
            p = command(answers, d, D11_WINDOW_START=start, D11_WINDOW_END=day(20), D13_SINCE=since, D13_HEAD=until)
            got = dict(x[7:].split("=", 1) for x in p.stdout.splitlines() if x.startswith("RESULT "))
            if "baseline_sha" not in got:
                raise RuntimeError(p.stderr.strip().splitlines()[-1])
            return {k: v.split(" ")[0] for k, v in got.items()}, p.returncode

        def pick(got, *names):
            return [got[0].get(n) for n in names]

        def want(what, got, names, values):
            check(what, lambda: pick(got(), *names) == values or pick(got(), *names))
        whole = [jobs, listing(runs), prs, *checks]
        r = run(whole)
        full = lambda: r
        want("a failed ci.yml run fills cfr_ci, and its failing job's unit cfr_tests beside a tests.yml run (over concluded runs)",
             full, ("cfr_any", "cfr_ci", "cfr_tests", "cfr_governance", "main_cancelled", "cfr_ci_cancelled"),
             ["0.5", "0.333", "0.5", "0.0", "2", "2"])
        want("the workflow, not the run's own name, is the key of time to restore", full,
             ("ttr_median_h_ci.yml",), ["49.0"])
        want("merge keying: the merge's own ci.yml suite, failed over failed plus passed", full,
             ("cfr_merge_keyed", "cfr_merge_unmeasured", "cfr_merge_cancelled"), ["0.333", "3", "2"])
        want("before the exclusion a cancelled merge with a red job is unmeasured (#5426)", full,
             ("cfr_merge_unexcluded", "cfr_merge_unexcluded_unmeasured"), ["0.667", "3"])
        want("head keying: over the heads read, with and without the diff-independent red", full,
             ("cfr_head_keyed", "cfr_head_unmeasured", "cfr_head_diff_dependent"), ["0.4", "1", "0.2"])
        want("every entry matched: no name unmatched", full, ("cfr_exclusions_unmatched",), ["[]"])
        check("and exit 0", lambda: r[1] == 0 or r[1])
        units = ("cfr_ci", "cfr_tests", "cfr_governance")
        want("a failed run whose jobs were not read: the unit rows are n/a, the workflow's is not",
             lambda: run([[jobs[0], None], *whole[1:]]), units, ["0.333", "n/a", "n/a"])
        many = [push(1, m[1], "success")] * 1000
        fed = ("window_cut", "main_heads", "cfr_any", *units, "ttr_median_h_ci.yml", "cfr_merge_keyed",
               "cfr_merge_unexcluded", "governance_failing_job_record")
        want("a listing cut short of the window's start: every rate it feeds is n/a",
             lambda: run([jobs, listing(many + runs[2:]), prs, *checks]), fed, ["true"] + ["n/a"] * 9)
        want("a full listing that reaches the start is not cut (control)",
             lambda: run([jobs, listing(many + runs), prs, *checks], start=day(2, 1)),
             ("window_cut", "cfr_ci"), ["false", "0.333"])
        want("a window with no merge has no rate", lambda: run(whole, since=m[6]),
             ("d13_window_merges", "cfr_merge_keyed", "cfr_head_keyed", "cfr_head_diff_dependent",
              "cfr_exclusions_unmatched"), ["0", "n/a", "n/a", "n/a", "n/a"])
        want("a window with no push run has no rate", lambda: run([listing([]), prs, *checks]),
             ("main_heads", "cfr_any", *units), ["0"] + ["n/a"] * 4)
        check("a push-run listing that was not read raises", lambda: L.raises(lambda: run([[listing([])[0], None], prs])))
        for lists_ in (dict(excluded="recorded"), dict(independent="nightly")):
            lists(**lists_)
            name = json.dumps([*lists_.values()])
            check(f"an entry no merge delivered is named and exits 1: {name}",
                  lambda: ((g := run(whole))[0].get("cfr_exclusions_unmatched"), g[1]) == (name, 1) or g)
        lists()
    page = [{"created_at": day(3)}] * 1000
    check("a listing at the 1000-result cap is cut unless it reaches the start; a shorter one never is",
          lambda: [is_cut(page, day(2)), is_cut(page, day(3)), is_cut(page[1:], day(2))] == [True, False, False])
    by_job = lambda *names: [{"jobs": [{"name": n, "conclusion": "failure"} for n in names]}]
    with L.stubbed([["actions/runs/9/jobs", by_job("tests / fast (3.14)") + by_job("governance / record")]]):
        check("a failed run's jobs are read to the last page, and the governance ones named",
              lambda: (got := unit_reds({"s": {"ci.yml": {"id": 9, "conclusion": "failure"}}}))
              == ({"tests": {"s"}, "governance": {"s"}}, {"record": 1}, 1) or got)
    check("by name: each keying over its own number of merges",
          lambda: cfr_by_name({1: {"x"}}, {1: {"x"}}, 1, 2) == {"x": [1.0, 0.5]})
    drop = lambda names: cfr_keyings({1: names}, {}, {"record"}, 1)["merge_keyed"]
    check("the exclusion matches the delivered name, its unit stripped", lambda: drop({"governance / record"}) == 0.0)
    check("and only that job (control)", lambda: drop({"governance / recorder"}) == 1.0)
    # #5498: latest_by_name bounded by mergedAt ignores runs started after merge and missing started_at.
    r_before = {"name": "gate", "conclusion": "failure", "started_at": "2026-01-05T10:00:00Z"}
    r_after = {"name": "gate", "conclusion": "success", "started_at": "2026-01-05T12:00:00Z"}
    r_nostart = {"name": "other", "conclusion": "failure"}
    check("latest_by_name(until=mergedAt) drops runs started after mergedAt and missing started_at (#5498)",
          lambda: (got := latest_by_name([r_before, r_after, r_nostart], until="2026-01-05T11:00:00Z"))
          == {"gate": r_before} or got)
    # #5426: merge_state treats a cancelled ci.yml run as unmeasured even when a job was red.
    check("merge_state treats a cancelled run as unmeasured even with a red job (#5426)",
          lambda: merge_state({"governance / record"}, "cancelled", (), run_conclusion="cancelled") == "unmeasured")
    # #5380: a PR carried as a second parent of a merge commit in D13_SINCE..D13_HEAD is counted and credited to the landing merge.
    with tempfile.TemporaryDirectory() as td:
        throwaway_git_init(td, "-q", "-b", "main")
        tree = L.git("hash-object", "-t", "tree", "-w", "/dev/null", root=td).strip()

        def mkc(parents, t_iso):
            cmd = ["git", "-C", td, "commit-tree", tree]
            for par in parents:
                cmd += ["-p", par]
            cmd += ["-m", "c"]
            return subprocess.run(
                cmd, env={**throwaway_git_env(), "GIT_COMMITTER_DATE": t_iso, "GIT_AUTHOR_DATE": t_iso},
                capture_output=True, text=True, check=True).stdout.strip()
        b0 = mkc([], day(1))
        carried_mc = mkc([b0], day(3))
        land = mkc([b0, carried_mc], day(4))
        L.git("tag", "v0.0.1", b0, root=td)
        L.git("tag", "v0.1.0", land, root=td)
        art = Path(td, CFR_EXCLUSIONS)
        art.parent.mkdir(parents=True)
        art.write_text(json.dumps({"excluded_jobs": {"record": {}}, "diff_independent": {"nightly-status": {}}}))
        c_runs = [dict(id=1, name=f"CI code sha={land}", path=".github/workflows/ci.yml", head_sha=land,
                       conclusion="success", check_suite_id=201, created_at=day(4, 1), updated_at=day(4, 2))]
        c_checks = [
            [f"commits/{land}/check-runs", [{"check_runs": [dict(name="gate", conclusion="success", started_at=day(4, 1), check_suite={"id": 201}),
                                                              dict(name="governance / record", conclusion="success", started_at=day(4, 1), check_suite={"id": 201})]}]],
            [f"commits/head_c/check-runs", [{"check_runs": [dict(name="tests / nightly-status", conclusion="success", started_at=day(3, 1), check_suite={"id": 0})]}]],
            [f"commits/head_c2/check-runs", [{"check_runs": [dict(name="gate", conclusion="success", started_at=day(4, 0), check_suite={"id": 0})]}]],
        ]
        c_prs = ["graphql", {"data": {"repository": {"pullRequests": {
            "pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [
                {"number": 10, "mergedAt": day(3), "updatedAt": day(4), "headRefOid": "head_c", "mergeCommit": {"oid": carried_mc}},
                {"number": 11, "mergedAt": day(4), "updatedAt": day(4), "headRefOid": "head_c2", "mergeCommit": {"oid": land}}]}}}}]
        p_c = command([["actions/runs[?]", [{"workflow_runs": c_runs}]], c_prs, *c_checks], td,
                      D11_WINDOW_START=day(1), D11_WINDOW_END=day(10), D13_SINCE=b0, D13_HEAD=land)
        got_c = {x[7:].split("=", 1)[0]: x[7:].split("=", 1)[1].split(" ")[0]
                 for x in p_c.stdout.splitlines() if x.startswith("RESULT ")}
        check("D13 window counts carried PR landed inside batch merge (#5380)",
              lambda: (got_c.get("d13_window_merges"), got_c.get("d13_window_carried")) == ("2", "1") or got_c)
    return check.done()


if __name__ == "__main__":  # the command's own entry; an importer sets its own window
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(self_test())
    missing = [v for v in WINDOW_VARS if not os.environ.get(v)]
    if missing:
        print(f"dora_keys: set {', '.join(missing)}: no window has a default (see the header)", file=sys.stderr)
        sys.exit(2)
    sys.exit(main())
