"""Self-test of round_metrics.py: the empty-input null control, a planted case per read, and one mutant per predicate.

Run through round_metrics.py's own test mode. Offline: planted state dirs, a throwaway git
repository (tests/throwaway_git.py) for the roster-entry clock, the merge classes, the round
windows and the gate check count, and a fake paginator for the producer's API half. The mutants
edit a temp copy of round_metrics.py; a mutant that survives, or whose copy does not run, fails.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

T0 = 1_800_000_000  # 2027-01-15T08:00Z; every planted stamp is T0 plus hours
H = 3600
D = 86400


def chk(f) -> bool:
    """A case that raises reads False, so a mutant that crashes a read is killed by its case's FAIL line."""
    try:
        return bool(f())
    except Exception:
        return False


def load(path: Path):
    spec = importlib.util.spec_from_file_location("round_metrics_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def at(m, hours: float) -> str:
    return m.datetime.fromtimestamp(T0 + hours * H, m.timezone.utc).isoformat().replace("+00:00", "Z")


def tsv(rows) -> str:
    return "sha\tpr\tct\tclass\ttokens\tgroup\tentered\n" + "".join(
        f"s{i}\t{i}\t{T0 + ct * H}\t{c}\tb\t{g}\t{'' if e is None else T0 + e * H}\n" for i, (ct, c, g, e) in enumerate(rows))


def state(td: Path, merges=None, runs=None, jobs=None, ci=None, tokens=None) -> Path:
    d = td / "sc"
    (d / "jobs").mkdir(parents=True, exist_ok=True)
    if merges is not None:
        (d / "merges.tsv").write_text(tsv(merges))
    if runs is not None:
        (d / "runs.json").write_text(json.dumps(runs))
    if ci is not None:
        (d / "ci_runs.json").write_text(json.dumps(ci))
    for rid, doc in (jobs or {}).items():
        (d / "jobs" / f"jobs_{rid}.json").write_text(json.dumps(doc))
    if tokens is not None:
        (d / "tokens.tsv").write_text("t\tseat_class\ttokens\n" + "".join(f"{t}\t{c}\t{n}\n" for t, c, n in tokens))
    return d


def gate_doc(*concl, attempt=1):
    """A job listing whose gate job concluded concl[k] at attempt k+1."""
    return {"attempt": attempt, "jobs": [{"name": "gate", "conclusion": c, "run_attempt": k + 1,
                                          "started_at": None, "completed_at": None} for k, c in enumerate(concl)]}


def git_cases(m, tests: Path, r: dict) -> None:
    sys.path.insert(0, str(tests))
    from throwaway_git import throwaway_git_init
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo"
        repo.mkdir()
        env = throwaway_git_init(repo, "-q", "-b", "main")

        def commit(when: int, files: dict, msg="c", merge_of=None):
            for f, text in files.items():
                (repo / f).parent.mkdir(parents=True, exist_ok=True)
                (repo / f).write_text(text)
            subprocess.run(["git", "add", "-A"], cwd=repo, env=env, check=True)
            e = dict(env, GIT_COMMITTER_DATE=f"{when} +0000", GIT_AUTHOR_DATE=f"{when} +0000")
            if merge_of:
                subprocess.run(["git", "merge", "-q", "--no-ff", "-m", msg, merge_of], cwd=repo, env=e, check=True)
            else:
                subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", msg], cwd=repo, env=e, check=True)
            return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, env=env, capture_output=True, text=True).stdout.strip()

        ros = "dev/programme/rosters/wave-r1-groups.json"
        g = lambda *names: json.dumps({"groups": [{"group": n, "resume": {"pr": 7} if n == "G-PR" else {}} for n in names]},
                                      indent=1)
        commit(T0, {ros: g("G-A"), "tools/ci/gate.py": "REQUIRED = {'push': ('a', 'b')}\n",
                   "dev/audit/rounds/round1/JUDGE.json": "[]"}, "base")
        subprocess.run(["git", "tag", "v0.0.0"], cwd=repo, env=env, check=True)
        commit(T0 + 2 * H, {ros: g("G-A", "G-B", "G-PR")}, "add G-B")
        subprocess.run(["git", "tag", "v1.0.0"], cwd=repo, env=env, check=True)
        commit(T0 + 3 * H, {ros: g("G-PR", "G-B", "G-A")}, "reorder: no group is added again")
        subprocess.run(["git", "checkout", "-q", "-b", "fix/g-b-p2"], cwd=repo, env=env, check=True)
        commit(T0 + 4 * H, {"custom_components/x.py": "x = 1\n"})
        subprocess.run(["git", "checkout", "-q", "main"], cwd=repo, env=env, check=True)
        commit(T0 + 5 * H, {}, "Merge pull request #5 from o/fix/g-b-p2", merge_of="fix/g-b-p2")
        subprocess.run(["git", "checkout", "-q", "-b", "fix/other"], cwd=repo, env=env, check=True)
        commit(T0 + 6 * H, {"tools/ci/gate.py": "REQUIRED = {'push': ('a', 'b', 'c')}\n"})
        subprocess.run(["git", "checkout", "-q", "main"], cwd=repo, env=env, check=True)
        commit(T0 + 7 * H, {}, "Merge pull request #7 from o/fix/other", merge_of="fix/other")
        subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"], cwd=repo, env=env, check=True)

        e = m.roster_entries(repo, "main", {})
        r["roster clock: a group's entry is the commit that first added it, not a later reorder"] = \
            e["entered"] == {"G-A": T0, "G-B": T0 + 2 * H, "G-PR": T0 + 2 * H}
        e2 = m.roster_entries(repo, "main", {"tip": e["tip"], "entered": {"G-A": 1}})
        r["roster clock: an incremental scan from the cached tip keeps the cache"] = e2["entered"] == {"G-A": 1}
        groups = m.rosters_at(repo, "main")
        rows = m.merge_rows(repo, T0, [], groups, e["entered"])
        r["merges: classes by machinery_ratchet, a split part maps to its group, resume.pr wins"] = \
            [(x["pr"], x["class"], x["group"], x["entered"]) for x in rows] == \
            [(5, "production", "G-B", str(T0 + 2 * H)), (7, "machinery", "G-PR", str(T0 + 2 * H))]
        r["merges: a cached class is not re-derived"] = \
            m.merge_rows(repo, T0, [{"sha": rows[0]["sha"], "class": "record"}], groups, {})[0]["class"] == "record"
        # Batch merge commit carrying Group: trailers in brought-in commits (and one unknown group ignored).
        subprocess.run(["git", "checkout", "-q", "-b", "feat/batch-ab", "v1.0.0"], cwd=repo, env=env, check=True)
        commit(T0 + 7 * H + 60, {"docs/ba.md": "a\n"}, "Merge a into batch\n\nGroup: G-A\nGroup: UNKNOWN\n")
        commit(T0 + 7 * H + 120, {"docs/bb.md": "b\n"}, "Merge b into batch\n\nGroup: G-B\n")
        subprocess.run(["git", "checkout", "-q", "main"], cwd=repo, env=env, check=True)
        batch_sha = commit(T0 + 8 * H, {}, "Merge pull request #8 from o/feat/batch-ab", merge_of="feat/batch-ab")
        subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"], cwd=repo, env=env, check=True)
        b_rows = m.merge_rows(repo, T0, [], groups, e["entered"])
        b_row = next((x for x in b_rows if x["sha"] == batch_sha), {})
        shared_groups = [{"group": "G-A", "resume": {"pr": 7}}, {"group": "G-B", "resume": {"pr": 7}}]
        shared_row = next((x for x in m.merge_rows(repo, T0, [], shared_groups, e["entered"]) if x["pr"] == 7), {})
        r["merges: batch merge links every Group: trailer in <p1>..<p2> and ignores unknown groups"] = \
            (b_row.get("group"), b_row.get("entered")) == ("G-A,G-B", f"{T0},{T0 + 2 * H}")
        r["merges: shared resume.pr links every roster group naming that PR"] = \
            (shared_row.get("group"), shared_row.get("entered")) == ("G-A,G-B", f"{T0},{T0 + 2 * H}")
        subprocess.run(["git", "reset", "-q", "--hard", "HEAD~1"], cwd=repo, env=env, check=True)
        subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"], cwd=repo, env=env, check=True)
        import re
        tg = sys.modules["topic_grammar"]  # merge_rows reads the subject grammar from its one owner at call time
        own, tg.MERGE_SUBJECT = tg.MERGE_SUBJECT, re.compile(r"^Merge pull request #(\d+) from (\S+)")
        try:
            moved = [x["tokens"] for x in m.merge_rows(repo, T0, [], groups, {})]
        finally:
            tg.MERGE_SUBJECT = own
        r["merges: the subject grammar is topic_grammar's, shared with merge_train: a variant owner pattern moves "
          "the rows' branch, the owner's own reads the head (null control)"] = \
            moved == ["o/fix/g-b-p2", "o/fix/other"] and [x["tokens"] for x in rows] == ["fix/g-b-p2", "fix/other"]
        w = m.round_window(repo, 2, T0 + 9 * H)
        r["window: an open round runs from its opening tag to now"] = w == (float(T0 + 2 * H), float(T0 + 9 * H), "open")
        r["window: a closed round runs from its opening tag to its own"] = \
            m.round_window(repo, 1, T0 + 9 * H) == (float(T0), float(T0 + 2 * H), "closed")
        r["window: a round with no opening tag is unread"] = m.round_window(repo, 5, T0) is None
        r["window: the open round is one past the newest major tag"] = m.open_round(repo) == 2
        r["gate checks: REQUIRED['push'] counted at the window's two ends"] = \
            m.gate_checks(repo, T0 + H, T0 + 8 * H) == "2 at the window's start, 3 at its end"
        r["gate checks: a commit without gate.py is unread"] = m.gate_checks_at(repo, "HEAD~9999") is None
        r["round_groups: each group carries its roster's round"] = [k for k, _ in m.round_groups(repo, "main")] == [1, 1, 1]

        # a late production merge after round 2's one finder baseline (merge #5), and the plan history
        subprocess.run(["git", "checkout", "-q", "-b", "fix/g-a"], cwd=repo, env=env, check=True)
        commit(T0 + 10 * H, {"custom_components/y.py": "y = 1\n"})
        subprocess.run(["git", "checkout", "-q", "main"], cwd=repo, env=env, check=True)
        commit(T0 + 11 * H, {}, "Merge pull request #9 from o/fix/g-a", merge_of="fix/g-a")
        rounds = "dev/audit/rounds/round{}/"
        judge = repo / rounds.format(2) / "JUDGE.json"
        commit(T0 + 12 * H, {rounds.format(2) + "LEADS.json": json.dumps([{"baseline_sha": rows[0]["sha"][:12]}]),
                             rounds.format(4) + "X.json": '{"baseline_sha": "deadbeefdead"}', str(judge.relative_to(repo)): "[]"})
        judge.unlink()
        commit(T0 + 13 * H, {}, "the register leaves")
        commit(T0 + 14 * H, {str(judge.relative_to(repo)): "[]"}, "and comes back: the first add is the register")
        commit(T0 + 15 * H, {"dev/programme/rosters/wave-r2-groups.json": json.dumps({"groups": [
            {"group": "R2-A", "kind": "feature", "resume": {"stage": "deferred"}},
            {"group": "R2-B", "kind": "fix", "resume": {"stage": "done"}}, {"note": "no group key"}]})}, "round 2's roster")
        subprocess.run(["git", "checkout", "-q", "-b", "plan1", "v0.0.0"], cwd=repo, env=env, check=True)
        for k, day in enumerate((20, 22, 21)):  # round 1's pages, each half an hour apart inside its closed window
            commit(T0 + (k + 1) * H // 2, {"handoff/round1/state/PLAN.html": f"<p>merge batches, closure 2027-01-{day}T08:00Z.</p>"})
        subprocess.run(["git", "update-ref", "refs/remotes/origin/handoff/audit-r1-plan", "plan1"], cwd=repo, env=env, check=True)
        subprocess.run(["git", "checkout", "-q", "main"], cwd=repo, env=env, check=True)
        subprocess.run(["git", "checkout", "-q", "-b", "plan"], cwd=repo, env=env, check=True)
        page = "handoff/round2/state/PLAN.html"
        for hr, text in ((20, "merge batches, closure 2027-01-20T08:00:00Z."), (21, "UNAVAILABLE"),
                         (46, "merge batches, closure 2027-01-21T08:00Z.")):  # the last page a day after the first
            commit(T0 + hr * H, {page: f"<p>{text}</p>"})
        for ref, at_ in (("refs/remotes/origin/main", "main"), ("refs/remotes/origin/handoff/audit-r2-plan", "plan")):
            subprocess.run(["git", "update-ref", ref, at_], cwd=repo, env=env, check=True)
        subprocess.run(["git", "checkout", "-q", "main"], cwd=repo, env=env, check=True)

        rows2 = m.merge_rows(repo, T0, [], groups, {})
        d = Path(td) / "sc"
        d.mkdir()
        (d / "groups.json").write_text(json.dumps({"G-A": {"kind": "feature"}, "G-B": {"kind": "fix"}}))
        rnd = lambda n: {"n": n, "repo": repo}
        r["unexamined: production merges no finder baseline contains, by roster group kind"] = chk(
            lambda: m.unexamined_line(d, rnd(2), rows2, T0, T0 + 20 * H) ==
            "unexamined 1/2 = 50% (production merges in the window no finder baseline of round 2 contains; "
            "1 baselines; by kind feature 1)")
        r["unexamined: a baseline that resolves to no commit is unread, never partial"] = chk(
            lambda: m.unexamined_line(d, rnd(4), rows2, T0, T0 + 20 * H) ==
            "unexamined unread (1 finder baselines of round 4 resolve to no commit: deadbeefdead)")
        r["unexamined: a round with no baseline, no round, no merges and no production merge are unread"] = chk(
            lambda: [m.unexamined_line(d, x, y, T0, b).split(" (")[0] for x, y, b in
                     ((rnd(3), rows2, T0 + 20 * H), (None, rows2, T0 + 20 * H), (rnd(2), None, T0 + 20 * H),
                      (rnd(2), rows2, T0 + H))] == ["unexamined unread"] * 4)
        h = m.plan_history(repo, 2, {})
        r["plan history: one forecast per page commit, an UNAVAILABLE page null, the register the first add"] = \
            h["history"] == [[T0 + 20 * H, T0 + 5 * D], [T0 + 21 * H, None], [T0 + 46 * H, T0 + 6 * D]] \
            and h["register"] == T0 + 12 * H
        r["plan history: an incremental scan from the cached tip keeps the cache"] = chk(
            lambda: m.plan_history(repo, 2, {"tip": h["tip"], "history": [[1, 2]]})["history"] == [[1, 2]])
        r["plan history: a round with no state ref keeps its cached history"] = chk(
            lambda: m.plan_history(repo, 3, {"history": [[1, 2]]}) == {"history": [[1, 2]], "register": None})
        producer_cases(m, tests, repo, Path(td), r)
        # the checkout leaves origin/main: a branch drops round 2's baseline and first adds round 3's register
        subprocess.run(["git", "checkout", "-q", "-b", "side"], cwd=repo, env=env, check=True)
        (repo / rounds.format(2) / "LEADS.json").unlink()
        commit(T0 + 30 * H, {rounds.format(3) + "JUDGE.json": "[]"}, "a branch the reads must not see")
        side = lambda: m.git(repo, "ls-tree", "--name-only", "HEAD", rounds.format(2)).split() == [rounds.format(2) + "JUDGE.json"] and \
            m.git(repo, "log", "--format=%ct", "HEAD", "--", rounds.format(3) + "JUDGE.json").strip() == str(T0 + 30 * H)
        r["unexamined: the baselines are origin/main's, not the checkout's"] = chk(
            lambda: side() and m.round_baselines(repo, 2) == ([rows[0]["sha"]], []))
        r["plan history: a register first added on a branch is no register"] = chk(
            lambda: side() and m.plan_history(repo, 3, {})["register"] is None)
        # round_baselines POSIX ERE check (on round5 so round2 assertions stay unchanged)
        r5 = repo / rounds.format(5) / "LEADS.json"
        r5.parent.mkdir(parents=True, exist_ok=True)
        r5.write_text('{"baseline_sha": "111111111111"}\n'
                      '{"baseline_sha":\t"222222222222"}\n'
                      '{"baseline_sha":"333333333333"}\n'
                      '{"baseline_sha":s"444444444444"}\n')
        subprocess.run(["git", "add", "-A"], cwd=repo, env=env, check=True)
        subprocess.run(["git", "commit", "-q", "-m", "round5 posix baselines"],
                       cwd=repo, env=dict(env, GIT_COMMITTER_DATE=f"{T0 + 31 * H} +0000",
                                          GIT_AUTHOR_DATE=f"{T0 + 31 * H} +0000"), check=True)
        subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"], cwd=repo, env=env, check=True)
        seen_cmds, real_run = [], m.subprocess.run

        def spy_run(cmd, *a, **kw):
            seen_cmds.append(list(cmd))
            return real_run(cmd, *a, **kw)

        m.subprocess.run = spy_run
        try:
            _, bad5 = m.round_baselines(repo, 5)
        finally:
            m.subprocess.run = real_run
        grep_cmd = next((c for c in seen_cmds if c[:2] == ["git", "grep"]), [])
        grep_pat = grep_cmd[grep_cmd.index("-E") + 1] if "-E" in grep_cmd else ""
        r["round_baselines: git grep -E receives a POSIX pattern matching space, tab and empty but not s"] = chk(
            lambda: r"\s" not in grep_pat and "[[:space:]]" in grep_pat
            and bad5 == ["111111111111", "222222222222", "333333333333"])


def producer_cases(m, tests: Path, repo: Path, td: Path, r: dict) -> None:
    """produce over the fixture: groups.json and plans.json read from its output, then main's --round read of them."""
    for p in (tests.parent / "tools/audit/seat", tests.parent / "tools/ci"):
        sys.path.insert(0, str(p))
    d = td / "produced"
    try:
        notes = m.produce(d, repo, "o/r", "main", lambda path, params: [])
    except (Exception, SystemExit):
        notes = None
    r["producer: groups.json carries each roster group's kind, resume.stage and round"] = chk(
        lambda: notes == [] and json.loads((d / "groups.json").read_text()) == {
            "G-A": {"kind": None, "stage": None, "round": 1}, "G-B": {"kind": None, "stage": None, "round": 1},
            "G-PR": {"kind": None, "stage": None, "round": 1},
            "R2-A": {"kind": "feature", "stage": "deferred", "round": 2}, "R2-B": {"kind": "fix", "stage": "done", "round": 2}})
    half = lambda k: T0 + k * H // 2
    r["producer: plans.json caches rounds N-1 and N from their state refs"] = chk(
        lambda: json.loads((d / "plans.json").read_text()) == {
            "1": {"tip": m.git(repo, "rev-parse", "plan1").strip(), "register": T0,
                  "history": [[half(1), T0 + 5 * D], [half(2), T0 + 7 * D], [half(3), T0 + 6 * D]]},
            "2": {"tip": m.git(repo, "rev-parse", "plan").strip(), "register": T0 + 12 * H,
                  "history": [[T0 + 20 * H, T0 + 5 * D], [T0 + 21 * H, None], [T0 + 46 * H, T0 + 6 * D]]}})
    obj = repo / "dev/audit/config/objective.json"
    obj.parent.mkdir(parents=True, exist_ok=True)

    def report(value, *more, read="closure_slip ") -> list[str]:
        obj.write_text(json.dumps({"thresholds": {"closure_slip_ceiling": {"value": value, "proposed": 0.2}}}))
        out, clock = io.StringIO(), m.time
        m.time = type("Clock", (), {"time": staticmethod(lambda: T0 + 40 * D)})  # round 2 stays open to T0 + 40 days
        try:
            with contextlib.redirect_stdout(out):
                rc = m.main(["report", "--round", "2", "--dir", str(d), "--repo", str(repo), *more])
        finally:
            m.time = clock
        return [ln for ln in out.getvalue().splitlines() if rc == 0 and ln.startswith(read)]
    slip = ("closure_slip 0.92 days per day (1.00 days later over 1.08 days of plan history after the register, "
            "2 daily samples of 3 pages; net +1.00 days; 1 pages without a forecast; {}; round start to closure "
            "5.9 days (forecast); 1 groups deferred out)")
    r["report --round: a set ceiling is read from objective.json's value"] = chk(
        lambda: report(0.5) == [slip.format("over the ceiling 0.5")])
    r["report --round: a null ceiling is undecided"] = chk(lambda: report(None) == [slip.format("ceiling unset, undecided")])
    r["report: coverage prints once, with the round's window and never per week"] = chk(
        lambda: [ln.split()[:2] for ln in report(None, "--weeks", read=("coverage ", "== "))][:3] ==
        [["==", "window"], ["coverage", "unread"], ["==", "week"]]
        and len(report(None, "--weeks", read="coverage ")) == 1)
    # Closed-round produce --round 1 (v0.0.0..v1.0.0): bounded query, resume past RateLimited, and post-stamp refusal.
    import ghapi
    queries, job_calls = [], []
    closed_runs = [
        {"id": 101, "created_at": at(m, 0.2), "conclusion": "success", "run_attempt": 1,
         "event": "push", "head_branch": "main", "head_sha": "a" * 40, "pull_requests": [], "display_title": "CI"},
        {"id": 102, "created_at": at(m, 0.5), "conclusion": "success", "run_attempt": 1,
         "event": "pull_request", "head_branch": "b", "head_sha": "b" * 40, "pull_requests": [{"number": 1}], "display_title": "CI"},
    ]
    hit_rl = {"done": False}

    def fake_closed(path, params):
        if path.endswith("/runs"):
            queries.append(params["created"])
            return closed_runs
        rid = int(path.split("/runs/")[1].split("/")[0])
        job_calls.append(rid)
        if rid == 102 and not hit_rl["done"]:
            hit_rl["done"] = True
            raise ghapi.RateLimited(path, 1800000555)
        return [{"name": "gate", "conclusion": "success", "run_attempt": 1,
                 "started_at": at(m, 0.2), "completed_at": at(m, 0.3)}]

    d_cl = td / "closed1"
    try:
        notes_p1 = m.produce(d_cl, repo, "o/r", "main", fake_closed, round_n=1)
        rs1 = m.runner_line(d_cl, [{"ct": T0 + H, "class": "production"}], T0, T0 + 2 * H)
        job_calls_p1 = list(job_calls)
        job_calls.clear()
        notes_p2 = m.produce(d_cl, repo, "o/r", "main", fake_closed, round_n=1)
        rs2 = m.runner_line(d_cl, [{"ct": T0 + H, "class": "production"}], T0, T0 + 2 * H)
        closed_ok = (queries == [f"{m._iso_s(T0)}..{m._iso_s(T0 + 2 * H)}"] * 2
                     and len(notes_p1) == 1 and "1 job listing(s) left" in notes_p1[0]
                     and rs1.startswith("runner_s unread")
                     and notes_p2 == [] and job_calls_p1 == [101, 102] and job_calls == [102]
                     and rs2.startswith("runner_s 720 per merge"))
    except (Exception, SystemExit):
        closed_ok = False
    r["producer --round: closed round queries tag N-1..tag N and resumes past RateLimited to read runner_s"] = closed_ok
    open_queries = []
    try:
        m.produce(td / "open_null", repo, "o/r", "main",
                  lambda path, params: open_queries.append(params["created"]) or [])
        open_ok = open_queries == [f">={m._iso_s(T0 + 2 * H)}"]
    except (Exception, SystemExit):
        open_ok = False
    r["producer null: before a stamp, no --round queries >= newest tag"] = open_ok
    orig_om = m.git(repo, "rev-parse", "origin/main").strip()
    subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "refs/tags/v1.0.0^{commit}"],
                   cwd=repo, check=True)
    refused_msg = ""
    d_ref = td / "refused_stamp"
    try:
        m.produce(d_ref, repo, "o/r", "main", lambda path, params: [])
    except SystemExit as exc:
        refused_msg = str(exc)
    except Exception:
        refused_msg = ""
    finally:
        subprocess.run(["git", "update-ref", "refs/remotes/origin/main", orig_om], cwd=repo, check=True)
    r["producer: no --round at stamp tag refuses rather than writing empty run files"] = (
        "pass --round 1" in refused_msg and not (d_ref / "ci_runs.json").exists()
        and not (d_ref / "runs.json").exists())
    miss_msg = ""
    try:
        m.produce(td / "miss", repo, "o/r", "main", lambda path, params: [], round_n=5)
    except SystemExit as exc:
        miss_msg = str(exc)
    except Exception:
        miss_msg = ""
    r["producer --round: missing opening tag refuses"] = "round 5 unread" in miss_msg
    old_prod = m.produce
    seen_rn = []
    try:
        m.produce = lambda d_, repo_, gh_, ros_, round_n=None: seen_rn.append(round_n) or []
        rc_rn = m.main(["produce", "--dir", str(d_cl), "--repo", str(repo), "--gh-repo", "o/r", "--round", "1"])
        r["producer cli: passes --round to produce"] = chk(lambda: rc_rn == 0 and seen_rn == [1])
    finally:
        m.produce = old_prod


