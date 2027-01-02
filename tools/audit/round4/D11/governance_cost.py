#!/usr/bin/env python3
"""D11 / round 4 -- what the governance loop costs per merge, and how many rounds it takes.

METRIC, over the pull requests merged in D11_WINDOW_START .. D11_WINDOW_END:
seconds per merge, governance against gate, on THREE SURFACES, each its own row
and never one total alone:
  head           the check runs at the merged head.
  earlier_heads  the check runs at the pull request's other listed commits. A
                 commit a force-push replaced is in no listing, so this row is
                 a floor.
  main           the check runs `push` and `workflow_run` runs left at the
                 window's first-parent commits of `origin/main` (fetch it
                 first), over the window's merges. Scheduled and dispatched
                 runs are left out: no merge started them.
  <row>_governance_seconds_mean  sum of (completed_at - started_at) over the job
                                 executions whose name's job id is in GOV below,
                                 over the merges.
  <row>_gate_seconds_mean        the same sum over every other execution.
  <row>_governance_share         governance seconds / both.
  head_*_seconds_median          the merged head's two medians.
  body_rounds                    `pr-contract` executions at the merged head,
                                 per merge: a body edit re-runs it. The skipped
                                 row a caller leaves is no round (#4517).

AN EXECUTION IS COUNTED ONCE. Every attempt is read, so a job that was run again
counts again; but GitHub lists a job that a re-run did NOT run again under the
new attempt too, with a new id and the first execution's own times and runner.
Summed as listed, those copies are more than half the seconds of a merged head.

A row with a reading that was not taken, and any row over no merge, is `n/a`.

These are DURATIONS REPORTED BY GITHUB, not wall clock on this box, so they are
contention-immune: no `load1` or `thread_factor` applies and none is quoted.

COMMAND (from the repository root):
  D11_WINDOW_START=2026-12-12T14:15:42Z D11_WINDOW_END=2026-12-19T14:15:42Z \
  PYTHONPATH=tests/hastub python3 tools/audit/round4/D11/governance_cost.py
Self-test, over a stub `gh`: python3 -I tools/audit/round4/D11/governance_cost.py --self-test

EXPECTED over that week (tolerance: exact, the window is closed), taken on
2026-12-25 with the pull requests served over REST; seconds are means a merge:
  merges=115
  head           governance=3483   gate=15203  share=0.186
  earlier_heads  governance=15123  gate=88268  share=0.146
  main           governance=5148   gate=14625  share=0.26
  body_rounds_mean=1.14  body_rounds_max=5  api_failures=0
MACHINE: any; reads the same cache the other D11 harnesses fill.

PERTURBATION. Move `pr-contract` out of the governance set in GOV below and
`head_governance_share` must fall; that is the control that the split is reading
names rather than reporting a constant.
"""

import datetime
import os
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d11lib as L  # noqa: E402

# The rule this set is derived from (#1241, D13-04): every job defined in
# .github/workflows/governance.yml, plus `briefs` (tests.yml), ci.yml's
# `sweep-self` (gate-sweep.yml's `sweep` where that file cannot start) and the jobs of
# `pr-contract.yml`, `budget-raise-gate.yml` and `gate-sweep.yml`,
# governance jobs held in their own files for their triggers. The set is
# carried here rather than parsed live because a harness is pinned, not
# self-modifying -- but tests/entities.py pins it BOTH WAYS against the
# workflow files: a GOV member that no workflow defines (the renamed
# `record-status`, which cost this instrument a window of delivery-status
# seconds counted as gate) and a job of one of those governance workflow
# files missing from GOV both redden there (D11-s1-72: before this PR the
# pin only enforced the second direction for governance.yml itself, so a new
# job added to pr-contract.yml, budget-raise-gate.yml or
# budget-raise-gate-rerun.yml -- as `rerun-stale-verdict` was -- passed
# uncounted), so the next job any of the four grows is refused until this
# set names it. A job of ci.yml itself is sorted there too, `_GOV_CI_JOBS` or
# `_NOT_GOV_CI` (`arch-score` is in the second), and one in neither is refused.
# After the layout cut-over (DESIGN-P2 section 9) the two rerun workflows are
# gone, `gate-sweep.yml`'s job replaces them, and a check run is named
# `<unit> / <job>` (`bare` strips the unit), so GOV stays keyed by job id.
GOV = {"policy-docs", "env-matrix", "wave-script", "pr-contract", "record",
       "briefs",
       "instrument-self-tests", "budget-raise-gate", "sweep", "sweep-self"}
