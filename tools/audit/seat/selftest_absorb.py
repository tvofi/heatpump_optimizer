#!/usr/bin/env python3
"""selftest_absorb.py -- the consumer of main's `selftest-closures` artifacts: one standing ref.

    python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir DIR [--repo OWNER/NAME]
        [--work DIR] [--max-runs N] [--run ID]... [--at SHA] [--push]
    python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir DIR --head SHA [--repo OWNER/NAME] [--work DIR]
    python3 -I tools/audit/seat/selftest_absorb.py land --repo-dir DIR --author-header FILE
        [--approver-header FILE] [--repo OWNER/NAME] [--work DIR] [--max-runs N]
    python3 tools/audit/seat/selftest_absorb.py --self-test

WHY (P-R11-SELFTEST-ABSORB; dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md
section 7). Main's push run measures every self-test step's reads and, where
tools/ci/selftest_closures.json misses one, computes the repaired table -- and
nothing committed it: each red became a hand hotfix measured at one sha and
outrun by the merges that added reads. This is the actor half, run by
.github/workflows/selftest-absorb.yml (`land`, below) and, as a monitor that
pushes nothing, by the beatd row `selftest-absorb` (tools/audit/seat/beat_jobs.py).

ONE PASS:
  1. Reads main's newest ci.yml push runs (or the --run ids) and, per run, the
     drift step DRIFT of the JOB job. It is `red` when it concluded failure, `owed`
     when it concluded success with a `selftest-absorbed` artifact (the drift
     step's ABSORB OWED note, .github/workflows/governance.yml), `clean` when
     it succeeded without one; any other conclusion is no measurement.
  2. The newest measured run clean: `SELFTEST-ABSORB CLEAN`, rc 0, nothing written.
  3. Otherwise the `selftest-closures` artifact of every red or owed run back
     to the last clean one (at most --max-runs) is absorbed by origin/main's TIP
     (or --at). A scratch clone under --work runs that commit's own
     `tools/ci/selftest_scope.py absorb --from A1 --from A2 ...`. At the tip,
     not at the runs' heads, so a merge since the runs is under the result and
     cannot outrun it.
  4. absorb added reads: `SELFTEST-ABSORB OWED <n> read(s), <m> step(s) ...`,
     rc 1. With --push the table is committed on the tip as the one standing
     ref STANDING, force-pushed by tools/pr/app_push.sh --branch-only
     (`pushed <sha>`), unless that ref already holds the same table on the
     same tip (`unchanged <sha>`); a refused push is `PUSH-REFUSED`.
  5. absorb added nothing. A refusal it reports remaining over the runs' own
     steps, or the newest run red at the tip itself (a refusal absorb cannot
     see: UNMEASURED, EXTRA, a wiring gap), is `SELFTEST-ABSORB RECORD-OWED`,
     rc 4, which only `selftest_scope.py record` repairs. Else a repair merged
     since the runs: `SELFTEST-ABSORB CLEAN`, rc 0.
  rc 2: `SELFTEST-ABSORB UNREADABLE <why>` (gh, a run, an artifact, the clone
  or absorb).

A STOP ENDS THE TOOL IT RUNS (tools/audit/seat/pr_args.sh's pusher census,
`runner-py`). The pass runs app_push.sh. So a TERM or HUP unwinds like Ctrl-C
(`stop_on_signal`) and `sh` TERMs the running tool, whose own EXIT trap reaps
its tree, then waits for it. The handler of subprocess.run itself SIGKILLs, which runs
no trap, and an untrapped TERM orphans the push. The scratch clone carries
`maintenance.auto=false` (tests/throwaway_git.py's local layer), so no detached
repack outlives the pass in --work.

THE CHECK of the standing pull request is mechanical (run by
.github/workflows/selftest-absorb.yml's `land`), and `verify` is it. It checks that the head
changes only the table and the commit message's `--at` is the head's parent; that a pass
re-run there over the message's `--run` ids writes a table byte-identical to
the head's (`cmp`), and that the parent's own `selftest_scope.py grows` finds no
read of the parent's table the head's drops. `SELFTEST-ABSORB VERIFIED`, rc 0;
else `SELFTEST-ABSORB VERIFY-REFUSED <why>`, rc 1; rc 2 unreadable.

THE LAND (R11-SELFTEST-SCOPE-P3, carry 8689c635; owner ruling 2026-11-29,
option 1) is .github/workflows/selftest-absorb.yml's pass, and the only pass
that pushes. The table alone is outside code ownership (D1), and a pull
request whose diff is that table alone, from this job, merges on its word
(D2). `land` holds an open pull request on STANDING that `automerge_refusals`
(the author App by id, STANDING -> main in one repository, open, not
conflicting, TABLE alone modified in place) and `verify` both pass at its live
head. The approver App reviews that head once, and the author App merges it with
`sha` pinned to it once `gate` there reads green. A `gate` that does not, or a
merge the ruleset refuses for now (405, 409), is `pending` for a later pass (each CI completion on main or STANDING). One
another author opened on STANDING is refused before any write or push. One
either refuses has the approver App's approvals dismissed and is re-cut by
`beat --push` and re-bodied (`pr_body`); with none open, an owed table is
pushed and the pull request opened. The tokens are header files minted by
tools/pr/app_mint.sh (`write`). The beatd row runs `beat` without `--push`,
a monitor: a second pusher would re-cut the held head on every main merge.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

JOB = "governance / instrument-self-tests"
DRIFT = "Refuse a self-test read set the committed table misses"
MEASURED, ABSORBED = "selftest-closures", "selftest-absorbed"
TABLE = "tools/ci/selftest_closures.json"
STANDING = "handoff/selftest-absorb"
SCOPE = "tools/ci/selftest_scope.py"
ADDED = re.compile(r"^selftest_scope absorb: (\d+) read\(s\) added to (\d+) step\(s\)$", re.M)
REMAIN = re.compile(r"^selftest_scope absorb: (\d+) refusal\(s\) remain over the sources' own steps$", re.M)
RUNS = "actions/workflows/ci.yml/runs?branch=main&event=push&status=completed&per_page=30"
NO_ARTIFACT = re.compile(r"^(?:no (?:valid )?artifacts? found\b|no artifact$)", re.I)


class Unreadable(Exception):
    pass


TOOL_STOP_SECONDS = 10  # app_push.sh's reap grants its tree 2 s (pr_args.sh's PR_REAP_TENTHS)


def stop_on_signal() -> None:
    """TERM and HUP raise SystemExit(128 + signal), so a stop unwinds through `sh`."""
    def unwind(signum, _frame):
        raise SystemExit(128 + signum)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, unwind)


def sh(argv: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> tuple[int, str, str]:
    try:
        p = subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as e:
        return 127, "", f"{e.__class__.__name__}: {e}"
    try:
        out, err = p.communicate(timeout=900)
    except BaseException as e:  # a stop (stop_on_signal) or the timeout: TERM the tool, never orphan it
        p.terminate()
        try:
            p.wait(TOOL_STOP_SECONDS)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        if isinstance(e, subprocess.TimeoutExpired):
            return 127, "", f"{e.__class__.__name__}: {e}"
        raise
    return p.returncode, out, err


def last(err: str) -> str:
    return (err.strip().splitlines() or [""])[-1][:200]


def record_merged(repo: str, repo_dir: Path, work: Path, author: Path, num: int) -> tuple[int, str]:
    """Post the #3394 disposition line for a merged table PR via record_beat.py.

    Reads the bearer token from `author` and passes it only through the child
    environment (GH_TOKEN and GIT_CONFIG_* basic auth for the main fetch),
    never in argv. Returns (rc, detail); non-zero is owed, never undoes the merge.
    """
    try:
        raw = author.read_text().strip()
    except OSError as e:
        return 1, f"author header unreadable: {e.__class__.__name__}"
    m = re.match(r"(?i)^authorization:\s*bearer\s+(\S+)$", raw)
    if not m:
        return 1, "author header carries no bearer token"
    tok = m.group(1)
    basic = base64.b64encode(f"x-access-token:{tok}".encode()).decode()
    env = {
        **os.environ,
        "GH_TOKEN": tok,
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
        "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {basic}",
    }
    sh(["git", "-C", str(repo_dir), "fetch", "-q", "origin", "main"], env=env)
    beat_py = Path(__file__).with_name("record_beat.py")
    rc, out, err = sh([sys.executable, "-I", str(beat_py), str(num), "--repo", repo,
                       "--state-dir", str(work / "record-beat")], cwd=repo_dir, env=env)
    return rc, last(out + "\n" + err)


class Pass:
    """One beat's inputs; `run` and `record` are the edges the self-test replaces."""

    def __init__(self, repo: str, repo_dir: Path, work: Path, run=sh, record=None):
        self.repo, self.repo_dir, self.work, self.run = repo, repo_dir, work, run
        self.record = record_merged if record is None else record

    def gh(self, path: str) -> dict:
        rc, out, err = self.run(["gh", "api", f"repos/{self.repo}/{path}"])
        try:
            if rc == 0:
                return json.loads(out)
        except ValueError:
            pass
        raise Unreadable(f"gh api {path.split('?')[0]} rc={rc}: {last(err)}")

    def git(self, *args: str, cwd: Path | None = None) -> tuple[int, str, str]:
        return self.run(["git", *args], cwd)


def state(p: Pass, run_id: str) -> str | None:
    """`red`, `owed`, `clean`, or None when the run's drift step measured nothing."""
    jobs = p.gh(f"actions/runs/{run_id}/jobs?per_page=100&filter=latest")
    if jobs.get("total_count", 0) > len(jobs.get("jobs", [])):
        raise Unreadable(f"run {run_id} has more jobs than one page")
    step = next((s for j in jobs.get("jobs", []) if j.get("name") == JOB
                 for s in j.get("steps", []) if s.get("name") == DRIFT), {})
    if step.get("conclusion") == "failure":
        return "red"
    if step.get("conclusion") != "success":
        return None
    return "owed" if p.gh(f"actions/runs/{run_id}/artifacts?name={ABSORBED}").get("total_count", 0) else "clean"


def window(p: Pass, runs: list[tuple[str, str]], max_runs: int):
    """(the newest measured run as (id, sha, state) or None, the red or owed runs back to the last clean one)."""
    newest, take = None, []
    for rid, sha in runs:
        st = state(p, rid)
        if st is None:
            continue
        newest = newest or (rid, sha, st)
        if st == "clean" or len(take) >= max_runs:
            break
        take.append((rid, sha, st))
    return newest, take


def absorb(p: Pass, take: list, tip: str) -> tuple[int, int, int | None, Path, Path]:
    """Each run's artifact absorbed by the tip's own selftest_scope.py: (reads, steps, remaining, table, clone)."""
    if p.work.exists():
        shutil.rmtree(p.work)
    arts, errs = [], []
    for rid, _, _ in take:
        d = p.work / "art" / str(rid)
        rc, _, err = p.run(["gh", "run", "download", str(rid), "-R", p.repo, "-n", MEASURED, "-D", str(d)])
        if rc == 0 and (d / "selftest_closures.json").is_file():
            arts.append(d / "selftest_closures.json")
        elif rc != 0:
            errs.append((rid, rc, last(err)))
    if not arts:
        ids = ",".join(str(r) for r, _, _ in take)
        detail = "; ".join(f"{r} rc={c}: {e}" if e else f"{r} rc={c}" for r, c, e in errs)
        if errs and not all(NO_ARTIFACT.search(e) for _, _, e in errs):
            raise Unreadable(f"{MEASURED} artifact download failed in run(s) {ids} ({detail})")
        raise Unreadable(f"no {MEASURED} artifact in run(s) {ids}" + (f" ({detail})" if detail else ""))
    clone = p.work / "clone"
    out = p.work / "selftest_closures.json"
    for argv, cwd in ((["clone", "-c", "maintenance.auto=false", "-c", "gc.auto=0", "-q", "--shared", "--no-checkout", str(p.repo_dir), str(clone)], None),
                      (["checkout", "-q", "--detach", tip], clone)):
        rc, _, err = p.git(*argv, cwd=cwd)
        if rc != 0:
            raise Unreadable(f"git {argv[0]} rc={rc}: {last(err)}")
    argv = [sys.executable, "-I", SCOPE, "absorb", *[x for a in arts for x in ("--from", str(a))], "--out", str(out)]
    rc, text, err = p.run(argv, clone)
    added, remain = ADDED.search(text), REMAIN.search(text)
    if rc != 0 or not added:
        raise Unreadable(f"absorb at {tip[:12]} rc={rc}: {last(err) or last(text)}")
    return int(added[1]), int(added[2]), (int(remain[1]) if remain else None), out, clone