def coverage_cases(m, tests: Path, r: dict) -> None:
    """The coverage read over a throwaway origin/main: planted reports, one edit of one row at a time."""
    sys.path.insert(0, str(tests))
    from throwaway_git import throwaway_git_init
    rd = "dev/audit/rounds/round2/"
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td) / "repo"
        repo.mkdir()
        env = throwaway_git_init(repo, "-q", "-b", "main")
        sh = lambda *a: subprocess.run(["git", *a], cwd=repo, env=env, check=True, capture_output=True, text=True).stdout.strip()

        def commit(files: dict) -> str:
            for f, text in files.items():
                (repo / f).parent.mkdir(parents=True, exist_ok=True)
                (repo / f).unlink(missing_ok=True) if text is None else (repo / f).write_text(text)
            sh("add", "-A")
            sh("commit", "-q", "--allow-empty", "-m", "c")
            sh("update-ref", "refs/remotes/origin/main", "HEAD")
            return sh("rev-parse", "HEAD")

        old = commit({"dev/audit/config/rotation.json": json.dumps({"_rule": "x", "D1": {"steps": ["M1", "M2"]}, "D2": {"steps": ["M1"]}}),
                      "tests/closures.json": json.dumps({"closures": {"tests/t.py": ["src/moved.py"], "tests/u.py": ["src/a.py"], "tests/v.py": ["src/a.py"]}}),
                      **{f: "1\n" for f in ("src/a.py", "src/moved.py", "src/gone.py", "x/same.py", "y/same.py", "top.py", "x/top.py", "tests/t.py", "tests/u.py", "tests/v.py", "NOTICE", "tools/git")}})
        base = commit({"src/moved.py": "2\n", "src/gone.py": None, "NOTICE": "2\n", "tests/closures.json": json.dumps(
            {"closures": {"tests/t.py": ["src/moved.py"], "tests/u.py": ["src/a.py"], "tests/v.py": ["src/moved.py"]}})})
        row = lambda step, ex, un, left=(): {"step": step, "examined": ex, "universe": un, "not_reached": list(left)}
        whole = {"D1-s1": [row("D1.M1", 4, 4), row("D1.M2", 3, 3)], "D2-s1": [row("D2.M1", 5, 5)]}

        def read(seats: dict, more: dict | None = None, missing=(), sweep=None, base=base, n=None) -> list[str]:
            """The lines over reports-B1.json holding `seats`, any further report file, and a sweep ledger."""
            doc = lambda s, miss=(): json.dumps({"missing": list(miss), "reports": {k: v and {"baseline_sha": base, "coverage": v}
                                                                                    for k, v in s.items()}})
            n = n or (12 if sweep else 2)   # only round 12 reads a sweep ledger
            at = f"dev/audit/rounds/round{n}/"
            files = {at + "reports-B1.json": doc(seats, missing), at + "reports-X.json": doc(more) if more else None,
                     at + "sweep_coverage.json": json.dumps(sweep) if sweep else None}
            commit(files)
            return m.coverage_lines({"n": n, "repo": repo})

        head = lambda k, n, x="": (f"coverage {k}/2 dimensions at 1 (round 2: the least examined/universe over each dimension's steps; "
                                   f"{n} step rows on origin/main{x})")
        one = "coverage D2 1.000 (1 steps)"
        r["coverage null: a report set whose every row examined its universe reads 1 in every dimension"] = chk(
            lambda: read(whole) == [head(2, 3), "coverage D1 1.000 (2 steps)", one])
        r["coverage null: dropping one step's row reads 0 for that dimension alone"] = chk(
            lambda: read(dict(whole, **{"D1-s1": whole["D1-s1"][:1]})) ==
            [head(1, 2), "coverage D1 0.000 (2 steps; below 1: D1.M2 no row)", one])
        r["coverage: a dimension no seat ran reads 0"] = chk(
            lambda: read({"D1-s1": whole["D1-s1"]})[2] == "coverage D2 0.000 (1 steps; below 1: D2.M1 no row)")
        r["coverage: the least step, floored so a share below 1 never prints 1"] = chk(
            lambda: read(dict(whole, **{"D1-s1": [row("D1.M1", 2999, 3000), row("D1.M2", 9999, 10000)]}))[1] ==
            "coverage D1 0.999 (2 steps; below 1: D1.M1 2999/3000, D1.M2 9999/10000)")
        r["coverage: two seats of a step sum; a seat with nothing to examine adds nothing"] = chk(
            lambda: read(dict(whole, **{"D2-s2": [row("D2.M1", 0, 5)], "D2-s3": [row("D2.M1", 0, 0)]}))[2] ==
            "coverage D2 0.500 (1 steps; below 1: D2.M1 5/10)")
        r["coverage: a step every seat found empty reads 0, and no sweep makes it narrower"] = chk(
            lambda: read(dict(whole, **{"D2-s1": [row("D2.M1", 0, 0)]}))[2] == "coverage D2 0.000 (1 steps; below 1: D2.M1 0/0)")
        r["coverage: one seat reported by two boxes counts its fullest row, never both"] = chk(
            lambda: read(dict(whole, **{"D2-s1": [row("D2.M1", 1, 5)]}), more={"D2-s1": [row("D2.M1", 4, 5)]})[2] ==
            "coverage D2 0.800 (1 steps; below 1: D2.M1 4/5)"
            and read(dict(whole, **{"D2-s1": [row("D2.M1", 4, 5)]}), more={"D2-s1": [row("D2.M1", 1, 5)]})[2] ==
            "coverage D2 0.800 (1 steps; below 1: D2.M1 4/5)")
        r["coverage: a row whose counts do not close examines nothing"] = chk(
            lambda: [read(dict(whole, **{"D2-s1": [row("D2.M1", ex, 5)]}))[2] for ex in (6, None, -1)] ==
            ["coverage D2 0.000 (1 steps; below 1: D2.M1 0/5)"] * 3)
        r["coverage: a row of no step rotation.json lists is beside"] = chk(
            lambda: read(dict(whole, **{"D1-s2": [row("D1.M9", 0, 5)]}))[:2] ==
            [head(2, 4, "; 1 name no step of dev/audit/config/rotation.json"), "coverage D1 1.000 (2 steps)"])
        r["coverage: a seat missing from every report leaves its dimension unread; one another box reported does not"] = chk(
            lambda: read(whole, missing=["D1-s2", "D2-s1"])[:3] ==
            [head(1, 3), "coverage D1 unread (no report from D1-s2)", one])
        r["coverage: a report with no coverage rows adds none; rows that state no universe (rounds 9 and 10) leave the read unread"] = chk(
            lambda: read(whole, more={"D1-s3": None, "D2-s4": []})[0] == head(2, 3)
            and read(dict(whole, **{"D1-s3": [{"step": "D1.M1", "depth": "deep"}]})) == ["coverage unread (round 2: 1 step rows state no universe)"])
        r["coverage: a round with no report, and no round, are unread"] = chk(
            lambda: [x.split(" (")[0] for rnd in ({"n": 7, "repo": repo}, None) for x in m.coverage_lines(rnd)] == ["coverage unread"] * 2)

        # the intake sweep's carry (0018 section 2, the trimmed round's amendment)
        items = ["src/a.py:3 f", "a.py: g", "src/moved.py:1", "src/gone.py", "tests/t.py", "tests/u.py::x", "same.py", "level no_file"]
        trim = {"D1-s1": [row("D1.M1", 2, 10, items), row("D1.M2", 3, 3)], "D2-s1": whole["D2-s1"]}
        led = lambda ex=10, un=10, **k: dict({"from": old, "whole_scope": ["D2"], "steps": {"D1.M1": {"universe": un, "examined": ex},
                                                                                          "D2.M1": {"universe": 5, "examined": 5}}}, **k)
        r["coverage carry: only a cell whose file and closure reads are unchanged since the sweep counts"] = chk(
            lambda: read(trim, sweep=led())[1] == "coverage D1 0.500 (2 steps; below 1: D1.M1 5/10; carried from the sweep: D1.M1 3)")
        # each item is a cell of its own in one row, so the count carried is the count of items credited
        def credited(its: list) -> int:
            n = len(its)
            line = read(dict(trim, **{"D1-s1": [row("D1.M1", 0, n, its), row("D1.M2", 3, 3)]}), sweep=led(ex=n, un=n))[1]
            return int(line.split("D1.M1 ")[-1].rstrip(")")) if "carried" in line else 0
        r["coverage carry: a cell naming a changed file beside an unchanged one is not credited, whichever comes first"] = chk(
            lambda: credited(["src/a.py and src/moved.py", "src/moved.py and src/a.py", "a.py, moved.py", "src/a.py, NOTICE"]) == 0)
        marks = ["{}.", "{}...", "./{}", "(see {}.)", "`{}`", "**{}**", "_{}_", "{}'s", "{}-", "{}:3-5", "{}@abc1", "b/{}", "../{}", "/w/{}", "{}/"]
        names = ["src/moved.py", "moved.py", "src/gone.py", "NOTICE", "src/Moved.PY", "src\\moved.py", "src/moved", "src/mov-\ned.py",
                 "src/{a,moved}.py", "src/*.py", "src/", "*.py", "src/a.py+src/moved.py", "a.py-moved.py"]
        r["coverage carry: no spelling of a changed file is credited beside an unchanged one"] = chk(
            lambda: credited([pair for k in marks for x in names for w in [k.replace("{}", x)]
                              for pair in (f"src/a.py and {w}", f"{w} and src/a.py")]) == 0)
        plain = ["src/a.py.", "./src/a.py", "(see src/a.py.)", "`a.py`: level 0.5, e.g. the read-only half", "src/a.py: git blame"]
        r["coverage carry null: an unchanged file is credited in the same punctuation and beside plain words"] = chk(
            lambda: credited(plain) == len(plain))
        r["coverage carry: a word that is also an extensionless file's name names no file by itself"] = chk(
            lambda: credited(["the git history"]) == 0)
        r["coverage carry: the closure is the baseline's, not the sweep's"] = chk(lambda: credited(["tests/v.py"]) == 0)
        r["coverage carry: no round but 12 reads a sweep ledger"] = chk(
            lambda: read(trim, sweep=led(), n=2)[1] == "coverage D1 0.200 (2 steps; below 1: D1.M1 2/10)")
        r["coverage carry null: without the sweep's ledger nothing is carried"] = chk(
            lambda: read(trim)[1] == "coverage D1 0.200 (2 steps; below 1: D1.M1 2/10)")
        r["coverage carry null: a step the sweep did not finish or did not run carries nothing"] = chk(
            lambda: [read(trim, sweep=x)[1] for x in (led(ex=9), led(ex=0, un=0), led(steps={}))] ==
            ["coverage D1 0.200 (2 steps; below 1: D1.M1 2/10)"] * 3)
        r["coverage carry: a step of one cell carries it"] = chk(
            lambda: read(dict(trim, **{"D1-s1": [row("D1.M1", 0, 1, ["src/a.py"]), row("D1.M2", 3, 3)]}), sweep=led(ex=1, un=1))[1] ==
            "coverage D1 1.000 (2 steps; carried from the sweep: D1.M1 1)")
        r["coverage carry null: a whole-scope dimension carries nothing"] = chk(
            lambda: read(dict(whole, **{"D2-s1": [row("D2.M1", 4, 5, ["src/a.py"])]}), sweep=led())[2] ==
            "coverage D2 0.800 (1 steps; below 1: D2.M1 4/5)")
        r["coverage carry: a grouped item counts its cells, and a list that does not close carries nothing"] = chk(
            lambda: [read(dict(trim, **{"D1-s1": [row("D1.M1", 2, 10, left), row("D1.M2", 3, 3)]}), sweep=led())[1] for left in
                     (["src/a.py (6 units)", "src/moved.py (2 units)"], ["src/a.py (6 units)", "src/moved.py (1 units)"])] ==
            ["coverage D1 0.800 (2 steps; below 1: D1.M1 8/10; carried from the sweep: D1.M1 6)",
             "coverage D1 0.200 (2 steps; below 1: D1.M1 2/10)"])
        r["coverage carry: a full path names its own file, whatever others share its name"] = chk(
            lambda: read(dict(trim, **{"D1-s1": [row("D1.M1", 9, 10, ["top.py"]), row("D1.M2", 3, 3)]}), sweep=led())[1] ==
            "coverage D1 1.000 (2 steps; carried from the sweep: D1.M1 1)")
        r["coverage carry: a step reported over fewer cells than the sweep's says so"] = chk(
            lambda: read(trim, sweep=led(ex=12, un=12))[1].endswith("; fewer cells than the sweep's: D1.M1 10 of 12)"))
        r["coverage carry: a baseline or sweep commit this clone does not hold leaves the read unread"] = chk(
            lambda: [read(trim, sweep=led(**k), base=b) for k, b in (({"from": "0" * 40}, base), ({}, "1" * 40))] ==
            [[f"coverage unread (round 12: the sweep's carry needs {x} in this clone)"]
             for x in (f"{'0' * 10} and {base[:10]}", f"{old[:10]} and {'1' * 10}")])