W0 = os.environ.get("D11_WINDOW_START", "2026-09-09T09:37:08Z")
W1 = os.environ.get("D11_WINDOW_END", L.BASELINE_UTC)
bare = L.bare


def dur(c):
    if not c.get("started_at") or not c.get("completed_at"):
        return 0.0
    a = datetime.datetime.fromisoformat(c["started_at"].replace("Z", "+00:00"))
    b = datetime.datetime.fromisoformat(c["completed_at"].replace("Z", "+00:00"))
    return max(0.0, (b - a).total_seconds())


def seconds(runs):
    """(governance, gate) seconds of a listing's executions."""
    g = sum(dur(c) for c in runs if bare(c["name"]) in GOV)
    return g, sum(map(dur, runs)) - g


def executions(sha):
    """The job executions at a commit, each once (see the header), or None when unread."""
    runs = L.check_runs(sha, True)
    return None if runs is None else [*{
        (c["check_suite"]["id"], c["name"], c["started_at"], c["completed_at"]): c
        for c in runs if c["conclusion"] != "skipped"}.values()]


def every(readings):
    """The readings in one list, or None when one was not taken."""
    out = []
    for r in readings:
        if r is None:
            return None
        out.append(r)
    return out


def earlier(n, seen):
    """The executions at the commits #n lists that are not in `seen`, which then holds them."""
    pages = L.api(f"repos/{L.REPO}/pulls/{n}/commits?per_page=100", paginate=True)
    if pages is None:
        return None
    shas = [c["sha"] for page in pages for c in page if c["sha"] not in seen]
    seen.update(shas)
    runs = every(map(executions, shas))
    return None if runs is None else sum(runs, [])


def on_main(sha):
    """The executions at `sha` that a push, or the end of another run, started there."""
    pages = L.api(f"repos/{L.REPO}/actions/runs?head_sha={sha}&per_page=100", paginate=True)
    runs = executions(sha)
    if pages is None or runs is None:
        return None
    suites = {r["check_suite_id"] for page in pages for r in page["workflow_runs"]
              if r["event"] in ("push", "workflow_run")}
    return [c for c in runs if c["check_suite"]["id"] in suites]


def row(name, listings, merges):
    """Print one surface's seconds per merge."""
    known = listings is not None and merges > 0
    g, t = map(sum, zip((0, 0), *map(seconds, listings))) if known else (0, 0)
    L.result(f"{name}_governance_seconds_mean", round(g / merges) if known else "n/a", "s/merge")
    L.result(f"{name}_gate_seconds_mean", round(t / merges) if known else "n/a", "s/merge")
    L.result(f"{name}_governance_share", round(g / (g + t), 3) if g + t else "n/a")