def push(p: Pass, clone: Path, tip: str, table: Path, ids: str, n: int, m: int) -> str:
    """The table committed on the tip as STANDING, force-pushed through app_push.sh; one result word and sha."""
    rc, url, err = p.git("-C", str(p.repo_dir), "remote", "get-url", "origin")
    if rc != 0 or p.git("-C", str(clone), "remote", "set-url", "origin", url.strip())[0] != 0:
        return f"PUSH-REFUSED origin url rc={rc}: {last(err)}"
    rc, have, err = p.git("-C", str(clone), "ls-remote", "origin", f"refs/heads/{STANDING}")
    if rc != 0:
        return f"PUSH-REFUSED ls-remote rc={rc}: {last(err)}"
    old = have.split()[0] if have.strip() else ""
    if old and p.git("-C", str(clone), "fetch", "-q", "origin", f"refs/heads/{STANDING}")[0] == 0:
        parent = p.git("-C", str(clone), "rev-parse", f"{old}^")[1].strip()
        blob = p.git("-C", str(clone), "rev-parse", f"{old}:{TABLE}")[1].strip()
        if parent == tip and blob and blob == p.git("-C", str(clone), "hash-object", str(table))[1].strip():
            return f"unchanged {old[:12]}"
    (clone / TABLE).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(table, clone / TABLE)
    msg = (f"selftest-absorb: main's measured self-test reads at {tip[:12]}\n\n"
           f"{n} read(s) added to {m} step(s), absorbed from run(s) {ids} by the tip's own selftest_scope.py.\n"
           "Regenerate (selftest-absorb.yml): python3 -I "
           f"tools/audit/seat/selftest_absorb.py beat --repo-dir . --at {tip} "
           + " ".join(f"--run {r}" for r in ids.split(",")) + "\n")
    for argv in (["checkout", "-q", "-B", STANDING, tip], ["add", TABLE], ["commit", "-q", "-m", msg]):
        rc, _, err = p.git("-C", str(clone), *argv)
        if rc != 0:
            return f"PUSH-REFUSED git {argv[0]} rc={rc}: {last(err)}"
    rc, _, err = p.run(["bash", str(clone / "tools/pr/app_push.sh"), "--branch-only", p.repo, str(clone), STANDING], clone)
    if rc != 0:
        return f"PUSH-REFUSED app_push rc={rc}: {last(err)}"
    return f"pushed {p.git('-C', str(clone), 'rev-parse', 'HEAD')[1].strip()[:12]}"


def beat(p: Pass, runs_given: list[str], max_runs: int, at: str | None, do_push: bool) -> tuple[int, list[str]]:
    try:
        if runs_given:
            runs = [(r, "") for r in runs_given]
        else:
            runs = [(str(r["id"]), r["head_sha"]) for r in p.gh(RUNS).get("workflow_runs", [])]
        newest, take = window(p, runs, max_runs)
        if newest is None:
            raise Unreadable(f"no measured drift step in {len(runs)} run(s)")
        if newest[2] == "clean":
            at_sha = f" at {newest[1][:12]}" if newest[1] else ""
            return 0, [f"SELFTEST-ABSORB CLEAN{at_sha} (run {newest[0]}): nothing to absorb"]
        rc, _, err = p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", "main")
        tip = at or p.git("-C", str(p.repo_dir), "rev-parse", "origin/main")[1].strip()
        if (rc != 0 and not at) or not re.fullmatch(r"[0-9a-f]{40}", tip):
            raise Unreadable(f"origin/main rc={rc}: {last(err)}")
        n, m, remain, table, clone = absorb(p, take, tip)
    except Unreadable as e:
        return 2, [f"SELFTEST-ABSORB UNREADABLE {e}"]
    ids = ",".join(str(r) for r, _, _ in take)
    if n:
        lines = [f"SELFTEST-ABSORB OWED {n} read(s), {m} step(s) at {tip[:12]} from run(s) {ids}; table {table}"]
        if do_push:
            lines.append(f"SELFTEST-ABSORB {push(p, clone, tip, table, ids, n, m)} {STANDING}")
        return 1, lines
    if remain is None:
        return 2, [f"SELFTEST-ABSORB UNREADABLE absorb at {tip[:12]} printed no remain line"]
    if remain or (newest[2] == "red" and newest[1] == tip):
        return 4, [f"SELFTEST-ABSORB RECORD-OWED drift red in run(s) {ids} and absorb at {tip[:12]} adds no read "
                   f"({remain} refusal(s) remain): re-record with python3 tools/ci/selftest_scope.py record --step ID (Linux)"]
    return 0, [f"SELFTEST-ABSORB CLEAN at {tip[:12]}: its table holds every read run(s) {ids} measured "
               "(a repair merged since)"]


def verify(p: Pass, head: str) -> tuple[int, list[str]]:
    """The standing pull request's mechanical review at `head`: regeneration and growth."""
    git = lambda *a: p.git("-C", str(p.repo_dir), *a)  # noqa: E731
    rc, parent, err = git("rev-parse", f"{head}^")
    rc2, paths, _ = git("diff", "--no-renames", "--name-only", f"{head}^", head)  # a rename onto the table lists both sides
    rc3, msg, _ = git("log", "-1", "--format=%B", head)
    rc4, want, _ = git("show", f"{head}:{TABLE}")
    if rc or rc2 or rc3 or rc4:
        return 2, [f"SELFTEST-ABSORB UNREADABLE {head[:12]}: rc={rc}/{rc2}/{rc3}/{rc4}: {last(err)}"]
    parent, runs = parent.strip(), re.findall(r"--run (\d+)", msg)
    at = re.search(r"--at ([0-9a-f]{40})", msg)
    if paths.split() != [TABLE]:
        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED {head[:12]} changes {paths.split()}, not {TABLE} alone"]
    if not at or at[1] != parent or not runs:
        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED {head[:12]}'s message names no --at equal to its parent "
                   f"{parent[:12]} and --run ids"]
    rc, lines = beat(p, runs, len(runs), parent, False)
    if rc != 1:
        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED regeneration at {parent[:12]} absorbs nothing: {lines[0]}"]
    table, clone = p.work / "selftest_closures.json", p.work / "clone"
    if table.read_text() != want:
        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED the head's table differs from the regeneration at {parent[:12]} "
                   f"over run(s) {','.join(runs)} (cmp {table})"]
    rc, out, err = p.run([sys.executable, "-I", SCOPE, "grows", "--old", TABLE, "--new", str(table)], clone)
    if rc != 0:
        return 1, [f"SELFTEST-ABSORB VERIFY-REFUSED the head's table drops reads of its parent's: "
                   f"{last(out) or last(err)}"]
    return 0, [f"SELFTEST-ABSORB VERIFIED {head[:12]}: regenerated byte-identical at {parent[:12]} over run(s) "
               f"{','.join(runs)}, and it drops no read of its parent's table"]


# ------------------------------------------------------------------ the land

#: The author App, by login, type and id (tools/audit/seat/record_row.py's RECORD_AUTHOR and RECORD_AUTHOR_ID,
#: read off `GET /users/hpo-author%5Bbot%5D`), and the approver App whose review the ruleset counts.
AUTHOR, AUTHOR_ID, APPROVER = "hpo-author[bot]", 331381602, "hpo-approver[bot]"
TITLE = "ci: absorb main's measured self-test reads"
OPEN = f"pulls?head={{owner}}%3A{STANDING.replace('/', '%2F')}&state=open"
API = "https://api.github.com/repos"


def automerge_refusals(pr: dict, files: list[dict], repo: str) -> list[str]:
    """Every reason the table pull request `pr` may NOT merge on the job's word (owner ruling 2026-11-29, D2).

    Empty means it passes: open, authored by the author App by login, type and id, from STANDING of `repo` into
    main, not conflicting, and its `/pulls/{n}/files` diff is TABLE alone, modified in place. Its content is
    `verify`'s, which `land` runs only on a head this passes."""
    why = []
    user = pr.get("user") or {}
    if (user.get("login"), user.get("type"), user.get("id")) != (AUTHOR, "Bot", AUTHOR_ID):
        why.append(f"author is {user.get('login')!r} (id {user.get('id')}), not {AUTHOR} (id {AUTHOR_ID})")
    head, base = pr.get("head") or {}, pr.get("base") or {}
    if (head.get("ref"), base.get("ref"), (head.get("repo") or {}).get("full_name"),
            (base.get("repo") or {}).get("full_name")) != (STANDING, "main", repo, repo):
        why.append(f"not {STANDING} -> main within {repo}")
    if pr.get("state") != "open":
        why.append(f"state {pr.get('state')!r}")
    if pr.get("mergeable") is False:
        why.append("conflicts with main")
    if [(f.get("filename"), f.get("status"), f.get("previous_filename")) for f in files] != \
            [(TABLE, "modified", None)]:
        why.append(f"the diff is not {TABLE} alone, modified in place: "
                   f"{[(f.get('filename'), f.get('status')) for f in files]}")
    return why


def pr_body(head: str, n: int, m: int, ids: str) -> str:
    """The table pull request's body, in the shape `pr-contract` grades; `## Head` names `head`."""
    return "\n".join([
        "The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test "
        f"reads `{TABLE}` misses, and this pull request commits them -- {n} read(s) added to {m} step(s), "
        f"absorbed from run(s) {ids} by the parent's own `selftest_scope.py absorb`. The diff is that table alone, "
        "which is outside code ownership (`.github/CODEOWNERS`, owner ruling 2026-11-29 D1); the job merges it "
        "once `selftest_absorb.py`'s automerge guard and `verify` pass at the head (D2).",
        "",
        "## Head",
        "",
        f"`{head}` (the standing ref's commit on main's tip; its message names the `--at` and `--run` ids the "
        "review regenerates)",
        "",
        "## Mutation proof",
        "",
        f"n/a: generated data only -- the one file is `{TABLE}`, written by `selftest_scope.py absorb`; there is "
        "no code here to mutate.",
        "",
        "## Null control",
        "",
        "n/a: no quantified claim beyond the review below, whose control is the regeneration it runs.",
        "",
        "## Figures",
        "",
        f"- the review, re-run at the head: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . "
        f"--head {head}` -- the head changes the table alone, a regeneration at its parent over its runs is "
        "byte-identical, and `selftest_scope.py grows` finds no read of the parent's table dropped.",
        "",
        "## Red checks",
        "",
        "none",
        "",
        "## Forward-carry",
        "",
        "none",
        "",
        "## Friction",
        "",
        "none",
        "",
        "## Contribution licence",
        "",
        "- [x] I certify the three points of the contributing guide's licence section.",
        "Third-party: none",
        "",
    ])