def cases(m, tests: Path) -> dict[str, bool]:
    r: dict[str, bool] = {}
    with tempfile.TemporaryDirectory() as td:
        none = {"n": 1, "repo": Path(td), "start": T0, "end": T0 + 100 * H, "state": "open", "ceiling": None}
        empty = m.window_lines(Path(td) / "none", T0, T0 + 100 * H, "unread", none)
        r["null: an empty input directory prints every read unread"] = len(empty) == 8 and all(" unread (" in x for x in empty)
        rows = [(10, "production", "A", 0), (20, "production", "A", 0), (30, "production", "B", 20), (40, "production", "C", 10),
                (50, "production", "", None), (60, "production", "D", 70), (15, "machinery", "M", 5), (200, "production", "Z", 0)]
        d = state(Path(td), merges=rows)
        lt = m.lead_lines(m.load_merges(d), T0, T0 + 100 * H)
        r["lead_time: the latest merge per group, p50 and p90 by nearest rank"] = \
            lt[0].startswith("lead_time production p50 20.0 h p90 30.0 h (n=3 groups;")
        r["lead_time: a merge naming no group and a group entered after its merge are beside"] = \
            "0 batches, - groups/batch; 1 production merges name no roster group; 1 groups entered after their merge" in lt[0]
        r["lead_time: each class its own line; a class with none merged is unread"] = \
            lt[1].startswith("lead_time machinery p50 10.0 h") and lt[2].startswith("lead_time record unread (")
        b_rows = [
            {"ct": T0 + 10 * H, "class": "production", "group": "A", "entered": str(T0)},
            {"ct": T0 + 20 * H, "class": "production", "group": "B,C", "entered": f"{T0},{T0 + 10 * H}"},
        ]
        b_lt = m.lead_lines(b_rows, T0, T0 + 100 * H)[0]
        b_lt3 = m.lead_lines(
            [{"ct": T0 + 10 * H, "class": "production", "group": "A", "entered": str(T0)},
             {"ct": T0 + 20 * H, "class": "production", "group": "B,C,E", "entered": f"{T0},{T0 + 10 * H},{T0}"}],
            T0, T0 + 100 * H)[0]
        r["lead_time: multi-group batch credits each group with batch merge time and prints batches and groups/batch"] = \
            (b_lt == "lead_time production p50 10.0 h p90 20.0 h (n=3 groups; 1 batches, 2.0 groups/batch; "
             "0 production merges name no roster group; 0 groups entered after their merge)"
             and "n=4 groups; 1 batches, 3.0 groups/batch;" in b_lt3)
        r["merges: the window's merges by class"] = \
            m.window_lines(d, T0, T0 + 100 * H, "x")[0] == "merges 7: production 6, machinery 1, record 0"
        r["rank: nearest rank"] = m.rank([1, 2, 3, 4], 0.5) == 2 and m.rank([1, 2, 3, 4], 0.9) == 4 and m.rank([5], 0.9) == 5

    with tempfile.TemporaryDirectory() as td:
        runs = [{"id": i, "t": at(m, h), "c": c} for i, (h, c) in enumerate(
            [(1, "success"), (2, "failure"), (3, "failure"), (5, "success"), (6, "cancelled"), (7, "failure"), (9, "success"),
             (11, "failure")])] + [{"id": 8, "t": at(m, 8), "c": "failure"}]
        jobs = {0: gate_doc("success"), 1: gate_doc("failure"), 2: gate_doc("failure", "success", attempt=2),
                3: gate_doc("success"), 5: gate_doc("failure"), 6: gate_doc("success"), 7: gate_doc("failure"),
                8: gate_doc("failure")}
        d = state(Path(td), runs=runs, jobs=jobs)
        g, rs = m.green_lines(m.read_json(d / "runs.json"), m.gate_conclusions(d), T0, T0 + 12 * H, "2 at x")
        r["product_green: concluded runs whose gate (latest attempt) succeeded; cancelled beside"] = \
            g == "product_green 4/8 = 50% (concluded main CI push runs; cancelled 1; gate checks 2 at x)"
        r["product_green: a run failing outside its gate counts green (null)"] = \
            m.green_lines([{"id": 1, "t": at(m, 1), "c": "failure"}], {1: "success"}, T0, T0 + 2 * H, "x")[0].startswith(
                "product_green 1/1 = 100%")
        r["restore: median over red spells closed in the window, an open spell beside"] = \
            rs == f"restore median 1.0 h over 2 red spells closed in the window (longest 2.0 h; open red spell since {m.iso(T0 + 11 * H)})"
        r["restore: a spell closed before the window is not counted"] = \
            m.green_lines(runs, m.gate_conclusions(d), T0 + 6 * H, T0 + 10 * H, "x")[1].startswith("restore median 2.0 h over 1 red")
        r["restore: no red spell is a read, not unread"] = \
            m.green_lines(runs[:1], {0: "success"}, T0, T0 + 2 * H, "x")[1] == "restore no red spell closed in the window (1 concluded runs read)"
        del jobs[3]
        (d / "jobs" / "jobs_3.json").unlink()
        g, rs = m.green_lines(runs, m.gate_conclusions(d), T0, T0 + 12 * H, "x")
        r["product_green: a concluded run with no job listing makes it unread (a partial ledger)"] = \
            g.startswith("product_green unread (1 of 8 concluded runs have no job listing") and rs.startswith("restore unread (")
        r["product_green: a cancelled run with no listing does not blind it"] = \
            m.green_lines(runs[:4], {0: "success", 1: "failure", 2: "success", 3: "success"}, T0, T0 + 12 * H, "x")[0].startswith(
                "product_green 3/4")

    with tempfile.TemporaryDirectory() as td:
        job = lambda a, b: {"name": "j", "conclusion": "success", "started_at": at(m, a), "completed_at": at(m, b), "run_attempt": 1}
        ci = [{"id": 1, "t": at(m, 1), "c": "success", "attempt": 1}, {"id": 2, "t": at(m, 2), "c": "failure", "attempt": 2},
              {"id": 3, "t": at(m, 50), "c": "success", "attempt": 1}]
        jobs = {1: {"attempt": 1, "jobs": [job(1, 1.5), job(1, 1), {"name": "s", "started_at": None, "completed_at": None}]},
                2: {"attempt": 2, "jobs": [job(2, 2.25), job(3, 3.25)]}}
        d = state(Path(td), merges=[(1, "machinery", "", None), (3, "production", "", None)], ci=ci, jobs=jobs,
                  tokens=[(at(m, 1), "orchestrator", 100), (at(m, 2), "local", 50), (at(m, 3), "cloud", 50), (at(m, 60), "cloud", 9)])
        merges = m.load_merges(d)
        r["runner_s: job seconds of the window's CI runs over its merges"] = \
            m.runner_line(d, merges, T0, T0 + 10 * H) == "runner_s 1800 per merge (3600 job seconds of 2 CI runs over 2 merges)"
        jobs[2]["attempt"] = 1
        (d / "jobs" / "jobs_2.json").write_text(json.dumps(jobs[2]))
        r["runner_s: a run whose listing is of an older attempt makes it unread"] = \
            m.runner_line(d, merges, T0, T0 + 10 * H).startswith("runner_s unread (1 of 2 CI runs")
        r["tokens: the ledger over the window, over production merges"] = \
            m.token_line(d, merges, T0, T0 + 10 * H) == "tokens 200 per production merge (window total 200; 1 production merges)"
        r["tokens: a seat class with no row in the window makes it unread"] = \
            m.token_line(d, merges, T0 + 2.5 * H, T0 + 10 * H) == \
            "tokens unread (seat classes with no ledger row: orchestrator, local; production merges 1)"
        r["weeks: 7-day spans from the start, the last short"] = \
            m.weeks(T0, T0 + 10 * 86400) == [(T0, T0 + 7 * 86400), (T0 + 7 * 86400, T0 + 10 * 86400)]
        r["group_of: resume.pr, then the branch, then the branch less a part suffix"] = \
            (m.group_of(9, "fix/x", {9: "P"}, {"X"}), m.group_of(1, "handoff/x-p3", {}, {"X"}),
             m.group_of(1, "fix/x-pr", {}, {"X"}), m.group_of(1, "hotfix/x", {}, {"X"})) == ("P", "X", "", "X")

        calls = []

        def fake(path, params):
            calls.append(path)
            if path.endswith("/runs"):
                return [{"id": 11, "created_at": at(m, 1), "conclusion": "success", "run_attempt": 2, "event": "push", "head_branch": "main"},
                        {"id": 12, "created_at": at(m, 2), "conclusion": "failure", "run_attempt": 1, "event": "pull_request", "head_branch": "x",
                         "head_sha": "b" * 40, "pull_requests": [{"number": 7}, {"number": 9}],
                         "display_title": "CI edit pr=7 base=main sha=" + "c" * 40}]
            return [{"name": "gate", "conclusion": "success", "run_attempt": 2, "started_at": None, "completed_at": None, "id": 5}]
        out = Path(td) / "fetched"
        m.fetch_runs(out, "o/r", T0, fake)
        r["producer: main push runs in runs.json, every run in ci_runs.json, each listing fetched"] = \
            [x["id"] for x in m.read_json(out / "runs.json")] == [11] and len(m.read_json(out / "ci_runs.json")) == 2 \
            and m.read_json(out / "jobs" / "jobs_11.json")["attempt"] == 2 and len(calls) == 3
        wide = {x["id"]: x for x in m.read_json(out / "ci_runs.json")}
        r["producer: ci_runs.json keeps head_sha, event, head_branch, the first pull request's number and the run's title"] = \
            wide[12] == {"id": 12, "t": at(m, 2), "c": "failure", "attempt": 1, "head_sha": "b" * 40,
                         "event": "pull_request", "head_branch": "x", "pr": 7,
                         "title": "CI edit pr=7 base=main sha=" + "c" * 40}
        r["producer: a run listed with no head_sha, no pull request and no title keeps each null"] = \
            (wide[11].get("head_sha", 0), wide[11].get("pr", 0), wide[11].get("event"), wide[11].get("title", 0)) \
            == (None, None, "push", None)
        r["producer: a runs.json row holds exactly id, t, c and attempt"] = \
            [sorted(x) for x in m.read_json(out / "runs.json")] == [["attempt", "c", "id", "t"]]
        calls.clear()
        m.fetch_runs(out, "o/r", T0, fake)
        r["producer: a listing cached at the run's latest attempt is not fetched again"] = len(calls) == 1
    slip_cases(m, r)
    coverage_cases(m, tests, r)
    resume_cases(m, tests, r)
    git_cases(m, tests, r)
    return r


