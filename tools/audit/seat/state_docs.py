#!/usr/bin/env python3
"""The state-doc pusher: regenerate the four handoff state docs in one call.

    python3 tools/audit/seat/state_docs.py [--repo OWNER/REPO] \
        [--roster-ref GITREF [--roster-path PATH] | --roster-file PATH] \
        [--checkout DIR] [--state-ref BR] [--pr-state FILE] \
        [--mirror DIR] [--push] [--message M] \
        [--plan PLAN_JSON [--github-snapshot FILE]]
    python3 tools/audit/seat/state_docs.py beat [the same flags] \
        [--watch-ref REF] [--interval SECONDS] [--tip-file PATH] [--once]
    python3 tools/audit/seat/state_docs.py --self-test

The loop the #1946 generators left open: run plan_table.py, merge_throughput.py
(its `flow` subcommand), resume_doc.py and handover_prompt.py in order, commit
exactly their outputs to the orphan
ref `handoff/audit-r<N>-plan` at handoff/round<N>/state/, and mirror the four
files to a local directory. Without --push it is a dry run: nothing remote
is written and it prints what it would push. N is the ROSTER's round, never a
constant here: the round `roster_lib.roster_path` picks (the newest
`dev/programme/rosters/wave-r<N>-groups.json` at --roster-ref, or
--roster-path) or the one --roster-file's name carries. A roster whose round
cannot be read is refused, so a round-10 beat cannot write round 9's state.

The write set is guarded the way record_row.py guards its rows: every path
the commit touches must be one of the four state docs, checked BEFORE any
commit exists to push. Every other path at the state ref's tip is carried
untouched -- the ref holds a round's evidence beside the state docs -- and
a tip whose content is already current is reported and left alone. The
commit is built with git plumbing over a TEMPORARY index (GIT_INDEX_FILE),
so the calling checkout's index is never touched. The push shape is
body_push.sh's: commit-tree onto the ref's tip, parentless when the ref
does not exist yet, a fast-forward afterwards -- never a force.

Stateless like the other seat tools: every input is a flag, nothing about a
session or a machine is hardcoded, stdlib only, and the four generators
are RUN, never re-implemented -- their logic lives in exactly one place.

`--plan` adds the plan page: `plan_page.py` draws that plan.json (the one
`tools/plan/replan.py` just wrote) as `PLAN.html`, published in the same
commit as `PLAN-TABLE.md` -- one ref, one durable path. A page that refuses
(a stale or violating plan, an unreadable roster) is the UNAVAILABLE page. The
ref keeps the last good PLAN.html, with its own snapshot time, when it holds
one, and carries the UNAVAILABLE page when it holds none. Either way the call
publishes the other docs and exits 1, so the caller sees the plan unread.
`--train-log` is handed on to `plan_page.py` (its flow section's skips). The
beat runs no replan, so it never passes `--plan`.

`beat` is the recurring half of tvofi's 2026-10-09 instruction that the state
docs are regenerated continuously rather than at session end. It replaces the
session-local loop an orchestrator kept in its own scratch directory, which is
decision 0013's defect shape: an instrument the programme runs, living outside
the tree where no later session can test it. A pass reads the watched ref and
the roster ref at origin; when either has moved it refreshes the roster ref (so
resume fields another seat wrote are visible), regenerates and pushes, and when
neither has it writes nothing. With no --roster-ref the roster ref is
`roster_lib.default_roster_ref`'s: the round's roster branch, else main. The tip is recorded ONLY on a
regeneration that returned 0, so a refused push is retried on the next pass
instead of silently losing that merge from the record. It takes no lock and
cancels nothing, so it is safe beside a merge train. `--once` is one pass --
a caller looping that form needs `--tip-file`, the loop's memo kept on disk;
`--interval` is the sleep between passes.

`beat --apply` runs the roster-sync step (`roster_sync.py`) at the START of
every pass, before the memo check, so an open pull request that moved no ref
is still recorded. The repository-measured half of `resume.stage` is derived
(MERGED -> done at the merge commit, OPEN -> in-progress) and written through
`roster_edit.py`'s lint gate. Without `--apply` the beat derives nothing; a
dry run per interval would print the same lines forever, so the dry-run form
is `roster_sync.py`'s own. A sync that writes moves the roster ref, and the
pass then regenerates the docs for it; a sync that refuses (an unreadable
`gh` read) is not recorded, so the next pass retries it.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import NamedTuple

SELF = "tools/audit/seat/state_docs.py"
SEAT = Path(__file__).resolve().parent
sys.path.insert(0, str(SEAT))
import roster_lib  # noqa: E402  which roster, hence which round
import ref_privacy  # noqa: E402  a ref or message never names this host (#2310)
import roster_sync  # noqa: E402  the roster-sync step `beat --apply` runs
#: The beat's default watched ref and sleep. The tip a pass reads is a full
#: ref name, so a short name that happens to be a prefix matches nothing.
WATCH_REF = "refs/heads/main"
BEAT_INTERVAL = 300.0
#: The four docs, one per generator (the flow board is merge_throughput.py's
#: `flow` subcommand, which lives beside this directory rather than in it).
#: Under a round's state dir they are the
#: WHOLE write surface: every other path at the state ref's tip -- a round's
#: evidence, the older state docs -- is carried, never touched.
DOC_NAMES = ("PLAN-TABLE.md", "FLOW-BOARD.md", "RESUME-CURRENT.md",
             "NEXT-SESSION-PROMPT.md")
#: `--plan`'s page, in the write set only on a call that draws it.
PLAN_PAGE = "PLAN.html"


class State(NamedTuple):
    ref: str
    dir: str
    write_set: tuple


def state_of(round_n: int) -> State:
    """A round's state ref, dir and write set, derived from its number."""
    d = f"handoff/round{round_n}/state"
    return State(f"handoff/audit-r{round_n}-plan", d,
                 tuple(f"{d}/{n}" for n in DOC_NAMES))


def roster_round_of(a) -> int:
    """The round of the roster this run reads: --roster-file's name, else
    roster_lib's pick at --roster-ref (or --roster-path). Refuses when there
    is none, rather than defaulting to some round."""
    try:
        if a.roster_file:
            return roster_lib.roster_round(a.roster_file)
        return roster_lib.roster_round(roster_lib.roster_path(
            a.checkout, a.roster_ref, a.roster_path))
    except roster_lib.RosterNotFound as e:
        raise Refuse(f"which round: {e}")


class Refuse(Exception):
    """A guard refusal with its reason; the caller prints it, fail-closed."""


def run(cmd, cwd=None, env=None, input_text=None) -> str:
    r = subprocess.run(cmd, cwd=cwd, env=env, input=input_text,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise Refuse(f"{' '.join(cmd)} (in {cwd or '.'}) failed: "
                     f"{(r.stderr or r.stdout).strip()[:400]}")
    return r.stdout


# ----------------------------------------------------------------- generate
def generate(repo: str, roster_args: list, checkout: str, pr_state: str,
             staging: Path, state_dir: str) -> dict:
    """Run the four generators, in order, into staging.

    Returns {repo path: text} keyed by the write-set paths. The generators
    are subprocesses with their own flags -- never copied logic. The
    next-session prompt takes no --resume: ready-next derives from the
    roster, the same hand run that wrote the live state docs (a --resume
    path would embed a scratch path in the committed doc and break the
    already-current check). A --roster-file is named in the docs by its file
    name, never by where this host keeps it.
    """
    local = {str(a): Path(a).name for flag, a in zip(roster_args, roster_args[1:])
             if flag == "--roster-file"}
    resume_flags = (["--offline", "--pr-state", pr_state]
                    if pr_state else [])
    # (script, doc name, subcommand, extra args, takes --repo). The flow board
    # is merge_throughput.py's `flow` subcommand, so its script sits one
    # directory up and its `--repo` is the checkout it reads -- never the
    # OWNER/REPO that resume_doc.py's `--repo` takes.
    plan = [
        (SEAT / "plan_table.py", "PLAN-TABLE.md", None, [], False),
        (SEAT.parent / "merge_throughput.py", "FLOW-BOARD.md", "flow", [], False),
        (SEAT / "resume_doc.py", "RESUME-CURRENT.md", None, resume_flags, True),
        (SEAT / "handover_prompt.py", "NEXT-SESSION-PROMPT.md", None, [], False),
    ]
    out: dict = {}
    for script, name, sub, extra, takes_repo in plan:
        target = staging / name
        cmd = [sys.executable, str(script)]
        if sub:
            cmd.append(sub)
        if takes_repo:
            cmd += ["--repo", repo]
        cmd += [*roster_args, "--out", str(target), *extra]
        r = subprocess.run(cmd, cwd=checkout, capture_output=True, text=True)
        if r.returncode != 0:
            raise Refuse(f"{script.name} failed rc {r.returncode}: "
                         f"{(r.stderr or r.stdout).strip()[:400]}")
        if not target.exists() or not target.read_text(encoding="utf-8").strip():
            raise Refuse(f"{script.name} produced no {name}")
        text = target.read_text(encoding="utf-8")
        for path, base in local.items():
            text = text.replace(path, base)
        out[f"{state_dir}/{name}"] = text
    return out


# ------------------------------------------------------------------ the tree
def check_write_set(staged: dict, write_set: tuple) -> None:
    """The guarded write set, record_row's shape: anything outside the four
    state docs is refused, never skipped."""
    bad = sorted(p for p in staged if p not in write_set)
    if bad:
        raise Refuse(
            f"outside the state-doc write set: {', '.join(bad)} -- the write "
            f"set is exactly {', '.join(write_set)}; every other path at the "
            "state ref is carried untouched, never written")


def write_tree(checkout: str, staged: dict, prev: str | None,
               write_set: tuple) -> str:
    """Build the state commit's tree over a TEMP index; returns the tree sha.

    `prev` is the state ref's current tip (None before the ref exists): its
    tree is read first, so every path this commit does not touch is carried
    exactly as it was. The temp index keeps the calling checkout's own index
    untouched. The guard runs before anything is staged.
    """
    check_write_set(staged, write_set)
    with tempfile.TemporaryDirectory() as t:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(t) / "index"))
        if prev:
            run(["git", "read-tree", prev], cwd=checkout, env=env)
        else:
            run(["git", "read-tree", "--empty"], cwd=checkout, env=env)
        for path in sorted(staged):
            blob = run(["git", "hash-object", "-w", "--stdin"], cwd=checkout,
                       env=env, input_text=staged[path]).strip()
            run(["git", "update-index", "--add", "--cacheinfo",
                 f"100644,{blob},{path}"], cwd=checkout, env=env)
        return run(["git", "write-tree"], cwd=checkout, env=env).strip()