def write(p: Pass, header: Path, method: str, path: str, payload: dict) -> tuple[int, dict]:
    """One API write as the App whose token header file `header` is (tools/pr/app_mint.sh's token.h): the
    token rides curl's `-H @file`, never argv or the environment. (HTTP code, response; 0 on no answer)."""
    d = Path(tempfile.mkdtemp())
    try:
        (d / "in.json").write_text(json.dumps(payload))
        rc, code, _ = p.run(["curl", "-sS", "-o", str(d / "out.json"), "-w", "%{http_code}", "-X", method,
                             "-H", f"@{header}", "-H", "Accept: application/vnd.github+json",
                             "--data-binary", f"@{d / 'in.json'}", f"{API}/{p.repo}/{path}"])
        try:
            got = json.loads((d / "out.json").read_text())
        except (OSError, ValueError):
            got = {}
        return (int(code) if rc == 0 and code.strip().isdigit() else 0), got if isinstance(got, dict) else {}
    finally:
        shutil.rmtree(d, ignore_errors=True)


def approvals(p: Pass, num: int) -> list[dict]:
    return [r for r in p.gh(f"pulls/{num}/reviews?per_page=100")
            if r.get("state") == "APPROVED" and (r.get("user") or {}).get("login") == APPROVER]


def merge_open(p: Pass, author: Path, approver: Path | None, num: int, head: str) -> tuple[int, str]:
    """A head the guard and verify passed: one approving review at it, then, once every suite's `gate` there
    concluded success (merge_train.py's reading, asked by name whatever the ruleset requires), the merge pinned to it."""
    if approver is None:
        return 0, f"review-manual #{num} at {head[:12]}: no approver token"
    if not any(r.get("commit_id") == head for r in approvals(p, num)):
        code, _ = write(p, approver, "POST", f"pulls/{num}/reviews", {
            "commit_id": head, "event": "APPROVE",
            "body": f"Automerge guard: table-only selftest-absorb pull request at {head}; "
                    "tools/audit/seat/selftest_absorb.py's automerge guard and verify passed (tvofi, 2026-11-29)."})
        if not 200 <= code < 300:
            return 1, f"review-refused #{num} at {head[:12]}: HTTP {code}"
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import merge_train
    gate = merge_train.latest_runs(p.gh(f"commits/{head}/check-runs?check_name=gate&per_page=100")["check_runs"]).get("gate")
    if gate is None or merge_train.run_state(gate) != "green":
        seen = "absent" if gate is None else gate.get("conclusion") or gate.get("status")
        return 0, f"pending #{num} at {head[:12]}: gate {seen}, no merge asked"
    code, got = write(p, author, "PUT", f"pulls/{num}/merge", {"sha": head, "merge_method": "merge"})
    if code == 200:
        return 0, f"merged #{num} at {head[:12]}"
    if code in (405, 409):  # the ruleset's required checks or review not yet met, or the head moved: a later pass
        return 0, f"pending #{num} at {head[:12]}: merge HTTP {code}"
    return 1, f"merge-refused #{num} at {head[:12]}: HTTP {code} {str(got.get('message', ''))[:120]}"


def land(p: Pass, author: Path, approver: Path | None, max_runs: int = 12) -> tuple[int, list[str]]:
    """The job's pass: the open table pull request merged when it passes, else main's reads absorbed and opened.

    THE HOLD (record-autofix's, tvofi 2026-10-07): an open pull request the guard and `verify` pass at its live
    head is not rebuilt, since a rebuild on every main merge restarts its checks and stales its review; it is
    approved and merged. One another author opened is refused first, before any dismissal or push. One either
    refuses has the approver App's approvals dismissed and is re-cut by `beat
    --push` at main's tip and re-bodied. Last line `SELFTEST-ABSORB LAND <word>`; rc 0 merged, pending,
    review-manual, opened, updated or clean; 1 a refused write; 2 unreadable; 4 record-owed."""
    lines: list[str] = []
    try:
        listing = p.gh(OPEN.format(owner=p.repo.split("/")[0]))
        num = int(listing[0]["number"]) if listing else 0
        pr = p.gh(f"pulls/{num}") if num else {}
        if num and (pr.get("user") or {}).get("id") != AUTHOR_ID:  # not this job's: no write, no push to its branch
            return 1, [f"SELFTEST-ABSORB LAND foreign #{num}: authored by {(pr.get('user') or {}).get('login')!r}, "
                       "not dismissed, pushed or re-bodied"]
        if num:
            head = str((pr.get("head") or {}).get("sha") or "")
            why = automerge_refusals(pr, p.gh(f"pulls/{num}/files?per_page=100"), p.repo)
            if not why:
                p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", f"+refs/heads/{STANDING}:refs/remotes/origin/{STANDING}")
                vrc, vlines = verify(p, head)
                lines += vlines
                if vrc:
                    why = [vlines[0]]
            if not why:
                rc, word = merge_open(p, author, approver, num, head)
                if word.startswith("merged "):
                    rrc, rmsg = p.record(p.repo, p.repo_dir, p.work, author, num)
                    if rrc != 0:
                        lines.append(f"SELFTEST-ABSORB OWED record #{num}: {rmsg}")
                return rc, lines + [f"SELFTEST-ABSORB LAND {word}"]
            lines.append(f"SELFTEST-ABSORB REFUSED #{num} at {head[:12]}: {'; '.join(why)}")
            for r in approvals(p, num):
                write(p, author, "PUT", f"pulls/{num}/reviews/{r['id']}/dismissals",
                      {"message": "The selftest-absorb guard refused this head; its review is manual.",
                       "event": "DISMISS"})
    except (Unreadable, KeyError, ValueError, TypeError) as e:
        return 2, lines + [f"SELFTEST-ABSORB UNREADABLE {e}", "SELFTEST-ABSORB LAND unreadable"]
    brc, blines = beat(p, [], max_runs, None, True)
    lines += blines
    if brc != 1:
        return brc, lines + [f"SELFTEST-ABSORB LAND {({0: 'clean', 4: 'record-owed'}).get(brc, 'unreadable')}"]
    if not any(re.match(r"SELFTEST-ABSORB (pushed|unchanged) ", ln) for ln in blines):
        return 1, lines + ["SELFTEST-ABSORB LAND push-refused"]
    owed = re.match(r"SELFTEST-ABSORB OWED (\d+) read\(s\), (\d+) step\(s\) at \S+ from run\(s\) ([\d,]+);", blines[0])
    rc_, have, _ = p.git("-C", str(p.repo_dir), "ls-remote", "origin", f"refs/heads/{STANDING}")
    head = have.split()[0] if rc_ == 0 and have.strip() else ""
    if not owed or not re.fullmatch(r"[0-9a-f]{40}", head):
        return 2, lines + [f"SELFTEST-ABSORB UNREADABLE the standing ref's head after the push: rc={rc_}",
                           "SELFTEST-ABSORB LAND unreadable"]
    body = {"title": TITLE, "body": pr_body(head, int(owed[1]), int(owed[2]), owed[3])}
    if num:
        code, _ = write(p, author, "PATCH", f"pulls/{num}", body)
        word = f"updated #{num}"
    else:
        code, got = write(p, author, "POST", "pulls", {**body, "head": STANDING, "base": "main"})
        word = f"opened #{got.get('number')}"
    if not 200 <= code < 300:
        return 1, lines + [f"SELFTEST-ABSORB LAND open-refused at {head[:12]}: HTTP {code}"]
    return 0, lines + [f"SELFTEST-ABSORB LAND {word} at {head[:12]}"]


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return self_test()
    if argv[:1] not in (["beat"], ["verify"], ["land"]):
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        return 2
    opt = {"--repo": "tvofi/heatpump_optimizer", "--repo-dir": None, "--work": None, "--max-runs": "12", "--at": None,
           "--head": None, "--author-header": None, "--approver-header": None}
    runs, i, args = [], 0, argv[1:]
    while i < len(args):
        if args[i] == "--push":
            opt["--push"] = "1"
            i += 1
        elif args[i] == "--run" and i + 1 < len(args):
            runs.append(args[i + 1])
            i += 2
        elif args[i] in opt and i + 1 < len(args):
            opt[args[i]] = args[i + 1]
            i += 2
        else:
            print(f"selftest_absorb: unknown argument {args[i]}", file=sys.stderr)
            return 2
    if not opt["--repo-dir"]:
        print("selftest_absorb: --repo-dir is required", file=sys.stderr)
        return 2
    stop_on_signal()
    repo_dir = Path(opt["--repo-dir"]).resolve()
    work = Path(opt["--work"] or repo_dir.parent / "selftest-absorb-work").resolve()
    if argv[0] == "land":
        if not opt["--author-header"]:
            print("selftest_absorb: land needs --author-header", file=sys.stderr)
            return 2
        rc, lines = land(Pass(opt["--repo"], repo_dir, work), Path(opt["--author-header"]),
                         Path(opt["--approver-header"]) if opt["--approver-header"] else None, int(opt["--max-runs"]))
        print("\n".join(lines))
        return rc
    if argv[0] == "verify":
        if not opt["--head"]:
            print("selftest_absorb: verify needs --head", file=sys.stderr)
            return 2
        rc, lines = verify(Pass(opt["--repo"], repo_dir, work), opt["--head"])
        print("\n".join(lines))
        return rc
    rc, lines = beat(Pass(opt["--repo"], repo_dir, work), runs, int(opt["--max-runs"]), opt["--at"],
                     opt.get("--push") == "1")
    print("\n".join(lines))
    return rc


# ---------------------------------------------------------------- self-test

#: The RCA's runs (P-R11-SELFTEST-ABSORB): the defect, run 44922703115 at
#: a8efe1d1c2 (7 refusals, 738 reads, absorbed equal to hotfix 25238b470a);
#: the fixed tree, the same run at 25238b470a (0 added); the null control,
#: green run 44379511133 at 107988b792.
DEFECT, GREEN = ("44922703115", "a8efe1d1c2" + "a" * 30), ("44379511133", "107988b792" + "b" * 30)
FIXED, NEWER = "25238b470a" + "c" * 30, "d" * 40