def main():
    prs = L.merged_prs(W0)
    win = sorted(n for n, p in prs.items() if W0 <= p["mergedAt"] <= W1)
    commits = [line.split() for line in
               L.git("log", "--first-parent", "--format=%H %cI", "origin/main").splitlines()]
    held = {sha for sha, _ in commits}
    landed = L.landing_commits("origin/main")
    window = [sha for sha, t in commits if W0 <= L.utc(t) <= W1]
    absent = [n for n in win if prs[n]["baseRefName"] == "main" and prs[n]["mergeCommit"]["oid"] not in landed]
    carried = [n for n in win if prs[n]["baseRefName"] == "main"
               and prs[n]["mergeCommit"]["oid"] in landed and prs[n]["mergeCommit"]["oid"] not in held]
    if carried:
        print(f"carried off first-parent (credited to landing commit): {len(carried)} {carried}")
    if absent:
        print(f"origin/main does not hold the merges of {absent}: fetch it; the main row is not read")
    heads = every(executions(prs[n]["headRefOid"]) for n in win)
    seen = {prs[n]["headRefOid"] for n in win} | held
    print(f"window {W0} .. {W1}  merges: {len(win)}  first-parent commits: {len(window)}")
    L.result("merges", len(win))
    L.result("carried_off_first_parent", len(carried))
    row("head", heads, len(win))
    row("earlier_heads", every(earlier(n, seen) for n in win), len(win))
    row("main", None if absent else every(map(on_main, window)), len(win))
    if heads:
        for name, values in zip(("governance", "gate"), zip(*map(seconds, heads))):
            L.result(f"head_{name}_seconds_median", round(statistics.median(values)), "s/merge")
        rounds = [sum(bare(c["name"]) == "pr-contract" for c in rs) for rs in heads]
        print(f"body rounds distribution: {dict(sorted(Counter(rounds).items()))}")
        L.result("body_rounds_mean", round(statistics.mean(rounds), 2))
        L.result("body_rounds_median", int(statistics.median(rounds)))
        L.result("body_rounds_max", max(rounds))
    L.footer()


