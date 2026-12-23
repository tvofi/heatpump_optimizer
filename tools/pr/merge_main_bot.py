#!/usr/bin/env python3
"""The merge-main bot: un-DIRTY a pull request whose only conflicts the merge
drivers resolve (R9-CI-2b; tvofi, 2026-10-08).

    python3 tools/pr/merge_main_bot.py run --repo OWNER/REPO --main SHA
        [--pushed-file PATH] [--dry-run]
    python3 tools/pr/merge_main_bot.py --self-test

WHY. GitHub computes `mergeStateStatus` with no merge driver, so a merge to
`main` that touched a driver file (`.gitattributes`' `merge=` lines:
tests/closures.json and the other ledgers, the two claim files) turns every
open pull request that touched it too DIRTY, and a DIRTY pull request runs no
CI at all (`claim-files.md`). Locally the drivers resolve those conflicts;
this does the same merge on GitHub's behalf, once per pull request per push
to `main`, and pushes it as `ci: merge main`.

IT PUSHES ONLY WHEN ALL OF THESE HOLD, and says which one failed otherwise:
  - the pull request is open, from this repository, and GitHub reports it
    unmergeable (`mergeable: false`, and `mergeable_state: dirty` where it gives
    a state) -- never a clean, behind or unknown one;
  - its head does not already contain the `main` it would merge;
  - git's own text merge (every driver replaced by `git merge-file`, which is
    what GitHub runs) conflicts, and ONLY on paths `main`'s .gitattributes
    routes to a driver -- any other conflicting path is a human's;
  - the real drivers then resolve every one of them: no conflict left, no
    `refused` marker on stderr (when the claim driver refused, its stderr is
    relayed under the status line: `claim_refusal`);
  - the push is a fast-forward of the head it read (never forced): a head that
    moved since is left for the next push to `main`;
  - the head holds no merge verdict AT THAT HEAD, read as the train's queue
    admission reads it (`merge_train.py posted-verdict`; `merge_verdict`), and
    the read succeeded (R11-CI-MERGEMAIN-VERDICT-SAFE, tvofi 2026-12-12): a
    push there moves the head off its verdict, which then needs a carry or a
    re-review (#4224: verdict at 0954f066, and this bot's `ci: merge main`
    97e37098 on it twelve minutes later). Such a head absorbs main at its merge turn
    instead. A verdict naming an older head holds nothing at this one, so that
    head merges as before; an unread verdict leaves the head alone;
  - `ci.yml` has no green and no active run at the head (`head_ci_state`; a run
    held `action_required` is neither), and the listing was read whole: a push
    there discards that run's result. An unread listing leaves the head alone;
  - no job of the mutation PIN CHAIN (`tests / mutation`, `tests /
    mutation-pins (*)`, `tests / mutation-autofix`: tests.yml's jobs as the
    umbrella ci.yml names them) is still queued or running at
    the head: a push there cancels the chain (#2282, 2026-10-15: twice, the
    shards ~2 h long), and while main keeps moving it never finishes. The
    next push to `main` after the chain settles merges it. An unreadable
    chain is left alone too. Deferral, not a carry of the pin result to the
    merged head: a kill is measured on the whole tree, main's half included,
    and the pins it writes are line-anchored -- main's commits can move both.
    Residual: GitHub lists a job only once its `needs` are met, so for the
    seconds between one stage concluding and the next being created no chain
    job is listed, and a push then still cancels the chain. A deferred head
    merges on the next push to `main` (or a dispatch) after the chain ends --
    in a quiet period it stays DIRTY until then.

WHAT RUNS. Only `main`'s copies: the merge is `git merge-tree` in a checkout of
`main`, so the drivers it calls and the .gitattributes it reads are `main`'s,
and nothing from the pull request's tree executes in a job that can push. The
commit is `git commit-tree <tree> -p <head> -p <main>`, the same first-parent
shape as a seat's `git merge origin/main`, so `app_approve.sh --carry` judges
it as an automatic merge: a verdict carries over it without a re-review.

LOOP GUARD. It runs on a push to `main` only. Its own push lands on a pull
request branch, which no `push: main` trigger sees, and the head it pushes
contains `main`, so a second run on the same `main` finds nothing to do. The
other bots key their guards on their own subjects (`ci-autofix.md`); after
this commit they run as they would after a seat's merge.

--dry-run decides and prints every pull request's status, and pushes nothing.
`--pushed-file` gets one `<branch> <sha> <pr> <base>` line per push (per
planned push under --dry-run), for the workflow's `ci.yml` dispatch and
held-run approval steps.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUBJECT = "ci: merge main"
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
#: What GitHub runs in a driver's place: git's own three-way text merge.
TEXT_MERGE = "git merge-file --quiet %A %O %B"
#: A branch name this job will write into a ref, a URL and a dispatch: the
#: pull request chose it, so anything else is skipped, never quoted.
BRANCH = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,199}$")


def git(repo: str, *args: str, env: dict | None = None,
        check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: rc={r.returncode} {r.stderr.strip()}")
    return r


def driver_paths(repo: str, ref: str) -> dict[str, str]:
    """`main`'s .gitattributes: path -> merge driver name."""
    r = git(repo, "show", f"{ref}:.gitattributes", check=False)
    out = {}
    for line in r.stdout.splitlines() if r.returncode == 0 else ():
        parts = line.split()
        if parts and not parts[0].startswith("#"):
            for a in parts[1:]:
                if a.startswith("merge="):
                    out[parts[0]] = a.split("=", 1)[1]
    return out


def merge_tree(repo: str, head: str, main: str,
               text_only: list[str] | None = None) -> tuple[int, str, list[str], str]:
    """(rc, tree, conflicting paths, stderr). `text_only` names the drivers to
    replace by git's text merge, which is the merge GitHub computes."""
    cfg = []
    for name in text_only or ():
        cfg += ["-c", f"merge.{name}.driver={TEXT_MERGE}"]
    r = git(repo, *cfg, "merge-tree", "--write-tree", "--name-only", "--no-messages",
            head, main, check=False)
    lines = r.stdout.splitlines()
    tree = lines[0] if lines else ""
    files = [l for l in lines[1:] if l.strip()] if r.returncode == 1 else []
    return r.returncode, tree, files, r.stderr


#: The line main's claim driver opens a refusal with (tests/env_drift.py's
#: `run_merge_driver`); the decision text follows it on the same stderr.
CLAIM_REFUSED = "MERGE-CLAIM: refused "