class Fake:
    """A gh/git/absorb world: runs {id: (drift conclusion, absorbed artifact?)}; records every argv."""

    def __init__(self, runs, order, added=(738, 7), remain=0, remote="", push_rc=0, tip=NEWER, gh_rc=0,
                 paths=TABLE + "\n", msg="", head_table='{"steps": {"x": {}}}', grows_rc=0, absorb_rc=0, paged=()):
        self.runs, self.order, self.added, self.remain = runs, order, added, remain
        self.remote, self.push_rc, self.tip, self.gh_rc, self.calls = remote, push_rc, tip, gh_rc, []
        self.paths, self.msg, self.head_table, self.grows_rc = paths, msg, head_table, grows_rc
        self.absorb_rc, self.paged = absorb_rc, paged  # paged: runs whose JOB is past the jobs API's first page

    def __call__(self, argv, cwd=None):
        self.calls.append(list(argv))
        a = " ".join(argv)
        if argv[:2] == ["gh", "api"]:
            if self.gh_rc:
                return self.gh_rc, "", "HTTP 502"
            if "/workflows/ci.yml/runs" in a:
                return 0, json.dumps({"workflow_runs": [{"id": int(r), "head_sha": s} for r, s in self.order]}), ""
            rid = argv[2].split("/runs/")[1].split("/")[0]
            concl, absorbed = self.runs[rid]
            if "/jobs" in a:
                steps = [{"name": "Refuse a self-testing seat instrument that no step runs", "conclusion": "failure"},
                         {"name": DRIFT, "conclusion": concl}]
                if rid in self.paged:
                    return 0, json.dumps({"total_count": 101, "jobs": [{"name": "governance / gate", "steps": []}]}), ""
                return 0, json.dumps({"total_count": 2, "jobs": [{"name": "governance / gate", "steps": []},
                                                                  {"name": JOB, "steps": steps}]}), ""
            return 0, json.dumps({"total_count": int(absorbed)}), ""
        if argv[:3] == ["gh", "run", "download"]:
            d = Path(argv[argv.index("-D") + 1])
            d.mkdir(parents=True, exist_ok=True)
            (d / "selftest_closures.json").write_text('{"steps": {}}')
            return 0, "", ""
        if len(argv) > 3 and argv[3] == "absorb":
            n, m = self.added
            if n:
                Path(argv[argv.index("--out") + 1]).write_text('{"steps": {"x": {}}}')
            text = (f"selftest_scope absorb: {n} read(s) added to {m} step(s)\n"
                    + ("" if self.remain is None else
                       f"selftest_scope absorb: {self.remain} refusal(s) remain over the sources' own steps\n"))
            return self.absorb_rc, text, ""
        if len(argv) > 3 and argv[3] == "grows":
            return self.grows_rc, f"selftest_scope grows: {self.grows_rc} read(s) of the old table the new one drops\n", ""
        if argv[0] == "git":
            if "--name-only" in argv:
                return 0, self.paths, ""
            if "log" in argv:
                return 0, self.msg, ""
            if "show" in argv:
                return 0, self.head_table, ""
            if "rev-parse" in argv and "origin/main" in argv:
                return 0, self.tip + "\n", ""
            if "ls-remote" in argv:
                return 0, self.remote, ""
            if "rev-parse" in argv and argv[-1].endswith("^"):
                return 0, self.tip + "\n", ""
            if "rev-parse" in argv and argv[-1].endswith(TABLE):
                return 0, "blob1\n", ""
            if "hash-object" in argv:
                return 0, "blob1\n", ""
            if "rev-parse" in argv:
                return 0, "e" * 40 + "\n", ""
            if "get-url" in argv:
                return 0, "https://github.com/o/r.git\n", ""
            return 0, "", ""
        if argv[0] == "bash" and argv[1].endswith("app_push.sh"):
            return self.push_rc, "", "app_push: refused\n" if self.push_rc else ""
        return 0, "", ""

    def ran(self, word: str) -> int:
        return sum(word in " ".join(c) for c in self.calls)


def gate_run(suite: int, conclusion: str | None = "success", status: str = "completed") -> dict:
    return {"name": "gate", "id": suite, "status": status, "conclusion": conclusion, "started_at": str(suite),
            "check_suite": {"id": suite}}


class LandFake(Fake):
    """Fake's world plus the standing pull request: `pr` is its API object (None: none open), `writes`
    {(METHOD, path suffix): HTTP code}; every curl write is recorded as (method, path, payload); `gate` the
    head's `gate` check runs (None: one green; "unread": the read fails)."""

    def __init__(self, *a, pr=None, files=None, reviews=(), writes=None, standing="9" * 40, gate=None, **kw):
        super().__init__(*a, **kw)
        self.pr, self.files, self.reviews = pr, files, list(reviews)
        self.codes, self.writes, self.standing = dict(writes or {}), [], standing
        self.gate = [gate_run(1)] if gate is None else gate

    def __call__(self, argv, cwd=None):
        a = " ".join(argv)
        if argv[:2] == ["gh", "api"] and "/check-runs" in a:
            self.calls.append(list(argv))
            if self.gate == "unread":
                return 1, "", "HTTP 502"
            return 0, json.dumps({"total_count": len(self.gate), "check_runs": self.gate}), ""
        if argv[:2] == ["gh", "api"] and "/pulls" in a:
            self.calls.append(list(argv))
            if self.gh_rc:
                return self.gh_rc, "", "HTTP 502"
            if "pulls?head=" in a:
                return 0, json.dumps([self.pr] if self.pr else []), ""
            if a.endswith("/files?per_page=100"):
                return 0, json.dumps(self.files if self.files is not None else
                                     [{"filename": TABLE, "status": "modified"}]), ""
            if "/reviews" in a:
                return 0, json.dumps(self.reviews), ""
            return 0, json.dumps(self.pr), ""
        if argv[0] == "curl":
            self.calls.append(list(argv))
            method, url = argv[argv.index("-X") + 1], argv[-1]
            data = json.loads(Path(argv[argv.index("--data-binary") + 1][1:]).read_text())
            self.writes.append((method, url.split("/repos/o/r/", 1)[1], data))
            code = next((c for (m, suffix), c in self.codes.items() if m == method and url.endswith(suffix)),
                        201 if method == "POST" else 200)
            out = {"number": 77} if method == "POST" and url.endswith("/pulls") else {"message": "x"}
            Path(argv[argv.index("-o") + 1]).write_text(json.dumps(out))
            return 0, str(code), ""
        if argv[0] == "git" and "ls-remote" in argv and self.standing and argv[2].endswith("repo"):
            self.calls.append(list(argv))
            return 0, f"{self.standing}\trefs/heads/{STANDING}\n", ""
        return super().__call__(argv, cwd)