def remote_tip(checkout: str, refspec: str) -> str | None:
    """The tip of `refspec` at origin, or None when the remote has no such ref.

    `refspec` is a FULL ref name -- `refs/heads/main`,
    `refs/heads/<state-ref>` -- because `ls-remote` treats a shorter one as a
    pattern. A name that is a prefix of another ref answers with the wrong tip
    and the beat would then see a move that never happened.
    """
    r = subprocess.run(["git", "-C", checkout, "ls-remote", "origin", refspec],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise Refuse(f"ls-remote origin {refspec} failed: "
                     f"{(r.stderr or r.stdout).strip()[:200]}")
    out = r.stdout.strip()
    return out.split()[0] if out else None


# THE PUSH RACE (R10-STATE-DOCS-PUSH-RACE). Generation takes ~30 s; a second
# writer (another postmerge run, a --retry) can land on the state ref inside
# that window. The push is then refused non-fast-forward. The shape is
# roster_edit.py's (R10-ROSTER-PUSH-RACE): re-read the tip, regenerate on it,
# at most PUSH_ATTEMPTS times, then refuse loudly; a refusal at an unmoved tip
# is not a race and refuses at once; never force.
PUSH_ATTEMPTS = 3


class Raced(Exception):
    """The push was refused and the state ref's tip had moved meanwhile."""


def fetched_tip(checkout: str, state_ref: str) -> str | None:
    """The state ref's tip at origin, fetched so its objects are local.

    One read: the sha is what `git fetch` landed in FETCH_HEAD, so the tip
    this run builds on is the tip it holds, and a tip the checkout lacked
    (`failed to unpack tree object`) is no longer a failure. None when the
    remote has no such ref.
    """
    if remote_tip(checkout, f"refs/heads/{state_ref}") is None:
        return None
    run(["git", "fetch", "-q", "origin", f"refs/heads/{state_ref}"],
        cwd=checkout)
    return run(["git", "rev-parse", "FETCH_HEAD"], cwd=checkout).strip()


def push_state(checkout: str, commit: str, state_ref: str,
               prev: str | None) -> None:
    """Push `commit` only onto `prev`, its parent (none: only where there is no ref), so a ref deleted since is
    not made again with all it held. Raises Raced when the push is refused
    and the tip is no longer `prev`; Refuse when it is refused at an unmoved
    tip (not a race: a hook, a permission, a network fault)."""
    r = subprocess.run(["git", "push", "-q", f"--force-with-lease=refs/heads/{state_ref}:{prev or ''}", "origin",
                        f"{commit}:refs/heads/{state_ref}"], cwd=checkout,
                       capture_output=True, text=True)
    if r.returncode == 0:
        return
    if remote_tip(checkout, f"refs/heads/{state_ref}") != prev:
        raise Raced(state_ref)
    raise Refuse(f"push to {state_ref} refused at an unmoved tip, so not a "
                 f"race: {(r.stderr or r.stdout).strip()[:300]}")


def mirror_files(staged: dict, mirror: str | None) -> None:
    if not mirror:
        return
    mdir = Path(mirror)
    mdir.mkdir(parents=True, exist_ok=True)
    for path in sorted(staged):
        (mdir / Path(path).name).write_text(staged[path], encoding="utf-8")
        print(f"mirrored {path} -> {mdir / Path(path).name}")


# -------------------------------------------------------------------- the beat
def roster_fetch_spec(checkout: str, roster_ref: str) -> list[str] | None:
    """The `git fetch` argv that refreshes a remote-tracking `roster_ref`, or
    None when it is not one.

    Derived, never assumed: the remote is one `git remote` names and the ref
    is `<remote>/<branch>` or its full `refs/remotes/<remote>/<branch>` form.
    A local ref, or a bare sha, returns None -- there is nothing to refresh
    and the caller says so rather than guessing a remote. The refspec is
    spelled out instead of letting `remote.<name>.fetch` decide, so the ref
    the generators read afterwards is exactly the one this fetched.
    """
    name = roster_ref
    if name.startswith("refs/remotes/"):
        name = name[len("refs/remotes/"):]
    for remote in run(["git", "remote"], cwd=checkout).split():
        if name.startswith(remote + "/") and len(name) > len(remote) + 1:
            branch = name[len(remote) + 1:]
            return ["fetch", "-q", remote,
                    f"+{branch}:refs/remotes/{remote}/{branch}"]
    return None


def read_tip(path: str | None) -> str | None:
    """The recorded watch tip, or None -- also with no path, the loop's
    in-memory-only case (`--tip-file` is what carries it between passes)."""
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        return None
    return p.read_text(encoding="utf-8").strip() or None


def beat_main_argv(a) -> list:
    """The `main()` arguments one regeneration runs with: the beat's own
    inputs plus `--push`, because publishing the regeneration is what the
    manual loop this replaces already did. The watch ref, the interval and
    the tip file are the LOOP's and are never passed on."""
    argv = ["--repo", a.repo, "--checkout", a.checkout, "--push"]
    if a.state_ref:
        argv += ["--state-ref", a.state_ref]
    if a.roster_file:
        argv += ["--roster-file", a.roster_file]
    else:
        if a.roster_ref:  # else main() resolves roster_lib's default
            argv += ["--roster-ref", a.roster_ref]
        if a.roster_path:
            argv += ["--roster-path", a.roster_path]
    if a.pr_state:
        argv += ["--pr-state", a.pr_state]
    if a.mirror:
        argv += ["--mirror", a.mirror]
    return argv


def sync_pass(a) -> int:
    """The roster-sync step a `--apply` beat runs each pass.

    Only the repository-measured half of the roster: merged -> done at the
    merge commit, open -> in-progress, a merged body's `Carry: <group>` items
    appended. It goes through roster_sync's own write path -- roster_edit's
    ops, dump and lint gate -- so the beat owns the cadence, never a second
    derivation. Without `--apply` the beat derives nothing: a dry run per
    interval would print the same lines forever, so the dry-run form is
    roster_sync.py's own.
    """
    argv = ["--repo", a.repo, "--checkout", a.checkout, "--apply"]
    if a.roster_file:
        argv += ["--roster-file", a.roster_file]
    else:
        if a.roster_ref:  # else roster_sync's default: main, round branch
            argv += ["--roster-ref", a.roster_ref]
        if a.roster_path:
            argv += ["--roster-path", a.roster_path]
    if a.pr_state:
        argv += ["--pr-state", a.pr_state]
    return roster_sync.main(argv)


def beat_pass(a, recorded: str | None) -> tuple[int, str | None]:
    """One pass: `(return code, the tip to record)`.

    An unchanged tip returns at once, having written nothing -- the pass
    costs one `ls-remote` and no generation at all. A moved tip refreshes
    the roster ref and regenerates through `main()`'s own guarded path.

    With `--apply` the roster-sync step runs FIRST, every pass, because a
    pull request can be opened or merged without moving a ref the pass reads:
    the memo check below would never see it. A sync that wrote moves the
    roster ref, so this pass regenerates the docs for it; a sync refusal is
    not recorded, and the next pass retries it.

    The tip is recorded on a 0 from `main()` ALONE: a refusal -- a failed
    generation or a push the remote rejected -- returns the tip that was
    already recorded. So the next pass still sees the ref as moved and
    retries, rather than losing that merge from the record.
    """
    if a.apply:
        rc = sync_pass(a)
        if rc != 0:
            print(f"beat: roster-sync returned {rc}; nothing recorded, the "
                  "next pass retries", file=sys.stderr)
            return rc, recorded
    tip = remote_tip(a.checkout, a.watch_ref)
    if tip is None:
        raise Refuse(f"origin has no {a.watch_ref}")
    # The roster ref is watched too (O17): its edits move the state docs as
    # main's merges do. With no --roster-ref it is the round's roster branch
    # (roster_lib), named from main's newest roster; the memo is both tips.
    roster_ref = None if a.roster_file else (
        a.roster_ref or roster_lib.round_ref(roster_lib.git_in(a.checkout)))
    spec = roster_fetch_spec(a.checkout, roster_ref) if roster_ref else None
    # spec[3] is fetch's `+<branch>:refs/remotes/<remote>/<branch>` refspec.
    rtip = remote_tip(a.checkout,
                      "refs/heads/" + spec[3].split(":", 1)[0].lstrip("+")) \
        if spec else None
    memo = f"{tip} {rtip}" if rtip else tip
    if memo == recorded:
        print(f"beat: {a.watch_ref} at {tip[:12]}"
              + (f" and {roster_ref} at {rtip[:12]}" if rtip else "")
              + " unchanged; nothing written")
        return 0, recorded
    if a.roster_file:
        print(f"beat: reading {a.roster_file}; nothing fetched")
    elif rtip:
        run(["git", *spec], cwd=a.checkout)
        print(f"beat: fetched {roster_ref}")
    else:
        print(f"beat: {roster_ref} is not a remote-tracking ref origin has; "
              "nothing fetched")
    rc = main(beat_main_argv(a))
    if rc != 0:
        print(f"beat: {a.watch_ref} at {tip[:12]} not recorded (rc {rc}); "
              "the next pass retries", file=sys.stderr)
        return rc, recorded
    return 0, memo


def beat(a) -> int:
    """The recurring beat: one pass per change of the watched ref, forever --
    or exactly one with `--once`.

    It takes no lock and cancels nothing, so it is safe beside a merge train.
    The only state it keeps is the tip it has recorded, in memory and, when
    `--tip-file` names one, on disk, so a `--once` caller has the loop's memo
    across invocations. A refused pass is printed and retried at the next
    interval rather than ending the beat; `--once` returns that pass's code.
    """
    if a.self_test:
        return run_self_test()
    if a.apply and a.roster_file:
        print("state_docs: REFUSED: --apply needs a branch to write; "
              "--roster-file is a read-only source", file=sys.stderr)
        return 2
    recorded = read_tip(a.tip_file)
    try:
        while True:
            try:
                rc, tip = beat_pass(a, recorded)
            except Refuse as e:
                print(f"beat: REFUSED: {e}", file=sys.stderr)
                rc, tip = 2, recorded
            if tip != recorded:
                if a.tip_file:
                    Path(a.tip_file).write_text(tip + "\n", encoding="utf-8")
                recorded = tip
            if a.once:
                return rc
            time.sleep(a.interval)
    except KeyboardInterrupt:
        print("beat: stopped")
        return 0


def run_self_test() -> int:
    """The self-test under the throwaway-git environment.

    Every entry point goes through here, so a caller that is not `main()` --
    tests/entities.py loads this module by path and runs this -- gets the same
    guard against an inherited GIT_DIR or GIT_CONFIG_PARAMETERS that the
    command line gets.
    """
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_environ
    with throwaway_git_environ():
        return self_test()


def draw_plan_page(a, staging: Path, page_path: str, prev: str | None):
    """`plan_page.py` over `--plan`: (staged {path: text}, refusal or None).

    A refusal stages the UNAVAILABLE page only where the state ref holds no
    PLAN.html; otherwise nothing is staged and the last good page is carried.
    """
    target = staging / PLAN_PAGE
    cmd = [sys.executable, str(SEAT / "plan_page.py"), "--plan", a.plan,
           "--html", str(target), "--repo", a.checkout, "--gh-repo", a.repo]
    if a.roster_path:
        cmd += ["--roster-path", a.roster_path]
    if a.github_snapshot:
        cmd += ["--github-snapshot", a.github_snapshot]
    if a.train_log:
        cmd += ["--train-log", a.train_log]
    r = subprocess.run(cmd, cwd=a.checkout, capture_output=True, text=True)
    text = target.read_text(encoding="utf-8") if target.exists() else ""
    if r.returncode == 0 and text.strip():
        return {page_path: text}, None
    if r.returncode != 1 or "PLAN UNAVAILABLE" not in text:
        raise Refuse(f"plan_page.py failed rc {r.returncode}: "
                     f"{(r.stderr or r.stdout).strip()[:400]}")
    why = (r.stderr.strip().splitlines() or ["refused"])[0]
    held = bool(prev) and subprocess.run(
        ["git", "-C", a.checkout, "cat-file", "-e", f"{prev}:{page_path}"],
        capture_output=True).returncode == 0
    print(f"state_docs: {PLAN_PAGE} UNAVAILABLE: {why}; "
          + ("the state ref keeps its last good page" if held
             else "publishing the UNAVAILABLE page"), file=sys.stderr)
    return ({} if held else {page_path: text}), why


# --------------------------------------------------------------------- main
def parser(beat_mode: bool = False) -> argparse.ArgumentParser:
    """One flag surface for both forms: `beat` adds only the loop's own
    inputs, so a flag the plain form has cannot drift out of the beat's."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--repo", default="tvofi/heatpump_optimizer")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--roster-ref", default=None,
                     help="default: the round roster branch, else origin/main "
                          "(roster_lib.default_roster_ref)")
    src.add_argument("--roster-file")
    p.add_argument("--roster-path",
                   help="the roster at --roster-ref (default: the newest "
                        "dev/programme/rosters/wave-r<N>-groups.json there)")
    p.add_argument("--checkout", default=".",
                   help="the clone the git operations and generators run in")
    p.add_argument("--state-ref", default=None,
                   help="the orphan ref the state docs are committed to "
                        "(default handoff/audit-r<N>-plan, N the roster's "
                        "round)")
    p.add_argument("--pr-state",
                   help="JSON list of open pull requests; passed to "
                        "resume_doc with --offline (no network, no gh)")
    p.add_argument("--mirror", help="directory the four files are copied to")
    p.add_argument("--push", action="store_true",
                   help="push the state ref; without it this is a dry run")
    p.add_argument("--message")
    p.add_argument("--self-test", action="store_true")
    if not beat_mode:
        p.add_argument("--plan",
                       help="plan.json to draw as PLAN.html (plan_page.py)")
        p.add_argument("--github-snapshot",
                       help="GitHub state for the plan page instead of gh")
        p.add_argument("--train-log",
                       help="the live train.log the plan page's flow section reads")
    if beat_mode:
        p.add_argument("--watch-ref", default=WATCH_REF,
                       help="the full ref name a pass reads at origin")
        p.add_argument("--interval", type=float, default=BEAT_INTERVAL,
                       help="seconds between passes (default 300)")
        p.add_argument("--tip-file",
                       help="file the recorded tip is kept in, so a --once "
                            "caller has the loop's memo across invocations")
        p.add_argument("--once", action="store_true",
                       help="one pass, then exit; the beat always pushes")
        p.add_argument("--apply", action="store_true",
                       help="run the roster-sync step each pass and write its "
                            "derived changes (roster_sync.py owns the dry run)")
    return p


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if argv[:1] == ["beat"]:
        return beat(parser(beat_mode=True).parse_args(argv[1:]))
    a = parser().parse_args(argv)
    if a.self_test:
        return run_self_test()
    if a.roster_file and a.roster_path:
        print("state_docs: REFUSED: --roster-path reads at --roster-ref; "
              "give --roster-file alone", file=sys.stderr)
        return 2
    if not a.roster_file:
        a.roster_ref = roster_lib.reader_ref(a.checkout, a.roster_ref)
    roster_args = (["--roster-file", a.roster_file] if a.roster_file
                   else ["--roster-ref", a.roster_ref]
                   + (["--roster-path", a.roster_path] if a.roster_path
                      else []))
    try:
        st8 = state_of(roster_round_of(a))
        state_ref = a.state_ref or st8.ref
        print(f"round state: {state_ref} at {st8.dir}/")
        for attempt in range(1, PUSH_ATTEMPTS + 1):
            try:
                return publish_once(a, roster_args, st8, state_ref)
            except Raced:
                if attempt == PUSH_ATTEMPTS:
                    raise Refuse(
                        f"{state_ref} moved under the push {PUSH_ATTEMPTS} "
                        "times running; nothing of this regeneration reached "
                        "origin (never forced)")
                print(f"state_docs: {state_ref} moved during generation; "
                      f"regenerating on the new tip (attempt {attempt + 1} "
                      f"of {PUSH_ATTEMPTS})")
    except Refuse as e:
        print(f"state_docs: REFUSED: {e}", file=sys.stderr)
        return 2


def publish_once(a, roster_args: list, st8: State, state_ref: str) -> int:
    """One read-generate-push pass at the tip read now; Raced if it lost."""
    write_set = st8.write_set
    prev = fetched_tip(a.checkout, state_ref)
    unread = None
    with tempfile.TemporaryDirectory() as st:
        staged = generate(a.repo, roster_args, a.checkout, a.pr_state,
                          Path(st), st8.dir)
        if a.plan:
            write_set += (f"{st8.dir}/{PLAN_PAGE}",)
            page, unread = draw_plan_page(a, Path(st), write_set[-1], prev)
            staged.update(page)
    rc = 1 if unread else 0
    for path in sorted(staged):
        print(f"generated {path}: "
              f"{len(staged[path].encode('utf-8'))} bytes")
    tree = write_tree(a.checkout, staged, prev, write_set)
    if prev:
        changed = run(["git", "diff-tree", "-r", "--name-only", prev,
                       tree], cwd=a.checkout).split()
        bad = sorted(p for p in changed if p not in write_set)
        if bad:  # unreachable while write_tree's guard holds; checked
            raise Refuse(  # again here, before any commit exists to push
                f"the commit would touch paths outside the write set: "
                f"{', '.join(bad)}")
        if not changed:
            print(f"already current: {state_ref} at {prev[:12]} carries "
                  "these bytes; nothing to commit or push")
            mirror_files(staged, a.mirror)
            return rc
    else:
        names = run(["git", "ls-tree", "-r", "--name-only", tree],
                    cwd=a.checkout).split()
        if sorted(names) != sorted(write_set):
            raise Refuse(f"the first commit on {state_ref} would carry "
                         f"{sorted(names)}, not exactly the write set")
    message = a.message or (
        "state: " + ", ".join(Path(p).name for p in sorted(staged))
        + " regenerated (state_docs.py)")
    why = ref_privacy.refusal(state_ref, (("the message", message),))
    if why:
        raise Refuse(f"{why} would publish this host (#2310); nothing committed")
    cargs = ["git", "commit-tree", tree]
    if prev:
        cargs += ["-p", prev]
    commit = run(cargs + ["-m", message], cwd=a.checkout).strip()
    if a.push:
        import content_guard  # here, so only a push reads it
        held = content_guard.pushed(a.checkout, [commit], [prev] if prev else [], strict=True)  # the ref's own tip is published already
        if held:
            raise Refuse("the content would publish this host or a credential; nothing pushed: " + "; ".join(held[:5]))
        push_state(a.checkout, commit, state_ref, prev)
        print(f"pushed {state_ref} at {commit}")
    else:
        print(f"ready: would push {state_ref} at {commit} (no --push)")
    mirror_files(staged, a.mirror)
    return rc


# ---------------------------------------------------------------- self-test
def plan_page_arms(root: Path, ok, git) -> None:
    """`--plan`: the page in the same commit as the plan table; a refused
    page keeps the last good one at the ref, or publishes the UNAVAILABLE
    page where there is none; both exit 1. A roster at a ref, because the
    plan's freshness is a blob at a ref (replan.stale_reason)."""
    sys.path.insert(0, str(SEAT.parents[1] / "plan"))
    import replan
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    seed, bare, drv = root / "pseed", root / "p.git", root / "pdrv"
    rel = f"{roster_lib.ROSTERS_DIR}/wave-r9-groups.json"
    (seed / rel).parent.mkdir(parents=True)
    groups = [{"group": "R9-P", "lane": "IN", "kind": "defect", "size": "S",
               "issues": [], "fixes": [], "after": [], "brief": "fixture P.",
               "resume": {"stage": "not-started"}}]
    (seed / rel).write_text(json.dumps({"groups": groups}), encoding="utf-8")
    throwaway_git_init(seed, "-q", "-b", "main")
    git("-C", str(seed), "add", "-A")
    git("-C", str(seed), "commit", "-q", "-m", "plan roster")
    throwaway_git_clone(seed, bare, "-q", "--bare")
    throwaway_git_clone(bare, drv, "-q")
    durations = json.loads((SEAT.parents[1] / "plan" / "durations.json")
                           .read_text(encoding="utf-8"))
    r_, ref_, blob_ = replan.load_roster(str(drv), "main")
    plan = replan.build_plan(r_, durations, dict(replan.DEFAULT_CAPS),
                             dt.datetime(2026, 1, 5), "v1.0.0", ref_, blob_,
                             round_n=roster_lib.roster_round(rel))
    planf, snapf = root / "plan.json", root / "psnap.json"
    planf.write_text(json.dumps(plan), encoding="utf-8")
    snapf.write_text(json.dumps({"issues": [], "open_prs": [], "merged_prs": []}),
                     encoding="utf-8")
    mirror, prs = root / "pmirror", root / "pprs.json"
    prs.write_text("[]", encoding="utf-8")
    train = root / "train.log"  # handed on to plan_page.py, whose flow section reads it
    train.write_text("BATCH 20261107-143937 pid=2 base=main queue=1 (#11) --overlap --skip-bad\n"
                     "SKIP #11 ci: #11 red at the head: gate\nSKIP REPORT: 1 skipped of 1\n",
                     encoding="utf-8")
    argv = ["--checkout", str(drv), "--roster-ref", "main", "--pr-state", str(prs),
            "--plan", str(planf), "--train-log", str(train),
            "--github-snapshot", str(snapf), "--mirror", str(mirror), "--push"]
    state_ref, sdir, write_set = state_of(9)
    page_path = f"{sdir}/{PLAN_PAGE}"

    def at(tip, path):
        r = subprocess.run(["git", "-C", str(bare), "show", f"{tip}:{path}"],
                           capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None

    def tip_of(ref):
        r = subprocess.run(["git", "-C", str(bare), "rev-parse", "-q", "--verify",
                            f"refs/heads/{ref}"], capture_output=True, text=True)
        return r.stdout.strip() or "no-such-ref"

    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        rc = main(argv)
    ok("plan page: the first --plan call exits 0", rc == 0, err.getvalue()[-600:])
    if rc:
        return
    tip1 = tip_of(state_ref)
    good = at(tip1, page_path) or ""
    # Keyed on the refusal page's own heading, as publish's crash guard is: a
    # drawn page may carry a flow metric's UNAVAILABLE cell (plan_page's Flow).
    ok("plan page: a fresh plan draws PLAN.html in the plan table's commit",
       rc == 0 and "Fix Plan" in good and "PLAN UNAVAILABLE" not in good
       and at(tip1, write_set[0]) is not None, (rc, good[:200]))
    ok("plan page: --train-log reaches plan_page.py: the page's train skips name its batch",
       "20261107-143937" in good, good[good.find("Flow"):good.find("Flow") + 300])
    ok("plan page: the mirror carries PLAN.html",
       (mirror / PLAN_PAGE).read_text(encoding="utf-8") == good)
    ok("plan page: without --plan the write set holds no PLAN.html (null control)",
       page_path not in write_set)
    # The roster moves under the plan: plan_page refuses it as stale.
    groups[0]["resume"]["stage"] = "in-progress"
    (drv / rel).write_text(json.dumps({"groups": groups}), encoding="utf-8")
    git("-C", str(drv), "commit", "-q", "-am", "roster moved")
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        rc = main(argv)
    tip2 = tip_of(state_ref)
    ok("plan page: a stale plan keeps the last good page at the ref, exit 1",
       rc == 1 and tip2 != tip1 and at(tip2, page_path) == good
       and "keeps its last good page" in err.getvalue(),
       (rc, tip2 == tip1, err.getvalue()[-300:]))
    with contextlib.redirect_stderr(io.StringIO()):
        rc = main(argv + ["--state-ref", "fresh-state"])
    first = at(tip_of("fresh-state"), page_path) or ""
    ok("plan page: with no page at the ref, the UNAVAILABLE page is published",
       rc == 1 and "<h1>PLAN UNAVAILABLE — " in first and "<table" not in first,
       (rc, first[:200]))
    # A crash is not a refusal: plan_page.py dies on a malformed plan.json
    # with a traceback, rc 1 and no page. That must refuse with rc 2 and
    # publish nothing, not an empty PLAN.html at exit 1.
    badf = root / "bad-plan.json"
    badf.write_text("{", encoding="utf-8")
    crash_argv = [str(badf) if x == str(planf) else x for x in argv]
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        rc = main(crash_argv + ["--state-ref", "crash-state"])
    ok("plan page: a crashing page refuses with rc 2 and publishes no PLAN.html",
       rc == 2 and tip_of("crash-state") == "no-such-ref"
       and "plan_page.py failed rc 1" in err.getvalue(),
       (rc, tip_of("crash-state"), err.getvalue()[-300:]))


def self_test() -> int:
    """Offline: tmp dirs and fixture repos, no network in any arm."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    fails: list[str] = []
    seen: list[str] = []
    # The fixtures are round 9's: the roster files below are named
    # wave-r9-groups.json, so the derived state is round 9's.
    STATE_REF, _, WRITE_SET = state_of(9)

    def ok(name: str, cond, got="") -> None:
        seen.append(name)
        if not cond:
            fails.append(f"{name} (got: {got})")

    def git(*args, cwd=None, env=None, input_text=None) -> str:
        return run(["git", *args], cwd=cwd, env=env,
                   input_text=input_text).strip()

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # the fixture roster and checkout
        seed = root / "seed"
        (seed / ".claude" / "workflows").mkdir(parents=True)
        roster = {
            "repo": "fixture/state", "session": "r9-fix", "groups": [
                {"group": "R9-A", "lane": "L1", "issues": [10], "fixes": [],
                 "after": [], "brief": "fixture group A does a thing.",
                 "resume": {"stage": "in-flight", "branch": "handoff/a",
                            "commit": "a" * 40,
                            "last_step": "fixer handed off",
                            "next_step": "review"}},
                {"group": "R9-B", "lane": "L1", "issues": [], "fixes": [],
                 "after": ["R9-A"], "brief": "fixture group B waits on A.",
                 "resume": {"stage": "not-started", "branch": "handoff/b"}},
            ]}
        roster_path = seed / ".claude" / "workflows" / "wave-r9-groups.json"
        roster_path.write_text(json.dumps(roster, indent=1) + "\n",
                               encoding="utf-8")
        throwaway_git_init(seed, "-q", "-b", "main")
        git("-C", str(seed), "add", "-A")
        git("-C", str(seed), "commit", "-q", "-m", "fixture roster")
        # a state tip with an unrelated path the tool must carry, never drop
        env = dict(os.environ,
                   GIT_INDEX_FILE=str(root / "seed-index"))
        git("read-tree", "--empty", cwd=str(seed), env=env)
        blob = git("hash-object", "-w", "--stdin", cwd=str(seed), env=env,
                   input_text="keep me\n").strip()
        git("update-index", "--add", "--cacheinfo",
            f"100644,{blob},docs/keep.md", cwd=str(seed), env=env)
        state0 = git("commit-tree", git("write-tree", cwd=str(seed), env=env),
                     "-m", "seed state", cwd=str(seed)).strip()
        bare = root / "origin.git"
        throwaway_git_clone(seed, bare, "-q", "--bare")
        git("-C", str(bare), "update-ref",
            f"refs/heads/{STATE_REF}", state0)
        drv = root / "drv"
        throwaway_git_clone(bare, drv, "-q")
        prstate = root / "prs.json"
        prstate.write_text(json.dumps(
            [{"number": 1234, "head": "fix/x", "state": "OPEN"}]),
            encoding="utf-8")
        mirror = root / "mirror"
        common = ["--checkout", str(drv), "--roster-file", str(roster_path),
                  "--pr-state", str(prstate), "--mirror", str(mirror)]

        def tip_at_origin() -> str:
            return git("-C", str(bare), "rev-parse",
                       f"refs/heads/{STATE_REF}").strip()

        # the dry run: everything but the push
        rc = main(common)
        ok("dry run rc 0", rc == 0, rc)
        ok("dry run moved nothing", tip_at_origin() == state0)
        # the push: exactly the write set changes, docs/keep.md is carried
        rc = main(common + ["--push"])
        ok("push rc 0", rc == 0, rc)
        tip = tip_at_origin()
        ok("pushed a new commit", tip != state0)
        names = git("-C", str(bare), "ls-tree", "-r", "--name-only",
                    tip).split()
        ok("write set exact, carried path kept",
           sorted(names) == sorted([*WRITE_SET, "docs/keep.md"]), names)
        show = lambda path: git("-C", str(bare), "show", f"{tip}:{path}")
        ok("plan table generated", "Swimlanes" in show(WRITE_SET[0]))
        ok("the docs name the roster file, never where this host keeps it",
           not any(str(roster_path) in show(f) for f in WRITE_SET)
           and roster_path.name in show(WRITE_SET[0]))
        ok("flow board generated", "# Flow board" in show(WRITE_SET[1])
           and "Takt 1.0" in show(WRITE_SET[1]))
        ok("resume generated", "## Roster" in show(WRITE_SET[2]))
        ok("prompt generated", "Next-session prompt" in show(WRITE_SET[3])
           and "R9-A" in show(WRITE_SET[3]))
        ok("mirror carries exactly the four files",
           sorted(p.name for p in mirror.iterdir())
           == sorted(Path(p).name for p in WRITE_SET))
        ok("parent is the previous tip",
           state0 in git("-C", str(bare), "log", "--format=%P", "-1", tip))
        plan_page_arms(root, ok, git)
        # THE GUARD: a write outside the four files refuses, in both the
        # direct check and a real write_tree call over the live tip.
        try:
            check_write_set({"dev/programme/HANDOVER.md": "x", WRITE_SET[0]: "ok"},
                            WRITE_SET)
            ok("guard refuses a path outside the write set", False)
        except Refuse:
            pass
        try:
            write_tree(str(drv), {**{p: "x" for p in WRITE_SET},
                                  "dev/programme/HANDOVER.md": "x"}, tip,
                       WRITE_SET)
            ok("write_tree refuses an outside path", False)
        except Refuse:
            pass
        ok("guard refused before the tree carried the bad path",
           "dev/programme/HANDOVER.md" not in git("-C", str(drv), "ls-tree", "-r",
                                         "--name-only", "HEAD"))
        # idempotence: a re-run over a current tip moves nothing
        rc = main(common + ["--push"])
        ok("re-run rc 0", rc == 0, rc)
        ok("re-run moved nothing", tip_at_origin() == tip)
        # a roster change regenerates and lands a new commit
        roster["groups"][0]["resume"]["stage"] = "done"
        roster_path.write_text(json.dumps(roster, indent=1) + "\n",
                               encoding="utf-8")
        # a message naming a host path refuses (#2310); the push below is its null
        rc = main(common + ["--push", "--message", "state: from /Users/" + "exampleuser/x"])
        ok("a message naming a host path refuses and pushes nothing",
           rc != 0 and tip_at_origin() == tip, rc)
        rc = main(common + ["--push"])
        ok("changed roster pushes", rc == 0 and tip_at_origin() != tip, rc)
        ok("plan table reflects the roster",
           "done" in git("-C", str(bare), "show",
                         f"{tip_at_origin()}:{WRITE_SET[0]}"))
        # What the ref publishes already is origin_scan.py's to report: it refuses no later state.
        blob = git("hash-object", "-w", "--stdin", cwd=str(bare), input_text="to alice@" + "mail.se\n").strip()
        tree = git("mktree", cwd=str(bare), input_text=git("ls-tree", tip_at_origin(), cwd=str(bare)).strip() + f"\n100644 blob {blob}\told.md\n").strip()
        old = git("commit-tree", tree, "-p", tip_at_origin(), "-m", "an earlier state", cwd=str(bare)).strip()
        git("update-ref", f"refs/heads/{STATE_REF}", old, cwd=str(bare))
        for brief, sent in (("mail alice@" + "mail.se", False), ("fixture group A, reworded", True)):
            was = roster["groups"][0]["brief"]
            roster["groups"][0]["brief"] = brief
            roster["groups"][0]["resume"]["next_step"] = brief
            roster["groups"][0]["resume"]["stage"] = "review"
            roster_path.write_text(json.dumps(roster, indent=1) + "\n", encoding="utf-8")
            rc = main(common + ["--push"])
            ok(f"over a state that holds an address, {'a clean one is sent' if sent else 'one that adds an address is refused'}",
               (rc == 0, tip_at_origin() != old) == (sent, sent), (rc, was))
        # The ref deleted between the read of its tip and the push: what it held does not go out again.
        import content_guard
        real_pushed = content_guard.pushed

        def deleting(*a, **k):
            content_guard.pushed = real_pushed
            git("update-ref", "-d", f"refs/heads/{STATE_REF}", cwd=str(bare))
            return real_pushed(*a, **k)
        ok("null: the state before holds the old file", git("log", "--format=%h", STATE_REF, "--", "old.md", cwd=str(bare)).strip() != "")
        content_guard.pushed = deleting
        roster["groups"][0]["brief"] = "fixture group A, once more"
        roster_path.write_text(json.dumps(roster, indent=1) + "\n", encoding="utf-8")
        try:
            rc = main(common + ["--push"])
        finally:
            content_guard.pushed = real_pushed
        ok("over a state ref deleted before the push, a fresh state is sent and nothing the ref held",
           rc == 0 and git("log", "--format=%h", STATE_REF, "--", "old.md", cwd=str(bare)).strip() == "", rc)

        # --- the push race (R10-STATE-DOCS-PUSH-RACE) ---------------------------
        # A rival lands on the state ref INSIDE this run's generation window (the
        # real one takes ~30 s). The hook below pushes a rival commit to origin
        # from a second clone each time generate() runs, up to `times` times.
        rival = root / "rival"
        throwaway_git_clone(bare, rival, "-q")
        rivals: list[str] = []
        serial = iter(range(1, 1000))
        real_generate = generate

        def rival_lands(times: int):
            def hooked(*args, **kw):
                if len(rivals) < times:
                    git("-C", str(rival), "fetch", "-q", "origin",
                        f"refs/heads/{STATE_REF}")
                    git("-C", str(rival), "checkout", "-q", "-B", "rival",
                        "FETCH_HEAD")
                    name = f"rival-{next(serial)}.md"
                    (rival / name).write_text(name + "\n", encoding="utf-8")
                    git("-C", str(rival), "add", name)
                    git("-C", str(rival), "commit", "-q", "-m", f"rival {name}")
                    git("-C", str(rival), "push", "-q", "origin",
                        f"HEAD:refs/heads/{STATE_REF}")
                    rivals.append(name)
                return real_generate(*args, **kw)
            return hooked

        def race_run(times: int) -> tuple[int, str]:
            """main(--push) under `times` rivals; (rc, stdout+stderr). The
            roster changes first, so the docs differ from the tip and a push
            is owed (identical bytes would end at "already current")."""
            r = json.loads(roster_path.read_text(encoding="utf-8"))
            r["groups"][1]["brief"] = f"fixture group B, race run {next(serial)}."
            roster_path.write_text(json.dumps(r, indent=1) + "\n",
                                   encoding="utf-8")
            globals()["generate"] = rival_lands(times)
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf), \
                        contextlib.redirect_stderr(buf):
                    return main(common + ["--push", "--message",
                                          f"state: race {times}"]), buf.getvalue()
            finally:
                globals()["generate"] = real_generate

        tracked = lambda: set(git("-C", str(bare), "ls-tree", "-r", "--name-only",
                                  tip_at_origin()).split())
        # null control: no rival -> rc 0, no race said.
        rivals.clear()
        pre = tip_at_origin()
        rc, out = race_run(0)
        ok("race null control: no rival, rc 0, no race said",
           rc == 0 and "moved during generation" not in out, (rc, out[-300:]))
        # one rival inside the window: rc 0, rival kept, regeneration on top.
        rivals.clear()
        rc, out = race_run(1)
        ok("race: one rival inside generation -> rc 0 after regenerating",
           rc == 0 and "moved during generation" in out, (rc, out[-400:]))
        ok("race: the rival's commit survives under the regeneration",
           rivals and rivals[0] in tracked()
           and git("-C", str(bare), "merge-base", "--is-ancestor",
                   pre, tip_at_origin()) == "", (rivals, tracked()))
        # a rival on every attempt: bounded, refused loudly, never forced.
        rivals.clear()
        before = tip_at_origin()
        rc, out = race_run(PUSH_ATTEMPTS)
        ok("race on every attempt: refused rc 2, said loudly",
           rc == 2 and "nothing of this regeneration reached origin" in out,
           (rc, out[-300:]))
        ok("race on every attempt: bounded at PUSH_ATTEMPTS rivals",
           len(rivals) == PUSH_ATTEMPTS, rivals)
        ok("race on every attempt: every rival kept, history only extended",
           set(rivals) <= tracked() and git(
               "-C", str(bare), "merge-base", "--is-ancestor", before,
               tip_at_origin()) == "", (rivals, tracked()))
        # a refusal at an UNMOVED tip is not a race: refused at once, one pass.
        hook = bare / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        try:
            rivals.clear()
            rc, out = race_run(0)
            ok("non-race refusal: rc 2 at once, named not a race",
               rc == 2 and "not a race" in out
               and "moved during generation" not in out, (rc, out[-300:]))
        finally:
            hook.unlink()

    # --- the beat (R9-RO-14) -----------------------------------------------
    # The three arms the issue names, each driven through `beat --once` with
    # the tip file the loop keeps its memo in. A moved tip regenerates and
    # pushes exactly once, an unchanged tip writes nothing at all, and a
    # refused push leaves the tip unrecorded so the next pass retries. The
    # loop is `while True` around this same pass, so a mutation of the memo
    # check or of the record-on-zero rule turns one of them red.
    import shutil
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        seed = root / "seed"
        (seed / roster_lib.ROSTERS_DIR).mkdir(parents=True)
        roster = {
            "repo": "fixture/state", "session": "r9-fix", "groups": [
                {"group": "R9-A", "lane": "L1", "issues": [10], "fixes": [],
                 "after": [], "brief": "fixture group A does a thing.",
                 "resume": {"stage": "in-flight", "branch": "handoff/a",
                            "commit": "a" * 40}}]}
        roster_path = seed / roster_lib.ROSTERS_DIR / "wave-r9-groups.json"

        def write_roster() -> None:
            roster_path.write_text(json.dumps(roster, indent=1) + "\n",
                                   encoding="utf-8")

        write_roster()
        throwaway_git_init(seed, "-q", "-b", "main")
        git("-C", str(seed), "add", "-A")
        git("-C", str(seed), "commit", "-q", "-m", "fixture roster")
        # the roster's own branch: the ref the beat re-fetches
        git("-C", str(seed), "branch", "handoff/audit-r9-fixplan")
        # a state tip carrying a path the tool must carry, never drop
        env = dict(os.environ, GIT_INDEX_FILE=str(root / "beat-index"))
        git("read-tree", "--empty", cwd=str(seed), env=env)
        blob = git("hash-object", "-w", "--stdin", cwd=str(seed), env=env,
                   input_text="keep me\n").strip()
        git("update-index", "--add", "--cacheinfo",
            f"100644,{blob},docs/keep.md", cwd=str(seed), env=env)
        state0 = git("commit-tree", git("write-tree", cwd=str(seed), env=env),
                     "-m", "seed state", cwd=str(seed)).strip()
        bare = root / "origin.git"
        throwaway_git_clone(seed, bare, "-q", "--bare")
        git("-C", str(bare), "update-ref", f"refs/heads/{STATE_REF}", state0)
        drv = root / "beat-drv"
        throwaway_git_clone(bare, drv, "-q")
        prstate = root / "beat-prs.json"
        prstate.write_text(json.dumps(
            [{"number": 7, "head": "fix/y", "state": "OPEN"}]), encoding="utf-8")
        mirror = root / "beat-mirror"
        tipfile = root / "beat-tip"
        beat_argv = ["beat", "--checkout", str(drv), "--repo", "fixture/state",
                     "--roster-ref", "origin/handoff/audit-r9-fixplan",
                     "--state-ref", STATE_REF, "--pr-state", str(prstate),
                     "--mirror", str(mirror), "--tip-file", str(tipfile),
                     "--once"]

        def on_branch(branch: str) -> None:
            git("-C", str(seed), "checkout", "-q", branch)

        def commit_main(name: str) -> None:
            on_branch("main")
            (seed / "docs").mkdir(exist_ok=True)
            (seed / "docs" / name).write_text(f"{name}\n", encoding="utf-8")
            git("-C", str(seed), "add", "-A")
            git("-C", str(seed), "commit", "-q", "-m", name)
            git("-C", str(seed), "push", "-q", str(bare),
                "main:refs/heads/main")

        def commit_roster(stage: str) -> str:
            on_branch("handoff/audit-r9-fixplan")
            roster["groups"][0]["resume"]["stage"] = stage
            write_roster()
            git("-C", str(seed), "add", "-A")
            git("-C", str(seed), "commit", "-q", "-m", f"roster: {stage}")
            git("-C", str(seed), "push", "-q", str(bare),
                "handoff/audit-r9-fixplan:refs/heads/handoff/audit-r9-fixplan")
            return git("-C", str(seed), "rev-parse", "HEAD").strip()

        def main_tip() -> str:
            return git("-C", str(bare), "rev-parse", "refs/heads/main").strip()

        def memo() -> str:
            """What the beat records: main's tip and the roster ref's (O17)."""
            return main_tip() + " " + git(
                "-C", str(bare), "rev-parse",
                "refs/heads/handoff/audit-r9-fixplan").strip()

        def state_tip() -> str:
            return git("-C", str(bare), "rev-parse",
                       f"refs/heads/{STATE_REF}").strip()

        def state_count() -> int:
            return len(git("-C", str(bare), "rev-list",
                           f"refs/heads/{STATE_REF}").split())

        # the fetch refresher, and the null controls that make its two
        # positives mean something: a local ref and a bare sha name no
        # remote, so neither fetches anything.
        fetched = ["fetch", "-q", "origin",
                   "+handoff/audit-r9-fixplan:"
                   "refs/remotes/origin/handoff/audit-r9-fixplan"]
        ok("the roster ref's fetch spec is derived from `git remote`",
           roster_fetch_spec(str(drv), "origin/handoff/audit-r9-fixplan")
           == fetched,
           roster_fetch_spec(str(drv), "origin/handoff/audit-r9-fixplan"))
        ok("and from the refs/remotes/ form of the same ref",
           roster_fetch_spec(str(drv),
                             "refs/remotes/origin/handoff/audit-r9-fixplan")
           == fetched)
        ok("null control: a local ref and a sha fetch nothing",
           roster_fetch_spec(str(drv), "main") is None
           and roster_fetch_spec(str(drv), "b" * 40) is None)

        # ARM 1 -- a moved tip regenerates and pushes exactly once, and the
        # push carries the roster edit only the RE-FETCH can deliver (drv's
        # copy of the roster ref is stale; the edit is on the remote alone).
        roster_sha = commit_roster("done")
        commit_main("main-1.md")
        ok("the driver's roster ref is stale before the pass",
           git("-C", str(drv), "rev-parse",
               "refs/remotes/origin/handoff/audit-r9-fixplan") != roster_sha)
        rc = main(beat_argv)
        ok("arm 1: a moved tip returns 0", rc == 0, rc)
        ok("arm 1: exactly one push, on the seed state tip",
           state_count() == 2, state_count())
        ok("arm 1: the pass re-fetched the roster ref",
           git("-C", str(drv), "rev-parse",
               "refs/remotes/origin/handoff/audit-r9-fixplan") == roster_sha)
        ok("arm 1: the pushed plan table carries the re-fetched roster",
           "done" in git("-C", str(bare), "show",
                         f"{state_tip()}:{WRITE_SET[0]}"))
        ok("arm 1: the carried path is still there",
           "docs/keep.md" in git("-C", str(bare), "ls-tree", "-r",
                                 "--name-only", state_tip()).split())
        ok("arm 1: the tip is recorded, main's and the roster ref's",
           tipfile.read_text(encoding="utf-8").strip() == memo(),
           tipfile.read_text(encoding="utf-8").strip())

        # ARM 2 -- an unchanged tip writes NOTHING. Neither main nor the
        # roster ref moved, and the mirror is removed, so a beat without the
        # memo check regenerates, re-mirrors and every assertion here fires.
        before = state_count()
        shutil.rmtree(mirror, ignore_errors=True)
        rc = main(beat_argv)
        ok("arm 2: an unchanged tip returns 0", rc == 0, rc)
        ok("arm 2: no push", state_count() == before, state_count())
        ok("arm 2: the tip stays what it was",
           tipfile.read_text(encoding="utf-8").strip() == memo())
        ok("arm 2: and nothing at all is written (the mirror is not made)",
           not mirror.exists())

        # ARM 2b (O17) -- the ROSTER REF moving alone regenerates: main is
        # unchanged, so a beat that watched main only (before O17) writes
        # nothing and the published plan keeps the old stage.
        roster_sha = commit_roster("in-flight")
        before = state_count()
        rc = main(beat_argv)
        ok("arm 2b: a roster-only move returns 0", rc == 0, rc)
        ok("arm 2b: exactly one push", state_count() == before + 1,
           state_count())
        ok("arm 2b: the pushed plan carries the roster's new stage",
           "in-flight" in git("-C", str(bare), "show",
                              f"{state_tip()}:{WRITE_SET[0]}"))
        ok("arm 2b: and the memo now names the roster's new tip",
           tipfile.read_text(encoding="utf-8").strip() == memo())

        # ARM 3 -- a REFUSED push leaves the tip unrecorded, so the next pass
        # (same tip, nothing else moved) retries and lands it. The refusal is
        # the remote's own pre-receive hook, which rejects everything.
        commit_main("main-2.md")
        # A roster edit too, so the regeneration differs from arm 2b's
        # published bytes and a push is really attempted.
        commit_roster("refused-then-landed")
        refused_memo = memo()
        hook = bare / "hooks" / "pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        hook.chmod(0o755)
        before = state_count()
        rc = main(beat_argv)
        ok("arm 3: the refused push returns non-zero", rc == 2, rc)
        ok("arm 3: nothing landed", state_count() == before, state_count())
        ok("arm 3: the tip was NOT recorded",
           tipfile.read_text(encoding="utf-8").strip() != refused_memo)
        hook.unlink()
        rc = main(beat_argv)
        ok("arm 3: the retry lands, with nothing but the tip file changed",
           rc == 0, rc)
        ok("arm 3: exactly one push, on the retry",
           state_count() == before + 1, state_count())
        ok("arm 3: and only now is the tip recorded",
           tipfile.read_text(encoding="utf-8").strip() == refused_memo)

        # ARM 4 -- the LOOP, not a pass: `beat` with no --once, in a child, as
        # the orchestrator runs it. Two changes, each landed by the pass that
        # saw it, is what "continuously" means; a beat that exited after one
        # pass, or that never re-read the ref, fails the second wait. The
        # deadline is generous (a pass runs four generators) and the process
        # is terminated by the test, which is how this instrument is stopped.
        def wait_tip(want: str, seconds: float = 120.0) -> bool:
            end = time.time() + seconds
            while time.time() < end:
                if (tipfile.exists()
                        and tipfile.read_text(encoding="utf-8").strip() == want):
                    return True
                time.sleep(0.1)
            return False

        commit_main("main-3.md")
        loop = subprocess.Popen(
            [sys.executable, str(SEAT / "state_docs.py"),
             *beat_argv[:-1], "--interval", "0.05"],
            cwd=str(drv), stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        try:
            ok("arm 4: the loop lands the first change it sees",
               wait_tip(memo()))
            commit_main("main-4.md")
            ok("arm 4: and beats again for the next one",
               wait_tip(memo()))
            ok("arm 4: and is still running, not one pass and out",
               loop.poll() is None)
        finally:
            loop.terminate()
            try:
                loop.wait(timeout=30)
            except subprocess.TimeoutExpired:
                loop.kill()
                loop.wait(timeout=30)

        # ARM 5 (O17) -- no --roster-ref: every generator, run standalone in
        # the driver, reads the ROUND's roster branch (handoff/audit-r9-roster
        # here, set at the fixplan tip, whose stage main never got). With that
        # ref absent each reads main's stage and says why on stderr.
        git("-C", str(bare), "update-ref", "refs/heads/handoff/audit-r9-roster",
            git("-C", str(bare), "rev-parse",
                "refs/heads/handoff/audit-r9-fixplan").strip())
        git("-C", str(drv), "fetch", "-q", "origin",
            "+handoff/audit-r9-roster:refs/remotes/origin/handoff/audit-r9-roster")
        git("-C", str(drv), "fetch", "-q", "origin",
            "+main:refs/remotes/origin/main")

        def standalone(script: str) -> tuple[str, str]:
            out = root / f"arm5-{script}.md"
            extra = (["--repo", "fixture/state", "--offline", "--pr-state", str(prstate)]
                     if script == "resume_doc.py" else [])
            r = subprocess.run([sys.executable, str(SEAT / script), "--out", str(out), *extra],
                               cwd=str(drv), capture_output=True, text=True)
            return (out.read_text(encoding="utf-8") if out.exists() else
                    f"rc {r.returncode}"), r.stderr
        gens = ("plan_table.py", "resume_doc.py", "handover_prompt.py")
        for script in gens:
            text, err = standalone(script)
            ok(f"arm 5: {script} with no --roster-ref reads the round branch",
               "refused-then-landed" in text and "roster_lib:" not in err,
               (text[:200], err[-200:]))
        git("-C", str(drv), "update-ref", "-d",
            "refs/remotes/origin/handoff/audit-r9-roster")
        for script in gens:
            text, err = standalone(script)
            ok(f"arm 5: {script} with the branch absent reads main, and says so",
               "refused-then-landed" not in text and "absent" in err,
               (text[:200], err[-200:]))

    # --- the roster-sync step (--apply) ------------------------------------
    # A beat --apply derives the factual half of resume.stage from a pull
    # request read. A merged PR makes its group done at the merge commit, an
    # open one makes it in-progress, a deferred stage is left alone. Without
    # --apply the roster branch is not written at all (the null control), and
    # a second applying pass rewrites nothing (the round-trip rule).
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        seed = root / "seed"
        (seed / roster_lib.ROSTERS_DIR).mkdir(parents=True)
        lint = seed / roster_sync.roster_edit.BRIEF_LINT_NEW
        lint.parent.mkdir(parents=True)
        lint.write_text(
            "console.log('TOTAL: 0 error(s) across 1 file(s)');\n",
            encoding="utf-8")
        roster = {"repo": "fixture/state", "session": "r9-sync", "groups": [
            {"group": "R9-MERGED", "lane": "L1", "issues": [], "fixes": [],
             "after": [], "brief": "fixture merged.",
             "resume": {"stage": "not-started", "branch": "handoff/r9-merged"}},
            {"group": "R9-OPEN", "lane": "L1", "issues": [], "fixes": [],
             "after": [], "brief": "fixture open.",
             "resume": {"stage": "queued", "branch": "handoff/r9-open"}},
            {"group": "R9-DEFER", "lane": "L1", "issues": [], "fixes": [],
             "after": [], "brief": "fixture deferred.",
             "resume": {"stage": "deferred", "branch": "handoff/r9-defer"}}]}
        (seed / roster_lib.ROSTERS_DIR / "wave-r9-groups.json").write_text(
            json.dumps(roster, indent=1) + "\n", encoding="utf-8")
        throwaway_git_init(seed, "-q", "-b", "main")
        git("-C", str(seed), "add", "-A")
        git("-C", str(seed), "commit", "-q", "-m", "fixture roster")
        # the round's roster branch: the ref the sync writes and the beat reads
        git("-C", str(seed), "branch", "handoff/audit-r9-roster")
        env = dict(os.environ, GIT_INDEX_FILE=str(root / "sync-index"))
        git("read-tree", "--empty", cwd=str(seed), env=env)
        blob = git("hash-object", "-w", "--stdin", cwd=str(seed), env=env,
                   input_text="keep me\n").strip()
        git("update-index", "--add", "--cacheinfo",
            f"100644,{blob},docs/keep.md", cwd=str(seed), env=env)
        state0 = git("commit-tree", git("write-tree", cwd=str(seed), env=env),
                     "-m", "seed state", cwd=str(seed)).strip()
        bare = root / "origin.git"
        throwaway_git_clone(seed, bare, "-q", "--bare")
        git("-C", str(bare), "update-ref", f"refs/heads/{STATE_REF}", state0)
        drv = root / "sync-drv"
        throwaway_git_clone(bare, drv, "-q")
        prstate = root / "sync-prs.json"
        prstate.write_text(json.dumps([
            {"number": 41, "state": "MERGED", "head": "handoff/r9-merged",
             "mergeCommit": {"oid": "f" * 40}, "body": "## Friction\n\n- none\n"},
            {"number": 42, "state": "OPEN", "head": "handoff/r9-open"},
            {"number": 43, "state": "MERGED", "head": "handoff/r9-defer",
             "mergeCommit": {"oid": "0" * 40}}]), encoding="utf-8")
        mirror = root / "sync-mirror"
        tipfile = root / "sync-tip"
        sync_argv = ["beat", "--checkout", str(drv), "--repo", "fixture/state",
                     "--roster-ref", "origin/handoff/audit-r9-roster",
                     "--state-ref", STATE_REF, "--pr-state", str(prstate),
                     "--mirror", str(mirror), "--tip-file", str(tipfile),
                     "--once"]
        roster_ref = "refs/heads/handoff/audit-r9-roster"
        sync_roster = f"{roster_lib.ROSTERS_DIR}/wave-r9-groups.json"

        def roster_bytes() -> str:
            return git("-C", str(bare), "show", f"{roster_ref}:{sync_roster}")

        def roster_tip() -> str:
            return git("-C", str(bare), "rev-parse", roster_ref)

        seed_bytes = roster_bytes()
        # ARM 1 -- the null control: a beat WITHOUT --apply derives nothing.
        rc = main(sync_argv)
        ok("sync arm 1: a beat without --apply returns 0", rc == 0, rc)
        ok("sync arm 1: and leaves the roster branch byte-identical",
           roster_bytes() == seed_bytes)
        # ARM 2 -- with --apply the derived stages land, through the lint gate.
        tipfile.unlink(missing_ok=True)
        rc = main(sync_argv + ["--apply"])
        ok("sync arm 2: a beat --apply returns 0", rc == 0, rc)
        synced = roster_lib.groups_of(json.loads(roster_bytes()))
        ok("sync arm 2: merged -> done at the merge commit",
           synced["R9-MERGED"]["resume"]["stage"] == "done"
           and synced["R9-MERGED"]["resume"]["commit"] == "f" * 40,
           synced["R9-MERGED"]["resume"])
        ok("sync arm 2: open -> in-progress with its number",
           synced["R9-OPEN"]["resume"]["stage"] == "in-progress"
           and synced["R9-OPEN"]["resume"].get("pr") == 42,
           synced["R9-OPEN"]["resume"])
        ok("sync arm 2: a deferred stage is left alone",
           synced["R9-DEFER"]["resume"]["stage"] == "deferred",
           synced["R9-DEFER"]["resume"])
        ok("sync arm 2: the pushed plan table carries the derived stage",
           "| R9-MERGED | L1 | 1 | done |" in git(
               "-C", str(bare), "show", f"{STATE_REF}:{WRITE_SET[0]}"))
        # ARM 3 -- the round-trip rule: the next pass derives the same set and
        # writes nothing, so the branch tip and the bytes do not move.
        tip, before = roster_tip(), roster_bytes()
        tipfile.unlink(missing_ok=True)
        rc = main(sync_argv + ["--apply"])
        ok("sync arm 3: a second --apply pass returns 0", rc == 0, rc)
        ok("sync arm 3: and moves nothing (byte-identical roster)",
           roster_tip() == tip and roster_bytes() == before)
        # ARM 4 -- a ref-lock race in the sync pass's fetch (another process
        # moved a remote-tracking ref mid-fetch) must not end the beat. One
        # race is retried inside the pass; a race outlasting the bound is a
        # refused pass (rc 2, retried at the next interval), not a traceback.
        re_ = roster_sync.roster_edit
        real_once, real_sleep = re_._fetch_once, re_.time.sleep
        race = (1, "", "error: cannot lock ref 'refs/remotes/origin/train-hold'"
                       ": is at " + "a" * 40 + " but expected " + "b" * 40 + "\n")
        calls = []

        def racing(n_races):
            def once(checkout, refs):
                calls.append(tuple(refs))
                return race if len(calls) <= n_races else real_once(checkout, refs)
            return once

        re_.time.sleep = lambda _s: None
        try:
            re_._fetch_once = racing(1)
            tipfile.unlink(missing_ok=True)
            try:
                rc = main(sync_argv + ["--apply"])
            except BaseException as e:  # noqa: BLE001 - the defect: a crash
                rc = f"raised {type(e).__name__}: {e}"
            ok("sync arm 4: the beat outlives one injected lock race", rc == 0, rc)
            ok("sync arm 4: the race was retried once, not skipped",
               len(calls) == 2, calls)
            calls.clear()
            re_._fetch_once = racing(10 ** 6)
            tipfile.unlink(missing_ok=True)
            try:
                rc = main(sync_argv + ["--apply"])
            except BaseException as e:  # noqa: BLE001 - the defect: a crash
                rc = f"raised {type(e).__name__}: {e}"
            ok("sync arm 4: a persistent race is a refused pass (rc 2), no crash",
               rc == 2, rc)
            ok("sync arm 4: and stops at the bound",
               len(calls) == re_.FETCH_ATTEMPTS, len(calls))
        finally:
            re_._fetch_once, re_.time.sleep = real_once, real_sleep

    # --- which round (R10-TICK d) ------------------------------------------
    # The state ref and dir follow the roster's round. A ref carrying round
    # 9's roster AND round 10's derives round 10; --roster-path picks the
    # other; a ref with no roster refuses before anything is generated.
    ok("round 10's state", state_of(10) == (
        "handoff/audit-r10-plan", "handoff/round10/state",
        tuple(f"handoff/round10/state/{n}" for n in DOC_NAMES)))
    with tempfile.TemporaryDirectory() as td:
        seed = Path(td) / "two"
        (seed / roster_lib.ROSTERS_DIR).mkdir(parents=True)
        throwaway_git_init(seed, "-q", "-b", "main")
        for n in (9, 10):
            (seed / roster_lib.ROSTERS_DIR / f"wave-r{n}-groups.json").write_text(
                json.dumps({"groups": []}), encoding="utf-8")
        git("-C", str(seed), "add", "-A")
        git("-C", str(seed), "commit", "-q", "-m", "two rounds")

        def round_for(*argv) -> int | str:
            try:
                return roster_round_of(parser().parse_args(
                    ["--checkout", str(seed), *argv]))
            except Refuse as e:
                return str(e)

        ok("two rosters at the ref: round 10", round_for("--roster-ref",
                                                         "main") == 10,
           round_for("--roster-ref", "main"))
        ok("--roster-path picks round 9", round_for(
            "--roster-ref", "main", "--roster-path",
            f"{roster_lib.ROSTERS_DIR}/wave-r9-groups.json") == 9)
        ok("--roster-file's name carries its round", round_for(
            "--roster-file", "/x/wave-r10-groups.json") == 10)
        git("-C", str(seed), "rm", "-q", "-r", roster_lib.ROSTERS_DIR)
        git("-C", str(seed), "commit", "-q", "-m", "none")
        got = round_for("--roster-ref", "main")
        ok("no roster refuses, naming the round question",
           isinstance(got, str) and "which round" in got, got)
        rc = main(["--checkout", str(seed), "--roster-ref", "main"])
        ok("main refuses rc 2 with no roster to take a round from", rc == 2, rc)

    if fails:
        print(f"{len(fails)} self-test check(s) failed: " + ", ".join(fails))
        return 1
    print(f"state_docs self-test: {len(seen)} checks, 0 failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