def claim_refusal(driver_err: str) -> str:
    """The drivers' stderr, verbatim and indented under the status line, when
    the claim driver refused a file -- its `merge_claim_refusal` text names
    each scenario, fixture or stamp both sides rewrote with both sides' lines
    (P214), and is relayed, never summarised, so its wording stays
    `env_drift.py`'s. Empty otherwise: a driver that could not run, or a
    refusal that is no claim's, leaves the filename list as it was."""
    lines = driver_err.rstrip("\n").splitlines()
    if not any(l.startswith(CLAIM_REFUSED) for l in lines):
        return ""
    return "".join(f"\n    {l}" for l in lines)


def decide(*, mergeable, same_repo: bool, contains_main: bool,
           text_conflicts: list[str], drivers: dict[str, str],
           driver_rc: int, driver_conflicts: list[str], driver_err: str,
           mergeable_state: "str | None" = None,
           verdict: "str | None" = "", ci_state: "str | None" = "none",
           pins: "list[str] | None" = ()) -> str:
    """One pull request's status; only `merge` pushes. `mergeable_state`, when
    supplied, must be `dirty`; `verdict` is the merge verdict held at the head
    (`merge_verdict`: "" none, None unread); `ci_state` is `head_ci_state`
    ("none" | "active" | "green" | None unread); `pins` the pin chain still
    running there (`pins_running`), None when unread."""
    if not same_repo:
        return "skip-fork"
    if mergeable is not False:
        return "skip-not-dirty"
    if mergeable_state is not None and str(mergeable_state).lower() != "dirty":
        return "skip-not-dirty"
    if contains_main:
        return "skip-contains-main"
    if not text_conflicts:
        return "skip-no-text-conflict"
    other = sorted(set(text_conflicts) - set(drivers))
    if other:
        return "skip-other-conflict " + ",".join(other)
    if driver_rc != 0 or driver_conflicts or "refused" in driver_err.lower():
        return ("skip-driver-refused " + ",".join(driver_conflicts or text_conflicts)
                + claim_refusal(driver_err))
    if verdict is None:
        return "skip-verdict-unread"
    if verdict:
        return "skip-verdict-held " + verdict
    if ci_state is None:
        return "skip-ci-unread"
    if ci_state == "green":
        return "skip-already-green"
    if ci_state == "active":
        return "skip-ci-active"
    if pins is None:
        return "skip-pins-unread"
    if pins:
        return "skip-pins-running " + ",".join(pins)
    return "merge"


#: Statuses where a ci.yml run is queued or running (not held `action_required`).
ACTIVE_CI_STATUSES = ("queued", "in_progress", "waiting", "pending", "requested")


def head_ci_state(repo_slug: str, head: str, api=None) -> "str | None":
    """Whether `ci.yml` already has a `'green'` (completed success), `'active'`
    (queued/running, not `action_required`), or `'none'` run at `<head>`; `None`
    when the runs listing cannot be read whole (owner 2026-12-22)."""
    api = api or gh_json
    try:
        active = False
        for page in range(1, 11):
            doc = api(f"repos/{repo_slug}/actions/workflows/ci.yml/runs?head_sha={head}&per_page=100&page={page}")
            chunk = doc["workflow_runs"]
            if not isinstance(chunk, list):
                return None
            for run_ in chunk:
                if run_.get("head_sha") != head:
                    continue
                status = run_.get("status")
                if status == "completed" and run_.get("conclusion") == "success":
                    return "green"
                if status in ACTIVE_CI_STATUSES:
                    active = True
            if len(chunk) < 100:
                return "active" if active else "none"
        return None
    except (RuntimeError, KeyError, TypeError, ValueError):
        return None


def existing_ci_heads(repo_slug: str, lines: list[str], state=head_ci_state) -> list[str]:
    """The `<branch> <sha>` pairs from `pushed.txt` lines that already have a
    green or active CI run at `<sha>`. Unread (`None`) is left out so the
    caller fails open to dispatch for a newly pushed head."""
    out = []
    for raw in lines:
        parts = raw.split()
        if len(parts) < 2:
            continue
        branch, sha = parts[0], parts[1]
        st = state(repo_slug, sha)
        if st in ("green", "active"):
            out.append(f"{branch} {sha}")
    return out


#: The jobs of tests.yml's mutation pin chain; a push to the head cancels them.
#: `mutation-pin-plan` folded into `mutation` (R10-CI-LAYOUT PR 1): `mutation`
#: is in the chain and runs until the plan is written, so no gap opens. Since
#: P2b, ci.yml's `tests` job calls tests.yml, so each is named `tests / <job>`.
PIN_CHAIN = re.compile(r"^tests / (?:mutation|mutation-pins(?: \(.*\))?|mutation-autofix)$")


def pins_running(repo_slug: str, head: str, api=None) -> "list[str] | None":
    """The pin-chain jobs not yet completed at <head>, from the Actions runs at
    that sha and their jobs (the job's `actions` grant reads both); None when
    any read fails -- an unread chain is not a settled one."""
    api = api or gh_json
    try:
        runs: list = []
        for page in range(1, 11):  # every page: a head re-run often enough hides the Tests run past 100
            chunk = api(f"repos/{repo_slug}/actions/runs?head_sha={head}&per_page=100&page={page}")["workflow_runs"]
            runs += chunk
            if len(chunk) < 100:
                break
        else:
            return None  # more than ten pages: not read whole, so not settled
        out = []
        for run_ in runs:
            if run_.get("status") == "completed":
                continue
            jobs = api(f"repos/{repo_slug}/actions/runs/{run_['id']}/jobs?per_page=100")["jobs"]
            out += [j["name"] for j in jobs if PIN_CHAIN.match(j.get("name") or "")
                    and j.get("status") != "completed"]
        return sorted(out)
    except (RuntimeError, KeyError, TypeError, ValueError):
        return None


#: posted_verdict's answers that mean "no merge verdict at the bus tip" (rc 1):
#: none is held, so the head merges as it did before the verdict rule. Any other
#: rc-1 line is a read that failed, and fails closed. Each is a substring of a
#: string merge_train.py writes, which the self-test reads in that file.
NO_VERDICT = ("no confirmed verdict on the bus", "is confirmed and not posted",
              "the newest posted verdict (comment", "the newest verdict is ",
              "stale merge verdict: ")
TRAIN = ROOT / "tools/audit/seat/merge_train.py"