def land_cases(mod, tmp: Path) -> dict[str, bool]:
    """The table pull request's job: guard, mechanical review, approval, pinned merge, and the open."""
    res = {}
    defect = {DEFECT[0]: ("failure", False), GREEN[0]: ("success", False)}
    head = "9" * 40
    msg = (f"selftest-absorb: x\n\nRegenerate: python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir . "
           f"--at {NEWER} --run {DEFECT[0]}\n")
    author_h, approver_h = tmp / "author.h", tmp / "approver.h"

    def pr(**kw):
        base = {"number": 5, "state": "open", "mergeable": True,
                "user": {"login": "hpo-author[bot]", "type": "Bot", "id": 331381602},
                "head": {"ref": STANDING, "sha": head, "repo": {"full_name": "o/r"}},
                "base": {"ref": "main", "repo": {"full_name": "o/r"}}}
        base.update(kw)
        return base

    def go(f, approver=True, record=None):
        rec = record if record is not None else (lambda *_a: (0, "recorded"))
        return mod.land(mod.Pass("o/r", tmp / "repo", tmp / "work", f, record=rec),
                        author_h, approver_h if approver else None)

    one = [{"filename": TABLE, "status": "modified"}]
    good = pr()
    res["the guard: the job's own pull request, from the standing ref, changing the table alone, passes"] = (
        mod.automerge_refusals(good, one, "o/r") == [])
    for name, p_, files in (
            ("another author (a bot of another id)",
             pr(user={"login": "hpo-author[bot]", "type": "Bot", "id": 1}), one),
            ("another head branch", pr(head={"ref": "fix/x", "sha": head, "repo": {"full_name": "o/r"}}), one),
            ("a fork's branch of the same name",
             pr(head={"ref": STANDING, "sha": head, "repo": {"full_name": "fork/r"}}), one),
            ("another base", pr(base={"ref": "dev", "repo": {"full_name": "o/r"}}), one),
            ("a conflict with main", pr(mergeable=False), one),
            ("a closed pull request", pr(state="closed"), one),
            ("a second file beside the table", good, one + [{"filename": "tools/ci/gate.py", "status": "modified"}]),
            ("a rename onto the table", good, [{"filename": TABLE, "status": "renamed",
                                                "previous_filename": "tools/ci/x.json"}]),
            ("the table deleted", good, [{"filename": TABLE, "status": "removed"}]),
            ("an empty diff", good, [])):
        res[f"the guard refuses {name}"] = bool(mod.automerge_refusals(p_, files, "o/r"))

    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good)
    recs = []
    rc, out = go(f, record=lambda repo, rdir, work, auth, num: (recs.append((repo, auth, num)) or (0, "ok")))
    review = [w for w in f.writes if w[1] == "pulls/5/reviews"]
    merge = [w for w in f.writes if w[1] == "pulls/5/merge"]
    curls = [c for c in f.calls if c[0] == "curl"]
    res["land: an open table pull request the guard and verify pass is approved by the approver App at its head and "
        "merged by the author App pinned to it; nothing is re-absorbed or pushed"] = (
        rc == 0 and out[-1] == f"SELFTEST-ABSORB LAND merged #5 at {head[:12]}"
        and len(review) == 1 and review[0][2]["commit_id"] == head and review[0][2]["event"] == "APPROVE"
        and merge == [("PUT", "pulls/5/merge", {"sha": head, "merge_method": "merge"})]
        and all(f"@{approver_h}" in c for c in curls if c[-1].endswith("/reviews"))
        and all(f"@{author_h}" in c for c in curls if c[-1].endswith("/merge"))
        and f.ran("app_push") == 0 and f.ran("ci.yml/runs") == 0)
    res["land: a merged table pull request posts its #3394 record line once through the author header"] = (
        recs == [("o/r", author_h, 5)])
    res["land: each write's payload directory is removed once the write returns"] = (
        len([Path(c[c.index("--data-binary") + 1][1:]) for c in curls]) == 2
        and not any(Path(c[c.index("--data-binary") + 1][1:]).parent.exists() for c in curls))
    fetch = ["git", "-C", str(tmp / "repo"), "fetch", "-q", "origin", f"+refs/heads/{STANDING}:refs/remotes/origin/{STANDING}"]
    grows = [i for i, c in enumerate(f.calls) if " grows " in f" {' '.join(c)} "]
    res["land: the standing ref is fetched before verify reads the head (else verify cannot resolve it)"] = (
        fetch in f.calls and bool(grows) and f.calls.index(fetch) < grows[0])
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good)
    rc, out = go(f, record=lambda *_a: (1, "boom"))
    res["land: a failing record post is printed OWED without undoing the merge"] = (
        rc == 0 and any("SELFTEST-ABSORB OWED record #5: boom" in ln for ln in out)
        and out[-1] == f"SELFTEST-ABSORB LAND merged #5 at {head[:12]}")
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, reviews=[
        {"id": 8, "state": "APPROVED", "commit_id": "0" * 40, "user": {"login": "hpo-approver[bot]"}}])
    rc, out = go(f)
    review = [w for w in f.writes if w[1] == "pulls/5/reviews"]
    res["land: an approval at an older head is not one at this head: the approver App reviews the live head, "
        "then the merge"] = (
        rc == 0 and len(review) == 1 and review[0][0] == "POST" and review[0][2]["commit_id"] == head
        and [w[1] for w in f.writes] == ["pulls/5/reviews", "pulls/5/merge"]
        and out[-1] == f"SELFTEST-ABSORB LAND merged #5 at {head[:12]}")
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, reviews=[
        {"id": 1, "state": "APPROVED", "commit_id": head, "user": {"login": "hpo-approver[bot]"}}])
    rc, out = go(f)
    res["land: one approving review per head: a head the approver App already approved is not reviewed again"] = (
        rc == 0 and not [w for w in f.writes if w[1] == "pulls/5/reviews"]
        and out[-1].startswith("SELFTEST-ABSORB LAND merged"))
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, writes={("PUT", "/merge"): 405})
    norec = []
    rc, out = go(f, record=lambda *_a: (norec.append(1) or (0, "ok")))
    res["land: a merge the ruleset refuses (required checks still running) is PENDING, green, and the head held"] = (
        rc == 0 and out[-1] == f"SELFTEST-ABSORB LAND pending #5 at {head[:12]}: merge HTTP 405"
        and f.ran("app_push") == 0 and not norec)
    # R13-GATE step 1a: every other fact green, and GitHub would accept the merge.
    for name, gate, rc_, want in (
            ("absent", [], 0, "pending #5"),
            ("red", [gate_run(1, "failure")], 0, "pending #5"),
            ("cancelled", [gate_run(1, "cancelled")], 0, "pending #5"),
            ("skipped", [gate_run(1, "skipped")], 0, "pending #5"),
            ("pending", [gate_run(1, None, "in_progress")], 0, "pending #5"),
            ("red in an older suite beside a green one", [gate_run(1, "failure"), gate_run(2)], 0, "pending #5"),
            ("unreadable", "unread", 2, "unreadable")):
        f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, gate=gate)
        rc, out = go(f, record=lambda *_a: (norec.append(1) or (0, "ok")))
        res[f"land: `gate` {name} at the head calls no merge and holds the head for a later pass"] = (
            rc == rc_ and out[-1].startswith(f"SELFTEST-ABSORB LAND {want}") and f.ran("app_push") == 0 and not norec
            and not [w for w in f.writes if w[1].endswith("/merge")])
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good)
    rc, out = go(f)
    last_two = [" ".join(c) for c in f.calls if c[0] in ("gh", "curl")][-2:]
    res["land null control: `gate` green at the head merges, its read the last call before the merge"] = (
        rc == 0 and out[-1].startswith("SELFTEST-ABSORB LAND merged #5")
        and f"commits/{head}/check-runs?check_name=gate" in last_two[0] and last_two[1].endswith("/pulls/5/merge"))
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, writes={("PUT", "/merge"): 500})
    rc, out = go(f, record=lambda *_a: (norec.append(1) or (0, "ok")))
    res["land: any other merge refusal is red"] = (
        rc == 1 and out[-1].startswith("SELFTEST-ABSORB LAND merge-refused #5") and not norec)
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, writes={("POST", "/reviews"): 422})
    rc, out = go(f)
    res["land: a refused review is red and nothing is merged"] = (
        rc == 1 and not [w for w in f.writes if w[1].endswith("/merge")]
        and out[-1].startswith("SELFTEST-ABSORB LAND review-refused #5"))
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good)
    rc, out = go(f, approver=False, record=lambda *_a: (norec.append(1) or (0, "ok")))
    res["land: no approver identity: no review, no merge attempt, the pull request keeps the manual review"] = (
        rc == 0 and not f.writes and not norec
        and out[-1] == f"SELFTEST-ABSORB LAND review-manual #5 at {head[:12]}: no approver token")
    bad_h = tmp / "bad.h"
    bad_h.write_text("not a bearer header\n")
    res["record_merged refuses missing or malformed author header before spawning anything"] = (
        mod.record_merged("o/r", tmp / "repo", tmp / "work", tmp / "absent.h", 5)[0] == 1
        and mod.record_merged("o/r", tmp / "repo", tmp / "work", bad_h, 5)[0] == 1)
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, head_table='{"steps": {"x": {}, "y": {}}}',
                 reviews=[{"id": 8, "state": "APPROVED", "commit_id": "0" * 40,
                           "user": {"login": "hpo-approver[bot]"}}])
    rc, out = go(f)
    dismissed = [w for w in f.writes if w[1] == "pulls/5/reviews/8/dismissals"]
    res["land: the dismissal of a refused head's approvals is written as the author App, never the approver"] = (
        [c[c.index("-H") + 1] for c in f.calls if c[0] == "curl" and c[-1].endswith("/dismissals")]
        == [f"@{author_h}"])
    res["land: a head verify refuses is never approved or merged: the approver App's approvals are dismissed, the "
        "table re-absorbed and pushed, the pull request re-bodied at the new head"] = (
        rc == 0 and any("VERIFY-REFUSED" in ln for ln in out) and len(dismissed) == 1 and dismissed[0][0] == "PUT"
        and not [w for w in f.writes if w[1].endswith("/merge") or w[1] == "pulls/5/reviews"]
        and f.ran("app_push") == 1 and [w[0] for w in f.writes if w[1] == "pulls/5"] == ["PATCH"]
        and out[-1] == f"SELFTEST-ABSORB LAND updated #5 at {'9' * 12}")
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, files=one + [{"filename": "x.py", "status": "added"}])
    rc, out = go(f)
    res["land: a head the guard refuses is not verified, approved or merged"] = (
        any(ln.startswith("SELFTEST-ABSORB REFUSED #5 ") for ln in out) and f.ran(" grows ") == 0
        and not [w for w in f.writes if w[1].endswith("/merge") or w[1] == "pulls/5/reviews"])
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=pr(user={"login": "someone", "type": "User", "id": 3}),
                 reviews=[{"id": 8, "state": "APPROVED", "commit_id": head, "user": {"login": "hpo-approver[bot]"}}])
    rc, out = go(f)
    res["land: a pull request on the standing ref by another author is refused before any write: no dismissal, "
        "no re-absorb, no push to its branch, no re-body, no merge (red)"] = (
        rc == 1 and not f.writes and f.ran("app_push") == 0 and f.ran("ci.yml/runs") == 0
        and out == [f"SELFTEST-ABSORB LAND foreign #5: authored by 'someone', not dismissed, pushed or re-bodied"])
    f = LandFake(defect, [DEFECT, GREEN], pr=None)
    rc, out = go(f)
    create = [w for w in f.writes if w[1] == "pulls"]
    res["land: no open pull request and a red run: the table pushed as the standing ref and the pull request opened "
        "from it into main as the author App, its body naming the pushed head"] = (
        rc == 0 and f.ran("app_push") == 1 and len(create) == 1 and create[0][0] == "POST"
        and create[0][2]["head"] == STANDING and create[0][2]["base"] == "main"
        and f"`{'9' * 40}`" in create[0][2]["body"]
        and all(f"@{author_h}" in c for c in f.calls if c[0] == "curl")
        and out[-1] == f"SELFTEST-ABSORB LAND opened #77 at {'9' * 12}")
    f = LandFake(defect, [DEFECT, GREEN], pr=None, writes={("POST", "/pulls"): 422})
    rc, out = go(f)
    res["land: an open the API refuses (POST) is red, open-refused, and claims nothing opened"] = (
        rc == 1 and f.ran("app_push") == 1 and [w[0] for w in f.writes] == ["POST"]
        and out[-1] == f"SELFTEST-ABSORB LAND open-refused at {'9' * 12}: HTTP 422")
    f = LandFake(defect, [DEFECT, GREEN], msg=msg, pr=good, head_table='{"steps": {"x": {}, "y": {}}}',
                 writes={("PATCH", "/pulls/5"): 403})
    rc, out = go(f)
    res["land: a re-body the API refuses (PATCH) is red, open-refused, and claims nothing updated"] = (
        rc == 1 and [w[0] for w in f.writes if w[1] == "pulls/5"] == ["PATCH"]
        and out[-1] == f"SELFTEST-ABSORB LAND open-refused at {'9' * 12}: HTTP 403")
    f = LandFake({GREEN[0]: ("success", False), DEFECT[0]: ("failure", False)}, [GREEN, DEFECT], pr=None)
    rc, out = go(f)
    res["land null (green run 44379511133): nothing open, nothing owed: no push, no write, clean, rc 0"] = (
        rc == 0 and not f.writes and f.ran("app_push") == 0 and out[-1] == "SELFTEST-ABSORB LAND clean")
    f = LandFake(defect, [DEFECT, GREEN], pr=None, added=(0, 0), remain=2)
    rc, out = go(f)
    res["land: a refusal absorb cannot repair is RECORD-OWED, rc 4, and opens nothing"] = (
        rc == 4 and not f.writes and out[-1] == "SELFTEST-ABSORB LAND record-owed")
    f = LandFake(defect, [DEFECT, GREEN], pr=None, push_rc=1)
    rc, out = go(f)
    res["land: a refused push opens nothing and is red"] = (
        rc == 1 and not f.writes and out[-1] == "SELFTEST-ABSORB LAND push-refused")
    f = LandFake(defect, [DEFECT, GREEN], pr=None, gh_rc=1)
    rc, out = go(f)
    res["land: an unreadable API is UNREADABLE, rc 2, and writes nothing"] = rc == 2 and not f.writes
    body = mod.pr_body(head, 738, 7, DEFECT[0])
    res["the body names the head, the runs and the review's command, and closes nothing"] = (
        f"`{head}`" in body and DEFECT[0] in body and f"selftest_absorb.py verify --repo-dir . --head {head}" in body
        and not re.search(r"(?i)\b(close[sd]?|fix(e[sd])?|resolve[sd]?)\s+#\d", body))
    return res


def code_owners(text: str, path: str) -> list[str]:
    """The owners GitHub's last-matching CODEOWNERS line gives `path` (tools/pr/app_approve.sh's matcher, for
    the anchored directory and file patterns that file uses; a wildcard is matched with fnmatch)."""
    import fnmatch
    got: list[str] = []
    for line in text.splitlines():
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        pat, p_ = words[0], words[0].strip("/")
        if any(ch in p_ for ch in "*?["):
            hit = fnmatch.fnmatch(path, p_) or fnmatch.fnmatch(path, p_ + "/*")
        elif pat.startswith("/") or "/" in p_:
            hit = path == p_ or path.startswith(p_ + "/")
        else:
            hit = p_ in path.split("/")
        if hit:
            got = words[1:]
    return got


LAND_WORKFLOW = ".github/workflows/selftest-absorb.yml"
LAND_ON = ('on:\n  workflow_run:\n    workflows: ["CI"]\n    types: [completed]\n'
           f'    branches: [main, {STANDING}]\n  workflow_dispatch:\n\npermissions: {{}}\n')
LAND_PERMS = "    permissions:\n      actions: read\n      checks: read\n      contents: read\n      pull-requests: read\n    steps:\n"
LAND_CALL = ('python3 -I tools/audit/seat/selftest_absorb.py land --repo "$REPO" --repo-dir . \\\n'
             '            --work "$RUNNER_TEMP/selftest-absorb" --author-header "$A/token.h" "${approver[@]}" \\\n'
             '            | tee "$RUNNER_TEMP/land.txt" || rc=$?\n')
LAND_CONCURRENCY = "\nconcurrency:\n  group: selftest-absorb\n  cancel-in-progress: false\n"
LAND_SECRETS = {"HPO_RECORD_PEM", "HPO_RECORD_APPID", "HPO_APPROVER_PEM", "HPO_APPROVER_APPID"}


def workflow_defects(text: str) -> list[str]:
    """What the job's wiring misses: main's copy on CI's completion, the record-writer environment, a read-only
    GITHUB_TOKEN, app_mint.sh's one mint for both Apps, this program's land call, and its exit as the job's."""
    jobs = text.split("\njobs:", 1)[-1]
    out = [why for why, ok in (
        ("triggers or top-level permissions", LAND_ON in text),
        ("main's ref guard", "      github.ref == 'refs/heads/main'\n" in jobs),
        ("the record-writer environment", "    environment: record-writer\n" in jobs),
        ("the read-only job permissions", jobs.count("    permissions:\n") == 1 and LAND_PERMS in jobs),
        ("main's checkout, no credential left", "          ref: main\n" in jobs
         and "          persist-credentials: false\n" in jobs and "ref: ${{" not in jobs),
        ("app_mint.sh's mint, caller-trapped, for both Apps", ". tools/pr/app_mint.sh\n" in jobs
         and "MINT_TRAP=caller" in jobs and "trap cleanup EXIT\n" in jobs
         and "MINT_ID=hpo-approver mint_identity\n" in jobs and "PRIV=$d mint_cleanup" in jobs),
        ("the land call", LAND_CALL in jobs),
        ("one pass at a time, none cancelled", LAND_CONCURRENCY in text.split("\njobs:", 1)[0]),
        ("the program's exit as the step's", jobs.rstrip().endswith('exit "$rc"')),
        ("a trigger payload field but the event's name reaches the job",
         not re.search(r"github\.event\.(?!workflow_run\.event\b|name\b)", jobs.replace("github.event_name", ""))),
        ("the secrets read", set(re.findall(r"secrets\.([A-Z_]+)", text)) == LAND_SECRETS)) if not ok]
    return out