def slip_cases(m, r: dict) -> None:
    reg = T0 + 10 * H
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        hist = [[T0 + 5 * H, T0 + 50 * D], [reg, T0 + 10 * D], [reg + D, T0 + 11 * D], [reg + 2 * D, None],
                [reg + 3 * D, T0 + 10.5 * D], [reg + 4 * D, T0 + 12.5 * D]]
        (d / "plans.json").write_text(json.dumps({"2": {"register": reg, "history": hist}, "3": {"register": None, "history": hist}}))
        (d / "groups.json").write_text(json.dumps({"A": {"round": 2, "stage": "deferred"}, "B": {"round": 1, "stage": "deferred"},
                                                   "C": {"round": 2, "stage": "done"}}))
        rnd = lambda n=2, **k: dict({"n": n, "start": T0, "end": T0 + 30 * D, "state": "open", "ceiling": 0.5}, **k)
        r["closure_slip: later moves only, over the plan-history days after the register"] = chk(
            lambda: m.slip_line(d, rnd(), T0, T0 + 30 * D) ==
            "closure_slip 0.75 days per day (3.00 days later over 4.00 days of plan history after the register, "
            "4 daily samples of 5 pages; net +2.50 days; 1 pages without a forecast; over the ceiling 0.5; round start to closure 12.5 days "
            "(forecast); 1 groups deferred out)")
        r["closure_slip: a closed round closes at its tag; a null ceiling is undecided"] = chk(
            lambda: "ceiling unset, undecided; round start to closure 20.0 days (closed)" in
            m.slip_line(d, rnd(state="closed", end=T0 + 20 * D, ceiling=None), T0, T0 + 30 * D))
        r["closure_slip: the window cuts the history"] = chk(
            lambda: m.slip_line(d, rnd(), T0, reg + 3.5 * D).startswith("closure_slip 0.33 days per day (1.00 days later over 3.00"))
        busy = [[reg, T0 + 10 * D], [reg + D / 4, T0 + 12 * D], [reg + D / 2, T0 + 10 * D], [reg + D, T0 + 11 * D],
                [reg + 2 * D, T0 + 11 * D]]
        (d / "plans.json").write_text(json.dumps({"2": {"register": reg, "history": busy}}))
        r["closure_slip: read at a fixed daily cadence, the last page of each day from the register"] = chk(
            lambda: m.slip_line(d, rnd(), T0, T0 + 30 * D).startswith(
                "closure_slip 0.67 days per day (1.00 days later over 1.50 days of plan history after the register, "
                "3 daily samples of 5 pages; net +1.00 days; 0 pages without a forecast;"))
        first = [[reg, T0 + 10 * D], [reg + D / 2, T0 + 12 * D], [reg + D + 1, T0 + 13 * D]]
        (d / "plans.json").write_text(json.dumps({"2": {"register": reg, "history": first}}))
        r["closure_slip: the net move is over the daily samples, the first day's last page to the last sample"] = chk(
            lambda: "2 daily samples of 3 pages; net +1.00 days;" in m.slip_line(d, rnd(), T0, T0 + 30 * D))
        (d / "plans.json").write_text(json.dumps({"2": {"register": reg, "history": hist}, "3": {"register": None, "history": hist}}))
        r["closure_slip: one page, no register, no history and no round are unread"] = chk(
            lambda: [m.slip_line(d, x, T0, b).split(" (")[0] for x, b in
                     ((rnd(), reg + 0.5 * D), (rnd(3), T0 + 30 * D), (rnd(5), T0 + 30 * D), (None, T0 + 30 * D))]
            == ["closure_slip unread"] * 4)