def _run(argv: list[str]) -> tuple[int, str]:
    r = subprocess.run(argv, capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout + r.stderr


def merge_verdict(repo_slug: str, n: int, head: str, run=None) -> "str | None":
    """The merge verdict pull request <n> holds AT <head>, as the train reads
    it (`merge_train.py posted-verdict`, the queue's own admission read):
    `comment <id>` when it is a merge verdict naming <head>; "" when there is
    none, or it names an older head (that verdict is already lost, and the
    head merges as before); None when the read failed (fail closed)."""
    rc, out = (run or _run)([sys.executable, "-I", str(TRAIN), "posted-verdict", str(n),
                             "--repo", repo_slug])
    line = next((ln for ln in out.splitlines() if ln.strip()), "")
    f = line.split()
    if rc == 0 and len(f) == 3 and f[0] == "VERDICT":
        return f"comment {f[2]}" if f[1] == head else ""
    if rc == 1 and any(r in line for r in NO_VERDICT):
        return ""
    return None


def plan_one(repo: str, head: str, main: str, *, mergeable, same_repo: bool,
             mergeable_state: "str | None" = None,
             verdict=lambda: None, ci_state=lambda: None, pins=lambda: None) -> tuple[str, str]:
    """(status, merge tree) for one head against `main`, in a checkout of `main`.
    `verdict()`, `ci_state()`, and then `pins()` are read only when every other
    condition says merge; a caller that passes none has read none, which fails
    closed (skip-verdict-unread, skip-ci-unread, skip-pins-unread)."""
    drivers = driver_paths(repo, main)
    contains = git(repo, "merge-base", "--is-ancestor", main, head, check=False).returncode == 0
    rc0, _, c0, _ = merge_tree(repo, head, main, text_only=sorted(set(drivers.values())))
    rc1, tree, c1, err1 = (1, "", [], "") if not c0 else merge_tree(repo, head, main)
    facts = dict(mergeable=mergeable, mergeable_state=mergeable_state,
                 same_repo=same_repo, contains_main=contains,
                 text_conflicts=c0, drivers=drivers, driver_rc=rc1,
                 driver_conflicts=c1, driver_err=err1)
    status = decide(**facts)
    if status == "merge":
        v = verdict()
        status = decide(**facts, verdict=v)
        if status == "merge":
            c = ci_state()
            status = decide(**facts, verdict=v, ci_state=c)
            if status == "merge":
                status = decide(**facts, verdict=v, ci_state=c, pins=pins())
    return status, tree


def commit_merge(repo: str, tree: str, head: str, main: str) -> str:
    env = {"GIT_AUTHOR_NAME": BOT[0], "GIT_AUTHOR_EMAIL": BOT[1],
           "GIT_COMMITTER_NAME": BOT[0], "GIT_COMMITTER_EMAIL": BOT[1]}
    # The message is the subject alone: pr-contract accepts a bot commit by its
    # exact message (policy_lint.mjs AUTOFIX_BOT_COMMITS).
    return git(repo, "commit-tree", tree, "-p", head, "-p", main, "-m", SUBJECT,
               env=env).stdout.strip()


def gh_json(path: str):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"gh api {path}: {r.stderr.strip()}")
    return json.loads(r.stdout)


def mergeable_of(repo_slug: str, n: int, tries: int = 6, wait: float = 10.0, api=None):
    """GitHub computes `mergeable` lazily after a push to the base: None until it has."""
    for i in range(tries):
        pr = (api or gh_json)(f"repos/{repo_slug}/pulls/{n}")
        if pr.get("mergeable") is not None:
            return pr
        if i + 1 < tries:
            time.sleep(wait)
    return pr


def plan_pr(repo_slug: str, p: dict, main: str, repo: str = ".", api=None,
            fetch: bool = True, run=None) -> tuple[str, str, str]:
    """(status, merge tree, head) for one open pull request `p` of the list:
    its mergeable state, its head fetched, `plan_one` with the head's merge
    verdict read through `run` and its CI state and pin chain through `api`."""
    n = p["number"]
    same = (p["head"].get("repo") or {}).get("full_name") == repo_slug
    if not same:
        return "skip-fork", "", p["head"]["sha"]
    pr = mergeable_of(repo_slug, n, api=api)
    head = pr["head"]["sha"]
    if fetch:
        git(repo, "fetch", "-q", "--no-tags", "origin", f"+refs/pull/{n}/head:refs/merge-main/{n}")
    status, tree = plan_one(repo, head, main, mergeable=pr.get("mergeable"),
                            mergeable_state=pr.get("mergeable_state"), same_repo=True,
                            verdict=lambda: merge_verdict(repo_slug, n, head, run=run),
                            ci_state=lambda: head_ci_state(repo_slug, head, api=api),
                            pins=lambda: pins_running(repo_slug, head, api=api))
    return status, tree, head


def pushed_line(branch: str, sha: str, pr: int, base: str) -> str:
    """One `--pushed-file` line: the workflow's single `ci.yml` dispatch reads all four."""
    return f"{branch} {sha} {pr} {base}"


def run(repo_slug: str, main: str, *, dry_run: bool, pushed_file: str | None,
        repo: str = ".") -> int:
    pushed = []
    prs = gh_json(f"repos/{repo_slug}/pulls?state=open&per_page=100")
    print(f"MERGE-MAIN: main {main}, {len(prs)} open pull request(s)")
    for p in prs:
        n, branch = p["number"], p["head"]["ref"]
        same = (p["head"].get("repo") or {}).get("full_name") == repo_slug
        if same and (not BRANCH.match(branch) or ".." in branch):
            print(f"MERGE-MAIN: #{n} skip-branch-name")
            continue
        try:
            status, tree, head = plan_pr(repo_slug, p, main, repo)
        except (RuntimeError, KeyError) as why:
            print(f"MERGE-MAIN: #{n} skip-error {why}")
            continue
        if status != "merge":
            print(f"MERGE-MAIN: #{n} {status}")
            continue
        sha = commit_merge(repo, tree, head, main)
        if dry_run:
            print(f"MERGE-MAIN: #{n} merge (dry run, not pushed) {head[:12]} -> {sha[:12]}")
            pushed.append(pushed_line(branch, sha, n, p["base"]["ref"]))
            continue
        auth = os.environ.get("PUSH_AUTH", "")
        cfg = ["-c", f"http.https://github.com/.extraheader=AUTHORIZATION: basic {auth}"] if auth else []
        r = git(repo, *cfg, "push", "-q", "origin", f"{sha}:refs/heads/{branch}", check=False)
        if r.returncode != 0:
            print(f"MERGE-MAIN: #{n} skip-push-refused (the head moved?) {r.stderr.strip()[-200:]}")
            continue
        print(f"MERGE-MAIN: #{n} pushed {head[:12]} -> {sha}")
        pushed.append(pushed_line(branch, sha, n, p["base"]["ref"]))
    if pushed_file:
        Path(pushed_file).write_text("".join(f"{l}\n" for l in pushed))
    print(f"MERGE-MAIN: {len(pushed)} {'planned' if dry_run else 'pushed'}")
    return 0