def workflow_cases(path: Path) -> dict[str, bool]:
    text = path.read_text() if path.is_file() else ""
    plants = {
        "a pull request's head checked out": text.replace("          ref: main\n",
                                                          "          ref: ${{ github.event.workflow_run.head_sha }}\n", 1),
        "a write grant": text.replace("      contents: read\n", "      contents: write\n", 1),
        "no check-run read": text.replace("      checks: read\n", "", 1),
        "no ref guard": text.replace("      github.ref == 'refs/heads/main'\n      && ", "      ", 1),
        "a second mint routine": text.replace(". tools/pr/app_mint.sh\n", ". ./my_mint.sh\n", 1),
        "the exit swallowed": text.replace('          exit "$rc"\n', "          exit 0\n", 1),
        "the approver unminted": text.replace("MINT_ID=hpo-approver mint_identity", "mint_identity", 1),
        "a pass cancelled": text.replace("  cancel-in-progress: false\n", "  cancel-in-progress: true\n", 1),
        "no concurrency group": text.replace("\nconcurrency:\n  group: selftest-absorb\n", "\n", 1),
        "a push event": text.replace("  workflow_dispatch:\n", "  workflow_dispatch:\n  push:\n", 1),
        "a payload field in a step": text.replace("          REPO: ${{ github.repository }}\n",
                                                  "          REPO: ${{ github.repository }}\n"
                                                  "          BR: ${{ github.event.workflow_run.head_branch }}\n", 1),
    }
    missed = sorted(k for k, t in plants.items() if t == text or not workflow_defects(t))
    if workflow_defects(text) or missed:
        print(f"    {LAND_WORKFLOW}: defects {workflow_defects(text)}, plants read clean {missed}")
    return {f"{LAND_WORKFLOW}: main's copy on CI's completion, record-writer's Apps through app_mint.sh, a read-only "
            "GITHUB_TOKEN, the land call's exit the job's; each plant reads as a defect":
            bool(text) and not workflow_defects(text) and not missed}


def body_contract(body: str, head: str) -> int | None:
    """`policy_lint.mjs --pr-body` over `body`, the table the diff's one path (None: no node to run it)."""
    import os
    root = Path(__file__).resolve().parents[3]
    if not shutil.which("node"):
        return None
    d = Path(tempfile.mkdtemp())
    (d / "body.md").write_text(body)
    (d / "paths.txt").write_text(TABLE + "\n")
    env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
    r = subprocess.run(["node", str(root / "tools/policy/policy_lint.mjs"), "--pr-body", str(d / "body.md"),
                        "--head", head, "--title", TITLE, "--paths-file", str(d / "paths.txt"),
                        "--existing-file", str(d / "paths.txt"), "--author", "hpo-author[bot]",
                        "--required-file", os.devnull], capture_output=True, text=True, env=env, cwd=root)
    shutil.rmtree(d, ignore_errors=True)
    if r.returncode:
        print(r.stdout[-3000:] + r.stderr[-2000:], file=sys.stderr)
    return r.returncode


def cases(mod) -> dict[str, bool]:
    res = {}
    tmp = Path(tempfile.mkdtemp())

    def go(f, runs=(), max_runs=12, at=None, push=False):
        return mod.beat(mod.Pass("o/r", tmp / "repo", tmp / "work", f), list(runs), max_runs, at, push)

    defect = {DEFECT[0]: ("failure", False), GREEN[0]: ("success", False)}
    f = Fake(defect, [DEFECT, GREEN], tip=DEFECT[1])
    rc, out = go(f)
    absorb_argv = next((c for c in f.calls if len(c) > 3 and c[3] == "absorb"), [])
    res["defect (run 44922703115 at a8efe1d1c2): OWED 738 read(s), 7 step(s), rc 1, from that run alone"] = (
        rc == 1 and out[0].startswith(f"SELFTEST-ABSORB OWED 738 read(s), 7 step(s) at {DEFECT[1][:12]} from run(s) "
                                      f"{DEFECT[0]};") and len(out) == 1
        and f.ran(f"download {DEFECT[0]}") == 1 and f.ran(f"download {GREEN[0]}") == 0
        and absorb_argv.count("--from") == 1 and absorb_argv[2] == SCOPE)
    f = Fake(defect, [DEFECT, GREEN], tip=NEWER)
    go(f)
    res["the runs are absorbed by origin/main's tip, never the runs' head"] = (
        ["checkout", "-q", "--detach", NEWER] in [c[1:] for c in f.calls if c[0] == "git"]
        and not any(DEFECT[1] in " ".join(c) for c in f.calls if c[0] == "git"))
    f = Fake(defect, [DEFECT, GREEN], added=(0, 0), tip=FIXED)
    rc, out = go(f)
    res["fixed (the same run at 25238b470a): absorb adds nothing, a repair merged since: CLEAN, rc 0, no push"] = (
        rc == 0 and out[0].startswith(f"SELFTEST-ABSORB CLEAN at {FIXED[:12]}") and f.ran("app_push.sh") == 0)
    f = Fake({GREEN[0]: ("success", False), DEFECT[0]: ("failure", False)}, [GREEN, DEFECT])
    rc, out = go(f, push=True)
    res["null (green run 44379511133): CLEAN, rc 0; no download, clone, absorb or push"] = (
        rc == 0 and out == [f"SELFTEST-ABSORB CLEAN at {GREEN[1][:12]} (run {GREEN[0]}): nothing to absorb"]
        and f.ran("download") + f.ran(" clone ") + f.ran(" absorb ") + f.ran("app_push") == 0)
    f = Fake({GREEN[0]: ("success", True), DEFECT[0]: ("success", False)}, [GREEN, DEFECT])
    rc, out = go(f)
    res["a green drift step with a selftest-absorbed artifact (rung 1's ABSORB OWED note) is owed, not clean"] = (
        rc == 1 and f.ran(f"download {GREEN[0]}") == 1 and f.ran(f"download {DEFECT[0]}") == 0)
    order = [("1", "1" * 40), ("2", "2" * 40), ("3", "3" * 40), ("4", "4" * 40), ("5", "5" * 40)]
    f = Fake({"1": ("failure", False), "2": ("cancelled", False), "3": ("success", True), "4": ("success", False),
              "5": ("failure", False)}, order)
    rc, out = go(f)
    res["the window: every red or owed run back to the last clean one; a cancelled run is no measurement"] = (
        rc == 1 and [c[3] for c in f.calls if c[:3] == ["gh", "run", "download"]] == ["1", "3"]
        and f.ran("runs/5/") == 0)
    f = Fake({"1": ("failure", False), "2": ("failure", False), "3": ("failure", False)}, order[:3])
    go(f, max_runs=2)
    res["the window stops at --max-runs"] = [c[3] for c in f.calls if c[:3] == ["gh", "run", "download"]] == ["1", "2"]
    f = Fake(defect, [DEFECT, GREEN], added=(0, 0), remain=3)
    rc, out = go(f)
    res["absorb adds nothing and refusals remain: RECORD-OWED, rc 4"] = (
        rc == 4 and out[0].startswith("SELFTEST-ABSORB RECORD-OWED ") and "(3 refusal(s) remain)" in out[0])
    f = Fake(defect, [DEFECT, GREEN], added=(0, 0), remain=0, tip=DEFECT[1])
    rc, out = go(f)
    res["absorb adds nothing at the red run's own head (UNMEASURED, EXTRA, a gap): RECORD-OWED, rc 4"] = (
        rc == 4 and "(0 refusal(s) remain)" in out[0])
    f = Fake(defect, [DEFECT, GREEN], added=(0, 0), remain=None, tip=FIXED)
    rc, out = go(f)
    res["an absorb that prints no remain line (a tip before it) is UNREADABLE, never clean"] = (
        rc == 2 and "printed no remain line" in out[0])
    f = Fake(defect, [DEFECT, GREEN], paged={DEFECT[0]})
    rc, out = go(f)
    res["a run whose instrument-self-tests job is past the jobs API's first page is UNREADABLE, never walked past"] = (
        rc == 2 and out[0] == f"SELFTEST-ABSORB UNREADABLE run {DEFECT[0]} has more jobs than one page"
        and f.ran("download") == 0)
    f = Fake(defect, [DEFECT, GREEN], absorb_rc=1)
    rc, out = go(f)
    res["an absorb that exits non-zero is UNREADABLE even when it printed a summary line, and nothing is owed"] = (
        rc == 2 and out[0].startswith(f"SELFTEST-ABSORB UNREADABLE absorb at {NEWER[:12]} rc=1: "))
    f = Fake(defect, [DEFECT, GREEN], gh_rc=1)
    rc, out = go(f)
    res["an unreadable API is UNREADABLE, rc 2"] = rc == 2 and out[0].startswith("SELFTEST-ABSORB UNREADABLE gh api ")
    f = Fake(defect, [DEFECT, GREEN])
    orig = f.__call__

    def nodl(argv, cwd=None):
        return (1, "", "no artifact") if argv[:3] == ["gh", "run", "download"] else orig(argv, cwd)
    rc, out = go(nodl)
    res["a red run with no artifact is UNREADABLE, and nothing is absorbed"] = (
        rc == 2 and f"no {MEASURED} artifact in run(s) {DEFECT[0]}" in out[0] and f.ran(" absorb ") == 0)
    def dl403(argv, cwd=None):
        return (1, "", "error downloading selftest-closures: Get \"https://x\": 403 Forbidden") if argv[:3] == ["gh", "run", "download"] else orig(argv, cwd)
    rc, out = go(dl403)
    res["a red run whose artifact download fails HTTP 403 reports download failed with rc and stderr, not no artifact"] = (
        rc == 2 and f"{MEASURED} artifact download failed in run(s) {DEFECT[0]}" in out[0]
        and f"{DEFECT[0]} rc=1: error downloading selftest-closures:" in out[0] and "403 Forbidden" in out[0]
        and f"no {MEASURED} artifact" not in out[0] and f.ran(" absorb ") == 0)
    f_mix = Fake({"1": ("failure", False), "2": ("failure", False)}, [("1", "1" * 40), ("2", "2" * 40)])
    orig_mix = f_mix.__call__
    def dlmix(argv, cwd=None):
        if argv[:3] == ["gh", "run", "download"]:
            return (1, "", "no artifact") if argv[3] == "1" else (1, "", "HTTP 403 Forbidden")
        return orig_mix(argv, cwd)
    rc, out = go(dlmix)
    res["mixed no-artifact and HTTP 403 runs report download failed naming both runs"] = (
        rc == 2 and f"{MEASURED} artifact download failed in run(s) 1,2" in out[0]
        and "1 rc=1: no artifact; 2 rc=1: HTTP 403 Forbidden" in out[0] and f_mix.ran(" absorb ") == 0)
    def dlempty(argv, cwd=None):
        return (1, "", "") if argv[:3] == ["gh", "run", "download"] else orig(argv, cwd)
    rc, out = go(dlempty)
    res["a failed artifact download with empty stderr reports download failed with rc and no trailing colon"] = (
        rc == 2 and out[0] == f"SELFTEST-ABSORB UNREADABLE {MEASURED} artifact download failed in run(s) {DEFECT[0]} ({DEFECT[0]} rc=1)")
    def dlpartial(argv, cwd=None):
        if argv[:3] == ["gh", "run", "download"]:
            d = Path(argv[argv.index("-D") + 1])
            d.mkdir(parents=True, exist_ok=True)
            (d / "selftest_closures.json").write_text('{"steps": {}}')
            return (1, "", "HTTP 403 Forbidden")
        return orig(argv, cwd)
    rc, out = go(dlpartial)
    res["a non-zero artifact download carrying a partial file is refused, never absorbed"] = (
        rc == 2 and f"{MEASURED} artifact download failed in run(s) {DEFECT[0]}" in out[0] and f.ran(" absorb ") == 0)
    f = Fake(defect, [DEFECT, GREEN])
    rc, out = go(f, runs=[DEFECT[0]], at=FIXED)
    res["--run and --at: those runs, that commit; main's run list is not read"] = (
        rc == 1 and f.ran("ci.yml/runs") == 0 and ["checkout", "-q", "--detach", FIXED] in [c[1:] for c in f.calls])
    f = Fake(defect, [DEFECT, GREEN], remote="")
    rc, out = go(f, push=True)
    ap = next((c for c in f.calls if c[0] == "bash"), [])
    commit = next((c for c in f.calls if "commit" in c), [])
    res["--push: committed on the tip and force-pushed as the standing ref through app_push.sh --branch-only"] = (
        rc == 1 and out[1] == f"SELFTEST-ABSORB pushed {'e' * 12} {STANDING}"
        and ap[1:] == [str(tmp / "work" / "clone" / "tools/pr/app_push.sh"), "--branch-only", "o/r",
                       str(tmp / "work" / "clone"), STANDING]
        and ["checkout", "-q", "-B", STANDING, NEWER] in [c[3:] for c in f.calls if c[0] == "git"]
        and f"--at {NEWER} --run {DEFECT[0]}" in commit[-1])
    f = Fake(defect, [DEFECT, GREEN], remote=f"{'f' * 40}\trefs/heads/{STANDING}\n")
    rc, out = go(f, push=True)
    res["--push: a standing ref holding this table on this tip is unchanged, and nothing is pushed"] = (
        rc == 1 and out[1] == f"SELFTEST-ABSORB unchanged {'f' * 12} {STANDING}" and f.ran("app_push") == 0)
    f = Fake(defect, [DEFECT, GREEN], remote=f"{'f' * 40}\trefs/heads/{STANDING}\n", tip=FIXED)
    orig2 = f.__call__

    def moved(argv, cwd=None):
        if argv[0] == "git" and "rev-parse" in argv and argv[-1].endswith("^"):
            return 0, NEWER + "\n", ""
        return orig2(argv, cwd)
    rc, out = go(moved, push=True)
    res["--push: a standing ref on an older tip is re-cut and pushed (null control of the one above)"] = (
        rc == 1 and out[1].startswith("SELFTEST-ABSORB pushed ") and f.ran("app_push") == 1)
    f = Fake(defect, [DEFECT, GREEN], push_rc=1)
    rc, out = go(f, push=True)
    res["--push: a refused push is PUSH-REFUSED with its reason, still rc 1"] = (
        rc == 1 and out[1] == f"SELFTEST-ABSORB PUSH-REFUSED app_push rc=1: app_push: refused {STANDING}")
    # verify: the standing pull request's mechanical review (fix-review.md)
    head = "9" * 40
    msg = f"selftest-absorb: x\n\nRegenerate: python3 -I tools/audit/seat/selftest_absorb.py beat --repo-dir . --at {NEWER} --run {DEFECT[0]}\n"

    def ver(**kw):
        f = Fake(defect, [DEFECT, GREEN], **{"msg": msg, **kw})
        return (*mod.verify(mod.Pass("o/r", tmp / "repo", tmp / "work", f), head), f)
    rc, out, f = ver()
    grows = next((c for c in f.calls if len(c) > 3 and c[3] == "grows"), [])
    res["verify: the head regenerated byte-identical at its parent over its runs, dropping nothing: VERIFIED, rc 0"] = (
        rc == 0 and out[0].startswith(f"SELFTEST-ABSORB VERIFIED {head[:12]}: regenerated byte-identical at {NEWER[:12]} "
                                      f"over run(s) {DEFECT[0]}")
        and ["checkout", "-q", "--detach", NEWER] in [c[1:] for c in f.calls] and f.ran("ci.yml/runs") == 0
        and grows[4:] == ["--old", TABLE, "--new", str(tmp / "work" / "selftest_closures.json")])
    rc, out, _ = ver(head_table='{"steps": {"x": {}, "y": {}}}')
    res["verify: a head table that differs from the regeneration is refused"] = (
        rc == 1 and "differs from the regeneration" in out[0])
    rc, out, _ = ver(paths=f"{TABLE}\ntools/x.py\n")
    res["verify: a head that changes any other path is refused"] = rc == 1 and "not tools/ci/selftest_closures.json alone" in out[0]
    rc, out, _ = ver(msg=msg.replace(NEWER, FIXED))
    res["verify: a message whose --at is not the head's parent is refused"] = rc == 1 and "names no --at equal" in out[0]
    for name, kw, word in (("CLEAN", {"added": (0, 0)}, "SELFTEST-ABSORB CLEAN at "),
                            ("RECORD-OWED", {"added": (0, 0), "remain": 2}, "SELFTEST-ABSORB RECORD-OWED ")):
        try:
            rc, out, f = ver(**kw)
            ok = (rc == 1 and out[0].startswith(f"SELFTEST-ABSORB VERIFY-REFUSED regeneration at {NEWER[:12]} "
                                                f"absorbs nothing: {word}") and f.ran(" grows ") == 0)
        except Exception:  # a refusal that is a traceback is no refusal
            ok = False
        res[f"verify: a regeneration that reads {name} (absorbs nothing) is VERIFY-REFUSED, naming it"] = ok
    rc, out, _ = ver(grows_rc=1)
    res["verify: a head table that drops a read of its parent's is refused"] = rc == 1 and "drops reads" in out[0]
    # The literals this file reads, pinned where they are written.
    root = Path(__file__).resolve().parents[3]
    scope, wf = (root / SCOPE).read_text(), (root / ".github/workflows/governance.yml").read_text()
    res["the absorb summary and remain lines this file parses are the ones selftest_scope.py prints"] = (
        '"selftest_scope absorb: {len(added)} read(s) added to "' in scope.replace("f\"", "\"")
        and "refusal(s) remain over the sources' own steps" in scope and ADDED.pattern.endswith("step\\(s\\)$")
        and 'if argv[:1] == ["grows"] and "--old" in argv and "--new" in argv:' in scope)
    res["the drift step's name, the job and both artifact names are governance.yml's"] = (
        f"- name: {DRIFT}\n        id: drift\n" in wf and f"name: {MEASURED}\n" in wf and f"name: {ABSORBED}\n" in wf
        and f"\n  {JOB.split(' / ')[1]}:\n" in wf)
    res["app_push.sh force-pushes the standing ref this file names"] = (
        f"STANDING_ABSORB={STANDING}\n" in (root / "tools/pr/app_push.sh").read_text())
    res.update(land_cases(mod, tmp))
    shutil.rmtree(tmp, ignore_errors=True)
    return res