def resume_cases(m, tests: Path, r: dict) -> None:
    ci_dir = str(tests.parent / "tools/ci")
    if ci_dir not in sys.path:
        sys.path.insert(0, ci_dir)
    import ghapi

    def run_row(rid: int, offset_s: float, event="pull_request", branch="feat", concl="success"):
        t = m.datetime.fromtimestamp(T0 + offset_s, m.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        return {"id": rid, "created_at": t, "conclusion": concl, "run_attempt": 1, "event": event, "head_branch": branch}

    job_ok = [{"name": "gate", "conclusion": "success", "run_attempt": 1, "started_at": None, "completed_at": None}]

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        # 1. >400 uncached runs fetched in one pass, concluded main push runs first, then other main push runs, then PR runs
        rows = [run_row(i, i) for i in range(1, 403)] + [
            run_row(500, 500, event="push", branch="main", concl="cancelled"),
            run_row(501, 501, event="push", branch="main", concl="success"),
            run_row(502, 502, event="push", branch="main", concl="failure"),
        ]
        order: list[int] = []

        def fake_many(path, params):
            if path.endswith("/runs"):
                return rows
            order.append(int(path.split("/")[-2]))
            return job_ok

        d1 = td_p / "many"
        order_box: list[list[int]] = []

        def run_many():
            order.clear()
            order_box.append(m.fetch_runs(d1, "o/r", T0, fake_many))
            return order_box[-1] == [] and len(order) == 405 and all(
                (d1 / "jobs" / f"jobs_{x['id']}.json").exists() for x in rows)

        r["producer: fetches past 400 uncached job listings in one pass"] = chk(run_many)
        r["producer: concluded main push runs fetch before cancelled main and PR runs"] = chk(
            lambda: order[:3] == [501, 502, 500])

        # 2. Transient ApiError on first run skips to the rest and succeeds on retry
        trio = [run_row(1, 1), run_row(2, 2), run_row(3, 3)]
        t_calls: list[int] = []

        def fake_transient(path, params):
            if path.endswith("/runs"):
                return trio
            rid = int(path.split("/")[-2])
            t_calls.append(rid)
            if rid == 1 and t_calls.count(1) == 1:
                raise ghapi.ApiError(path, 502, "Server Error")
            return job_ok

        d2 = td_p / "transient"

        def run_transient():
            t_calls.clear()
            notes2 = m.fetch_runs(d2, "o/r", T0, fake_transient)
            return notes2 == [] and t_calls == [1, 2, 3, 1] and all(
                (d2 / "jobs" / f"jobs_{i}.json").exists() for i in (1, 2, 3))

        r["producer: transient job-listing ApiError skips to the rest and succeeds on retry"] = chk(run_transient)

        # 3. Persistent ApiError and transport error cache the rest, leave failed runs uncached, and report them
        p_calls: list[int] = []

        def fake_persist(path, params):
            if path.endswith("/runs"):
                return trio
            rid = int(path.split("/")[-2])
            p_calls.append(rid)
            if rid == 1:
                raise ghapi.ApiError(path, 502, "Server Error")
            if rid == 2:
                raise TimeoutError("timed out")
            return job_ok

        d3 = td_p / "persist"

        def run_persist():
            p_calls.clear()
            notes3 = m.fetch_runs(d3, "o/r", T0, fake_persist)
            return (p_calls == [1, 2, 3, 1, 2]
                    and (d3 / "jobs" / "jobs_3.json").exists()
                    and not (d3 / "jobs" / "jobs_1.json").exists()
                    and not (d3 / "jobs" / "jobs_2.json").exists()
                    and len(notes3) == 1 and "2 job listing(s) failed" in notes3[0] and "1, 2" in notes3[0])

        r["producer: persistent job-listing failure caches the rest, leaves failed runs uncached, and reports them"] = chk(run_persist)

        # 4. RateLimited stops fetching immediately after saving earlier runs
        rl_calls: list[int] = []

        def fake_rl(path, params):
            if path.endswith("/runs"):
                return trio
            rid = int(path.split("/")[-2])
            rl_calls.append(rid)
            if rid == 2:
                raise ghapi.RateLimited(path, 1800000999, "limit")
            return job_ok

        d4 = td_p / "rl"

        def run_rl():
            rl_calls.clear()
            notes4 = m.fetch_runs(d4, "o/r", T0, fake_rl)
            return (rl_calls == [1, 2]
                    and (d4 / "jobs" / "jobs_1.json").exists()
                    and not (d4 / "jobs" / "jobs_2.json").exists()
                    and not (d4 / "jobs" / "jobs_3.json").exists()
                    and len(notes4) == 1 and "1800000999" in notes4[0] and "2 job listing(s) left" in notes4[0])

        r["producer: RateLimited stops fetching after saving earlier runs and reports remaining"] = chk(run_rl)

        # 5. RUN_LIST_CAP splitting & guards (using cap=3; burst at 10,11,12,12 exercises inner high-half split at mid+1)
        burst = [run_row(10 + i, s) for i, s in enumerate((0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 12))]
        old_cap = m.RUN_LIST_CAP if hasattr(m, "RUN_LIST_CAP") else None

        def fake_capped(path, params):
            if path.endswith("/runs"):
                c = params["created"]
                if c.startswith(">="):
                    lo = m.epoch(c[2:])
                    hit = [x for x in burst if m.epoch(x["created_at"]) >= lo]
                else:
                    a_s, b_s = c.split("..")
                    hit = [x for x in burst if m.epoch(a_s) <= m.epoch(x["created_at"]) <= m.epoch(b_s)]
                return sorted(hit, key=lambda x: (x["created_at"], x["id"]), reverse=True)[:3]
            return job_ok

        try:
            m.RUN_LIST_CAP = 3
            d5 = td_p / "cap"

            def run_cap():
                notes5 = m.fetch_runs(d5, "o/r", T0, fake_capped)
                ids5 = [x["id"] for x in (m.read_json(d5 / "ci_runs.json") or [])]
                return old_cap == 1000 and notes5 == [] and ids5 == list(range(20, 9, -1)) and all(
                    (d5 / "jobs" / f"jobs_{i}.json").exists() for i in ids5)

            r["producer: listing hitting RUN_LIST_CAP splits created range and deduplicates runs"] = chk(run_cap)

            def fake_ignore(path, params):
                return [run_row(20, 0), run_row(21, 5), run_row(22, 10)] if path.endswith("/runs") else job_ok

            def run_ignore():
                notes6 = m.fetch_runs(td_p / "ign", "o/r", T0, fake_ignore)
                return len(notes6) == 1 and "ignored created filter" in notes6[0]

            r["producer: listing ignoring created filter stops splitting and reports capped"] = chk(run_ignore)

            same_s = [run_row(30, 0), run_row(31, 0), run_row(32, 0)]

            def run_same():
                notes7 = m.fetch_runs(td_p / "same", "o/r", T0,
                                      lambda path, params: same_s if path.endswith("/runs") else job_ok)
                return len(notes7) == 1 and "in 2027-01-15T08:00:00Z" in notes7[0]

            r["producer: listing hitting RUN_LIST_CAP inside one second stops splitting and reports capped"] = chk(run_same)

            inner_tie = [run_row(40, 0), run_row(41, 0), run_row(42, 0), run_row(43, 1)]

            def fake_inner_tie(path, params):
                if not path.endswith("/runs"):
                    return job_ok
                c = params["created"]
                if c.startswith(">="):
                    hit = inner_tie
                else:
                    a_s, b_s = c.split("..")
                    hit = [x for x in inner_tie if m.epoch(a_s) <= m.epoch(x["created_at"]) <= m.epoch(b_s)]
                return sorted(hit, key=lambda x: (x["created_at"], x["id"]), reverse=True)[:3]

            def run_inner_tie():
                notes8 = m.fetch_runs(td_p / "tie", "o/r", T0, fake_inner_tie)
                return len(notes8) == 1 and "in 2027-01-15T08:00:00Z" in notes8[0]

            r["producer: inner split hitting RUN_LIST_CAP in one second stops and reports capped"] = chk(run_inner_tie)
        finally:
            if old_cap is None:
                if hasattr(m, "RUN_LIST_CAP"):
                    delattr(m, "RUN_LIST_CAP")
            else:
                m.RUN_LIST_CAP = old_cap

        # 5b. Failure note truncates sample at 10 run IDs
        def fail_n(n: int) -> list[str]:
            many_bad = [run_row(100 + i, i) for i in range(n)]

            def fake_fail(path, params):
                if path.endswith("/runs"):
                    return many_bad
                raise ghapi.ApiError(path, 502, "Server Error")

            return m.fetch_runs(td_p / f"fail{n}", "o/r", T0, fake_fail)

        r["producer: failure note shows up to 10 ids and summarizes the rest"] = chk(
            lambda: (lambda n10, n11: len(n10) == 1 and "(+" not in n10[0] and "109" in n10[0]
                     and len(n11) == 1 and "(+1 more)" in n11[0]
                     and "110" not in n11[0].split("; last:")[0])(fail_n(10), fail_n(11)))

        # 6. main(["produce", ...]) exits 1 with stderr note when notes are non-empty, 0 when empty
        old_prod = m.produce
        try:
            err_buf = io.StringIO()
            m.produce = lambda *a, **kw: ["round_metrics: 1 job listing(s) failed (9); ledger stays partial"]
            with contextlib.redirect_stderr(err_buf):
                rc_bad = m.main(["produce", "--dir", str(td_p), "--repo", str(td_p), "--gh-repo", "o/r"])
            m.produce = lambda *a, **kw: []
            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                rc_ok = m.main(["produce", "--dir", str(td_p), "--repo", str(td_p), "--gh-repo", "o/r"])
            r["producer cli: non-empty notes exit 1 on stderr, empty notes exit 0 quietly"] = chk(
                lambda: rc_bad == 1 and "1 job listing(s) failed" in err_buf.getvalue()
                and rc_ok == 0 and out_buf.getvalue() == "")
        finally:
            m.produce = old_prod


#: (needle in round_metrics.py, replacement, the case that must fail). One per predicate.
MUTANTS = {
    "rank index": ("math.ceil(p * len(s)) - 1", "math.floor(p * len(s))", "rank: nearest rank"),
    "lead latest per group": ('key=lambda r: r["ct"])', 'key=lambda r: -r["ct"])', "lead_time: the latest merge"),
    "lead unknowable kept": ("hrs = [h for h in hrs if h >= 0]", "hrs = hrs", "lead_time: the latest merge"),
    "lead class filter": ('if r["class"] == cls and a <= r["ct"] < b', 'if a <= r["ct"] < b', "lead_time: each class"),
    "green concluded": ('for r in runs if r["c"] in CONCLUDED', 'for r in runs if r["c"] != "x"', "product_green: concluded runs"),
    "green gate": ('ok = sum(gate.get(r["id"]) == "success" for r in w)', 'ok = sum(r["c"] == "success" for r in w)',
                   "product_green: a run failing outside"),
    "green partial ledger": ("    if any(a <= epoch(r[\"t\"]) for r in blind):", "    if False:",
                             "product_green: a concluded run with no job listing"),
    "gate latest attempt": ('key=lambda j: j.get("run_attempt") or 0)', 'key=lambda j: -(j.get("run_attempt") or 0))',
                            "product_green: concluded runs"),
    "restore window": ("            if epoch(r[\"t\"]) >= a:\n", "            if True:\n", "restore: a spell closed before"),
    "restore start kept": ('if gate[r["id"]] != "success" and start is None:', 'if gate[r["id"]] != "success":',
                           "restore: median"),
    "runner attempt": ('doc.get("attempt") != r["attempt"]', "False", "runner_s: a run whose listing is of an older"),
    "runner window": ('w = [r for r in runs if a <= epoch(r["t"]) < b]', "w = list(runs)", "runner_s: job seconds"),
    "tokens class": ("missing or not prod", "not prod", "tokens: a seat class"),
    "tokens production": ('r["class"] == "production" and a <= r["ct"] < b for r', 'a <= r["ct"] < b for r', "tokens: the ledger"),
    "roster first add": ("and m[1] not in entered", "", "roster clock: a group's entry"),
    "roster incremental": ('span = f"{old}..{tip}" if old and', 'span = tip if old and', "roster clock: an incremental"),
    "group part suffix": ('re.sub(r"-P\\d+$", "", k)', "k", "group_of:"),
    "group by pr": ("found = set(by_pr_multi.get(pr) or ()) if pr is not None else set()", "found = set()", "merges: shared resume.pr"),
    "group trailer": ("for g in GROUP_TRAILER.findall(msg):", "for g in []:", "merges: batch merge links every Group:"),
    "group trailer known": ("        if g in names:\n            found.add(g)", "        found.add(g)", "merges: batch merge links every Group:"),
    "batch count": ("            if len(gs) > 1:\n                batches += 1", "            if len(gs) > 0:\n                batches += 1", "lead_time: a merge naming no group"),
    "batch groups sum": ("batch_groups += len(gs)", "batch_groups += 1", "lead_time: multi-group batch credits each group"),
    "merge cached class": ("cached.get(sha) or ", "", "merges: a cached class"),
    "producer main filter": ('r["event"] == "push" and r["head_branch"] == "main"', "True", "producer: main push runs"),
    "producer narrow runs.json": ("for x, r in zip(narrow, listed) if r[", "for x, r in zip(ci, listed) if r[",
                                  "producer: a runs.json row holds exactly"),
    "producer first pull request": ('for q in r.get("pull_requests") or []), None)', 'for q in reversed(r.get("pull_requests") or [])), None)',
                                    "producer: ci_runs.json keeps"),
    "producer cache": ('.get("attempt") != r["attempt"]]', ".get(\"attempt\") is not None or True]", "producer: a listing cached"),
    "producer main priority": ('todo.sort(key=lambda r: (0 if r["id"] in concluded_main else 1 if r["id"] in main_ids else 2))',
                               "pass", "producer: concluded main push runs fetch before"),
    "producer retry pass": ("for attempt in range(JOB_RETRY_PASSES + 1):", "for attempt in range(1):",
                            "producer: transient job-listing ApiError skips"),
    "producer per-run skip": ("except (ghapi.ApiError, *ghapi.TRANSPORT) as exc:",
                              "except TimeoutError as exc:",
                              "producer: transient job-listing ApiError skips"),
    "producer per-run transport": ("except (ghapi.ApiError, *ghapi.TRANSPORT) as exc:",
                                   "except ghapi.ApiError as exc:",
                                   "producer: persistent job-listing failure caches"),
    "producer rate limit stops": ("return notes\n            except (ghapi.ApiError",
                                  "continue\n            except (ghapi.ApiError",
                                  "producer: RateLimited stops fetching"),
    "producer run cap split": ("if len(first) < RUN_LIST_CAP:", "if True:",
                               "producer: listing hitting RUN_LIST_CAP splits"),
    "producer ignore-filter guard": ("if any(not (a <= epoch(r[\"created_at\"]) <= b) for r in chunk):",
                                     "if False:",
                                     "producer: listing ignoring created filter"),
    "producer same-second guard": ("if lo >= hi:", "if False:",
                                   "producer: listing hitting RUN_LIST_CAP inside one second"),
    "producer cli exit 1": ("            return 1\n", "            return 0\n",
                            "producer cli: non-empty notes exit 1"),
    "window open": ('(b if b is not None else now)', "now", "window: a closed round"),
    "week span": ("min(t + WEEK_S, b)", "t + WEEK_S", "weeks:"),
    "slip later only": ("max(0.0, q[1] - p[1])", "(q[1] - p[1])", "closure_slip: later moves only"),
    "slip register": ('h[0] >= doc["register"] and ', "", "closure_slip: later moves only"),
    "slip window": (' and a <= h[0] < b)', ")", "closure_slip: the window cuts"),
    "slip blank page": ("hist = [h for h in every if h[1] is not None]", "hist = every", "closure_slip: later moves only"),
    "slip two pages": ("len(daily) < 2", "len(daily) < 1", "closure_slip: one page"),
    "slip daily cadence": ('(h[0] - doc["register"]) // SLIP_SAMPLE_S', "h[0]", "closure_slip: read at a fixed daily cadence"),
    "slip net daily": ("{(daily[-1][1] - daily[0][1]) / DAY_S:+.2f}", "{(hist[-1][1] - hist[0][1]) / DAY_S:+.2f}",
                       "closure_slip: the net move is over the daily samples"),
    "ceiling value key": ('.get("closure_slip_ceiling") or {}).get("value")', '.get("closure_slip_ceiling") or {})',
                          "report --round: a null ceiling"),
    "produce prior round": ("for k in (n - 1, n):", "for k in (n,):", "producer: plans.json"),
    "groups json round": ('"round": k} for k, g in pairs', '"round": 0} for k, g in pairs', "producer: groups.json"),
    "groups json stage": ('"stage": (g.get("resume") or {}).get("stage")', '"stage": None', "producer: groups.json"),
    "groups json kind": ('{"kind": g.get("kind"), "stage"', '{"kind": None, "stage"', "producer: groups.json"),
    "groups json write": ('    write(d / "groups.json", json.dumps({g["group"]',
                          '    (lambda *a: None)(d / "groups.json", json.dumps({g["group"]', "producer: groups.json"),
    "plans json write": ('    write(d / "plans.json", json.dumps(plans, sort_keys=True))\n', "", "producer: plans.json"),
    "baselines posix": ('BASELINE_ERE, "origin/main"', 'BASELINE.pattern, "origin/main"',
                        "round_baselines: git grep -E receives a POSIX pattern"),
    "baselines ref": ('"origin/main", "--", f"dev/audit/rounds/round{n}/"',
                      '"HEAD", "--", f"dev/audit/rounds/round{n}/"',
                      "unexamined: the baselines are origin/main's"),
    "register ref": ('"--format=%ct", "origin/main", "--"', '"--format=%ct", "--all", "--"',
                     "plan history: a register first added on a branch"),
    "slip ceiling": ("slip <= cap", "slip >= cap", "closure_slip: later moves only"),
    "slip closed round": ('if rnd["state"] == "closed"', "if False", "closure_slip: a closed round"),
    "slip deferred round": ("g.get('round') == n and ", "", "closure_slip: later moves only"),
    "unexamined ancestry": ('if r["sha"] not in seen]', "]", "unexamined: production merges"),
    "unexamined production": ('prod = [r for r in merges if r["class"] == "production" and ', "prod = [r for r in merges if ",
                              "unexamined: production merges"),
    "unexamined partial": ("    if bad:\n", "    if False:\n", "unexamined: a baseline that resolves"),
    "unexamined none": ("    if not shas:\n", "    if False:\n", "unexamined: a round with no baseline"),
    "unexamined kind": ('(groups.get(r["group"]) or {}).get("kind")', "None", "unexamined: production merges"),
    "plan register first add": ("int(reg[-1])", "int(reg[0])", "plan history: one forecast"),
    "plan incremental": ('f"{old}..{tip}" if inc else tip', "tip", "plan history: an incremental"),
    "coverage least step": ("least = min(ex / un", "least = max(ex / un", "coverage null: dropping one step"),
    "coverage no row": ("if k in rows else [0, 0, 0]", "if k in rows else [1, 1, 0]", "coverage: a dimension no seat ran"),
    "coverage floor": ("math.floor(least * 1000) / 1000", "least", "coverage: the least step, floored"),
    "coverage fullest row": ("max(old, (ex + more, un, more), key", "min(old, (ex + more, un, more), key", "coverage: one seat reported by two"),
    "coverage counts close": ("ex if ex in range(un + 1) else 0", "ex", "coverage: a row whose counts"),
    "coverage stray step": ("{stray} name no step", "{0} name no step", "coverage: a row of no step"),
    "coverage silent seat": ('for s in doc.get("missing") or []} - {s for s, _ in seats}', 'for s in doc.get("missing") or []}',
                             "coverage: a seat missing from every report"),
    "coverage missing read": ('for s in doc.get("missing") or []}', "for s in []}", "coverage: a seat missing from every report"),
    "coverage empty report": ("for s, rep in doc[\"reports\"].items() if rep]", "for s, rep in doc[\"reports\"].items()]",
                              "coverage: a report with no coverage rows"),
    "coverage no universe": ('if blind := sum(', 'if blind := 0 * sum(', "coverage: a report with no coverage rows"),
    "coverage unread": ("if not seats or not dims:", "if not dims:", "coverage: a round with no report"),
    "coverage ref": ('ref = rnd["n"], rnd["repo"], "origin/main"', 'ref = rnd["n"], rnd["repo"], "HEAD~1"', "coverage null: a report set"),
    "coverage report files": ('r"/reports-[^/]*\\.json$"', 'r"/reports-B[^/]*\\.json$"', "coverage: one seat reported by two"),
    "carry changed file": ("changed = set(git(", "changed = set() and set(git(", "coverage carry: only a cell"),
    "carry closure": ("if changed & set(reads)}", "if False}", "coverage carry: only a cell"),
    "carry names a file": ("return bool(named) and all(", "return all(", "coverage carry: only a cell"),
    "carry every named file": ("return bool(named) and all(", "return bool(named) and any(", "coverage carry: a cell naming a changed file beside"),
    "carry punctuated name": ('.removeprefix("./").rstrip(".")', "", "coverage carry null: an unchanged file is credited"),
    "carry unresolved name": ("            elif shaped.search(w):\n                return False\n", "", "coverage carry: no spelling"),
    "carry unresolved path": ('rf"/|(?i:', 'rf"(?i:', "coverage carry: no spelling"),
    "carry unresolved extension": ("(?i:{alt(exts)})(?![A-Za-z0-9])|", "", "coverage carry: no spelling"),
    "carry unresolved bare name": ("|(?<![A-Za-z0-9])(?:{alt(bare)})(?![A-Za-z0-9])", "", "coverage carry: no spelling"),
    "carry bare word": ("[fs for t, fs in words if t not in bare]", "words", "coverage carry: a word that is also"),
    "carry closure at the baseline": ('show_json(repo, base, "tests/closures.json")', 'show_json(repo, sweep, "tests/closures.json")',
                                      "coverage carry: the closure is the baseline's"),
    "coverage last row": ("max(old, (ex + more, un, more), key=lambda v: v[0] / v[1] if v[1] else 0)", "(ex + more, un, more)",
                          "coverage: one seat reported by two"),
    "carry ambiguous name": ("len(fs) == 1 and not", "not", "coverage carry: only a cell"),
    "carry full path": ("    paths.update((f, {f}) for f in files)\n", "", "coverage carry: a full path"),
    "carry list closes": ("if sum(sizes) == left else 0", "", "coverage carry: a grouped item"),
    "carry group size": ("int(m[1]) if (m := ITEM_CELLS", "1 if (m := ITEM_CELLS", "coverage carry: a grouped item"),
    "carry step whole": ('0 < swept["universe"] == swept["examined"]', '0 < swept["universe"]', "coverage carry null: a step the sweep"),
    "carry whole scope": ('and step.split(".")[0] not in sweep["whole_scope"]', "", "coverage carry null: a whole-scope"),
    "carry narrowed universe": ("if tot[k][1] < u", "if False", "coverage carry: a step reported over fewer"),
    "carry missing commit": ("            except subprocess.CalledProcessError:\n                return [f\"coverage",
                             "            except ZeroDivisionError:\n                return [f\"coverage", "coverage carry: a baseline or sweep"),
    "report coverage once": ("(coverage_lines(rnd) if k == 0 else [])", "coverage_lines(rnd)", "report: coverage prints once"),
    "plan cache on a gone ref": ("    if not tip:\n        return out\n", "", "plan history: a round with no state ref"),
    "produce stamp refusal": ("        if round_closed_at_tip(repo, n - 1):", "        if False:",
                              "producer: no --round at stamp tag refuses"),
    "produce stamp tip match": ("return bool(tip and tag and tip == tag)", "return bool(tip and tag and tip != tag)",
                                "producer: no --round at stamp tag refuses"),
    "produce round closed until": ('until = end if state == "closed" else None', "until = None",
                                   "producer --round: closed round queries tag N-1..tag N"),
    "produce round missing tag": ("        if w is None:\n            raise SystemExit(f\"round_metrics: round {round_n}",
                                  "        if False:\n            raise SystemExit(f\"round_metrics: round {round_n}",
                                  "producer --round: missing opening tag refuses"),
    "produce cli round": ("notes = produce(a.dir, a.repo, a.gh_repo, a.roster_ref, round_n=a.round)",
                          "notes = produce(a.dir, a.repo, a.gh_repo, a.roster_ref)",
                          "producer cli: passes --round to produce"),
}


def mutant(item: tuple, ctx: tuple) -> tuple[str, str | None]:
    """(verdict line, the failure it records or None) of one MUTANTS item,
    over ctx (round_metrics.py, its source, this file, the tests dir)."""
    name, (old, new, case) = item
    path, src, here, tests = ctx
    if src.count(old) != 1:
        return f"FAIL mutant {name}: needle found {src.count(old)} times", name
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / path.name).write_text(src.replace(old, new))
        (Path(td) / here.name).write_text(here.read_text())
        p = subprocess.run([sys.executable, "-I", str(Path(td) / here.name), str(tests), str(path.parents[1])],
                           capture_output=True, text=True, timeout=300)
    killed = p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines())
    return (("ok   " if killed else "FAIL ") + f"mutant killed: {name} (by '{case}')",
            None if killed else "mutant " + name)