def self_test() -> int:
    from throwaway_git import throwaway_git_init  # on sys.path: the --self-test arm
    fails, n = 0, 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal fails, n
        n += 1
        print(f"  {'ok  ' if cond else 'FAIL'} {name}" + ("" if cond else f"  [{detail}]"))
        fails += not cond

    base = dict(mergeable=False, same_repo=True, contains_main=False,
                text_conflicts=["led.json"], drivers={"led.json": "fake"},
                driver_rc=0, driver_conflicts=[], driver_err="")
    check("decide: a DIRTY head conflicting only on a driver file the driver resolves merges",
          decide(**base) == "merge")
    for name, change, want in (
            ("a clean head", {"mergeable": True}, "skip-not-dirty"),
            ("a head GitHub has not computed", {"mergeable": None}, "skip-not-dirty"),
            ("a fork", {"same_repo": False}, "skip-fork"),
            ("a head already containing main", {"contains_main": True}, "skip-contains-main"),
            ("a DIRTY head git's text merge does not conflict on", {"text_conflicts": []},
             "skip-no-text-conflict"),
            ("a conflict on a file no driver owns", {"text_conflicts": ["led.json", "a.py"]},
             "skip-other-conflict a.py"),
            ("a driver that refused", {"driver_err": "LEDGER-MERGE: refused led.json: x"},
             "skip-driver-refused led.json"),
            ("a driver that left a conflict", {"driver_rc": 1, "driver_conflicts": ["led.json"]},
             "skip-driver-refused led.json")):
        got = decide(**{**base, **change})
        check(f"decide: {name} is not pushed ({want})", got == want, got)
    # A conflict on a file no driver owns is answered by that filename alone: the
    # claim driver's refusal text is for driver-refused statuses (null control:
    # the same row with an empty driver_err gives the same string).
    claim_err = "MERGE-CLAIM: refused tests/golden/claimed_drift.txt\n  coord_a: x"
    for label, err in (("a claim-refusal driver_err", claim_err), ("an empty driver_err", "")):
        got = decide(**{**base, "text_conflicts": ["led.json", "a.py"], "driver_err": err})
        check(f"decide: a conflict on a file no driver owns, with {label}, is exactly "
              "skip-other-conflict a.py", got == "skip-other-conflict a.py", got)

    # THE PIN CHAIN (R10-TICK-TRAIN, 2026-10-15): this bot re-merged main into
    # #2282 twice while its mutation-pins shards ran (532eb85d3: shard 2 and
    # mutation-autofix cancelled at the push), and a ~2 h chain never finishes
    # while main keeps moving. A head with the chain still running is left
    # alone; the next push to main after it settles merges it.
    check("decide: a mergeable-by-driver head whose pin chain still runs is left alone",
          decide(**base, pins=["mutation-pins (2)"]) == "skip-pins-running mutation-pins (2)",
          decide(**base, pins=["mutation-pins (2)"]))
    check("decide: a pin-chain read that failed is left alone too (fail closed)",
          decide(**base, pins=None) == "skip-pins-unread", decide(**base, pins=None))
    check("decide: a settled pin chain still merges (null control)", decide(**base, pins=[]) == "merge")
    check("decide: the earlier refusals still decide first (a clean head is skip-not-dirty, pins or not)",
          decide(**{**base, "mergeable": True}, pins=["mutation-pins (1)"]) == "skip-not-dirty")

    # THE MERGE VERDICT (R11-CI-MERGEMAIN-VERDICT-SAFE; tvofi, 2026-12-12): a head
    # holding a merge verdict at that head is left untouched -- the bot's push
    # moved #4224's head off its verdict at 0954f066 -- and absorbs main at its
    # merge turn instead. `verdict` is merge_verdict's read: "" none, None unread.
    check("decide: a head holding a merge verdict at that head is left alone",
          decide(**base, verdict="comment 77") == "skip-verdict-held comment 77",
          decide(**base, verdict="comment 77"))
    check("decide: an unread verdict is left alone too (fail closed)",
          decide(**base, verdict=None) == "skip-verdict-unread", decide(**base, verdict=None))
    check("decide: a head with no merge verdict still merges, as before this change (null control)",
          decide(**base, verdict="") == "merge" and decide(**base, verdict="", pins=[]) == "merge")
    check("decide: the earlier refusals still decide first (a clean head is skip-not-dirty, verdict or not)",
          decide(**{**base, "mergeable": True}, verdict="comment 77") == "skip-not-dirty")
    # Strict DIRTY and already-green/active CI checks (owner 2026-12-22).
    check("decide: mergeable_state='dirty' still merges (null control)",
          decide(**base, mergeable_state="dirty") == "merge")
    for bad_state in ("blocked", "clean", "behind", "unstable", "unknown"):
        got = decide(**base, mergeable_state=bad_state)
        check(f"decide: mergeable_state={bad_state!r} is skip-not-dirty",
              got == "skip-not-dirty", repr(got))
    check("decide: an already-green head at the same SHA is left alone",
          decide(**base, ci_state="green") == "skip-already-green",
          repr(decide(**base, ci_state="green")))
    check("decide: a head with an active CI run is left alone",
          decide(**base, ci_state="active") == "skip-ci-active",
          repr(decide(**base, ci_state="active")))
    check("decide: an unread CI state fails closed",
          decide(**base, ci_state=None) == "skip-ci-unread",
          repr(decide(**base, ci_state=None)))
    check("decide: ci_state='none' still merges (null control)",
          decide(**base, ci_state="none") == "merge")
    check("decide: earlier refusals decide before ci_state (clean head with green CI is skip-not-dirty)",
          decide(**{**base, "mergeable": True}, ci_state="green") == "skip-not-dirty")

    def ran(rc, out):
        return lambda argv: (rc, out)
    H = "a" * 40
    for label, rc, out, want in (
            ("rc 0 naming this head", 0, f"VERDICT {H} 123\n", "comment 123"),
            ("rc 0 naming an older head (the verdict this head lost)", 0, f"VERDICT {'b' * 40} 123\n", ""),
            ("no confirmed verdict", 1, "no confirmed verdict on the bus (verdict/7)\n", ""),
            ("a blocked newest verdict", 1, f"the newest verdict is blocked: Fix review: blocked {H} x\n", ""),
            ("a confirmed, unposted tip", 1, f"verdict/7 at {H} is confirmed and not posted\n", ""),
            ("a superseded posting", 1, f"the newest posted verdict (comment 9) is not verdict/7's tip {H}\n", ""),
            ("a stale merge verdict", 1, "stale merge verdict: its nonce 1234abcd was dispatched at x\n", ""),
            ("an undecidable stale verdict", 1, "stale merge verdict undecidable: verdict/7's history could not be read\n", None),
            ("unreadable comments", 1, "its comments could not be read: HTTP 502\n", None),
            ("an unreadable bus", 1, "the verdict bus could not be read: x\n", None),
            ("a crash (rc 2, a traceback)", 2, "Traceback (most recent call last):\n", None),
            ("rc 0 with no VERDICT line", 0, "\n", None)):
        got = merge_verdict("o/r", 7, H, run=ran(rc, out))
        check(f"merge_verdict: {label} reads {want!r}", got == want, repr(got))
    got = _run([sys.executable, "-c", "import sys; print('VERDICT x 1'); print('why', file=sys.stderr); sys.exit(1)"])
    check("_run (merge_verdict's default runner) returns the rc and stdout, then stderr, as text",
          got == (1, "VERDICT x 1\nwhy\n"), repr(got))
    seen = []
    merge_verdict("o/r", 7, H, run=lambda argv: (seen.append(argv), (1, "no confirmed verdict on the bus"))[1])
    check("merge_verdict asks the train's own reader: merge_train.py posted-verdict <pr> --repo <slug>",
          seen and seen[0][-4:] == ["posted-verdict", "7", "--repo", "o/r"]
          and seen[0][-5].endswith("tools/audit/seat/merge_train.py"), repr(seen))
    # The no-verdict reasons are the train's strings: a rewording there must
    # redden here, or every no-verdict head would read unread and never merge.
    train_src = (ROOT / "tools/audit/seat/merge_train.py").read_text()
    missing = [r for r in NO_VERDICT if r not in train_src]
    check("every NO_VERDICT reason is a string merge_train.py's posted_verdict writes", not missing,
          repr(missing))

    def api(world):
        def get(path):
            world.setdefault("reads", []).append(path)
            if "/actions/runs?" in path:
                return {"workflow_runs": world["runs"]}
            rid = int(path.split("/actions/runs/")[1].split("/")[0])
            return {"jobs": world["jobs"][rid]}
        return get
    W = {"runs": [{"id": 5, "status": "in_progress"}, {"id": 6, "status": "completed"}],
         "jobs": {5: [{"name": "tests / mutation-pins (2)", "status": "in_progress"},
                      {"name": "tests / mutation-pins (1)", "status": "completed"},
                      {"name": "mutation-nightly", "status": "queued"},
                      {"name": "tests / fast (3.14)", "status": "in_progress"}],
                  6: [{"name": "tests / mutation-autofix", "status": "in_progress"}]}}
    check("pushed_line carries branch, sha, PR number and base ref, in the order the workflow reads",
          pushed_line("ci/x", "b" * 40, 12, "main") == f"ci/x {'b' * 40} 12 main",
          pushed_line("ci/x", "b" * 40, 12, "main"))
    got = pins_running("o/r", "a" * 40, api=api(W))
    check("pins_running names the pin-chain jobs of a run still in progress at the head, and no other "
          "job (a completed run's jobs are not read)",
          got == ["tests / mutation-pins (2)"] and not any("/runs/6/" in x for x in W["reads"])
          and f"head_sha={'a' * 40}" in W["reads"][0], repr(got))
    W2 = {"runs": [{"id": 5, "status": "queued"}],
          "jobs": {5: [{"name": "tests / mutation", "status": "queued"}, {"name": "tests / mutation-autofix", "status": "waiting"}]}}
    check("a queued run's mutation and mutation-autofix jobs are the chain too (the pins follow them)",
          pins_running("o/r", "a" * 40, api=api(W2)) == ["tests / mutation", "tests / mutation-autofix"])

    W3 = {"runs": [{"id": 5, "status": "in_progress"}],
          "jobs": {5: [{"name": "tests / mutation", "status": "in_progress"},
                       {"name": "tests / mutation-pin-plan", "status": "in_progress"}]}}
    check("while mutation runs (its last step sizes the pins) it holds the head, and the retired "
          "mutation-pin-plan name is no chain job (R10-CI-LAYOUT PR 1 folded it into mutation)",
          pins_running("o/r", "a" * 40, api=api(W3)) == ["tests / mutation"])
    W4 = {"runs": [{"id": 5, "status": "in_progress"}],
          "jobs": {5: [{"name": "mutation-pins (2)", "status": "in_progress"},
                       {"name": "tests / mutation-pins (1)", "status": "in_progress"}]}}
    check("the umbrella's name is the chain: `tests / mutation-pins (1)` holds the head, and the "
          "pre-P2b bare `mutation-pins (2)` (a Tests run's) is not read (P2b cuts over; null control)",
          pins_running("o/r", "a" * 40, api=api(W4)) == ["tests / mutation-pins (1)"])
    check("a malformed runs page (no list) is unread, not settled",
          pins_running("o/r", "a" * 40, api=lambda path: {"workflow_runs": None}) is None)
    # THE NAMES THE STUB CANNOT SEE: PIN_CHAIN keys on tests.yml's job ids
    # (no job-level `name:` override), so a rename there must redden here.
    import re as _re
    wf = (ROOT / ".github/workflows/tests.yml").read_text()
    ids = _re.findall(r"(?m)^  ([A-Za-z0-9_-]+):\n", wf)
    chain = {j for j in ids if PIN_CHAIN.match(f"tests / {j}")}
    def block(j):  # the job's own lines: from its id to the next top-level key
        m = _re.search(rf"(?m)^  {_re.escape(j)}:\n((?:(?:    [^\n]*)?\n)*)", wf)
        return m.group(1) if m else ""
    renamed = [j for j in chain if _re.search(r"(?m)^    name:", block(j))]
    check("PIN_CHAIN matches exactly tests.yml's three pin-chain jobs as `tests / <id>`, none renamed by a `name:`",
          chain == {"mutation", "mutation-pins", "mutation-autofix"} and not renamed,
          f"{sorted(chain)} renamed={renamed}")

    def broken(path):
        raise RuntimeError("gh api: HTTP 502")
    check("an unreadable pin chain is None, never an empty (green) list",
          pins_running("o/r", "a" * 40, api=broken) is None)
    # head_ci_state & existing_ci_heads (owner 2026-12-22).
    H1 = "a" * 40
    H2 = "b" * 40
    def ci_api(pages):
        def get(path):
            assert "/actions/workflows/ci.yml/runs?" in path, path
            pg = int(path.rsplit("page=", 1)[1])
            return {"workflow_runs": pages[pg - 1] if pg <= len(pages) else []}
        return get
    check("head_ci_state: completed success at head reads 'green'",
          head_ci_state("o/r", H1, api=ci_api([[{"head_sha": H1, "status": "completed", "conclusion": "success"}]]))
          == "green")
    for act in ("queued", "in_progress", "waiting", "pending", "requested"):
        check(f"head_ci_state: status={act!r} at head reads 'active'",
              head_ci_state("o/r", H1, api=ci_api([[{"head_sha": H1, "status": act, "conclusion": None}]]))
              == "active")
    for label, rows in (
            ("action_required (held)", [{"head_sha": H1, "status": "action_required", "conclusion": None}]),
            ("completed failure", [{"head_sha": H1, "status": "completed", "conclusion": "failure"}]),
            ("different SHA green", [{"head_sha": H2, "status": "completed", "conclusion": "success"}]),
            ("empty list", [])):
        check(f"head_ci_state: {label} reads 'none'",
              head_ci_state("o/r", H1, api=ci_api([rows])) == "none")
    check("head_ci_state: 'green' beats 'active' when both exist at head",
          head_ci_state("o/r", H1, api=ci_api([[
              {"head_sha": H1, "status": "in_progress", "conclusion": None},
              {"head_sha": H1, "status": "completed", "conclusion": "success"}]])) == "green")
    hundred_other = [{"head_sha": H2, "status": "completed", "conclusion": "failure"} for _ in range(100)]
    check("head_ci_state: pages past 100 runs to find a green run",
          head_ci_state("o/r", H1, api=ci_api([hundred_other, [{"head_sha": H1, "status": "completed", "conclusion": "success"}]]))
          == "green")
    check("head_ci_state: API error returns None (unread)",
          head_ci_state("o/r", H1, api=broken) is None)
    check("head_ci_state: malformed runs page returns None (unread)",
          head_ci_state("o/r", H1, api=lambda path: {"workflow_runs": None}) is None)
    ex_states = {"aaa": "green", "bbb": "active", "ccc": "none", "ddd": None}
    check("existing_ci_heads: records only green and active heads; leaves none and unread to dispatch",
          existing_ci_heads("o/r", ["fix/a aaa 1 main", "fix/b bbb 2 main", "fix/c ccc 3 main", "fix/d ddd 4 main"],
                            state=lambda repo, sha: ex_states[sha])
          == ["fix/a aaa", "fix/b bbb"])

    with tempfile.TemporaryDirectory() as td:
        r = os.path.join(td, "r")
        # The shared helper, not a hand-rolled init: it drops the inherited
        # local layer, and writes maintenance.auto/gc.auto into the repository's
        # own config so a git call made without this env still reads them off.
        throwaway_git_init(r, "-q", "-b", "main")
        g = lambda *a, **k: git(r, *a, **k)
        # A driver that keeps both sides' lines, sorted: a stand-in for a ledger
        # driver that resolves what the text merge cannot.
        drv = os.path.join(td, "union.sh")
        Path(drv).write_text('#!/bin/sh\nsort -u "$2" "$3" -o "$2"\n')
        os.chmod(drv, 0o700)
        g("config", "merge.fake.driver", f"{drv} %O %A %B")
        Path(r, ".gitattributes").write_text("led.json merge=fake\n")
        Path(r, "led.json").write_text("a\nz\n")
        Path(r, "code.py").write_text("x = 1\n")
        g("add", "-A"); g("commit", "-qm", "m0")
        g("checkout", "-qb", "fix")
        Path(r, "led.json").write_text("a\nb\nz\n"); Path(r, "own.py").write_text("y\n")
        g("add", "-A"); g("commit", "-qm", "fix: own")
        fix = g("rev-parse", "HEAD").stdout.strip()
        g("checkout", "-q", "main")
        Path(r, "led.json").write_text("a\nc\nz\n"); g("commit", "-qam", "m1")
        m1 = g("rev-parse", "HEAD").stdout.strip()
        none = lambda: ""
        no_ci = lambda: "none"
        status, tree = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none, ci_state=no_ci, pins=lambda: [])
        check("a ledger-only conflict the driver resolves is planned for a merge",
              status == "merge", status)
        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none, ci_state=no_ci)
        check("plan_one with no pin read passed fails CLOSED (skip-pins-unread), never as settled",
              status == "skip-pins-unread", status)
        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none, pins=lambda: [])
        check("plan_one with no ci_state read passed fails CLOSED (skip-ci-unread)",
              status == "skip-ci-unread", status)
        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, ci_state=no_ci, pins=lambda: [])
        check("plan_one with no verdict read passed fails CLOSED (skip-verdict-unread)",
              status == "skip-verdict-unread", status)

        def unasked():
            raise AssertionError("the pin chain or CI state was read for a head its verdict already keeps")
        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True,
                             verdict=lambda: "comment 5", ci_state=unasked, pins=unasked)
        check("a driver-resolvable head holding its merge verdict is left untouched, its pins and CI state unread",
              status == "skip-verdict-held comment 5", status)
        # THE PRODUCTION WIRE (review of #2297, M11): plan_pr is run()'s one
        # per-PR step; its pin read goes through the same api as its PR read.
        def bot_api(jobs, runs_pages=None, ci_runs=None, mergeable_state=None):
            def get(path):
                if path.endswith("/pulls/7"):
                    doc = {"number": 7, "mergeable": False, "head": {"sha": fix}}
                    if mergeable_state is not None:
                        doc["mergeable_state"] = mergeable_state
                    return doc
                if "/actions/workflows/ci.yml/runs?" in path:
                    return {"workflow_runs": ci_runs if ci_runs is not None else []}
                if "/actions/runs?" in path:
                    pg = int(path.rsplit("page=", 1)[1])
                    pages = runs_pages or [[{"id": 5, "status": "in_progress"}]]
                    return {"workflow_runs": pages[pg - 1] if pg <= len(pages) else []}
                return {"jobs": jobs}
            return get
        listed = {"number": 7, "head": {"sha": fix, "ref": "fix", "repo": {"full_name": "o/r"}}}
        asked = []
        no_v = lambda argv: (asked.append(argv[-3]), (1, "no confirmed verdict on the bus (verdict/7)"))[1]
        got = plan_pr("o/r", listed, m1, r, api=bot_api([{"name": "tests / mutation-pins (3)", "status": "in_progress"}]),
                      fetch=False, run=no_v)
        check("plan_pr (run()'s per-PR step) reads the head's pin chain: a running shard is skip-pins-running",
              got[0] == "skip-pins-running tests / mutation-pins (3)", repr(got[0]))
        got = plan_pr("o/r", listed, m1, r, api=bot_api([{"name": "tests / mutation-pins (3)", "status": "completed"}]),
                      fetch=False, run=no_v)
        check("... and the same head with its chain settled merges (null control)", got[0] == "merge", repr(got[0]))
        got = plan_pr("o/r", listed, m1, r, fetch=False, run=no_v,
                      api=bot_api([], ci_runs=[{"head_sha": fix, "status": "completed", "conclusion": "success"}]))
        check("plan_pr: an already-green head at the same SHA is skipped (skip-already-green)",
              got[0] == "skip-already-green", repr(got[0]))
        got = plan_pr("o/r", listed, m1, r, fetch=False, run=no_v,
                      api=bot_api([], ci_runs=[{"head_sha": fix, "status": "in_progress", "conclusion": None}]))
        check("plan_pr: a head with an active CI run is skipped (skip-ci-active)",
              got[0] == "skip-ci-active", repr(got[0]))
        got = plan_pr("o/r", listed, m1, r, fetch=False, run=no_v,
                      api=bot_api([], mergeable_state="blocked"))
        check("plan_pr: mergeable=False with mergeable_state='blocked' is skipped (skip-not-dirty)",
              got[0] == "skip-not-dirty", repr(got[0]))
        got = plan_pr("o/r", listed, m1, r, fetch=False, run=no_v,
                      api=bot_api([], mergeable_state="dirty"))
        check("plan_pr: mergeable=False with mergeable_state='dirty' still merges (null control)",
              got[0] == "merge", repr(got[0]))
        check("plan_pr asks the verdict of the listed pull request's number", asked and set(asked) == {"7"},
              repr(asked))
        got = plan_pr("o/r", listed, m1, r, fetch=False,
                      api=bot_api([{"name": "tests / mutation-pins (3)", "status": "completed"}]),
                      run=lambda argv: (0, f"VERDICT {fix} 7612009375\n"))
        check("plan_pr: the same settled head holding a merge verdict at that head is left untouched",
              got[0] == "skip-verdict-held comment 7612009375", repr(got[0]))
        got = plan_pr("o/r", listed, m1, r, fetch=False,
                      api=bot_api([{"name": "tests / mutation-pins (3)", "status": "completed"}]),
                      run=lambda argv: (0, f"VERDICT {m1} 7612009375\n"))
        check("plan_pr: a merge verdict at another head holds nothing at this one: it merges (null control)",
              got[0] == "merge", repr(got[0]))
        hundred = [{"id": 900 + i, "status": "completed"} for i in range(100)]
        got = plan_pr("o/r", listed, m1, r, fetch=False, run=no_v,
                      api=bot_api([{"name": "tests / mutation-autofix", "status": "queued"}],
                                  runs_pages=[hundred, [{"id": 5, "status": "in_progress"}]]))
        check("the runs read pages past the first 100 runs (the Tests run on page 2 still holds the head)",
              got[0] == "skip-pins-running tests / mutation-autofix", repr(got[0]))
        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True, verdict=none, ci_state=no_ci,
                             pins=lambda: ["mutation-pins (1)"])
        check("the same head with its pin chain running is not merged (plan_one asks the chain)",
              status == "skip-pins-running mutation-pins (1)", status)

        def never():
            raise AssertionError("the pin chain was read for a head that does not merge anyway")
        status, _ = plan_one(r, m1, m1, mergeable=False, same_repo=True, ci_state=never, pins=never)
        check("the chain is read only for a head every other condition would merge (no API call otherwise)",
              status == "skip-contains-main", status)
        sha = commit_merge(r, tree, fix, m1)
        parents = g("rev-list", "--parents", "-n1", sha).stdout.split()[1:]
        check("the commit is a merge of main into the head, first parent the head",
              parents == [fix, m1], repr(parents))
        check("its whole message is the subject pr-contract accepts",
              g("log", "-1", "--format=%B", sha).stdout.strip() == SUBJECT)
        check("its tree holds both sides' ledger lines and the branch's own file",
              g("show", f"{sha}:led.json").stdout == "a\nb\nc\nz\n"
              and g("show", f"{sha}:own.py").stdout == "y\n")
        check("its author is the Actions bot",
              g("log", "-1", "--format=%an", sha).stdout.strip() == BOT[0])
        # Null control: the same history with a code conflict beside it.
        g("checkout", "-q", "fix"); Path(r, "code.py").write_text("x = 2\n")
        g("commit", "-qam", "fix: code"); fix2 = g("rev-parse", "HEAD").stdout.strip()
        g("checkout", "-q", "main"); Path(r, "code.py").write_text("x = 3\n")
        g("commit", "-qam", "m2"); m2 = g("rev-parse", "HEAD").stdout.strip()
        status, _ = plan_one(r, fix2, m2, mergeable=False, same_repo=True)
        check("a code conflict beside the ledger one is left for a human (null control)",
              status == "skip-other-conflict code.py", status)
        # A driver that refuses: the text merge conflicts and so does the driver.
        Path(drv).write_text('#!/bin/sh\necho "LEDGER-MERGE: refused led.json: test" >&2\nexit 1\n')
        status, _ = plan_one(r, fix, m1, mergeable=False, same_repo=True)
        check("a ledger conflict its driver refuses is left for a human",
              status == "skip-driver-refused led.json", status)
        status, _ = plan_one(r, m1, m1, mergeable=False, same_repo=True)
        check("a head that already contains main is left alone",
              status == "skip-contains-main", status)
        # THE CLAIM DRIVER'S REFUSAL REACHES THE STATUS (P214, from #2872: the
        # bot answered the bare filename and the owner diffed both sides to
        # learn the decision). #2834's shape: both sides rewrote the same two
        # scenarios' claims, so main's own env_drift driver refuses both.
        sys.path.insert(0, str(ROOT / "tests"))
        import env_drift
        rc_ = os.path.join(td, "claims")
        throwaway_git_init(rc_, "-q", "-b", "main")
        h = lambda *a, **k: git(rc_, *a, **k)
        cf = "tests/golden/claimed_drift.txt"
        claim_driver = (f"{shlex.quote(sys.executable)} "
                        f"{shlex.quote(str(ROOT / 'tests' / 'env_drift.py'))} "
                        "--merge-claim-file %O %A %B %L %P")
        h("config", "merge.claimnotes.driver", claim_driver)
        h("config", "merge.fake.driver", f"{drv} %O %A %B")
        Path(rc_, ".gitattributes").write_text(f"{cf} merge=claimnotes\nled.json merge=fake\n")
        os.makedirs(os.path.join(rc_, "tests", "golden"))
        sides = {"base": "# claims-for: 1.0.0\n",
                 "ours": "# claims-for: 1.0.0\ncoord_a # ours a\ncoord_b # ours b\n",
                 "theirs": "# claims-for: 1.0.0\ncoord_a # main a\ncoord_b # main b\n"}

        def side(start: str, branch: str, path: str, text: str) -> str:
            h("checkout", "-q", "-b", branch, start)
            Path(rc_, path).write_text(text)
            h("commit", "-qam", branch)
            return h("rev-parse", "HEAD").stdout.strip()
        Path(rc_, cf).write_text(sides["base"]); Path(rc_, "led.json").write_text("a\nz\n")
        h("add", "-A"); h("commit", "-qm", "c0")
        c0 = h("rev-parse", "HEAD").stdout.strip()
        cfix = side(c0, "cfix", cf, sides["ours"])
        cmain = side(c0, "cmain", cf, sides["theirs"])
        want = env_drift.merge_claim_refusal(sides["base"], sides["ours"], sides["theirs"])
        status, _ = plan_one(rc_, cfix, cmain, mergeable=False, same_repo=True)
        first, _, rest = status.partition("\n")
        relayed = "\n".join(l[4:] for l in rest.splitlines())
        check("a claim conflict the driver refuses relays the driver's own message under today's line, "
              "naming each scenario both sides rewrote with both sides' lines",
              first == f"skip-driver-refused {cf}" and want in relayed
              and relayed.startswith(f"{CLAIM_REFUSED}{cf}")
              and all(f"{s}: this branch ['ours {s[-1]}']; the merge brings in ['main {s[-1]}']"
                      in relayed for s in ("coord_a", "coord_b")), status)
        # Null controls. The driver cannot be run: today's filename list, no guess.
        h("config", "merge.claimnotes.driver", "hpo-no-such-driver %O %A %B")
        status, _ = plan_one(rc_, cfix, cmain, mergeable=False, same_repo=True)
        check("a claim driver that cannot be run leaves today's filename list, byte for byte",
              status == f"skip-driver-refused {cf}", status)
        h("config", "--unset", "merge.claimnotes.driver")
        status, _ = plan_one(rc_, cfix, cmain, mergeable=False, same_repo=True)
        check("... and so does an uninstalled one (git's text merge conflicts, no driver speaks)",
              status == f"skip-driver-refused {cf}", status)
        # No claim conflict: the (still refusing) ledger driver prints today's line,
        # with the claim driver installed and silent on a file it never saw.
        h("config", "merge.claimnotes.driver", claim_driver)
        status, _ = plan_one(rc_, side(c0, "lfix", "led.json", "a\nb\nz\n"),
                             side(c0, "lmain", "led.json", "a\nc\nz\n"),
                             mergeable=False, same_repo=True)
        check("a merge with no claim conflict (a ledger driver refusing) prints exactly today's line",
              status == "skip-driver-refused led.json", status)
    # pr-contract accepts this commit by identity and exact message, held as
    # constants in policy_lint.mjs; drift between the two would turn every
    # bot merge into a red contract.
    pl = ROOT / "tools" / "policy" / "policy_lint.mjs"
    r = subprocess.run(["node", "--input-type=module", "-e",
                        f"import({json.dumps(pl.as_uri())}).then((m) => "
                        "console.log(JSON.stringify(m.AUTOFIX_BOT_COMMITS)))"],
                       capture_output=True, text=True)
    try:
        const = json.loads(r.stdout)
    except ValueError:
        const = {}
    check("pr-contract accepts this bot's identity and message as a merge",
          (const.get("name"), const.get("email")) == BOT
          and (const.get("messages", {}).get(SUBJECT) or {}).get("merge") is True,
          f"rc={r.returncode} {r.stderr.strip()[-200:]} {const}")
    for name, ok in (("fix/r9-ci-2b-pr", True), ("handoff/x.y_z", True), ("a;rm -rf", False),
                     ("$(id)", False), ("-x", False), ("a b", False)):
        check(f"branch {name!r} is {'accepted' if ok else 'skipped'}", bool(BRANCH.match(name)) == ok)
    print(f"merge_main_bot self-test: {n} checks, {fails} failed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv[1:] == ["--self-test"]:
        # Every git call in the self-test, this runner's and the production
        # wrapper's under test, works in a throwaway repository: all of them
        # take the env layer, which a per-call env= cannot give the wrapper's
        # calls that pass none (tests/throwaway_git.py's docstring).
        sys.path.insert(0, str(ROOT / "tests"))
        from throwaway_git import throwaway_git_environ
        with throwaway_git_environ():
            return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--repo", required=True)
    r.add_argument("--main", required=True)
    r.add_argument("--pushed-file")
    r.add_argument("--dry-run", action="store_true")
    ec = sub.add_parser("existing-ci")
    ec.add_argument("--repo", required=True)
    ec.add_argument("--pushed-file", required=True)
    ec.add_argument("--out", required=True)
    a = ap.parse_args(argv[1:])
    if shutil.which("gh") is None:
        print("merge_main_bot: gh is not on PATH", file=sys.stderr)
        return 1
    if a.cmd == "existing-ci":
        lines = Path(a.pushed_file).read_text().splitlines()
        present = existing_ci_heads(a.repo, lines)
        Path(a.out).write_text("".join(f"{ln}\n" for ln in present))
        print(f"MERGE-MAIN: {len(present)} of {len([l for l in lines if l.strip()])} "
              "pushed head(s) already have a green or active CI run")
        return 0
    return run(a.repo, a.main, dry_run=a.dry_run, pushed_file=a.pushed_file)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