#: (old, new, the case that must fail). Each old string appears once in this file above the self-test.
MUTANTS = {
    "failure_not_red": ('    if step.get("conclusion") == "failure":\n        return "red"',
                        '    if step.get("conclusion") == "failurex":\n        return "red"',
                        "defect (run 44922703115 at a8efe1d1c2): OWED 738 read(s), 7 step(s), rc 1, from that run alone"),
    "absorbed_ignored": ('return "owed" if p.gh(', 'return "clean" if p.gh(',
                         "a green drift step with a selftest-absorbed artifact (rung 1's ABSORB OWED note) is owed, not clean"),
    "window_past_clean": ('        if st == "clean" or len(take) >= max_runs:', '        if len(take) >= max_runs:',
                          "the window: every red or owed run back to the last clean one; a cancelled run is no measurement"),
    "window_uncapped": ('        if st == "clean" or len(take) >= max_runs:', '        if st == "clean":',
                        "the window stops at --max-runs"),
    "absorb_at_run_head": ('(["checkout", "-q", "--detach", tip], clone)', '(["checkout", "-q", "--detach", take[0][1] or tip], clone)',
                           "the runs are absorbed by origin/main's tip, never the runs' head"),
    "remain_ignored": ("    if remain or (newest[2]", "    if (newest[2]", "absorb adds nothing and refusals remain: RECORD-OWED, rc 4"),
    "red_at_tip_ignored": ('    if remain or (newest[2] == "red" and newest[1] == tip):', '    if remain:',
                           "absorb adds nothing at the red run's own head (UNMEASURED, EXTRA, a gap): RECORD-OWED, rc 4"),
    "no_remain_is_clean": ("    if remain is None:\n        return 2", "    if False:\n        return 2",
                           "an absorb that prints no remain line (a tip before it) is UNREADABLE, never clean"),
    "unchanged_any_tip": ("        if parent == tip and blob", "        if blob",
                          "--push: a standing ref on an older tip is re-cut and pushed (null control of the one above)"),
    "unchanged_never": ("        if parent == tip and blob and", "        if False and",
                        "--push: a standing ref holding this table on this tip is unchanged, and nothing is pushed"),
    "push_refusal_silent": ('        return f"PUSH-REFUSED app_push rc={rc}: {last(err)}"', '        pass',
                            "--push: a refused push is PUSH-REFUSED with its reason, still rc 1"),
    "verify_no_cmp": ("    if table.read_text() != want:", "    if False:",
                      "verify: a head table that differs from the regeneration is refused"),
    "verify_any_paths": ("    if paths.split() != [TABLE]:", "    if False:", "verify: a head that changes any other path is refused"),
    "verify_any_at": ("    if not at or at[1] != parent or not runs:", "    if not runs:",
                      "verify: a message whose --at is not the head's parent is refused"),
    "verify_no_grows": ('    rc, out, err = p.run([sys.executable, "-I", SCOPE, "grows"', '    rc, out, err = 0, "", ""; (lambda *a: 0)([sys.executable, "-I", SCOPE, "grows"',
                        "verify: a head table that drops a read of its parent's is refused"),
    # The next three sites are spelled as adjacent literals, so each stays the
    # one exact occurrence in the file a review's external driver (ev/mut.py) keys on.
    "jobs_page_unguarded": ('if jobs.get("total_count", 0) ' '> len(jobs.get("jobs", [])):', "if False:",
                            "a run whose instrument-self-tests job is past the jobs API's first page is UNREADABLE, "
                            "never walked past"),
    "absorb_rc_ignored": ("    if rc != 0 " "or not added:", "    if not added:",
                          "an absorb that exits non-zero is UNREADABLE even when it printed a summary line, and "
                          "nothing is owed"),
    "verify_only_unreadable": ("    if rc " "!= 1:\n", "    if rc == 2:\n",
                               "verify: a regeneration that reads CLEAN (absorbs nothing) is VERIFY-REFUSED, naming it"),
    "clean_absorbs": ('    if newest[2] == "clean":\n', '    if newest[2] == "never":\n',
                      "null (green run 44379511133): CLEAN, rc 0; no download, clone, absorb or push"),
    # The table pull request's job (owner ruling 2026-11-29, D2): the guard, the hold, the review, the merge.
    "guard_any_author": ('    if (user.get("login"), user.get("type"), user.get("id")) != (AUTHOR, "Bot", AUTHOR_ID):',
                         "    if False:", "the guard refuses another author (a bot of another id)"),
    "guard_any_branch": ('(base.get("repo") or {}).get("full_name")) != (STANDING, "main", repo, repo):',
                         '(base.get("repo") or {}).get("full_name")) == (STANDING, "x", repo, repo):',
                         "the guard refuses a fork's branch of the same name"),
    "guard_open_any": ('    if pr.get("state") != "open":', "    if False:", "the guard refuses a closed pull request"),
    "guard_conflict_ok": ('    if pr.get("mergeable") is False:', "    if False:", "the guard refuses a conflict with main"),
    "guard_any_files": ('f.get("previous_filename")) for f in files] != \\\n', 'f.get("previous_filename")) for f in files][:1] != \\\n',
                        "the guard refuses a second file beside the table"),
    "guard_any_status": ('            [(TABLE, "modified", None)]:', '            [(TABLE, f.get("status"), None) for f in files[:1]]:',
                         "the guard refuses the table deleted"),
    "land_unguarded": ("            why = automerge_refusals(pr, p.gh(", "            why = [] and automerge_refusals(pr, p.gh(",
                       "land: a head the guard refuses is not verified, approved or merged"),
    "land_unverified": ("                if vrc:\n                    why = [vlines[0]]", "                if False:\n                    why = [vlines[0]]",
                        "land: a head verify refuses is never approved or merged: the approver App's approvals are "
                        "dismissed, the table re-absorbed and pushed, the pull request re-bodied at the new head"),
    "land_no_hold": ("                return rc, lines + [f\"SELFTEST-ABSORB LAND {word}\"]",
                     "                if False: return rc, lines + [f\"SELFTEST-ABSORB LAND {word}\"]",
                     "land: an open table pull request the guard and verify pass is approved by the approver App at "
                     "its head and merged by the author App pinned to it; nothing is re-absorbed or pushed"),
    "merge_unrecorded": ('                if word.startswith("merged "):',
                         '                if False:',
                         "land: a merged table pull request posts its #3394 record line once through the author header"),
    "record_owed_silent": ('                    if rrc != 0:\n                        lines.append(f"SELFTEST-ABSORB OWED record #{num}: {rmsg}")',
                           '                    if False:\n                        lines.append(f"SELFTEST-ABSORB OWED record #{num}: {rmsg}")',
                           "land: a failing record post is printed OWED without undoing the merge"),
    "review_every_pass": ('    if not any(r.get("commit_id") == head for r in approvals(p, num)):', "    if True:",
                          "land: one approving review per head: a head the approver App already approved is not "
                          "reviewed again"),
    "review_as_author": ('        code, _ = write(p, approver, "POST", f"pulls/{num}/reviews", {',
                         '        code, _ = write(p, author, "POST", f"pulls/{num}/reviews", {',
                         "land: an open table pull request the guard and verify pass is approved by the approver App at "
                         "its head and merged by the author App pinned to it; nothing is re-absorbed or pushed"),
    "review_refusal_ignored": ("        if not 200 <= code < 300:\n            return 1, f\"review-refused",
                               "        if False:\n            return 1, f\"review-refused",
                               "land: a refused review is red and nothing is merged"),
    "merge_gate_unread": ('    if gate is None or merge_train.run_state(gate) != "green":', "    if False:",
                          "land: `gate` red at the head calls no merge and holds the head for a later pass"),
    "merge_gate_absent_ok": ("    if gate is None or merge_train", "    if gate is not None and merge_train",
                             "land: `gate` absent at the head calls no merge and holds the head for a later pass"),
    "merge_unpinned": ('{"sha": head, "merge_method": "merge"}', '{"merge_method": "merge"}',
                       "land: an open table pull request the guard and verify pass is approved by the approver App at "
                       "its head and merged by the author App pinned to it; nothing is re-absorbed or pushed"),
    "pending_is_red": ("    if code in (405, 409):", "    if code in (409,):",
                       "land: a merge the ruleset refuses (required checks still running) is PENDING, green, and the "
                       "head held"),
    "any_refusal_pending": ("    if code in (405, 409):", "    if code != 200:", "land: any other merge refusal is red"),
    "no_approver_merges": ("    if approver is None:\n        return 0,", "    if approver is None and False:\n        return 0,",
                           "land: no approver identity: no review, no merge attempt, the pull request keeps the manual "
                           "review"),
    "no_dismissal": ('            for r in approvals(p, num):\n                write(', '            for r in []:\n                write(',
                     "land: a head verify refuses is never approved or merged: the approver App's approvals are "
                     "dismissed, the table re-absorbed and pushed, the pull request re-bodied at the new head"),
    "foreign_written": ('        if num and (pr.get("user") or {}).get("id") != AUTHOR_ID:', "        if False:",
                        "land: a pull request on the standing ref by another author is refused before any write: no "
                        "dismissal, no re-absorb, no push to its branch, no re-body, no merge (red)"),
    "approve_any_head": ('any(r.get("commit_id") == head for r in approvals', 'any(True for r in approvals',
                         "land: an approval at an older head is not one at this head: the approver App reviews the live "
                         "head, then the merge"),
    "write_tempdir_leaked": ("    finally:\n        shutil.rmtree(d, ignore_errors=True)\n\n\ndef approvals",
                             "    finally:\n        pass\n\n\ndef approvals",
                             "land: each write's payload directory is removed once the write returns"),
    "standing_unfetched": ('                p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", f"+refs/heads/{STANDING}',
                           '                0 and p.git("-C", str(p.repo_dir), "fetch", "-q", "origin", f"+refs/heads/{STANDING}',
                           "land: the standing ref is fetched before verify reads the head (else verify cannot resolve it)"),
    "push_refusal_opens": ('    if not any(re.match(r"SELFTEST-ABSORB (pushed|unchanged) ", ln) for ln in blines):',
                           "    if False:", "land: a refused push opens nothing and is red"),
    "land_open_refusal_ok": ('    if not 200 <= code < 300:\n        return 1, lines + [f"SELFTEST-ABSORB LAND open-refused',
                             '    if False:\n        return 1, lines + [f"SELFTEST-ABSORB LAND open-refused',
                             "land: an open the API refuses (POST) is red, open-refused, and claims nothing opened"),
    "patch_refusal_ok": ('        code, _ = write(p, author, "PATCH", f"pulls/{num}", body)',
                         '        code, _ = 200, write(p, author, "PATCH", f"pulls/{num}", body)',
                         "land: a re-body the API refuses (PATCH) is red, open-refused, and claims nothing updated"),
    "dismiss_as_approver": ('                write(p, author, "PUT", f"pulls/{num}/reviews/{r[\'id\']}/dismissals",',
                            '                write(p, approver, "PUT", f"pulls/{num}/reviews/{r[\'id\']}/dismissals",',
                            "land: the dismissal of a refused head's approvals is written as the author App, never the "
                            "approver"),
    "record_owed_opens": ("    if brc != 1:", "    if brc not in (1, 4):",
                          "land: a refusal absorb cannot repair is RECORD-OWED, rc 4, and opens nothing"),
    "download_rc_ignored": ('        if rc == 0 and (d / "selftest_closures.json").is_file():',
                            '        if (d / "selftest_closures.json").is_file():',
                            "a non-zero artifact download carrying a partial file is refused, never absorbed"),
    "download_err_swallowed": ("        if errs and not all(NO_ARTIFACT.search(e) for _, _, e in errs):",
                               "        if False:",
                               "a red run whose artifact download fails HTTP 403 reports download failed with rc and "
                               "stderr, not no artifact"),
    "download_mixed_any": ("not all(NO_ARTIFACT.search(e) for _, _, e in errs):",
                           "not any(NO_ARTIFACT.search(e) for _, _, e in errs):",
                           "mixed no-artifact and HTTP 403 runs report download failed naming both runs"),
}