def self_test():
    """The command over a throwaway repository and a stub `gh`, one planted defect at a time."""
    import subprocess
    import tempfile
    from pathlib import Path
    root = next(p for p in Path(__file__).resolve().parents if (p / "tests/throwaway_git.py").is_file())
    sys.path.append(str(root / "tests"))
    from throwaway_git import throwaway_git_env, throwaway_git_init
    check = L.Checks("governance_cost")
    ids = iter(range(1, 1000))

    def job(name, start, seconds, suite=1, conclusion="success"):
        at = lambda n: f"2026-01-05T{n // 3600:02d}:{n % 3600 // 60:02d}:{n % 60:02d}Z"
        return dict(id=next(ids), name=name, conclusion=conclusion, started_at=at(start),
                    completed_at=at(start + seconds), check_suite={"id": suite})
    with tempfile.TemporaryDirectory() as d:
        throwaway_git_init(d, "-q", "-b", "main")
        tree, parent, shas = L.git("hash-object", "-t", "tree", "-w", "/dev/null", root=d).strip(), None, []
        for day in (1, 5, 6, 7, 20):  # before the window, #1's merge, a direct push, #2's merge, after it
            t = f"2026-01-{day:02d}T00:00:00Z"
            parent = subprocess.run(
                ["git", "-C", d, "commit-tree", tree, *(["-p", parent] if parent else []), "-m", "c"],
                env={**throwaway_git_env(), "GIT_COMMITTER_DATE": t, "GIT_AUTHOR_DATE": t},
                capture_output=True, text=True, check=True).stdout.strip()
            shas.append(parent)
        _, m1, direct, m2, _ = shas
        L.git("update-ref", "refs/remotes/origin/main", parent, root=d)
        checks = {
            "head1": [job("governance / policy-docs", 0, 100), job("governance / policy-docs", 0, 100),
                      job("tests / fast (3.14)", 0, 300), job("pr-contract / pr-contract", 0, 10),
                      job("pr-contract / pr-contract", 50, 10), job("pr-contract", 60, 0, conclusion="skipped")],
            "head2": [job("tests / fast (3.14)", 0, 200), job("sweep-self", 0, 20),
                      job("pr-contract", 60, 0, conclusion="skipped")],
            "early": [job("governance / policy-docs", 0, 40), job("tests / fast (3.14)", 0, 60)],
            m1: [job("tests / fast (3.14)", 0, 500, 11), job("sweep", 0, 50, 12), job("Nightly leg", 0, 9000, 13)],
            direct: [job("governance / policy-docs", 0, 30, 14)], m2: []}
        suites = {m1: [(11, "push"), (12, "workflow_run"), (13, "schedule")], direct: [(14, "push")], m2: []}
        commits = {1: ["early", "head1"], 2: ["early", "head2"]}
        merge = {1: m1, 2: m2}
        world = {
            "graphql": {"data": {"repository": {"pullRequests": {
                "pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [
                    {"number": n, "mergedAt": f"2026-01-{day:02d}T00:00:00Z", "updatedAt": "2026-01-09T00:00:00Z",
                     "headRefOid": f"head{n}", "baseRefName": "main", "mergeCommit": {"oid": merge[n]}}
                    for n, day in ((1, 5), (2, 7))]}}}},
            **{f"commits/{s}/check-runs.*filter=all": [{"check_runs": r}] for s, r in checks.items()},
            # The default listing: one run of a name in a suite.
            **{f"commits/{s}/check-runs": [{"check_runs": [*{c["name"]: c for c in r}.values()]}]
               for s, r in checks.items()},
            **{f"actions/runs[?]head_sha={s}": [{"workflow_runs": [
                {"check_suite_id": i, "event": e} for i, e in v]}] for s, v in suites.items()},
            **{f"pulls/{n}/commits": [[{"sha": s} for s in v]] for n, v in commits.items()}}

        def run(end="2026-01-10T00:00:00Z", start="2026-01-04T00:00:00Z", **moved):
            """{result: value} of the command, `moved` naming the answers that differ."""
            unread = {k: None for k in moved.get("unread", ())}
            with L.stubbed([*{**world, **unread}.items()]):
                p = subprocess.run([sys.executable, "-I", __file__], capture_output=True, text=True, cwd=d, env={
                    **os.environ, "D11_CACHE": str(L.CACHE),
                    "D11_WINDOW_START": start, "D11_WINDOW_END": end})
            got = dict(x[7:].split("=", 1) for x in p.stdout.splitlines() if x.startswith("RESULT "))
            if "baseline_sha" not in got:
                raise RuntimeError(p.stderr.strip().splitlines()[-1])
            return {k: v.split(" ")[0] for k, v in got.items()}

        def want(what, got, row, values):
            names = [f"{row}_{k}" for k in ("governance_seconds_mean", "gate_seconds_mean", "governance_share")]
            check(what, lambda: (v := [got().get(n) for n in names]) == values or v)
        none = ["n/a"] * 3
        full = run()
        want("head: every execution once, a job a re-run carried over not again, sweep-self governance",
             lambda: full, "head", ["70", "250", "0.219"])
        want("earlier_heads: the other listed commits, one two pull requests list counted once",
             lambda: full, "earlier_heads", ["20", "30", "0.4"])
        want("main: push and workflow_run suites, a direct push's too, over merges; a schedule's never",
             lambda: full, "main", ["40", "250", "0.138"])
        check("body_rounds: executed pr-contract runs, never a skipped row",
              lambda: (v := [full.get(f"body_rounds_{k}") for k in ("mean", "max")]) == ["1", "2"] or v)
        check("no row is a total of the others", lambda: "governance_share" not in full)
        for key, row in (("commits/head1/check-runs.*filter=all", "head"), ("pulls/2/commits", "earlier_heads"),
                         ("commits/early/check-runs.*filter=all", "earlier_heads"),
                         (f"actions/runs[?]head_sha={direct}", "main"),
                         (f"commits/{m1}/check-runs.*filter=all", "main")):
            got = run(unread=[key])
            want(f"{row}: n/a when {key.replace(m1, 'M1').replace(direct, 'D')[:24]} was not read", lambda: got, row, none)
            other = "main" if row != "main" else "earlier_heads"
            want(f"and {other} is read as before (control)", lambda: got, other,
                 [full.get(f"{other}_{k}") for k in ("governance_seconds_mean", "gate_seconds_mean", "governance_share")])
        for row in ("head", "earlier_heads", "main"):
            want(f"{row}: n/a over no merge", lambda: run(end="2026-01-04T12:00:00Z"), row, none)
        want("main: a merge at the window's first and last second is in it",
             lambda: run(end="2026-01-05T00:00:00Z", start="2026-01-05T00:00:00Z"), "main", ["50", "500", "0.091"])
        listed = lambda *items: [[i] for i in items]
        with L.stubbed([["pulls/9/commits", listed({"sha": "p1"}, {"sha": "p2"})],
                        ["commits/p", [{"check_runs": [job("gate", 0, 5)]}]],
                        ["actions/runs[?]head_sha=p1", [{"workflow_runs": []},
                                                        {"workflow_runs": [{"check_suite_id": 1, "event": "push"}]}]]]):
            check("the commits of a pull request, and the runs at a commit, are read to the last page",
                  lambda: (v := [len(earlier(9, set())), len(on_main("p1"))]) == [2, 1] or v)
        L.git("update-ref", "refs/remotes/origin/main", m1, root=d)
        want("main: n/a when origin/main does not hold a merge of the window", run, "main", none)
        L.git("update-ref", "refs/remotes/origin/main", parent, root=d)
        t_car = "2026-01-06T12:00:00Z"
        side = subprocess.run(
            ["git", "-C", d, "commit-tree", tree, "-p", m1, "-m", "carried"],
            env={**throwaway_git_env(), "GIT_COMMITTER_DATE": t_car, "GIT_AUTHOR_DATE": t_car},
            capture_output=True, text=True, check=True).stdout.strip()
        m_batch = subprocess.run(
            ["git", "-C", d, "commit-tree", tree, "-p", parent, "-p", side, "-m", "batch"],
            env={**throwaway_git_env(), "GIT_COMMITTER_DATE": "2026-01-20T00:00:00Z", "GIT_AUTHOR_DATE": "2026-01-20T00:00:00Z"},
            capture_output=True, text=True, check=True).stdout.strip()
        L.git("update-ref", "refs/remotes/origin/main", m_batch, root=d)
        carried_world = {
            **world,
            "graphql": {"data": {"repository": {"pullRequests": {
                "pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": [
                    *world["graphql"]["data"]["repository"]["pullRequests"]["nodes"],
                    {"number": 3, "mergedAt": "2026-01-06T12:00:00Z", "updatedAt": "2026-01-09T00:00:00Z",
                     "headRefOid": "head2", "baseRefName": "main", "mergeCommit": {"oid": side}}]}}}},
            "pulls/3/commits": [[{"sha": "head2"}]],
            f"actions/runs[?]head_sha={m_batch}": [{"workflow_runs": []}],
            f"commits/{m_batch}/check-runs.*filter=all": [{"check_runs": []}],
            f"commits/{m_batch}/check-runs": [{"check_runs": []}],
        }
        with L.stubbed([*carried_world.items()]):
            p_car = subprocess.run([sys.executable, "-I", __file__], capture_output=True, text=True, cwd=d, env={
                **os.environ, "D11_CACHE": str(L.CACHE),
                "D11_WINDOW_START": "2026-01-04T00:00:00Z", "D11_WINDOW_END": "2026-01-10T00:00:00Z"})
        got_car = {x[7:].split("=", 1)[0]: x[7:].split("=", 1)[1].split(" ")[0]
                   for x in p_car.stdout.splitlines() if x.startswith("RESULT ")}
        check("main: a carried PR landed off first-parent does not void the main row",
              lambda: got_car.get("main_governance_seconds_mean") != "n/a" and got_car.get("carried_off_first_parent") == "1"
              or got_car)
    return check.done()


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(self_test())
    main()