def run(path: Path, mutants: bool, tests: Path) -> int:
    bad: list[str] = []
    for name, ok in cases(load(path), tests).items():
        print(("ok   " if ok else "FAIL ") + name)
        if not ok:
            bad.append(name)
    if mutants:
        sys.path.append(str(path.parents[2] / "ci"))
        from selftest_scope import fork_map   # the one pool: a worker per CPU, in MUTANTS order
        ctx = (path, path.read_text(), Path(__file__).resolve(), tests)
        for line, failed in fork_map(mutant, list(MUTANTS.items()), ctx):
            print(line)
            if failed:
                bad.append(failed)
    print("round_metrics self-test: " + ("FAIL " + "; ".join(bad) if bad else f"ok ({'with' if mutants else 'without'} mutants)"))
    return 1 if bad else 0


if __name__ == "__main__":  # a mutant copy runs its cases only: argv is the tests dir and tools/audit
    sys.path.insert(0, sys.argv[2])
    sys.path.append(str(Path(sys.argv[2]) / "seat"))  # topic_grammar, merge_rows' subject grammar; after the copy's own dir
    sys.path.append(str(Path(sys.argv[2]).parent / "ci"))  # ghapi, for fetch_runs in the temp copy
    sys.exit(run(Path(__file__).with_name("round_metrics.py"), False, Path(sys.argv[1])))