def stop_survivor(src: str, install: bool) -> bool | None:
    """Drive `src`'s `sh` over a tool that records its pid and sleeps, TERM the
    driver once the tool runs, and say whether the tool outlived it (None: the
    driver never started the tool). `install` calls stop_on_signal first, as
    `main` does; without it a TERM ends the driver at the default action."""
    import os
    import time
    d = Path(tempfile.mkdtemp())
    (d / "absorb_stop.py").write_text(src)
    pidf = d / "tool.pid"
    drv = ("import sys; sys.path.insert(0, sys.argv[1]); import absorb_stop as m; "
           + ("m.stop_on_signal(); " if install else "")
           + "m.sh(['bash', '-c', 'echo $$ > ' + sys.argv[2] + '; exec sleep 30'])")
    p = subprocess.Popen([sys.executable, "-I", "-c", drv, str(d), str(pidf)])
    pid = None
    try:
        for _ in range(100):
            if pidf.is_file() and pidf.read_text().strip():
                pid = int(pidf.read_text())
                break
            time.sleep(0.05)
        if pid is None:
            return None
        p.terminate()
        p.wait(TOOL_STOP_SECONDS + 5)
        time.sleep(0.2)
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        os.kill(pid, signal.SIGKILL)
        return True
    finally:
        if p.poll() is None:
            p.kill()
        shutil.rmtree(d, ignore_errors=True)


#: (old, new) narrowing `sh`'s reap to the timeout: a stop must then leave the tool running.
STOP_MUTANT = ("    except BaseException as e:  # a stop", "    except subprocess.TimeoutExpired as e:  # a stop")


def self_test() -> int:
    import importlib.util
    path = Path(__file__).resolve()
    src = path.read_text()
    body = src[:src.index("# ---------------------------------------------------------------- self-test")]

    def load(text: str, name: str):
        d = Path(tempfile.mkdtemp())
        (d / f"{name}.py").write_text(text)
        spec = importlib.util.spec_from_file_location(name, d / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        shutil.rmtree(d, ignore_errors=True)
        return mod
    res = cases(sys.modules[__name__])
    # Once, not per mutant: no mutant edits the body, and node takes about a second per run.
    res["the body passes policy_lint.mjs's own body contract at its head, the table its one path"] = (
        body_contract(pr_body("9" * 40, 738, 7, DEFECT[0]), "9" * 40) == 0)
    root = path.parents[3]
    owners = (root / ".github/CODEOWNERS").read_text()
    res["CODEOWNERS (D1): the table alone is unowned, the rest of /tools/ci/ stays owned; null: without the "
        "exemption line the table is owned"] = (
        code_owners(owners, TABLE) == [] and code_owners(owners, "tools/ci/gate.py") == ["@tvofi"]
        and code_owners(owners, TABLE + ".bak") == ["@tvofi"]
        and code_owners(owners.replace(f"\n/{TABLE}\n", "\n", 1), TABLE) == ["@tvofi"])
    res.update(workflow_cases(root / LAND_WORKFLOW))
    failed = 0
    for name, ok in res.items():
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
        failed += not ok
    total = len(res)
    for i, (mname, (old, new, case)) in enumerate(MUTANTS.items()):
        total += 1
        if body.count(old) != 1 or case not in res:
            print(f"  FAIL mutant {mname}: its site appears {body.count(old)} times, or its case is unnamed")
            failed += 1
            continue
        try:
            killed = cases(load(src.replace(old, new, 1), f"selftest_absorb_m{i}")).get(case) is False
        except Exception as e:  # a crash is no kill
            print(f"    mutant {mname} crashed: {e.__class__.__name__}: {e}")
            killed = False
        print(f"  {'ok  ' if killed else 'FAIL'} mutant {mname} killed by: {case}")
        failed += not killed
    stops = {"a TERM to the pass TERMs the tool `sh` runs, and none of it survives": stop_survivor(src, True) is False,
             "  null control: without stop_on_signal the TERM ends the pass and its tool survives":
                 stop_survivor(src, False) is True,
             "  mutant stop_orphans_tool (sh reaps on the timeout only): the stopped pass leaves its tool running":
                 body.count(STOP_MUTANT[0]) == 1 and stop_survivor(src.replace(*STOP_MUTANT, 1), True) is True}
    for name, ok in stops.items():
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
        failed += not ok
    total += len(stops)
    print(f"selftest_absorb self-test: {total} checks, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
