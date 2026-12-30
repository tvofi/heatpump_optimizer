#!/usr/bin/env python3
"""The merge train: land a queue of verdicted pull requests, one at a time or as a batch.

    python3 tools/audit/seat/merge_train.py run <queue.json> [--mandate LABEL]
        [--approver-role ROLE] [--ignore-red NAME]... [--repo OWNER/REPO]
        [--state-dir DIR] [--min-runs N]
    python3 tools/audit/seat/merge_train.py batch <queue.json> [run's options]
        [--base main|batch/<name>] [--tag TAG] [--skip-bad] [--overlap]
    python3 tools/audit/seat/merge_train.py add <pr> <verdict> [--verdict-comment ID] [--front]
        [--state-dir DIR] [--repo OWNER/REPO] [--mandate ID] [--auto | -- <train.sh flags>]
    python3 tools/audit/seat/merge_train.py add <pr> --remove | --front [--state-dir DIR]
    python3 tools/audit/seat/merge_train.py wait-ci <40-hex sha> [--min-runs N]
    python3 tools/audit/seat/merge_train.py queue <out.json | -> [--repo OWNER/REPO]
    python3 tools/audit/seat/merge_train.py sweep [--mandate ID] [--state-dir DIR] [--repo OWNER/REPO]
    python3 tools/audit/seat/merge_train.py --self-test

The queue is a JSON list, merged in order -- or, for `batch`, a JSON list of such
lists: SEVERAL BATCHES, run one after another on one train, each with its own
admission, proof and merges (THE LIVE QUEUE, below). `queue` writes one
(Train.build_queue: the open pull requests whose newest verdict is merge at the
head or carries to it), and `sweep` -- THE SWEEP block, above `_self_test` --
`add`s each such head the live train does not already hold:

    [{"pr": 1869, "verdict": "<40-hex head the merge verdict names>",
      "verdict_comment": "<the verdict comment's id, quoted in a mandate approval; the comment itself must cite an absolute evidence path -- app_approve.sh's evidence gate reads the comment and refuses a verdict naming no qualifying absolute directory>",
      "branch": "<optional; read from the pull request>",
      "worktree": "<optional; the recarry makes one under the state directory, holding the pull request's BRANCH (see step 1)>",
      "issues": [<optional; the issues the body intends to close, for preflight>]}]

PER PULL REQUEST, IN ORDER; THE TRAIN STOPS AT THE FIRST REFUSAL, because every
later pull request would be graded against a `main` the refused one never joined:
  1. recarry  -- a head that does not contain `origin/main` gets main merged in by
                 `remerge_main.sh` (an automatic merge, no resolution), pushed by
                 `app_push.sh --recarry`, whose prepr skip-or-run line is logged; a conflict
                 or a push that did not land stops the train. The recarry worktree
                 is the pull request's BRANCH checked out at `origin/<branch>`
                 (-B, so an existing local branch is reset), never a detached
                 HEAD: `app_push.sh` pushes only a committed tip, and a detached
                 auto-merge sha is not the committed tip of anything (#1943);
  2. ci       -- every check run at the head completes (all pages, at least
                 --min-runs); a latest run that is not success, skipped or
                 neutral stops it, except the `--ignore-red` names (default
                 `tests / nightly-status`, which grades `main`, not the head);
                 `gate` is read per check suite, success only, and checked
                 against GitHub's own required-check evaluation (A5). A head
                 whose TIP is a GITHUB_TOKEN push (author `github-actions[bot]`)
                 is refused before any check is read: such a push's
                 `pull_request` runs are held `action_required`, so the
                 required contexts only one writes stay ABSENT at it until a
                 held run is approved, and the merge would be refused with
                 nothing saying why (R9-RC-AUTOFIX-GOVERNANCE).
                 The required follow-up is an App push -- step 1's recarry is
                 one, which is why the refusal fires only where the head
                 already contains main;
  3. carry    -- `app_approve.sh --carry <verdict> <head>` must say `CARRY: yes`:
                 the pull request's patch at the head is the verdicted one's (L6);
  4. main     -- `origin/main` is still inside the head after CI (else main moved:
                 recovered up to --main-moved-tries times, below);
  5. policy   -- no changed file (`--no-renames`, so a rename names the path it
                 left; a failing merge-base or diff stops the train) is policy, as `policy_lint.mjs --corpus-filter`
                 defines it (probed with a sentinel pair first, as preflight.sh
                 does). A POLICY HEAD LANDS ONLY UNDER A VALID MANDATE: the
                 owner's APPROVED review at exactly this head, cited by id to
                 a mandate whose window is open AT THE MERGE, both re-read by
                 `land` when it merges -- the mandate read is `budget_raise_gate.py`'s own (mandate_state,
                 decision 0013 amended 2026-10-02, tvofi's scope for policy
                 merging `all`). With no such mandate the train refuses exactly
                 as it did before one existed (tvofi, 2026-10-09, #201 comment 6083743563:
                 batch merging of policy under an exceptional mandate, falling
                 back when there is none -- after its window no code edit is
                 needed). Under a --mandate naming that mandate's comment id, in
                 force for policy merging NOW, the train posts the approval itself
                 (`policy_approve`, citing `mandate comment <id>`) when the owner
                 has none at the head and no budget file changed; `policy_gate`
                 still judges it at the merge;
  6. approve  -- `app_approve.sh` at the head. When its refusal is exactly its own
                 code-owned line for this pull request (anchored: a blocked
                 verdict's echoed reason can carry the same words), and `--mandate` was given,
                 the train approves as the account `gh` is logged in as, with a
                 body naming the mandate label, the role, the verdict comment and
                 the carried head. Without `--mandate`, or on any other refusal
                 (missing evidence included), it stops. A budget RAISE --
                 `Train.raise_hold`: budget_raise_gate's own `raises_between`
                 from the merge base, the direction CI's gate reads, never a
                 `*_budgets.json` path, so a file that only gains rows is none
                 -- is the owner's (0013): it lands only on the owner's approval
                 already at the head, judged as the gate's `decide` judges it
                 (the body's raise justification included) with its mandate
                 read at the merge, and else stops with the gate's reason;
  7. ready, preflight of the title (`REFUSE` stops), merge with
     `--match-head-commit` (retried; `main` re-checked before each attempt;
     every refusal logged in GitHub's words, a base-moved one -- or, serially,
     every attempt refused with main moved past the head -- recovered as a
     moved main; a base-branch policy refusal is diagnosed from the merge
     state, review decision and check rollup and PARKS the entry
     [BRANCH-POLICY] with that reason unless a required context is still
     pending, a missing approval first offered to --approval-carry), the
     closing-issue read-back, and `worktree_gc.sh`. The
     recarry worktrees a run made are removed before its closing line.

It prints one line per step and ends `TRAIN DONE` or `TRAIN STOPPED #<pr> <step>:
<reason>` (exit 1). A real run publishes `TRAIN HOLD refs/heads/train-hold`
before anything merges and releases it just before the closing line: CI
cannot see this process's pidfile, and nightly.yml's record beat auto-merges
record pull requests otherwise, moving main mid-train (#2291/#2295/#2299,
2026-10-15; issue #2302). Every GitHub write is the orchestrator's: run this
only from the orchestrator's machine and identity (decisions 0011, 0013).
Replaces the session-local train3.py / mergewhen.sh / waitci.sh of round 9;
the stale-base guard mergewhen.sh carried is subsumed by step 4, which refuses
any head that does not contain the `main` it merges into.

BATCH (R9-RO-12; tvofi chose B and D of the merge-batching pre-study, 2026-10-07).
Same queue file; no head is re-merged with main. In order:
  0. main     -- every required context at main's tip completed green, or
                 nothing is admitted (a proof on a red main blames its entries);
  1. admit    -- each head's own files (three-dot from main) are classed by
                 merge_fastpath.py's `file_class`: a workflow, claim, grader or
                 any `*_budgets.json` change goes SERIAL (a routing by path, not
                 a raise reading: serially, step 6's `raise_hold` decides
                 whether the change is a raise), and so does a head
                 whose tip is a GITHUB_TOKEN push (`bot-head`): its
                 `pull_request` runs are held, so no proof can carry it, and its serial recarry -- once the batch's own merges
                 moved main -- is the App push that cures it (refused there as
                 before when main never moved). The
                 rest must be green at their head (all check runs, less
                 --ignore-red), carry their verdict, carry their row and pass
                 step 5's policy decision -- else it stops; `land` re-reads
                 that decision at the merge, so admission is only the early
                 refusal, not the verdict;
  2. build    -- P_i = the merge of P_(i-1) and head i that GitHub will make
                 (git's text merge in place of every merge driver the clone
                 configures, which GitHub never runs: `text_merge`), P_0 = origin/main; a head that does not merge
                 cleanly goes serial, which covers every pairwise conflict;
  3. prove    -- B: two or more entries push P_n to batch/<tag>-<n> as the App
                 (`app_push.sh --branch-only`), dispatch DISPATCH on it, and wait
                 for every required context of `main-protect-checks` less
                 PR_ONLY. Red drops the one entry whose files are in the closure
                 of every script the red jobs name and proves the rest again;
                 unattributed, every all-but-one set is proved side by side and
                 the green one dropping the latest entry merges; none green
                 stops, nothing merged. D: a batch of one is not proved;
  4. merge    -- each entry as `run` approves and merges it, only while main's
                 tree equals P_(i-1)'s (the first only while main's tip is still
                 green, re-read), and main's tree must equal P_i's after. A
                 FOREIGN merge before an entry's merge (the batch's own leave
                 the tree equal to the proof's) rebuilds and re-proves what is
                 left on the new main, up to --main-moved-tries times;
  5. serial   -- routed and dropped entries go through `run`'s steps, in queue
                 order; after a D merge, only once main's run on it is green.
The spent batch/ branches are deleted when the batch completes; a delete the
remote refuses is logged as NOT deleted, never as done. Residuals: GitHub's
merge takes no expected base, so a merge landing between the guard and ours is
caught only by step 4's after-check; and a proved pair's second merge lands
before main's push run on the first finishes, so a red that run would show
does not hold the second back -- accepted, because the proof graded the tree
both merges make, and main's run on the last merge grades it again.
A single merge thus rests on main's FULL push run, red there reverted first
(orchestrator.md section 11). `--base batch/<name>` REHEARSES on a throwaway
base: steps 1's carry, row and policy reads, 4's approval and 5 are skipped.

`--skip-bad` (batch only) answers a train stopped by ONE bad entry -- the
orchestrator re-fired the whole queue for it three times in a day. A Stop an
entry raises in its own admission, recarry, carry, CI wait or merge logs
`SKIP #<pr> <phase>: <reason>` (the reason echoed exactly as the stop would
have printed it) and the train continues with the next entry; the run closes
with `<state-dir>/skipped.json` ([{pr, phase, reason}...]) and a
`SKIP REPORT: N skipped of M` line, and the exit code is 1 -- the queue ran
to its end, but a caller that treats rc 0 as "nothing to look at" must be
told some entries were left behind. An entry skipped and then re-added and
merged by the same train is cured (`CURED #<pr>` line): it leaves
skipped.json, the report's count and the exit code. Two Stops are never skippable: a red
MAIN (the step-0 gate and the merge guard's re-read stay global -- a proof
on a red main blames its entries), and a Stop arriving AFTER the merge API
call, which is fatal for its entry alone: logged `SKIP #<pr> post-merge`,
the entry is never retried (the merge may already have landed), and the next
entry's guard still refuses to merge onto a tree nobody read. Without the
flag every Stop stops the train, exactly as before.

`--overlap` (batch only) is the owner's P7 decision: do not wait on main's CI
before a merge. Two measured facts shape it. Main's post-merge required run
blocks the next entry through `main_green` -- under the flag that gate is
LOG-ONLY (the batch's own green proofs and each head's own required contexts
remain the gates). And after a recarry the RULESET still blocks `gh pr merge`
until the pull request's OWN required contexts conclude at the recarry head
(~40 min; no flag can bypass a ruleset) -- so the win is overlap, not
skipping: under the flag every SERIAL entry is re-carried UP FRONT, at batch
start, pushing each branch so all their pull_request runs fire concurrently;
entries then land one at a time in queue order, each when its own contexts
conclude. Queue order holds absolutely: an earlier entry still pending is
never jumped by a later eligible one. An entry recarried up front guards its
merge on the base it was recarried onto remaining main's ancestor -- main may
advance only by this batch's own merges, and anything else stops the train.
AND a car whose base the batch's own merges moved is GRADED before it lands
(`grade_merge`): that merge makes a tree no CI has read, so policy_lint -- and
structure.py where the gate's own closure selects it -- runs over that tree,
and a red is held and recarried, never merged (#2586; R10-TRAIN-OVERLAP-GRADE).
Without the flag the serial path is byte-for-byte today's: recarry one, wait,
merge, next.

`--approval-carry` (run and batch) answers a cost measured three times on
2026-10-12: a recarry moves a head from h0 to h, the owner's APPROVED review no
longer names the live head, and a budget-raise entry then hard-stops for an
approval the owner already gave -- which the orchestrator then re-posts by
hand. Under the flag, when THIS invocation's recarry moved the head from h0 to
h, the `git diff --name-only h0..h` delta names no branch-own file (a clean
merge of main's commits only -- a conflict resolution is branch-own by
definition and never qualifies), and the pull request's latest owner APPROVED
review sits at h0 with a body citing exactly one mandate comment, the train
re-posts that approval at h: the prior body plus one line -- "Carried by the
train's clean recarry from h0 (delta: main's commits only); prior owner review
<id>; mandate re-read in force at merge: <label>." The mandate is RE-READ at
the merge moment by budget_raise_gate's own mandate_state through the train's
existing read, never cached from admission. Each of these leaves the entry
exactly where today's train left it, stop included: the flag off, the mandate
not in force, a branch-own file in the delta, no qualifying prior review, or a
re-post that fails its byte-identical read-back. The approval may name any head
this invocation's recarries moved through (a main-moved recovery recarries
again). And an owner approval ALREADY at the live head is the owner's, with
nothing re-posted, flag or not -- GitHub re-anchors an approval's commit_id
across a clean base merge, which is why #2209's carry found no approval at h0
(its review named 8a8e66e7 in the body; the API reports the recarried 8876da3b).

THE LIVE QUEUE (R10-TRAIN-UPGRADE; tvofi, 2026-10-24). `batch` runs its batches
in order and, between two, drains `<state-dir>/queue-add.jsonl` -- what `add`
appended while a batch ran -- into one more batch; a batch in proof is never
changed. `add` (train.sh add) takes the state dir's flock, is a no-op for a pull
request the live train or the spool already holds (ALREADY: `already_held`,
the one rule the drain applies too, over `queue.seen.json`), runs
`Train.admit_add` (ADD REFUSED #<pr> <rule>: <why>), then spools the entry for
the live train or, with none, starts one over it. `add --front` puts the entry
first in the next batch (a spooled one is moved there) and `add --remove` drops
a spooled one, each under the same flock with every other spool line kept
byte-identical, printing the spool order read back (P112: never a hand edit of
queue-add.jsonl). A batch that stops ends the
train (NOT RUN lines); spooled entries stay for the next. One train per state
dir: `queue.open` names it, and a second is refused. Step 5's approval is
posted by the train itself (`policy_approve`) under a --mandate id in force for
policy merging, so a policy head batches like any other; a budget raise still
goes serial and stays the owner's.
Who adds (R10-FLOW-AUTOTRAIN): bus.sh, the moment it posts a merge verdict
(`add --auto`, with HPO_BUS_TRAIN_STATE set), and `sweep`, the slow backstop
for a head that event missed (THE SWEEP).

THE 2026-10-15 OPTIONS (R10-TICK-TRAIN, tvofi: "handle main moved and collect and
merge bot PRs automatically"; run and batch):
  --main-moved-tries N (default 3; 0 is the old stop) -- a foreign merge that
      moves main under a settled head is recovered: serially by a recarry onto
      the new main and a fresh CI wait (carry, approval, policy gate and
      --match-head-commit all re-read at the new head); in a batch by
      re-proving the remaining entries on the new main. Past N it stops as
      before, naming the spent bound. A post-merge skip disables the batch
      recovery: that tree is the batch's own unexplained one.
  --bot-prs -- the open record/autofix pull request merges in the train's own
      sequence (before the batch's base is read, before each recarry), behind
      record_row.py's identical `--automerge-check --require-green` guard at
      its head and --match-head-commit; a refusal or a pending check never
      merges it and never stops the train; GitHub's refusal is named in the
      BOT line. A refused merge attempt (not base-moved) sweeps once more, and
      a record PR merged there recarries the entry by the recovery above. A
      critical-path entry (roster_lib; unread = none) skips the sweep before
      its recarry, or before a batch holding it reads its base, and the sweep
      runs after its merge(s). Its CI beat still merges one the train has not
      taken; the recovery above answers that move.
  --pre-flight -- queue_pre_flight.py's reads first; a PARK or FAIL entry is
      left out (`PARK #<pr>` line, skipped.json, rc 1) instead of stopping the
      train at its turn.
  --free-holders -- a recarry branch checked out in another worktree that is
      clean (no untracked file) with HEAD at origin/<branch> or an ancestor of
      it (no commit origin lacks) is detached
      (`git -C <holder> switch <branch>` restores it); anything else is the
      HOLDER stop, its reason appended.
"""

from __future__ import annotations

import os
import sys

if __name__ == "__main__" and sys.argv[1:2] == ["classify"] and os.environ.get("HPO_CLASSIFY"):
    # THE classify hook (R11-INSTR-head-readiness, design section 2 A): every caller
    # (bus.sh, cloud_relay.sh, merge_pr.sh, ci-watch.sh, review_packet.py) runs this
    # file, so one variable replaces the command for all of them, a caller's own
    # environment never the one that misses it. Read before the imports below, so a
    # stubbed call costs an interpreter start and not this module's load.
    import shlex
    _hook = shlex.split(os.environ["HPO_CLASSIFY"])
    _env = {k: v for k, v in os.environ.items() if k != "HPO_CLASSIFY"}
    os.execvpe(_hook[0], [*_hook, *sys.argv[1:]], _env)

import argparse
import ast
import contextlib
import datetime
import fcntl
import base64
import fnmatch
import functools
import io
import json
import re
import signal
import subprocess
import tempfile
import time
from pathlib import Path

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import gh_read  # noqa: E402  the bounded retry of GitHub reads (R10-FLY-GH-READ-RETRY)

ROOT = Path(__file__).resolve().parents[3]
HEX = frozenset("0123456789abcdef")

# A stopped train ends the tool it is running (R10-PUSHER-REAP). A TERM or HUP
# unwinds like Ctrl-C (stop_on_signal), so Train._run TERMs the tool -- whose own
# EXIT trap (pr_args.sh) reaps the tool's tree -- and waits for it. An untrapped
# TERM ended the train with remerge_main.sh's app_push and its prepr still
# running; subprocess.run's own handler SIGKILLs, which runs no trap.
TOOL_STOP_SECONDS = 10  # the tool's reap grants its tree 2 s (pr_args.sh's PR_REAP_TENTHS)


def stop_on_signal() -> None:
    """TERM and HUP raise SystemExit(128 + signal), so a stop unwinds through
    Train._run's handler and the train's own `finally` blocks."""
    def unwind(signum, _frame):
        raise SystemExit(128 + signum)
    for sig in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, unwind)

@contextlib.contextmanager
def stop_ignored():
    """The closing lines (worktree release, then the hold DELETE) are not cut short
    by a stop and do not swallow one. A TERM or HUP in the block is recorded, not
    raised, so the DELETE follows the release; the handlers stop_on_signal
    installed are restored after.

    Entered with a stop already unwinding (a SystemExit in flight), a further
    signal is dropped: the stop is being delivered. Entered otherwise -- the close
    of a batch that completed, the train going on to the next -- the first signal
    is delivered when the block ends, through the restored handler, so the stop
    reaches the loop that would have merged the next batch. Ignoring it (SIG_IGN)
    discarded it."""
    stopping = isinstance(sys.exc_info()[1], SystemExit)
    pending: list[int] = []

    def defer(signum, _frame):
        pending.append(signum)
    handler = defer  # mut:stopign
    saved = {sig: signal.signal(sig, handler)
             for sig in (signal.SIGTERM, signal.SIGHUP)}
    try:
        yield
    finally:
        for sig, old in saved.items():
            signal.signal(sig, old)
        if pending and not stopping:
            old = saved[pending[0]]
            old(pending[0], None) if callable(old) else os.kill(os.getpid(), pending[0])  # mut:deferdeliver


# EVERY SCRIPT THE TRAIN RUNS, AND WHERE THE ROW IT REQUIRES LIVES (#1990's RCA,
# dev/audit/rca/R9-RCA-1990.md). R9-RO-6 moved app_approve.sh and preflight.sh to
# tools/pr/ and R9-RO-5 lifted the delivery rows under dev/programme/; the train
# kept the old strings, so every run stopped at the carry, and its self-test --
# whose stub answers any argv containing a script's basename -- stayed 43/43
# green. A script resolves to the first candidate in the tree, the old path
# first, the convention the move set for the scripts it moved; the self-test
# refuses a name none of whose candidates exists, and a bare script path in a
# `self.run` argv that bypasses this table.
TOOLS = {
    "app_approve": ("tools/audit/app_approve.sh", "tools/pr/app_approve.sh"),
    "app_push": ("tools/audit/app_push.sh", "tools/pr/app_push.sh"),
    "preflight": ("tools/audit/preflight.sh", "tools/pr/preflight.sh"),
    "remerge_main": ("tools/audit/seat/remerge_main.sh",),
    "worktree_gc": ("tools/audit/worktree_gc.sh",),
    "postmerge": ("tools/audit/seat/postmerge.py",),
    "review_carry": ("tools/audit/seat/review_carry.py",),
}
ROW_DIR = "dev/programme/delivery"


def tool(name: str) -> str:
    for c in TOOLS[name]:
        if (ROOT / c).is_file():
            return c
    return TOOLS[name][-1]


def is_sha(s: str) -> bool:
    return len(s) == 40 and set(s) <= HEX
GREEN = ("success", "skipped", "neutral")
# THE STATE CLASSIFIER (R10-FLOW-MAIN-GATE, Lean flow study K15): the one
# owner of "is this head red" for the train, merge_pr.sh and the orchestrator
# tick (its MAIN and PRS sections import these; no third rule). At main
# e7c66485 on 2026-10-21, checks in flight plus owed record reds made the
# --overlap gate log "main is not green ... revert it first".
#: Contexts that grade the record beat or the nightly lane, never a merge: a
#: ruleset that listed one would still not make a head red.
NOT_GATING = ("record", "record-autofix", "nightly-status", "delivery-status")
#: A check-run's workflow run, read from its details_url (K15 (b)).
RUN_URL = re.compile(r"/actions/runs/(\d+)(?:/|$)")
# THE UMBRELLA'S ONE REQUIRED CHECK (R10-CI-LAYOUT P2b; DESIGN-P2 9, plan
# addendum A5). Every `CI` run is a check suite of its own, so one head carries
# one `gate` per run: an older red (R-9's defer red) beside a newer green.
# GitHub's ruleset refuses a merge while ANY suite at the head carries a
# non-success required run (#2009, budget_raise_gate.stale_run; M-2 was decided
# on that reading, plan/ci-layout EXECUTION.md 5), so GATE is read per suite
# and its worst suite stands for it, never the newest alone. Only `success` is
# a green gate: a skipped or neutral one judged nothing, and RATE-LIMITED is
# gate.py's exit 3, a failure, never a pass (A1 item 4).
GATE = "gate"
GATE_GREEN = ("success",)
#: The names gate.py can owe (`gate_required`), read from the fixture, never restated.
REQUIRED_CONTEXTS = ROOT / "tools/policy/fixtures/required-contexts.json"


def latest_runs(runs) -> dict:
    """The check runs keyed by name, the latest started winning -- except
    GATE: the latest run of each check suite is kept and the worst stands
    (pending before red before green), so an older suite's red is never
    hidden behind a newer green (A5)."""
    out = {c["name"]: c for c in sorted(runs, key=lambda c: c.get("started_at") or "")}
    suites = gate_suites(runs)
    if suites:
        out[GATE] = min(suites, key=lambda c: ("pending", "red", "green").index(run_state(c)))
    return out


def gate_suites(runs) -> "list[dict]":
    """The latest GATE run of each check suite (A5: one CI run, one suite, one gate)."""
    runs = sorted(runs, key=lambda c: c.get("started_at") or "")
    return list({(c.get("check_suite") or {}).get("id") or ("run", c.get("id")): c
                 for c in runs if c["name"] == GATE}.values())


def run_state(cr: dict) -> str:
    """'pending' while not completed (wait, never red); else 'green' for a
    GREEN conclusion (GATE_GREEN for GATE) and 'red' for any other, one
    GitHub adds later included."""
    if cr.get("status") != "completed":
        return "pending"
    return "green" if (cr.get("conclusion") or "") in (GATE_GREEN if cr.get("name") == GATE else GREEN) else "red"


def gating_names(required):
    """The names whose red is a REQUIRED red: the ruleset's, plus -- once the
    ruleset requires GATE -- every name gate.py can owe (the fixture's
    `gate_required`), so a unit's red is never classed non-required (DESIGN-P2
    9, item 11). It names reds; what decides a merge stays `required`."""
    if required is None or GATE not in required:
        return required
    owed = json.loads(REQUIRED_CONTEXTS.read_text())["gate_required"]
    return sorted(set(required) | set(owed))


def judged(required) -> "list[str]":
    """<required> less NOT_GATING: the names whose red the train counts. Over
    `gating_names` of the live ruleset it is THE required set a red is judged
    against -- `classify` here, and every `## Red checks` obligation through
    `owed-reds` (owner ruling tvofi 2026-11-07: a red outside it owes no answer)."""
    return [n for n in required if n not in NOT_GATING]


def owed_reds(train) -> "tuple[int, str]":
    """`owed-reds`: (rc, output). The names whose red a pull-request body owes
    an answer, one per line, from the ruleset a PR head is judged against; an
    unreadable ruleset is rc 2 and a REFUSE line, which policy_lint reads as no
    set (every red owed, as before the ruling)."""
    try:
        req = train.required(pr_head=True)
    except Stop as s:
        return 2, f"REFUSE {s.step}: {s.why}"
    return 0, "\n".join(judged(gating_names(req)))


ROLLUP_Q = ("query($o:String!,$n:String!,$pr:Int!,$after:String){repository(owner:$o,name:$n){pullRequest(number:$pr){"
            "commits(last:1){nodes{commit{oid statusCheckRollup{contexts(first:100,after:$after){pageInfo{hasNextPage endCursor} "
            "nodes{__typename ... on CheckRun{name status conclusion isRequired(pullRequestNumber:$pr)} "
            "... on StatusContext{context state isRequired(pullRequestNumber:$pr)}}}}}}}}}}")
PLATFORM_PASS = ("SUCCESS", "NEUTRAL", "SKIPPED")


def platform_gate(payload, head: str) -> "tuple[str, str]":
    """GitHub's own required-check evaluation at <head> (A5 item 3), from the
    statusCheckRollup ROLLUP_Q answers: ('green' | 'red' | 'wait' | 'unread',
    why). Green only when the contexts GitHub marks required are GATE's
    check runs alone, every one completed and passing by GitHub's rule."""
    try:
        commit = payload["data"]["repository"]["pullRequest"]["commits"]["nodes"][0]["commit"]
        ctx = commit["statusCheckRollup"]["contexts"]
        nodes, more = ctx["nodes"], ctx["pageInfo"]["hasNextPage"]
    except (KeyError, IndexError, TypeError):
        return "unread", "the answer carries no statusCheckRollup"
    if commit.get("oid") != head:
        return "unread", f"the rollup is at {str(commit.get('oid'))[:8]}, not {head[:8]}"
    if more:
        return "unread", "more than 100 contexts: not read whole"
    req = [n for n in nodes if n.get("isRequired")]
    gates = [n for n in req if n.get("__typename") == "CheckRun" and n.get("name") == GATE]
    other = sorted({n.get("name") or n.get("context") or "?" for n in req} - {GATE}
                   | {n.get("context") for n in req if n.get("__typename") != "CheckRun"})
    if not gates or other:
        return "red", (f"GitHub also requires {', '.join(other)}" if other
                       else "GitHub marks no `gate` check run required at this head")
    if any(n.get("status") != "COMPLETED" for n in gates):
        return "wait", f"a required gate run of {len(gates)} is not completed"
    bad = [n.get("conclusion") for n in gates if n.get("conclusion") not in PLATFORM_PASS]
    if bad:
        return "red", f"{len(bad)} of {len(gates)} required gate run(s) concluded {', '.join(map(str, bad))}"
    return "green", f"{len(gates)} required gate run(s) pass"


def rollup_walk(fetch, head: str, max_pages: int = gh_read.MAX_PAGES):
    """Every page of the rollup's contexts as ONE ROLLUP_Q-shaped payload
    (R10-HOTFIX-TRAIN-CONTEXT-PAGES): a required context past the first 100 was
    never seen, and platform_gate read such a head `unread`, a green approved
    head refused. `fetch(cursor)` is one read (None for the first page) and
    returns the parsed answer or raises ValueError/OSError; the walk follows
    `endCursor` and stops on the first page whose answer carries no rollup or
    is at another head, returning that payload for platform_gate to call
    unread. A walk past <max_pages> returns the merge with hasNextPage still
    true: refused as unread, never truncated. One read per page, so a head of
    one page makes the one read it always did."""
    merged, cursor = None, None
    for _ in range(max_pages):
        payload = fetch(cursor)
        try:
            commit = payload["data"]["repository"]["pullRequest"]["commits"]["nodes"][0]["commit"]
            ctx = commit["statusCheckRollup"]["contexts"]
            more, cursor = ctx["pageInfo"]["hasNextPage"], ctx["pageInfo"].get("endCursor")
        except (KeyError, IndexError, TypeError):
            return payload
        if commit.get("oid") != head:
            return payload
        if merged is None:
            merged = payload
        else:
            have = merged["data"]["repository"]["pullRequest"]["commits"]["nodes"][0]["commit"]["statusCheckRollup"]["contexts"]
            have["nodes"] = list(have["nodes"]) + list(ctx["nodes"])
            have["pageInfo"] = ctx["pageInfo"]
        if not more or not cursor:
            return merged
    return merged


#: P436's barrier lives in `classify` itself, so no caller list exists to be
#: incomplete: a reader names how it read deferral, and the read is judged at
#: run time by its value and its caller's frame, whatever spelling, alias,
#: getattr, partial or module reached the call. `busy` is required: a `Busy`
#: (gate.py's reading at the head), or FINAL, a read that ignores deferral,
#: accepted only from the frames registered in FINAL_READERS. Anything else --
#: no busy, None, (), a plain list -- raises BlindRead.
class FinalRead:
    """The type of FINAL, the one value a read ignoring deferral passes as `busy`."""

    def __repr__(self) -> str:
        return type(self).__name__


FINAL = FinalRead()

#: The frames whose FINAL read is a decision, keyed (repo path, co_qualname) of
#: the function calling `classify`.
FINAL_READERS = {
    ("tools/audit/seat/merge_train.py", "approval_owed"): "re-reads a head whose approval is owed: a deferral there is the policy gate's, not this read's",
    ("tools/audit/seat/merge_train.py", "Train.classify_at"): "the first read of the two-step: a red GATE is re-read against busy/sweep right after",
    ("tools/audit/seat/merge_train.py", "Train.wait_ci"): "the first read of the poll: a red GATE is re-read against busy right after",
    ("tools/audit/seat/merge_train.py", "green_instant"): "a replay of a merged head's concluded history: every gate it reads is settled",
    ("tools/audit/seat/merge_train.py", "first_owed_red"): "a replay of a reviewed head's recorded history: a red is the answer it is asked for",
    ("tools/audit/seat/merge_train.py", "Train.main_green"): "main's tip: a push to main runs the full code run, no edit-run deferral exists there",
    ("tools/audit/seat/orchestrator_tick.py", "Tick._classify_reading"): "the fallback when classify_at cannot run: a red stays red (fail closed)",
}

#: The functions that read a head's runs, the only frames that may mint an EMPTY
#: Busy ("nothing at this head is busy" is a reading; a non-empty Busy only
#: ever turns a red into a wait, so it is minted anywhere).
BUSY_MINTERS = frozenset({("tools/audit/seat/merge_train.py", "gate_busy"),
                          ("tools/audit/seat/merge_train.py", "gate_rerunning")})


class BlindRead(TypeError):
    """A read of the gate conclusion that states no deferral reading."""


def caller_frame(depth: int) -> "tuple[str, str]":
    """(repo path, co_qualname) of the function <depth> frames above the caller of
    this function; a file outside ROOT keeps its absolute path, so no
    registered key matches it."""
    code = sys._getframe(depth + 1).f_code
    path = Path(code.co_filename).resolve()
    rel = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)
    return rel, code.co_qualname


def blind_sites(sources: "dict[str, str]") -> "list[str]":
    """The barrier's direct spellings found BEFORE run time (carry 2): in each
    (repo path -> source) given, a `classify(..)` call passing FINAL from a
    frame not in FINAL_READERS, or an empty `Busy()` from a frame not in
    BUSY_MINTERS, as "path:line qualname what". Frames are named as
    `caller_frame` names them (co_qualname). An alias, getattr or partial is
    beyond a scan; the run-time barrier still refuses those."""
    out = []

    def walk(path: str, node, qual: str) -> None:
        for ch in ast.iter_child_nodes(node):
            q = qual
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = (f"{qual}.<locals>.{ch.name}" if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                     else f"{qual}.{ch.name}" if qual else ch.name)
            if isinstance(ch, ast.Call):
                f = ch.func
                name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
                final = any(isinstance(a, ast.Name) and a.id == "FINAL" or isinstance(a, ast.Attribute)
                            and a.attr == "FINAL" for a in [*ch.args, *(k.value for k in ch.keywords)])
                if name == "classify" and final and (path, qual) not in FINAL_READERS:
                    out.append(f"{path}:{ch.lineno} {qual or '<module>'} classify(.., FINAL)")
                if name == "Busy" and not ch.args and not ch.keywords and (path, qual) not in BUSY_MINTERS:
                    out.append(f"{path}:{ch.lineno} {qual or '<module>'} Busy()")
            walk(path, ch, q)
    for path, src in sources.items():
        walk(path, ast.parse(src), "")
    return out


class Busy(list):
    """gate.py's `busy` at one head: the ci.yml run ids still adding a source.
    Non-empty, a red GATE is a wait; empty, it is final -- so an empty one is
    minted only by BUSY_MINTERS."""

    def __init__(self, ids=()):
        super().__init__(ids)
        if not self and caller_frame(1) not in BUSY_MINTERS:
            raise BlindRead(f"an empty Busy minted at {caller_frame(1)}, which reads no runs")


def classify(latest: dict, required, busy) -> "tuple[str, list[str], list[str]]":
    """(state, pending, red) over the required contexts less NOT_GATING, each
    on its latest run: 'red' when any concluded non-green, else 'wait' while
    any is pending or has no run yet, else 'green'. A red GATE is pending
    while `busy` (a Busy) is non-empty; FINAL reads it red, from a
    FINAL_READERS frame only (BlindRead otherwise). `required` None (a ruleset
    that could not be read) raises ValueError: a refusal, never green. A head is
    reviewable (K15 (d)) exactly when `red` is empty."""
    if isinstance(busy, Busy):
        deferred = {GATE} if busy else set()
    elif busy is FINAL and caller_frame(1) in FINAL_READERS:
        deferred = set()
    else:
        raise BlindRead(f"classify from {caller_frame(1)} with busy={busy!r}: pass gate_busy's Busy, "
                        "or FINAL from a FINAL_READERS frame")
    if required is None:
        raise ValueError(f"{RULESET}'s required contexts are unreadable; nothing is judged against a guessed list")
    names = judged(required)
    pending = sorted(n for n in names if n not in latest or run_state(latest[n]) == "pending"
                     or (n in deferred and run_state(latest[n]) == "red"))
    red = sorted(n for n in names if n in latest and run_state(latest[n]) == "red" and n not in deferred)
    return ("red" if red else "wait" if pending else "green"), pending, red


# A DEFERRED GATE IS NOT A VERDICT (R10-HOTFIX-TRAIN-DEFER-WAIT). An edit run's
# gate fails at once deferring ("run(s) [..] at this head are still being
# judged; their gate decides": gate.py `deferral`, fa921fd59, 2026-11-05), and
# the code run it defers to publishes no `gate` check run until every unit of
# that run finishes, so the check runs alone read the head red: 32 of 56
# `ci red=['gate']` SKIPs over 2026-11-05/07 sat at heads whose code run
# concluded success. While gate.py's own `busy` names an unfinished ci.yml run
# at the head, a red GATE is a wait; GATE's success, `cross_check` and the
# ruleset still decide a merge, and `polls` still bounds the wait (TIMEOUT).
_GATE_PY = ROOT / "tools/ci/gate.py"


@functools.lru_cache(maxsize=1)
def _gate_py():
    """tools/ci/gate.py, imported from its tree path: its `busy` is THE rule, never a copy."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("hpo_ci_gate", str(_GATE_PY))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def gate_busy(ci_runs, check_runs) -> list:
    """The ci.yml run ids at a head gate.py's `busy` reads as still adding a
    source (unfinished, not held, not judging), from the train's two reads:
    the head's ci.yml runs listing and its check runs. A run's jobs are its
    check suite's check runs (a job is a check run of its run's suite, by the
    same name), so `judging` reads what gate.py's per-run jobs read gives it,
    with no read per run."""
    by_suite: dict = {}
    for c in sorted(check_runs or (), key=lambda c: c.get("started_at") or ""):
        sid = (c.get("check_suite") or {}).get("id")
        by_suite.setdefault(sid, {})[c["name"]] = (c.get("status"), c.get("conclusion"))
    runs = [{"id": r["id"], "title": r.get("display_title") or "", "status": r.get("status"),
             "jobs": {} if r.get("status") == "action_required" else by_suite.get(r.get("check_suite_id"), {})}
            for r in ci_runs]
    # The train is no run: gate.py's tie-break between two gates (a LATER run
    # whose gate started) has no train side, so run_id is past every id.
    return Busy(_gate_py().busy({"run_id": float("inf")}, runs))


def gate_rerunning(ci_runs, check_runs) -> list:
    """The unfinished ci.yml run ids at a head whose check suite's latest GATE
    run is completed: `gate` is ci.yml's last job, so such a run is a re-run
    attempt (gate-sweep's) whose gate is not yet listed again, and gate.py's
    `busy` reads it judging. Its red is the one being re-judged."""
    done = {(c.get("check_suite") or {}).get("id") for c in gate_suites(check_runs or ())
            if c.get("status") == "completed"}
    return Busy(sorted(r["id"] for r in ci_runs
                  if r.get("status") not in ("completed", "action_required") and r.get("check_suite_id") in done))


def green_gate_end(check_runs) -> "str | None":
    """The newest `completed_at` among the green GATE suites, as the ISO string
    GitHub wrote, or None when none is green or a stamp is unreadable."""
    ends = [c.get("completed_at") for c in gate_suites(check_runs or ()) if run_state(c) == "green"]
    try:
        return max(ends, key=lambda t: datetime.datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp())
    except (ValueError, AttributeError):
        return None


def replay(runs):
    """(instant, the runs as they stood then) at each start and completion stamp of a head's
    check-run history (every attempt, `filter=all`): a run started by then and not completed
    reads in progress."""
    for at in sorted({c[k] for c in runs for k in ("started_at", "completed_at") if c.get(k)}):
        yield at, [c if c.get("completed_at") and c["completed_at"] <= at
                   else dict(c, status="in_progress", conclusion=None)
                   for c in runs if c.get("started_at") and c["started_at"] <= at]


def green_instant(runs, required) -> "str | None":
    """Carry 9, the recorder carry 0's benchmark reads: the earliest instant at
    which `classify` reads GREEN over a head's `replay`. Path-neutral: the chains and the
    train landed heads whose history GitHub keeps alike. None: never GREEN."""
    for at, seen in replay(runs):
        if classify(latest_runs(seen), required, FINAL)[0] == "green":  # mut:greenat
            return at
    return None


def first_owed_red(runs, required) -> "str | None":
    """#3656, the reviewer's early return: the earliest instant at which `classify` reads RED
    over a head's `replay`, a cancelled owed check included (`run_state`). None: never RED. No
    seat calls it live; dev/audit/harnesses/r12_early_red_replay.py reads it over past dispatches."""
    for at, seen in replay(runs):
        if classify(latest_runs(seen), required, FINAL)[0] == "red":  # mut:owedred
            return at
    return None


def green_at_cmd(t: "Train", prs: "list[int]", out: Path) -> int:
    """`green-at`: per merged pull request, `green_instant` at its merged head,
    folded into <out> ({pr: iso}, the `merge_throughput.py flow --bench-green`
    file); rc 1 when any pull request has no instant (left out: the bench reads
    it unmatched, never a zero wait), 2 on an unreadable ruleset."""
    try:
        got = json.loads(out.read_text()) if out.exists() else {}
        req = t.required(pr_head=True)
    except (ValueError, OSError, Stop) as e:
        print(f"REFUSE green-at: {e}")
        return 2
    rc = 0
    for pr in prs:
        # REST, never `gh pr view` (GraphQL, which a cloud seat's proxy refuses)
        h = t.out("gh", "api", f"repos/{t.repo}/pulls/{pr}",
                  "--jq", '(if .merged_at then "MERGED" else .state end) + " " + .head.sha').split()
        merged = len(h) == 2 and h[0] == "MERGED"
        code, runs, _ = (t.pages(f"repos/{t.repo}/commits/{h[1]}/check-runs?filter=all", "check_runs") if merged
                         else (1, None, ""))
        at = green_instant(runs, req) if code == 0 and runs else None
        if at is None:
            rc = 1
            print(f"NO-GREEN #{pr} {' '.join(h)[:120] or 'unread'}")
            continue
        got[str(pr)] = at
        print(f"GREEN #{pr} {h[1][:12]} {at}")
    out.write_text(json.dumps(got, indent=1, sort_keys=True) + "\n")
    return rc


def sweep_settling(check_runs, now: float) -> bool:
    """Whether the newest green GATE suite completed at most SWEEP_SETTLE_SECONDS
    before <now> (epoch seconds), so gate-sweep's re-run of a red beside it may
    not have started. A stamp ahead of <now>, or none readable, is unknowable:
    no settle, the red stands."""
    end = green_gate_end(check_runs)
    if end is None:
        return False
    return 0 <= now - datetime.datetime.fromisoformat(end.replace("Z", "+00:00")).timestamp() <= SWEEP_SETTLE_SECONDS


#: The one marker a Busy carries when the wait is on a gate-sweep.yml run that is
#: queued or in progress (`Train._sweep_busy`), as against a ci.yml run id.
SWEEP_QUEUED = "sweep-run"


#: Polls a red GATE beside a green GATE suite is still waited on once no run is
#: busy: gate-sweep.yml starts on the green run's completion and re-runs the
#: deferred red gate (tools/ci/sweep.py), which lists its run unfinished again.
#: One poll (HEARTBEAT_SECONDS) covers the sweep's start; a sweep that never
#: re-runs it leaves the red standing, read one poll later.
SWEEP_SETTLE_POLLS = 1

#: How long after its run_started_at a started ci.yml run at a deferring head is
#: waited on past `polls`: the longest job ceiling in ci.yml (prelude, 30 min
#: since #3885 L3 W1 made a prelude that would wait on another run's sources
#: defer at once), one named constant in place of reading each job's
#: timeout-minutes. A wait on a run past it, or on a queued one, is bounded by
#: `polls` alone (TIMEOUT).
CODE_RUN_DEADLINE_SECONDS = 30 * 60


#: A stage answer's word and exit code under `classify --stage`; the approval
#: row answers APPROVAL-OWED (rc 4) at every stage, as `classify --pr` does today.
STAGE_WORDS = {"ready": ("GREEN", 0), "pending": ("WAIT", 3), "not-ready": ("RED", 1)}


MUTATION_CONTEXT = "tests / mutation"
CLAIM_FILES = ("tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt")
CIPROXY_REF_RE = re.compile(r"^refs/heads/probe/ci-(\d+)-([0-9a-f]{8})$")
CIPROXY_SIG_RE = re.compile(r"^bus-signature: (\S+)$", re.M)


def _ciproxy_key_path() -> Path:
    """Dedicated ciproxy signing key slot (RULINGS.md 2026-12-22; owner_only.py IDENTITY_FILES)."""
    idir = os.environ.get("HPO_IDENTITY_DIR") or os.path.join(os.path.expanduser("~"), ".zcode")
    return Path(idir) / "identity-ciproxy.pem"


def _verify_ciproxy_sig(run, pr: int, commit: str) -> "tuple[bool, str]":
    """Verify canonical base64 bus-signature over `hpo-bus ciproxy <pr> <tree>` using
    identity-ciproxy.pem; fails closed when key is absent or signature invalid."""
    key = _ciproxy_key_path()
    if not key.is_file() or key.stat().st_size == 0:
        return False, f"identity-ciproxy.pem missing or empty ({key.name})"
    rc_m, msg = run(["git", "log", "-1", "--format=%B", commit])
    if rc_m != 0:
        return False, "could not read receipt commit message"
    sigs = CIPROXY_SIG_RE.findall(msg or "")
    if len(sigs) != 1:
        return False, "missing bus-signature trailer" if not sigs else "duplicate bus-signature trailers"
    line = sigs[0]
    try:
        sig = base64.b64decode(line, validate=True)
    except (ValueError, base64.binascii.Error):
        return False, "invalid base64 bus-signature"
    if not sig or base64.b64encode(sig).decode("ascii") != line:
        return False, "non-canonical base64 bus-signature"
    rc_t, tree = run(["git", "rev-parse", f"{commit}^{{tree}}"])
    tree = (tree or "").strip()
    if rc_t != 0 or not is_sha(tree):
        return False, "could not read receipt commit tree"
    payload = f"hpo-bus ciproxy {pr} {tree}\n".encode("utf-8")
    with tempfile.TemporaryDirectory(prefix="ciproxy_sig.") as td:
        pub = Path(td) / "pub.pem"
        sig_f = Path(td) / "sig.bin"
        sig_f.write_bytes(sig)
        p_pub = subprocess.run(["openssl", "rsa", "-in", str(key), "-pubout", "-out", str(pub)],
                               capture_output=True)
        if p_pub.returncode != 0:
            return False, "could not derive public key from identity-ciproxy.pem"
        p_ver = subprocess.run(["openssl", "dgst", "-sha256", "-verify", str(pub), "-signature", str(sig_f)],
                               input=payload, capture_output=True)
        if p_ver.returncode != 0:
            return False, "bus-signature verification failed"
    return True, ""


def _claimnotes_only_dirty(run, base_ref: str, sha: str) -> bool:
    """True iff merge-tree conflicts are non-empty and every conflicted path matches
    `merge=claimnotes` in `origin/<base>:.gitattributes` (never working-tree check-attr; dr-12)."""
    if run(["git", "cat-file", "-e", f"{sha}^{{commit}}"])[0] != 0:
        run(["git", "fetch", "-q", "--no-tags", "origin", sha])
    if run(["git", "cat-file", "-e", f"{base_ref}^{{commit}}"])[0] != 0:
        base_name = base_ref.split("/", 1)[-1]
        run(["git", "fetch", "-q", "--no-tags", "origin", base_name])
    conf = conflicts(run, base_ref, sha)
    if not conf:
        return False
    rc_a, attrs = run(["git", "show", f"{base_ref}:.gitattributes"])
    if rc_a != 0 or not attrs:
        return False
    rules: list[tuple[str, str]] = []
    for raw in attrs.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        toks = line.split()
        if len(toks) < 2:
            continue
        merge_attr: str | None = None
        for t in toks[1:]:
            if t.startswith("merge=") or t in ("-merge", "!merge"):
                merge_attr = t
        if merge_attr is not None:
            rules.append((toks[0], merge_attr))
    if not rules:
        return False

    def _is_claimnotes(path: str) -> bool:
        val: str | None = None
        for pat, attr in rules:
            if path == pat or fnmatch.fnmatchcase(path, pat):
                val = attr
        return val == "merge=claimnotes"

    return all(_is_claimnotes(p) for p in conf)


def _eval_ciproxy_commit(run, base_ref: str, pr: int, live: str, tip: str, expected_head: str,
                         touched: "list[str] | None") -> "tuple[object, int]":
    """Verify signature, non-PR-branch shape, and parse CI-RECEIPT.md with P843/P844 preconditions."""
    import head_ready as hr
    if run(["git", "merge-base", "--is-ancestor", tip, live])[0] == 0:
        return hr.ReceiptResult(state="invalid", pr=pr, head=expected_head,
                                reason="receipt commit is an ancestor of the PR branch"), 0
    ok_sig, sig_why = _verify_ciproxy_sig(run, pr, tip)
    if not ok_sig:
        return hr.ReceiptResult(state="invalid", pr=pr, head=expected_head, reason=sig_why), 0
    rc_r, text = run(["git", "show", f"{tip}:CI-RECEIPT.md"])
    if rc_r != 0 or not (text or "").strip():
        return hr.ReceiptResult(state="invalid", pr=pr, head=expected_head, reason="unreadable CI-RECEIPT.md"), 0
    pre = hr.parse_ci_receipt(text, pr, expected_head)
    if pre.state in ("invalid", "non-gate-only") and pre.reason != hr.UNCONFIRMED_MAIN_REASON:
        return pre, 0
    if pre.state != "fail" and touched is None:
        return hr.ReceiptResult(state="invalid", pr=pr, head=expected_head,
                                reason="could not determine PR changed files (P843/P844 fail closed)"), 0
    main_on_origin: bool | None = None
    if pre.main_sha and run(["git", "cat-file", "-e", f"{pre.main_sha}^{{commit}}"])[0] == 0:
        rc_anc, _ = run(["git", "merge-base", "--is-ancestor", pre.main_sha, base_ref])
        if rc_anc == 0:
            main_on_origin = True
        elif rc_anc == 1:
            main_on_origin = False
    require_mutation = bool(touched) and any(p.startswith("custom_components/") for p in touched)
    pr_has_claims = bool(touched) and any(p in CLAIM_FILES for p in touched)
    rmv: str | None = None
    lmv: str | None = None
    if pr_has_claims and pre.state != "fail":
        gref = pre.golden_ref or pre.main_sha
        if gref != pre.main_sha:
            rc_ge, _ = run(["git", "cat-file", "-e", f"{gref}^{{commit}}"])
            rc_ga = run(["git", "merge-base", "--is-ancestor", gref, base_ref])[0] if rc_ge == 0 else -1
            if rc_ga != 0:
                return hr.ReceiptResult(state="invalid", pr=pr, head=expected_head,
                                        reason="Golden-Ref is missing or not an ancestor of origin/main"), 0
        rc_rv, o_rv = run(["git", "show", f"{gref}:VERSION"])
        if rc_rv == 0:
            rmv = o_rv.strip() or None
        rc_lv, o_lv = run(["git", "show", f"{base_ref}:VERSION"])
        if rc_lv == 0:
            lmv = o_lv.strip() or None
    parsed = hr.parse_ci_receipt(
        text, pr, expected_head,
        require_mutation=require_mutation,
        pr_has_claims=pr_has_claims,
        receipt_main_version=rmv,
        live_main_version=lmv,
        main_on_origin=main_on_origin,
    )
    main_ct = 0
    if pre.main_sha:
        rc_ct, o_ct = run(["git", "log", "-1", "--format=%ct", pre.main_sha])
        if rc_ct == 0 and (o_ct or "").strip().isdigit():
            main_ct = int(o_ct.strip())
    return parsed, main_ct


def _probe_ciproxy(run, base_ref: str, pr: int, live: str) -> dict:
    """Resolve `refs/heads/probe/ci-<pr>-<head8>` with decision-0017 `ours` guard,
    symmetric bus-signature verification, exact-head isolation, and ancestor tie-breaking."""
    import head_ready as hr
    empty = {"state": "none", "ref": None, "head": None, "carried_from": None, "reds": {}, "notes": [], "selftest_status": ""}
    rc_ls, ls_out = run(["git", "ls-remote", "--heads", "origin", f"refs/heads/probe/ci-{pr}-*"])
    if rc_ls != 0 or not (ls_out or "").strip():
        return empty
    refs: dict[str, str] = {}
    for raw in ls_out.splitlines():
        parts = raw.split()
        if len(parts) >= 2 and is_sha(parts[0]):
            refs[parts[1]] = parts[0]
    if not refs:
        return empty
    # Decision 0017 `ours` guard: refuse probe/ci-* on fork heads or unreadable origin tips.
    rc_all, all_heads = run(["git", "ls-remote", "--heads", "origin"])
    if rc_all != 0 or not re.search(rf"^{re.escape(live)}\s+refs/heads/", all_heads or "", re.M):
        return {**empty, "notes": ["ciproxy ignored: PR head is not an origin branch tip of ours"]}
    if run(["git", "cat-file", "-e", f"{live}^{{commit}}"])[0] != 0:
        run(["git", "fetch", "-q", "--no-tags", "origin", live])
    touched: list[str] | None = None
    rc_mb, mb = run(["git", "merge-base", base_ref, live])
    if rc_mb == 0 and is_sha((mb or "").strip()):
        rc_df, df_out = run(["git", "diff", "--no-renames", "--name-only", mb.strip(), live])
        if rc_df == 0:
            touched = [ln.strip() for ln in (df_out or "").splitlines() if ln.strip()]

    def _result_dict(res, ref: str, carried_from: "str | None") -> dict:
        notes = [f"ciproxy {ref}: {res.reason}"] if res.reason else []
        reds = {c: hr.INTRODUCED for c in res.failed_checks} if res.state == "fail" else {}
        return {
            "state": res.state, "ref": ref, "head": res.head or None,
            "carried_from": carried_from, "reds": reds, "notes": notes,
            "selftest_status": (getattr(res, "selftest_status", "") or "").lower(),
        }

    # 1. Exact ref evaluated alone: NEVER fall back to an ancestor receipt.
    exact_ref = f"refs/heads/probe/ci-{pr}-{live[:8]}"
    if exact_ref in refs:
        tip = refs[exact_ref]
        if run(["git", "cat-file", "-e", f"{tip}^{{commit}}"])[0] != 0:
            run(["git", "fetch", "-q", "--no-tags", "origin", exact_ref])
        res, _ = _eval_ciproxy_commit(run, base_ref, pr, live, tip, live, touched)
        return _result_dict(res, exact_ref, None)

    # 2. Ancestor candidates: distance asc, FAIL before PASS, newest Main ct desc, lexical anc asc.
    cands: list[tuple[int, int, int, str, str, object]] = []
    notes: list[str] = []
    for ref, tip in refs.items():
        m = CIPROXY_REF_RE.match(ref)
        if not m or int(m.group(1)) != pr:
            continue
        head8 = m.group(2)
        if run(["git", "cat-file", "-e", f"{tip}^{{commit}}"])[0] != 0:
            run(["git", "fetch", "-q", "--no-tags", "origin", ref])
        rc_r, text = run(["git", "show", f"{tip}:CI-RECEIPT.md"])
        if rc_r != 0:
            continue
        hm = re.search(r"^Head:\s*([0-9a-fA-F]{40})\s*$", text or "", re.M)
        if not hm:
            continue
        anc = hm.group(1).lower()
        if not anc.startswith(head8):
            continue
        if run(["git", "cat-file", "-e", f"{anc}^{{commit}}"])[0] != 0:
            run(["git", "fetch", "-q", "--no-tags", "origin", anc])
        if run(["git", "merge-base", "--is-ancestor", anc, live])[0] != 0:
            continue
        res, main_ct = _eval_ciproxy_commit(run, base_ref, pr, live, tip, anc, touched)
        if res.state not in ("pass", "fail"):
            if res.reason:
                notes.append(f"ciproxy {ref}: {res.reason}")
            continue
        rc_cnt, cnt_s = run(["git", "rev-list", "--count", f"{anc}..{live}"])
        if rc_cnt != 0 or not (cnt_s or "").strip().isdigit():
            continue
        dist = int(cnt_s.strip())
        cands.append((dist, 0 if res.state == "fail" else 1, -main_ct, anc, ref, res))
    cands.sort(key=lambda x: x[:4])
    carry_script = str(ROOT / tool("review_carry"))
    for _dist, _prio, _neg_ct, anc, ref, res in cands:
        if res.state == "fail":
            rc_c, out_c = run([sys.executable, "-I", carry_script, anc, live,
                               "--mode", "ciproxy-fail", "--main", base_ref])
            if rc_c == 0:
                return _result_dict(res, ref, anc)
            # STOP immediately on any closer verified FAIL that does not carry (never resurrect older PASS).
            notes.append(f"ciproxy stopped at closer verified FAIL {ref} (rc {rc_c}): {(out_c or '').strip()[-120:]}")
            return {**empty, "notes": notes}
        args = [sys.executable, "-I", carry_script, anc, live, "--mode", "ciproxy", "--main", base_ref]
        if res.main_sha:
            args += ["--receipt-main", res.main_sha]
        rc_c, _ = run(args)
        if rc_c == 0:
            out = _result_dict(res, ref, anc)
            out["notes"] = notes + out["notes"]
            return out
    return {**empty, "notes": notes}


def _build_readiness_facts(t: "Train", sha: str, pr: int, runs, req, row, main, body, ciproxy_lane: bool):
    import head_ready as hr
    runs = t._check_runs(sha) if runs is None else runs
    if runs is None:
        raise Stop("ci", f"the check runs at {sha[:12]} could not be read")
    req = t.required(pr_head=True) if req is None else req
    state, pending, red = t.classify_at(sha, runs, req)
    unit_req = [n for n in judged(gating_names(req)) if n != MUTATION_CONTEXT]
    _ustate, unit_pend, unit_red = t.classify_at(sha, runs, unit_req)
    last = latest_runs(runs)
    reds = sorted(n for n, c in last.items() if run_state(c) == "red")
    concl = {n: last[n].get("conclusion") or "" for n in reds}
    raw = ""
    if row is None:
        raw = t.out("gh", "pr", "view", str(pr), "--repo", t.repo, "--json", "headRefOid,mergeStateStatus")
        try:
            row = json.loads(raw) if raw else {}
        except ValueError:
            row = {}
    live = str(row.get("headRefOid") or "") if isinstance(row, dict) else ""
    if not is_sha(live):
        raise Stop("head", f"could not read #{pr}'s live head: {raw[:120]}")
    merge_state = str(row.get("mergeStateStatus") or "")
    claimnotes_only = (_claimnotes_only_dirty(t.run, f"origin/{t.base}", sha)
                       if merge_state == "DIRTY" else False)
    cp_ignored = os.environ.get("HPO_IGNORE_CIPROXY") == "1"
    cp = ({"state": "none", "ref": None, "head": None, "carried_from": None, "reds": {}, "notes": [], "selftest_status": ""}
          if (cp_ignored or sha != live or merge_state == "DIRTY")
          else _probe_ciproxy(t.run, f"origin/{t.base}", pr, live))
    # P-R12-CIPROXY-SELFTEST-CANCELLED (fail-closed across 2a-2e):
    # - 2e: exact-head signed ciproxy PASS only (never carried_from)
    # - 2a: selftest_status must not be fail/skipped ("pass" or "" with Gate-Status/Status PASS)
    # - 2b: allowlist completed non-gate conclusions strictly to success/skipped/neutral/cancelled
    # - 2c: only ciproxy-covered contexts (tests/*, SELFTESTS, gate) may move to pending;
    #       governance gates (pr-contract, budget-raise-gate, arch-score, CodeQL, hassfest, validate)
    #       stay in required_reds/unit_reds blocking merge=ready even on ciproxy_lane=True
    # - 2d: waived cancelled SELFTESTS sets intro=None so it remains in pending_t/unit_pending_t
    #       when ciproxy_lane=False (never silently dropped to ready with pending=()).
    exact_cp_pass = (
        cp.get("state") == "pass"
        and cp.get("carried_from") is None
        and cp.get("head") == live
    )
    exact_cp_selftest_pass = exact_cp_pass and cp.get("selftest_status", "") in ("pass", "")
    waivable_concl = ("success", "skipped", "neutral", "cancelled")
    non_gate_ok = all(
        n == GATE or c.get("status") != "completed" or (c.get("conclusion") or "") in waivable_concl
        for n, c in last.items()
    )
    ciproxy_covered = lambda n: n == GATE or n == SELFTESTS or n.startswith("tests / ")
    extra_notes: list[str] = []
    try:
        intro, _how = t.introduced(sha, runs)
    except Stop as exc:
        msg = str(exc)
        if (
            msg.startswith("selftests:")
            and "concluded cancelled, which reads no step" in msg
            and exact_cp_selftest_pass
            and non_gate_ok
        ):
            intro = None
            extra_notes.append("selftests-waived-by-ciproxy")
        else:
            raise
    why = approval_owed(t, pr, sha, runs, req) if (state == "red" or RAISE_GATE in unit_red) else None
    main_at = (main or t.main_reading)() if (reds or intro) else None
    if why:
        required_reds: dict[str, str] = {}
        unit_reds: dict[str, str] = {}
    else:
        required_reds = {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in red}
        unit_reds = {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in unit_red}
    waived_req: list[str] = []
    waived_unit: list[str] = []
    all_red_keys = set(required_reds) | set(unit_reds)
    if exact_cp_pass and non_gate_ok and all(ciproxy_covered(n) for n in all_red_keys):
        for n in list(required_reds):
            if n == GATE or concl.get(n) == "cancelled":
                required_reds.pop(n, None)
                waived_req.append(n)
        for n in list(unit_reds):
            if n == GATE or concl.get(n) == "cancelled":
                unit_reds.pop(n, None)
                waived_unit.append(n)
        if waived_req or waived_unit:
            extra_notes.append("cancelled-only-waived-by-ciproxy")
    if intro:
        required_reds[SELFTESTS] = hr.INTRODUCED
        unit_reds[SELFTESTS] = hr.INTRODUCED
    all_check_reds = set(required_reds) | set(unit_reds)
    named = (hr.named_in((body or t.pr_body)(pr), all_check_reds)
             if (hr.INHERITED in required_reds.values() or hr.INHERITED in unit_reds.values())
             else ())
    judged_req = set(judged(req))
    other = {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in reds
             if n not in judged_req and n not in all_check_reds}
    red_sources = {n: "github" for n in (all_check_reds | set(other))}
    pending_t = tuple(pending) + ((SELFTESTS,) if intro is None else ()) + tuple(waived_req)
    unit_pending_t = tuple(unit_pend) + ((SELFTESTS,) if intro is None else ()) + tuple(waived_unit)
    facts = hr.Facts(
        asked=sha, live=live, merge_state=merge_state,
        required_reds=required_reds, other_reds=other, named=frozenset(named),
        pending=pending_t, approval=why,
        claimnotes_only_dirty=claimnotes_only,
        unit_reds=unit_reds, unit_pending=unit_pending_t,
        ciproxy_state=cp["state"], ciproxy_ref=cp["ref"], ciproxy_head=cp["head"],
        ciproxy_carried_from=cp["carried_from"], ciproxy_reds=cp["reds"],
        ciproxy_lane=ciproxy_lane, ciproxy_ignored=cp_ignored,
        red_sources=red_sources, notes=tuple(cp["notes"]) + tuple(extra_notes),
    )
    return facts, state, pending, red


def stage_answer(facts, stage: str):
    """head_ready's answer over <facts> (Train.readiness_facts) for <stage>: a
    caller holding one gathering asks several stages without a second read."""
    import head_ready as hr
    return hr.decide(facts, stage)


def classify_cmd(t: "Train", sha: str, pr, on_main: bool, stage: "str | None" = None,
                 ciproxy_lane: bool = False, as_json: bool = False) -> "tuple[int, str]":
    """The `classify` subcommand's one read at <sha>, as (exit code, line or JSON):
    GREEN 0, RED 1, WAIT 3, APPROVAL-OWED 4. A Stop is the caller's REFUSE.
    With <stage> (and <pr>) the word is `Train.readiness`'s answer for that
    stage, and the line appends its stage, answer, cause and classed reds."""
    if stage is not None:
        if pr is None or on_main:
            raise Stop("classify", "--stage judges a pull request's head: it takes --pr and not --main")
        import head_ready as hr
        facts, _state, pending, red = t.readiness_facts(sha, pr, ciproxy_lane=ciproxy_lane)
        ans = hr.decide(facts, stage)
        word, rc = ("APPROVAL-OWED", 4) if ans.cause == "approval" else STAGE_WORDS[ans.answer]
        if as_json:
            return rc, json.dumps(hr.verdict_payload(pr, facts, ans, word, rc))
        return rc, (f"{word} {sha} pending: {' '.join(ans.waits or pending) or 'none'} "
                    f"red: {' '.join(red) or 'none'} {ans.suffix()}")
    runs = t._check_runs(sha)
    if runs is None:
        raise Stop("ci", f"the check runs at {sha[:12]} could not be read")
    req = t.required(pr_head=not on_main)
    state, pending, red = t.classify_at(sha, runs, req)
    line = f"{sha} pending: {' '.join(pending) or 'none'} red: {' '.join(red) or 'none'}"
    if pr is not None and not on_main:
        intro, how = t.introduced(sha, runs)
        if intro:  # a finding of the pull request: RED whatever the required set reads
            return 1, "\n".join([f"RED {line} introduced: {len(intro)}",
                                  *(f"INTRODUCED {n}" for n in intro)])
        if intro is None and state == "green":  # its job still runs: a hang reads WAIT, never GREEN
            return 3, f"WAIT {line} introduced: pending ({how})"
    why = approval_owed(t, pr, sha, runs, req) if state == "red" and pr is not None else None
    if why:
        return 4, f"APPROVAL-OWED {sha} {why}"
    return {"green": 0, "red": 1, "wait": 3}[state], f"{state.upper()} {line}"


# AN INTRODUCED SELF-TEST RED IS THE PULL REQUEST'S (R10-INTRODUCED-REDS-BARRIER,
# dev/audit/rca/R10-RCA-PUSHER-CENSUS-ESCAPE.md). SELFTESTS is in no required
# set (decision 0013's HPO_JOB_GRADES boundary), so the 2026-11-07 ruling owes
# its red no answer, and #3361 and #3425 merged reds their own diffs made. A
# step red at the head and selected by the diff's scope (selftest_scope.py's
# rule) is the PR's finding; one the diff cannot reach is main's, inherited and
# still unowed. CI-4 (owner 2026-11-21): the reading needs no merge-base job,
# which a cancelled main push run never concluded; a scope that cannot be read
# (FULL, git unable to diff) counts every red. A reached red is main's too when
# the same step is red in the latest SELFTESTS job on main that did conclude
# (`main_selftest_job`, D13-s2-01); with no such job, or one that cannot be
# read, it stays the PR's, so no reading waits on a job of main.
SELFTESTS = "governance / instrument-self-tests"
#: The push-only step: SELFTEST_TRACE (strace) is set on a push to main alone,
#: so its red is main's read-set table, never a pull request's diff.
SELFTESTS_PUSH_ONLY = frozenset({"Refuse a self-test read set the committed table misses"})
#: A commit's SELFTESTS check runs alone, one page: a main commit carries over
#: 100 check runs, so an unfiltered first page can miss the job.
SELFTESTS_RUNS = "check-runs?check_name=governance%20%2F%20instrument-self-tests&per_page=100"
#: main's newest pushes, one page: how far back `main_selftest_job` looks for a
#: concluded job. 45 pushes in a row held none on 2026-12-24.
MAIN_PUSHES = "actions/workflows/ci.yml/runs?branch=main&event=push&per_page=50"


#: A step or job conclusion that is red: review_packet.RED, the repository's one
#: definition (its self-test pins the two equal). A hang the pull request makes
#: concludes the job timed_out with its running step cancelled.
RED_CONCLUSIONS = frozenset({"failure", "cancelled", "timed_out", "action_required", "startup_failure"})
#: A SELFTESTS job conclusion read clean at no job read (skipped: the prelude
#: scoped it out); one in SELFTESTS_STEP_READ is read step by step; any other
#: (a job-level cancelled, startup_failure, action_required) has no reading.
SELFTESTS_CLEAN = frozenset({"success", "skipped", "neutral"})
SELFTESTS_STEP_READ = frozenset({"failure", "timed_out"})
#: The INTRODUCED name of a head job that timed out on a step the diff's scope
#: reaches (or with no scope read): a hang hides every step after it.
JOB_TIMED_OUT = "(the job concluded timed_out)"


#: Names a module reads without binding them that are not a defect: the builtins
#: and the module attributes the import system sets.
MODULE_DUNDERS = frozenset({"__file__", "__name__", "__doc__", "__spec__", "__loader__", "__package__",
                            "__path__", "__builtins__", "__annotations__", "__cached__", "__dict__"})


def undefined_globals(src: str) -> "set[str] | None":
    """The global names <src> reads and never binds at module level (an
    assignment, def, class, import, or a `global` declaration assigned in a
    function), less the builtins and MODULE_DUNDERS: the NameError a module
    raises when the path runs. None when <src> does not compile; a star import
    binds what it cannot see, so it reads as none. Pure, stdlib `symtable`."""
    import builtins
    import symtable
    try:
        top = symtable.symtable(src, "<merge>", "exec")
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return None
    if any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree)):
        return set()
    bound = {x.get_name() for x in top.get_symbols() if x.is_assigned() or x.is_imported() or x.is_namespace()}
    used: set[str] = set()
    tables = [top]
    while tables:
        t = tables.pop()
        tables.extend(t.get_children())
        for x in t.get_symbols():
            if x.is_global() and (x.is_assigned() or x.is_imported()) and x.is_declared_global():
                bound.add(x.get_name())
            elif x.is_referenced() and x.is_global():
                used.add(x.get_name())
    return used - bound - set(dir(builtins)) - MODULE_DUNDERS


def collision_names(merged: "str | None", base: "str | None", head: "str | None") -> "list[str]":
    """The undefined globals a merge introduces in one file: undefined in the
    <merged> text and in neither parent's (#3661: #3651 moved SEAT_WINDOW_MIN out
    of orchestrator_tick.py, #3635 added a read of it, each green alone). A
    side without the file contributes nothing; a merged text that does not
    compile while both sides do is the collision `<syntax>`."""
    m = undefined_globals(merged) if merged is not None else set()
    sides = [undefined_globals(x) if x is not None else set() for x in (base, head)]
    if m is None:
        return [] if None in sides else ["<syntax>"]
    return sorted(m - set().union(*(x or set() for x in sides)))


def selftest_job(runs) -> "dict | None":
    """The latest SELFTESTS check run in a commit's check runs, concluded or not
    (an Actions job's check-run id is its job id; a re-run's is higher), else None."""
    mine = [r for r in runs or () if r.get("name") == SELFTESTS]
    return max(mine, key=lambda r: int(r["id"])) if mine else None


def main_selftest_job(pushes, runs_at) -> "dict | None":
    """The latest SELFTESTS job on main that concluded success or a step-read
    red: over <pushes>, main's pushed commits newest first, the first whose
    check runs (`runs_at(sha)`, None unreadable) hold one. A cancelled, skipped
    or running job graded no step and is walked past; an unreadable commit ends
    the walk with None, so an older red is never read over a newer job."""
    for sha in pushes:
        runs = runs_at(sha)
        if runs is None:
            return None
        job = selftest_job([r for r in runs if _job_conclusion(r) in {"success"} | SELFTESTS_STEP_READ])
        if job:
            return job
    return None


def _red_steps(steps) -> "set[str]":
    return {s.get("name") for s in steps if s.get("conclusion") in RED_CONCLUSIONS}


def introduced_reds(head_steps, unreached) -> "list[str]":
    """The SELFTESTS step names concluded red (RED_CONCLUSIONS) at the head,
    less SELFTESTS_PUSH_ONLY and less `unreached`, the gated steps the diff's
    scope does not select; pure. `unreached` None (no scope reading): every
    head red is introduced. A step skipped by scoping concluded `skipped`, so
    it is never red; one the scope does not select ran only because the run
    was unscoped (a FULL or dispatched run), so its red is main's."""
    return sorted(_red_steps(head_steps) - SELFTESTS_PUSH_ONLY - set(unreached or ()))


@functools.lru_cache(maxsize=1)
def _selftest_scope():
    """tools/ci/selftest_scope.py, imported from its tree path: its `select` is THE scope rule."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("hpo_selftest_scope", str(ROOT / "tools/ci/selftest_scope.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def selftest_unreached(git, base: str, head: str, tree: "str | None" = None) -> "set[str] | None":
    """The names of the gated SELFTESTS steps the three-dot diff base...head
    does not reach, by tools/ci/selftest_scope.py's own `select` over the
    workflow and table at <tree> -- the commit CI ran, <head> when not given.
    None -- every red counts -- when the selection is FULL or a read fails; an
    ungated or unknown step name is never in the set.
    `git(*args)` returns stdout, or None when git refuses."""
    st = _selftest_scope()
    diff = git("diff", "--no-renames", "--name-status", f"{base}...{head}")
    at = tree or head
    wf, table = git("show", f"{at}:{st.WORKFLOW}"), git("show", f"{at}:{st.TABLE}")
    if diff is None or wf is None or table is None:
        return None
    changes = [(ln.split("\t")[0][:1], ln.split("\t")[1]) for ln in diff.splitlines() if ln.count("\t") == 1]
    steps = st.job_steps(wf)
    plan = st.select(changes, st.parse_table(table), steps)
    if plan["mode"] != "SCOPED" or not steps:
        return None
    return {x.name for x in steps if x.gated and x.id not in set(plan["ids"])}


def _job_conclusion(job: dict) -> str:
    return job.get("conclusion") if job.get("status") == "completed" else str(job.get("status"))


def introduced_at(head_runs, scope, job_steps, main_job) -> "tuple[list[str] | None, str]":
    """(introduced names, how read) from the head's check runs; `scope()` reads
    the gated step names the diff's scope leaves out (None: every red counts) and
    `job_steps(job id)` one job's steps (None unreadable), each called only when
    the head's latest SELFTESTS job is red. `main_job()` is main's latest
    concluded one (`main_selftest_job`), read only when a reached step is red: a
    step red there too is main's and leaves the names; None, or a job whose steps
    cannot be read, clears nothing. Names None: the head's job has not
    concluded (a wait). No run, or a clean conclusion, is ([], ...) at no read.
    A job concluding timed_out adds JOB_TIMED_OUT unless the step it cancelled
    is out of scope: the steps after it are unread, whatever main reads. Any head input with no reading (unreadable, a job-level
    cancelled, a red job with no red step) raises ValueError: fail closed,
    never an empty list."""
    hj = selftest_job(head_runs)
    if hj is None:
        return [], f"head {SELFTESTS}: no run"
    hc = _job_conclusion(hj)
    if hj.get("status") != "completed":
        return None, f"head {SELFTESTS} job {hj['id']}: {hc}"
    if hc in SELFTESTS_CLEAN:
        return [], f"head {SELFTESTS}: {hc}"
    if hc not in SELFTESTS_STEP_READ:
        raise ValueError(f"the head's {SELFTESTS} job {hj['id']} concluded {hc}, which reads no step: re-run it")
    hs = job_steps(hj["id"])
    if hs is None:
        raise ValueError(f"the head's {SELFTESTS} job {hj['id']} is unreadable")
    if not _red_steps(hs):
        raise ValueError(f"the head's {SELFTESTS} job {hj['id']} concluded {hc} with no red step")
    unreached = scope()
    names = introduced_reds(hs, unreached)
    mj = main_job() if names else None
    shared = sorted(set(names) & _red_steps((job_steps(mj["id"]) if mj else None) or ()))
    names = [n for n in names if n not in shared]
    hung = {x.get("name") for x in hs if x.get("conclusion") == "cancelled"}
    if hc == "timed_out" and not (hung and hung <= set(unreached or ())):
        names.insert(0, JOB_TIMED_OUT)
    return names, (f"head job {hj['id']} {hc} scope "
                   + (f"leaves {len(unreached)} step(s) out" if unreached is not None
                      else "unread: every head red counts")
                   + (f"; red on main too (job {mj['id']}): {', '.join(shared)}" if shared else ""))


def introduced_cmd(t: "Train", head: str, base: "str | None") -> "tuple[int, str]":
    """The `introduced` subcommand: INTRODUCED <step> lines and a summary,
    rc 1 when any, 0 when none, 3 while the head's job runs; a Stop (unreadable) is rc 2."""
    intro, against = t.introduced(head, None, base)
    if intro is None:
        return 3, f"introduced: pending at {head} {against}"
    return (1 if intro else 0), "\n".join([*(f"INTRODUCED {n}" for n in intro),
                                           f"introduced: {len(intro)} at {head} {against}"])


#: The gate unit whose red, before the review, is every budget raise's state (K15 (d)).
RAISE_GATE = "budget-raise-gate / budget-raise-gate"


def approval_owed(train: "Train", pr: int, head: str, runs, required) -> "str | None":
    """The ONE owner of K15 (d)'s raise exception (P345): the gate's reason
    when <head> is red only because a budget raise's approval is owed, else
    None. Owed exactly when (a) every red name over `gating_names(required)`
    (the ruleset's `gate` alone never names the unit) is GATE or RAISE_GATE,
    RAISE_GATE among them; (b) every reason each red gate suite printed is
    RAISE_GATE's own failure (`gate_raise_only`: a SKIPPED, ABSENT or PENDING
    unit, or a reason naming no unit, reddens `gate` while leaving the red set
    alone -- #3073); and (c) `Train.raise_hold` -- and so budget_raise_gate's
    own raises_between and approval -- reads at least one raise not held, over
    the three-dot names from git. A read that fails or a raise_hold Stop is
    None: fail closed, the head stays not reviewable. The merge state is
    untouched: `classify` and the train judge as before."""
    red = set(classify(latest_runs(runs), gating_names(required), FINAL)[2])
    if RAISE_GATE not in red or red - {GATE, RAISE_GATE}:
        return None
    if not gate_raise_only(train, runs):
        return None
    code, base = train.run(["git", "merge-base", "origin/main", head])
    if code or not is_sha(base.strip()):
        return None
    code, names = train.run(["git", "diff", "--no-renames", "--name-only", base.strip(), head])
    if code:
        return None
    try:
        raises, held, why = train.raise_hold(pr, head, names.split())
    except Stop:
        return None
    return why if raises and not held else None


#: The one reason a gate red only through an owed raise prints (gate.py's judge,
#: the unit read in this run or in an earlier one at the head).
RAISE_REASON = re.compile(rf"^{re.escape(RAISE_GATE)}: failure \((?:this run|run \d+)\)$")


#: The flag gh needs to pass an Actions log's terminal escapes (measured on the
#: R9-RO-12 proof), and gh 2.89's refusal of it as an unknown flag (measured on
#: the #3242 review seat, which reads the same log without it).
ESCAPES_FLAG = "--allow-escape-sequences"


def job_log(run, repo: str, job_id) -> "str | None":
    """The one reader of an Actions job's log (a check run's id is its job's
    id): `gh api <ESCAPES_FLAG>`, and on a gh that does not know the flag the
    same read without it. None when the read fails, so no caller judges an
    unread log. `run` None is the train's own subprocess runner; a shell
    caller reads it as `merge_train.py job-log <job id> <owner/repo>`. Every
    Actions job-log read in the tree goes through here (`git grep -nE
    'actions/jobs/[^ ]*/logs' -- '*.py' '*.sh'` names this module, fixtures
    and the mutant harness alone)."""
    run = run or Train._run
    path = f"repos/{repo}/actions/jobs/{job_id}/logs"
    code, text = run(["gh", "api", ESCAPES_FLAG, path])
    if code and f"unknown flag: {ESCAPES_FLAG}" in text:
        code, text = run(["gh", "api", path])
    return None if code else text


def gate_raise_only(train: "Train", runs) -> bool:
    """True when at least one gate suite is red, none is still running, and
    every red one's log (`gate_outcome`, gate.py's own FAIL reasons) lists
    RAISE_REASON alone. An unread log, a gate step that never ran or a
    RATE-LIMITED gate is False. The logs are read by `job_log`."""
    suites = gate_suites(runs)
    if not suites or any(run_state(c) == "pending" for c in suites):
        return False
    reds = [c for c in suites if run_state(c) == "red"]
    for c in reds:
        log = job_log(train.run, train.repo, c.get("id"))
        out = gate_outcome(log) if log is not None else None
        if not out or out[0] != "fail" or not out[1] or not all(RAISE_REASON.match(x) for x in out[1]):
            return False
    return bool(reds)


#: P671: `wait_ci` runs `rerun_stale` at poll STALE_POLL_FIRST and every
#: STALE_POLL_EVERY polls after it while a waited-on context is pending: #3455
#: at cbf80c6e waited 19 polls on a gate check-run queued over a completed run.
STALE_POLL_FIRST, STALE_POLL_EVERY = 3, 6


def stale_poll(k: int) -> bool:
    """Whether `wait_ci`'s poll <k> (1-based) is one that runs the stale re-run."""
    return k == STALE_POLL_FIRST or (k > STALE_POLL_FIRST and (k - STALE_POLL_FIRST) % STALE_POLL_EVERY == 0)


def stale(cr: dict, run_status: str) -> bool:
    """K15 (b): a check-run still queued or in progress while its workflow run
    has completed is stale, not pending: nothing will conclude it (#2559's
    budget-raise-gate check-run 119308796140 held the merge BLOCKED)."""
    return cr.get("status") in ("queued", "in_progress") and run_status == "completed"


def text_merge(run) -> "list[str] | None":
    """`-c` arguments putting git's own text merge in place of every merge
    driver this clone's config defines, since GitHub runs none: a merge here
    is then the one GitHub makes. None when the config could not be read
    (rc 1 is git's "no such key", so no driver). Only a configured driver can
    run; an attribute naming none already falls back to the text merge."""
    code, o = run(["git", "config", "--get-regexp", r"^merge\..+\.driver$"])
    if code not in (0, 1):
        return None
    names = sorted({k[len("merge."):-len(".driver")] for k in (x.split(" ", 1)[0] for x in o.splitlines()) if k})
    return [x for n in names for x in ("-c", f"merge.{n}.driver=git merge-file %A %O %B")]


def conflicts(run, base: str, head: str) -> "list[str] | None":
    """K15 (c): the paths `git merge-tree --write-tree base head` leaves
    conflicted under GitHub's merge (`text_merge`), [] for a clean merge;
    None when git could not answer (an unknown commit also exits 1, with no
    tree line). A claim file the local claimnotes driver would resolve is
    therefore listed: GitHub reports that head DIRTY, and the driver is its
    repair, not a reason to read it clean (it also printed `MERGE-CLAIM:` to
    stderr, which a stdout+stderr runner read as merge-tree output)."""
    drivers = text_merge(run)
    if drivers is None:
        return None
    code, o = run(["git", *drivers, "merge-tree", "--write-tree", "--name-only", "--no-messages", base, head])
    lines = [x.strip() for x in o.splitlines() if x.strip()]
    if code not in (0, 1) or not lines or not is_sha(lines[0]) or (code == 1) != (len(lines) > 1):
        return None
    return lines[1:]


def dirty_repair(files: list[str], claim_files) -> str:
    """The repair a DIRTY head is owed, its conflicted files named first: the
    claimnotes driver only when every one is a claim file; anything else is a
    content conflict, back to the owning fixer, and its verdict does not carry
    (the tick sent #2569 to the driver over a conflict in roster_edit.py)."""
    if files and all(f in claim_files for f in files):
        return f"claim-file conflict in {', '.join(files)}: absorb main locally with the claimnotes driver"
    return (f"content conflict in {', '.join(files) or '(unnamed)'}: back to the owning fixer; "
            "the resolution changes reviewed code, so its verdict does not carry")


# THE INFRA RE-RUN (V142, triage s6-batch45 P228): main's red that is only the
# API's rate limit or reachability is re-run once, past the reset, instead of
# waiting on a hand re-run (the v7.0.5 stamp e8cb7e683, run 40596083060: red
# 23:10Z, re-run by hand 01:17Z; b281d0325, dev/audit/rca/ratelimit-recur.md).
INFRA_STRINGS = ("API rate limit exceeded for installation", "RATE-LIMITED reset_epoch=",
                 "the GitHub API is unreachable")
#: With no printed reset_epoch, the re-run is due this long after the last
#: matching job completed: the installation bucket refills hourly.
INFRA_WAIT_SECONDS = 3600
LOG_STAMP = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ?")
RESET_EPOCH = re.compile(r"RATE-LIMITED reset_epoch=(\d+)")
#: The one reason shape a qualifying `gate` prints (gate.py's judge).
OWN_FAILURE = re.compile(r"^(.+): failure \(this run\)$")


def gate_outcome(log: str) -> "tuple[str, list[str]] | None":
    """The `gate` job's verdict from its log, the runner's timestamps stripped:
    ('limited', [outcome line]) for gate.py's RATE-LIMITED exit, ('fail',
    reasons) for its FAIL -- the text after `FAIL ` on the outcome line, then
    each following line up to the step's `##[error]` line, which gate.py
    prints unprefixed -- and None when neither is found."""
    lines = [LOG_STAMP.sub("", x).rstrip("\r") for x in log.splitlines()]
    end = next((i for i, x in enumerate(lines) if x.startswith("##[error]")), None)
    for i in range(end - 1 if end is not None else -1, -1, -1):
        if lines[i].startswith("RATE-LIMITED reset_epoch="):
            return "limited", [lines[i]]
        if lines[i].startswith("FAIL "):
            return "fail", [lines[i][len("FAIL "):], *lines[i + 1:end]]
    return None


def infra_due(attempt: int, failed: list[dict], logs: dict) -> "tuple[float, list[str]] | None":
    """V142: (due epoch, matched strings) when a run's red is infrastructure
    alone and it may be re-run once at or after `due`; None leaves today's red.
    `failed` is the run's failed jobs (name, id, completed_at), `logs` each
    job id's log text, None when unreadable. Only attempt 1 qualifies, so the
    attempt counter is the bound and nothing is kept. Every failed job other
    than GATE must carry one of INFRA_STRINGS; a failed GATE qualifies when it
    printed RATE-LIMITED, or when its reasons, read as a set, are at least one
    and each is `<job>: failure (this run)` naming a matching failed job."""
    if attempt != 1 or not failed:
        return None
    matched, epochs, ended, infra = set(), [], [], set()
    for j in (j for j in failed if j.get("name") != GATE):
        log = logs.get(j.get("id")) or ""
        hit = [s for s in INFRA_STRINGS if s in log]
        if not hit:
            return None
        matched.update(hit)
        epochs += RESET_EPOCH.findall(log)
        ended.append(j.get("completed_at") or "")
        infra.add(j.get("name"))
    for g in (j for j in failed if j.get("name") == GATE):
        out = gate_outcome(logs.get(g.get("id")) or "")
        if out and out[0] == "limited":
            matched.add("RATE-LIMITED reset_epoch=")
            epochs += RESET_EPOCH.findall(out[1][0])
            continue
        named = [OWN_FAILURE.match(x) for x in (out[1] if out else [])]
        if not named or not all(m and m.group(1) in infra for m in named):
            return None
    if epochs:
        return float(max(map(int, epochs))), sorted(matched)
    try:
        last = max(datetime.datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp() for t in ended)
    except ValueError:  # no completion time to count from: not judged
        return None
    return last + INFRA_WAIT_SECONDS, sorted(matched)


# Five minutes between re-asks (tvofi, 2026-10-07: every seat shares one API
# quota, and it ran out). `wait_ci` reads a head's check-runs every
# min(POLL_SECONDS, HEARTBEAT_SECONDS), so its 24 polls wait about 96 min.
POLL_SECONDS = 300
# Carry 6 (ii): a re-run the train starts for a non-priority pull request waits
# while a priority run is queued, re-asked each POLL_SECONDS; past six polls
# (30 min, the order of the priority wait carry 4 measured) it runs anyway,
# logged, so a priority queue that never drains cannot stall the train.
HOLD_POLLS = 6
# The heartbeat (tvofi, 2026-10-13): the batch train sat silent 2+ hours inside
# --overlap's up-front recarry phase (each recarry logs only on completion, and
# app_push's prepr takes 5-15 min per entry) and inside wait_ci's poll cycle,
# and two HEALTHY trains were killed as dead. Every HEARTBEAT_SECONDS of
# elapsed wait one `beat:` line goes out -- time-based, not poll-based, so a
# poll slower or faster than the beat never hides it. The `beat:` lines are log
# only. The constant also bounds wait_ci's sleep and sets SWEEP_SETTLE_SECONDS.
HEARTBEAT_SECONDS = 240
#: Seconds after the newest green GATE suite completed during which a red GATE
#: beside it, with no ci.yml run busy or re-running, is still a wait for the
#: one-read readers (`classify_at`): gate-sweep.yml starts on that completion,
#: its workflow_run runs at main's sha, so no listing by the head names it.
#: The poller's SWEEP_SETTLE_POLLS polls, in seconds. Measured: 62 s from the
#: green completion to the re-run's request at a38bd141 (20:02:31Z -> 20:03:33Z).
SWEEP_SETTLE_SECONDS = SWEEP_SETTLE_POLLS * HEARTBEAT_SECONDS
# The main-moved recovery's bound (R10-TICK-TRAIN, tvofi 2026-10-15: #2284 sat
# green 14/14 and was stopped because a record PR auto-merged). Each recovery
# costs one full CI wait at the new head (~40 min), so three bound a busy
# main's entry to about two hours before it stops as before.
MAIN_MOVED_TRIES = 3
# THE RECORD-BEAT HOLD (R10-TRAIN-HOLD, issue #2302). CI cannot see this
# process's pidfile, and the record beat in nightly.yml auto-merges record pull
# requests on its own schedule: #2291, #2295 and #2299 each landed mid-train
# on 2026-10-15 and stopped or re-carried #2284 and #2290. A real run
# publishes this ref while it is live and deletes it at its closing line; the
# beat skips while the ref is younger than its own HOLD_MAX_AGE_S and treats
# an older one as stale, so a crashed train cannot block records forever. The
# ref points at a commit created at publication, whose committer date is the
# age the beat reads; it is refreshed at the start of every queue item, before
# every recarry, and before every sleep inside wait_ci, so the age is the last
# REFRESH's, not the run's, and the beat's bound prices that gap -- one phase
# (a recarry or a poll), never a whole CI wait and never a whole batch. A
# `batch/` rehearsal publishes nothing: it merges nothing into main.
HOLD_REF = "refs/heads/train-hold"
#: The reverse hold: a stamp (tools/release/stamp.py, `STAMP_HOLD_REF` there) publishes
#: it while it runs; a merge attempt waits on it (`Train.stamp_hold_wait`), and a hold
#: at or past STAMP_HOLD_MAX_AGE_S is a dead holder's and is taken over.
STAMP_HOLD_REF = "refs/heads/stamp-hold"
STAMP_HOLD_MAX_AGE_S = 7200
STAMP_HOLD_POLL_S = 30
#: The approver App's login (app_approve.sh's VERDICT_AUTHORS): its APPROVED
#: review at a head is that head's approval, never posted twice (P86).
APPROVER_LOGIN = "hpo-approver[bot]"
#: The grain of the wait for an approval's review-event run before a merge (P86).
REVIEW_POLL_SECONDS = 5
#: P331 (2): a `CI review` run that ended this recently still explains a BLOCKED/APPROVED refusal.
REVIEW_SETTLE_SECONDS = 120
# The recarry re-read's settle (R9-RC-RECARRY-READBACK). app_push.sh --recarry
# now confirms a push GitHub has not yet indexed inside its own bounded
# read-back, so a non-PUSHED recarry is a real refusal -- or a lag that outran
# app_push's budget. Before declaring a stop the train re-reads the head once
# after this settle: a push that landed moves the head, so a head that is no
# longer the pre-recarry one proves the push landed despite the refusal. One
# GET /pulls/{n} on this host measured TTFB 0.06-0.36s, so 2s is ~6x the worst
# observed -- enough for one more read against a multi-minute pass, and paid
# only on a refusal (never on the common path).
RECARRY_RESETTLE = 2
# THE BATCH PROOF (`batch`). The required contexts are read from this ruleset at
# run time. These three are written only by a pull-request event -- a body's
# contract, a diff's closure scope, a budget raise -- so no dispatch writes
# them; each is a required context, green at every head the batch admits.
RULESET = "main-protect-checks"
# Under the umbrella (R10-CI-LAYOUT P2b) the one required context is GATE, which
# a dispatch naming no PR writes (gate.py REQUIRED["no-pr"]), so nothing is
# PR-only, and one dispatch of ci.yml writes it; `recheck` gives the PR-like
# `fast` (GATE_SCOPE=auto against main's merge base, the batch's whole diff).
PR_ONLY: "tuple[str, ...]" = ()
DISPATCH = (("ci.yml", ("-f", "recheck=true")),)
# run.sh's lane report prints one of two lines for a non-zero script: FAILED
# (it reached a summary) or ENDED BEFORE ITS SUMMARY (it crashed first); both
# name the script, so both are read.
FAILED_SCRIPT = re.compile(r">>> (?:FAILED|ENDED BEFORE ITS SUMMARY): .*?(tests/[\w./-]+\.(?:py|mjs|sh))\b")


@functools.lru_cache(maxsize=None)
def _fastpath():
    """merge_fastpath.py, whose file classes route a pull request serial."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("merge_fastpath", ROOT / "tools/audit/merge_fastpath.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def grade_reason(o: str) -> str:
    """The one line of a whole-tree check's output that names its red: the
    first FAIL/ERROR line, else a TOTAL/RATCHET/FAILED summary, else the last
    line. Both scripts print their failure, then pages of remedy prose after
    it, so the LAST line names the remedy and never the red."""
    lines = [ln.strip() for ln in o.splitlines() if ln.strip()]
    for ln in lines:
        if re.match(r"(?:FAIL|ERROR)\b", ln):
            return ln[-160:]
    for ln in reversed(lines):
        if ln.startswith("TOTAL:") or "FAILED" in ln or "RATCHET" in ln:
            return ln[-160:]
    return lines[-1][-160:] if lines else "no output"


# THE OVERLAP GRADE (R10-TRAIN-OVERLAP-GRADE). Under --overlap a serial car is
# re-carried onto the batch's start base and merged later, so the batch's OWN
# merges can move the base under it: the tree that lands is a merge no CI has
# read, and the ruleset is non-strict (#2586; the third instance after
# 6077bf70e and 143e2d0ac). Before such a merge the train grades that tree with
# the gate's own whole-tree checks, in the tree the checks read: policy_lint
# always -- it reads the whole corpus, so no car's own diff can be trusted to
# have graded it -- and structure.py where tests/closure.py's table, which
# selects the gate's run, reaches what the merge changes.
GRADE_POLICY = (".claude/workflows/policy_lint.mjs", "tools/policy/policy_lint.mjs")
GRADE_STRUCTURE = "tests/structure.py"
GRADE_CLOSURES = "tests/closures.json"
# Carry 3: the one budget file a batch may carry, when it raises nothing and the
# proof runs structure.py (`Train.structure_measured`); every other budget routes serial.
STRUCTURE_BUDGETS = "tests/structure_budgets.json"
# CI's own order (`test -f .claude/workflows/... || test -f tools/policy/...`),
# so the grade runs the linter the gate would run, at the merge tree's copy.
POLICY_LINT_REL = next((p for p in GRADE_POLICY if (ROOT / p).is_file()), GRADE_POLICY[-1])


class Stop(Exception):
    def __init__(self, step: str, why: str, cls: "str | None" = None) -> None:
        super().__init__(f"{step}: {why}")
        self.step, self.why, self.cls = step, why, cls


# THE BLOCK CLASSES (tvofi, 2026-10-13, after train-batch3 stopped all eight
# entries on one unexplained worktree refusal): every stop whose shape the
# train has seen before carries its class, its verified cause and the exact
# remedy IN THE LINE ITSELF -- a skip is self-describing and the orchestrator
# never re-derives the fix from raw git output. The class goes in brackets
# right after the step (`TRAIN STOPPED #7 recarry [HOLDER]: ...`), so a line
# greps by class and the old `TRAIN STOPPED <step>:` prefix is unchanged.
# GitHub's refusals that mean the base moved under the merge (the REST 405
# "Base branch was modified", the GraphQL "is not up to date" family).
BASE_MOVED = re.compile(r"base branch was modified|not up to date|head branch is behind|is behind the base", re.I)
HOLDER = "HOLDER"                    # the recarry's branch is checked out in another worktree
OUTSIDE = "OUTSIDE"                  # a head from a fork (decision 0017): its contract, or a move only the fork can make, is owed
def runs_approved(runs: "list[dict]") -> bool:
    """True when a head's pull_request runs listing has at least one run and
    none still held action_required (its status or its conclusion)."""
    return bool(runs) and not any("action_required" in (r.get("status"), r.get("conclusion")) for r in runs)


BOT_HEAD = "BOT-HEAD"                # a GITHUB_TOKEN push is the head: its pull_request runs are held
STALE_VERDICT_CARRY = "STALE-VERDICT-CARRY"  # the verdict sha no longer carries: the branch moved post-verdict
ROW_MISSING = "ROW-MISSING"          # no delivery row in the three-dot diff
BOT_ROUTE = "bot-head"               # batch: a GITHUB_TOKEN tip goes serial, where its recarry cures it
MAIN_MOVED = "MAIN-MOVED"            # origin/main moved under a settled head or a proof
BRANCH_POLICY = "BRANCH-POLICY"      # every merge attempt refused by GitHub's base-branch policy
CI_TIMEOUT = "TIMEOUT"               # the train's own wait on a head's required contexts ran out of polls
HEAD_MOVED = "HEAD-MOVED"            # the branch moved off the head the train had read (a bot merge-main)
BRANCH_POLICY_SAID = re.compile(r"base branch policy prohibits the merge", re.I)
# A required context's statusCheckRollup reading (a CheckRun's conclusion or a
# StatusContext's state) that holds a policy refusal for good: the car parks.
POLICY_RED = ("FAILURE", "CANCELLED", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE", "ERROR")
# A skip of these classes is the environment's, not the entry's: the train's own
# worktree holder (P189) or GitHub's branch policy at the last merge attempt
# (P291). Re-added at the SAME verdict head, such an entry is admitted again.
#: A pre-flight park (`Train.preflight`) of any step other than the holder's. A body
#: patch moves no head, so the park's cause can be cured at the same verdict;
#: `train_add` re-runs the pre-flight at the add (`Train.preflight_entry`) and
#: refuses while the cause holds, the drain's batch pre-flight does the same.
PREFLIGHT_PARK = "PRE-FLIGHT"

#: Carry 15 (tvofi 2026-11-01, production-share ruling): a record pull request
#: merges only in a stamp's batch, never singly. Record = every changed path is
#: stamp.py's record class (`record_class_paths`: delivery rows, carries, plans)
#: or one of the programme's own records below (triage batches, the handover,
#: the round's rosters). The record/autofix branch is not judged here: it stays
#: `--bot-prs`'s, behind record_row.py's guard.
PROGRAMME_RECORD = re.compile(r"^dev/programme/(?:triage/[^/]+\.md|HANDOVER\.md|rosters/[^/]+\.json)$")
HELD_FOR_STAMP = "a record pull request (every changed path is a record) merges only in a stamp's batch"


def record_pr(paths: "list[str]") -> bool:
    """True when there is at least one path and every one is a record (carry 15)."""
    sys.path.insert(0, str(ROOT / "tools/release"))
    import stamp
    paths = [p for p in paths if p]
    return bool(paths) and all(stamp.record_class_paths([p]) or PROGRAMME_RECORD.match(p) for p in paths)
#: R11-HOTFIX-TRAIN-SKIP-READMIT: a skip the train's own CI wait timed out, or a
#: read at a head main or the branch moved off, is the environment's too -- but
#: only once the live head classifies GREEN and the verdict carries to it, which
#: `add` re-reads (`Train.readmit_refusal`); a real red carries no class.
READMIT_ON_GREEN = (CI_TIMEOUT, MAIN_MOVED, HEAD_MOVED)
READMIT_SAME_VERDICT = (HOLDER, BRANCH_POLICY, PREFLIGHT_PARK) + READMIT_ON_GREEN


class MainMoved(Stop):
    """A foreign merge moved origin/main under a head (or a proof) the train
    had settled. `--main-moved-tries` recovers it: the serial path re-carries
    onto the new main and waits CI again, the batch re-proves what is left on
    it -- every guard re-read at the new head. Past the bound it stops as a
    plain Stop always did."""

    def __init__(self, step: str, why: str) -> None:
        super().__init__(step, why, cls=MAIN_MOVED)


class HeadRed(Stop):
    """A head's required contexts concluded red (step "ci"): <red> the names, <head> the sha.
    Under --skip-bad a skip whose red holds GATE is the rejoin's candidate (`Train.rejoin`)."""

    def __init__(self, why: str, head: str, red: "list[str]") -> None:
        super().__init__("ci", why, cls=CI_TIMEOUT if red == ["TIMEOUT"] else None)
        self.head, self.red = head, red


def classified(s: Stop) -> str:
    """<why>, prefixed `[<class>] ` when the stop is one of the known shapes."""
    return f"[{s.cls}] {s.why}" if s.cls else s.why


# The one reader of the owner's recorded mandate, old path first (the TOOLS
# convention above).
GATE_PATHS = (".claude/workflows/budget_raise_gate.py", "tools/policy/budget_raise_gate.py")

# THE ONE OWNER of "is this pull request's head a fork's, is it an admitted
# outside pull request, which class is each path it changes, and is its class-O
# read the owner's" is tools/pr/outside.py (decision 0017). The train loads it
# by path, as it loads the mandate gate, and re-types none of it: no second
# definition of cross-repository, of the classes or of the outside-read line.
# The two calls it makes are `Train.fork_head` and `Train.outside_contract`.
OUTSIDE_PATH = "tools/pr/outside.py"
# What that contract executes or reads on our side. The train runs it only
# from files byte-equal to origin/main's own (`Train.outside_is_mains`): a
# seat checkout behind main is an old contract, and one ahead of it is nobody's.
OUTSIDE_MAIN_COPIES = (OUTSIDE_PATH, GATE_PATHS[-1], "dev/governance/config/outside_contributors.json",
                       ".github/CODEOWNERS", "tools/pr/app_approve.sh", "tools/policy/policy_lint.mjs",
                       "tests/closure.py")
FORK_REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


@functools.lru_cache(maxsize=None)
def _outside_gate():
    p = ROOT / OUTSIDE_PATH
    if not p.is_file():
        raise Stop("outside", f"{OUTSIDE_PATH} is not in this checkout, so whether a head is a fork's cannot "
                   "be read; an unread head is never taken for ours")
    import importlib.util
    spec = importlib.util.spec_from_file_location("outside", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@functools.lru_cache(maxsize=None)
def _mandate_gate():
    """budget_raise_gate.py, imported, never copied (fixer.md step 17): the
    grammar of a mandate, its scope sets, its window, the owner's pinned
    identity and the loose revocation are the gate's and live in no other
    file. The API plumbing in `Train._mandate_read` is the train's own
    because every command the train runs goes through `self.run`, which the
    self-test stubs; that is plumbing, not a second reading of the concept."""
    p = next((ROOT / c for c in GATE_PATHS if (ROOT / c).is_file()), None)
    if p is None:
        raise Stop("policy", f"budget_raise_gate.py is in no place the train looks "
                   f"({', '.join(GATE_PATHS)}), so no mandate can be read")
    import importlib.util
    spec = importlib.util.spec_from_file_location("budget_raise_gate", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# A fixture comment id for both self-tests (the run arms and the batch arms
# approve-and-mandate through these builders, so they read one shape).
MID = 4100000001


def policy_fixture_builders():
    """(gate module, owner_review, mandate, revoke) -- the objects the policy
    stop reads, built from the gate's own pinned constants so a fixture can
    never disagree with the pin it is checked against."""
    g = _mandate_gate()
    own = {"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE}

    def iso(dt: datetime.datetime) -> str:
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    def owner_review(sha: str, at: datetime.datetime, cite: bool = True, state: str = "APPROVED") -> dict:
        return {"user": own, "state": state, "commit_id": sha, "submitted_at": iso(at),
                "body": (f"Agent approval (the orchestrator, not {g.OWNER_LOGIN} in person) "
                         f"under mandate {MID}." if cite
                         else f"Approved: the policy change reads right.")}

    def mandate(at: datetime.datetime, scope: str = "all", from_min: int = -60, until_min: "int | None" = 60) -> dict:
        created = iso(at + datetime.timedelta(minutes=from_min))
        until = "programme-end" if until_min is None else iso(at + datetime.timedelta(minutes=until_min))
        return {"id": MID, "user": own, "created_at": created, "updated_at": created,
                "issue_url": f"https://api.github.com/repos/{g.DEFAULT_REPO}/issues/201",
                "body": f"MANDATE: agents may approve as {g.OWNER_LOGIN}, scope {scope}, "
                        f"from {created} until {until}"}

    def revoke(comment_id: int = MID) -> dict:
        return {"id": comment_id + 1, "user": own, "body": f"MANDATE REVOKED {comment_id}"}
    return g, owner_review, mandate, revoke


# The self-tests' budget worlds: {path: (text at the merge base, text at the
# head)}, None for an end the file is absent at. RAISE_FIXTURE is a real raise
# (a cap goes up); NEW_ROWS_FIXTURE is #2401's shape, a budget file that only
# gains rows, which budget_raise_gate reads as no raise at all.
RAISE_FIXTURE = {"tests/structure_budgets.json": ('{\n "m": 3\n}\n', '{\n "m": 4\n}\n')}
NEW_ROWS_FIXTURE = {"tests/ci_budgets.json": (
    '{\n "archscore.hub_solve_writes": 41,\n "reason": "r"\n}\n',
    '{\n "archscore.hub_solve_writes": 41,\n "archscore.shape_copies": 66,\n "reason": "new row"\n}\n')}
JUSTIFIED_BODY = ("## Summary\n\nRaise.\n\n## Raise justification\n\n- Payments tried: none left.\n"
                  "- Architecture score: dS +0.4 IMPROVES\n")


def noisy_driver_merge(d, files: "dict | None" = None, stale: bool = False) -> dict:
    """A repository at <d>, its own `origin`, holding one pull request whose
    clean merge of main ran a merge driver that writes to stderr, as this
    repository's drivers do: {"approved", "merged", "edited" (a branch commit on
    top of the merge), "stderr" (what the driver wrote)}. <stale>: the clone's
    origin/main is still the fork point. For a self-test that runs a program's
    own git runner, which `carry_fixture` cannot; the tick's uses it too."""
    from throwaway_git import throwaway_git_init
    env = throwaway_git_init(d, "-q", "-b", "main")

    def git(*a, err: bool = False) -> str:
        r = subprocess.run(["git", *a], cwd=d, env=env, capture_output=True, text=True, check=True)
        return r.stderr if err else r.stdout.strip()

    def commit(first: str, last: str, msg: str, more: "dict | None" = None) -> str:
        for f, text in {**(more or {}), "ledger": "\n".join([first, *"abcdefgh", last, ""])}.items():
            (Path(d) / f).parent.mkdir(parents=True, exist_ok=True)
            (Path(d) / f).write_text(text)
        git("add", "-A")
        git("commit", "-qm", msg)
        return git("rev-parse", "HEAD")

    git("config", "merge.noisy.driver", "echo noisy driver: resolved >&2; git merge-file %A %O %B")
    git("remote", "add", "origin", str(d))
    fork = commit("1", "1", "fork", {".gitattributes": "ledger merge=noisy\n", **(files or {})})
    git("checkout", "-qb", "pr")
    out = {"approved": commit("2", "1", "the pull request")}
    git("checkout", "-q", "main")
    commit("1", "3", "main moves")
    git("checkout", "-q", "pr")
    out["stderr"] = git("merge", "-q", "--no-ff", "-m", "Merge main", "main", err=True)
    out["merged"] = git("rev-parse", "HEAD")
    out["edited"] = commit("2", "4", "one more line")
    git("update-ref", "refs/remotes/origin/main", fork if stale else "main")
    return out


def carry_fixture(world: dict, argv: list[str]) -> "tuple[int, str] | None":
    """A stubbed `run`'s answer to approval_carries' git reads for an approval
    at world["carried"], a commit whose own diff the head left unchanged. None:
    not a read of that commit's carry."""
    a, tree = world.get("carried"), "7" * 40
    if not a:
        return None
    if argv[:2] == ["git", "cat-file"] or argv[:4] == ["git", "merge-base", "--is-ancestor", a]:
        return 0, ""
    if argv[:3] == ["git", "merge-base", "origin/main"]:
        return 0, "e" * 40 + "\n"
    if argv[:2] == ["git", "merge-tree"] and a in argv:
        return 0, tree + "\n"
    if argv[:2] == ["git", "rev-parse"] and argv[2].endswith("^{tree}"):
        return 0, tree + "\n"
    if argv[:2] == ["git", "diff"] and "--no-textconv" in argv:
        return 0, "+x\n"
    return None


def budget_fixture(budgets: "dict | None", argv: list[str], base: str) -> "tuple[int, str] | None":
    """A stubbed `run`'s answer to raise_hold's tree and blob reads from a
    budget world (above): the base tree is <base>, any other sha the head.
    None: not a read this world answers."""
    if not budgets:
        return None
    if argv[:4] == ["git", "ls-tree", "-r", "--name-only"]:
        end = 0 if argv[4] == base else 1
        return 0, "".join(f"{p}\n" for p, ends in budgets.items() if ends[end] is not None)
    if argv[:2] == ["git", "show"] and ":" in argv[2]:
        sha, path = argv[2].split(":", 1)
        if path in budgets:
            text = budgets[path][0 if sha == base else 1]
            return (0, text) if text is not None else (128, f"fatal: path '{path}' does not exist in '{sha}'")
    return None


# THE LIVE QUEUE (R10-TRAIN-UPGRADE; tvofi, 2026-10-24: "sequence multiple batches
# on the same train, as well as loading more PRs on an already running train").
# One state dir holds one train. Every file below is read and written only under
# QUEUE_LOCK, an fcntl.flock taken in this process (never the shell's flock(1),
# which macOS lacks): `add` appends to the spool while a train holds QUEUE_OPEN,
# and the train drains the spool BETWEEN batches only -- a batch in proof is never
# mutated -- each drain becoming its next batch. The train's close is a final
# drain that found nothing, under the same lock, so an entry is either drained or
# met by no open queue (and then starts a train itself): none is accepted unseen.
QUEUE_LOCK = "queue.lock"            # the flock every reader and writer below takes
QUEUE_OPEN = "queue.open"            # the live train's pid: the queue accepts adds
QUEUE_SPOOL = "queue-add.jsonl"      # one entry per line, appended by `add`
QUEUE_PENDING = "queue.pending.json"  # the PRs still to run (running and later batches), read by review_packet
QUEUE_SEEN = "queue.seen.json"        # every PR the live train held: {pr: {verdict, state[, class]}}
ADD_SETTLE_SECONDS = 10              # how long `add` waits on a train.sh starting, or one closing


# THE BLAST RANK (R11-TRAIN-THROUGHPUT-P2, carries 8ffdacdb and 8f089ac0; owner
# order tvofi 2026-12-12). The ruleset is not strict, so a merge stales another
# open pull request only when git's merge of the new main with its head
# conflicts, with this clone's claimnotes/ledgermerge drivers applied: that PR
# must absorb main, which drops its CI proof and, for a content conflict
# (`dirty_repair`), its merge verdict. Inside a tier the train lands first the
# entry whose merge does that to the fewest others, and walks the order into
# one batch whose accumulated tip every entry merges onto clean.

class BlastOracle:
    """`onto(tip, head)` -> (the merge commit, or None on a conflict; the
    conflicted paths): `git merge-tree --write-tree` with this clone's merge
    drivers, the tree committed so the next merge can build on it. Memoised:
    a pair is asked once per oracle. Raises RuntimeError when git cannot
    answer, never reads a failure as clean."""

    def __init__(self, run):
        self.run, self.memo = run, {}

    def onto(self, tip: str, head: str) -> "tuple[str | None, list[str]]":
        if (tip, head) not in self.memo:
            code, o = self.run(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", tip, head])
            lines = [x.strip() for x in o.splitlines() if x.strip()]
            if code not in (0, 1) or not lines or not is_sha(lines[0]):
                raise RuntimeError(f"merge-tree {tip[:8]} {head[:8]}: rc {code} {o.strip()[-160:]}")
            if code:
                self.memo[(tip, head)] = (None, sorted(set(lines[1:])))
            else:
                c, m = self.run(["git", "-c", "user.name=blast", "-c", "user.email=blast@invalid",
                                 "commit-tree", lines[0], "-p", tip, "-p", head, "-m", "blast tip"])
                if c or not is_sha(m.strip()):
                    raise RuntimeError(f"commit-tree {lines[0][:8]}: rc {c} {m.strip()[-160:]}")
                self.memo[(tip, head)] = (m.strip(), [])
        return self.memo[(tip, head)]


def blast_sets(onto, main: str, prs: dict, cands) -> dict:
    """{a: {"hard": [b...], "soft": [b...]}} for each candidate a. HARD: the
    open pull requests b that merge clean onto main but conflict once a is
    on it (`onto`, drivers applied). SOFT: the others sharing a changed file
    with a. Two heads sharing no changed file cannot conflict, so only a
    shared file is merged. <prs> maps a number to {"head", "files"}."""
    clean = {n: onto(main, p["head"])[0] is not None for n, p in prs.items()}
    out = {}
    for a in cands:
        tip = onto(main, prs[a]["head"])[0]
        hard, soft = [], []
        for b in sorted(prs):
            if b == a or not set(prs[a]["files"]) & set(prs[b]["files"]):
                continue
            if tip and clean[b] and onto(tip, prs[b]["head"])[0] is None:  # mut:blast-hard
                hard.append(b)
            else:
                soft.append(b)
        out[a] = {"hard": hard, "soft": soft}
    return out


def blast_key(n: int, prs: dict, inter: dict) -> tuple:
    """The rank inside a tier (the caller's outer key, never crossed): hard
    blast over the ready and near-ready pull requests, then over every open
    one, then soft, then roster dependents unblocked (more first). Ties keep
    the caller's order (arrival in the train, number in `order`)."""
    hard = inter[n]["hard"]
    return (sum(1 for b in hard if prs[b].get("state") in ("ready", "near")),  # mut:blast-key
            len(hard), len(inter[n]["soft"]), -int(prs[n].get("dependents") or 0))


def blast_batch(onto, main: str, heads: dict, ranked) -> "tuple[list, str, dict]":
    """(batch, its tip, {left out: the conflicted paths}): <ranked> walked
    onto main+A1+A2...; an entry conflicting with the accumulated tip is
    left out, so main moves once for a batch no member of which breaks
    another."""
    tip, batch, left = main, [], {}
    for n in ranked:
        new, files = onto(tip, heads[n])
        if new is None:  # mut:blast-tip
            left[n] = files
            continue
        tip = new
        batch.append(n)
    return batch, tip, left


def blast_replay(run, since: str, until: str, watch: "list[int]", out=print) -> dict:
    """`blast-replay`: <watch>'s re-merges and lost merge verdicts over the main
    moves in [since, until], under the realized order (what drain_order landed)
    and under the blast order re-sequencing the same merges. Rules, stated:
    - a watched PR keeps its head live at <since> (its first head when opened
      later); a move OWES it a re-merge when GitHub's merge of that head with the
      new tip (`conflicts`) leaves a path conflicted that its last re-merge did
      not; that re-merge LOSES its verdict when a merge verdict on verdict/<pr>
      is committed by then and a path is no claim file (`dirty_repair`'s rule);
    - a move with no PR (a stamp, a bot push) keeps its slot; at a PR slot the
      blast order takes, among the PRs merged later in the window holding a
      merge verdict by then and merging clean onto the simulated tip, the least
      (tier, `blast_key`) over those PRs and the unmerged watched ones, ties in
      realized order; a merged PR's content is its merged head.
    Returns {"old": {pr: [re-merges, lost]}, "new": ..., "seq_old", "seq_new"}."""
    import churn_guard
    import roster_lib
    import topic_grammar  # the merge-subject grammar's one owner, shared with round_metrics.merge_rows
    when = lambda iso: datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()  # noqa: E731

    def git(*a: str) -> str:
        code, o = run(["git", *a])
        if code:
            raise RuntimeError(f"git {' '.join(a[:2])}: {o.strip()[-160:]}")
        return o
    t0, t1 = when(since), when(until)
    moves = []
    for ln in git("log", "--first-parent", "--format=%H %ct %P%x09%s", "origin/main").splitlines():
        meta, _, subj = ln.partition("\t")
        sha, ct, *par = meta.split()
        if float(ct) < t0:
            break
        mm = topic_grammar.MERGE_SUBJECT.match(subj)
        if float(ct) <= t1:
            moves.append({"sha": sha, "t": float(ct), "pr": int(mm[1]) if mm and len(par) > 1 else None,
                          "branch": mm[2] if mm else None, "head": par[1] if len(par) > 1 else sha})
    moves.reverse()
    if not moves:
        raise RuntimeError("no main move in the window")
    base0 = git("rev-parse", moves[0]["sha"] + "^1").strip()
    nums = sorted({m["pr"] for m in moves if m["pr"]} | set(watch))
    refs = {r.strip(): s for s, _, r in (ln.partition("\t") for ln in git(
        "ls-remote", "origin", *[f"refs/heads/verdict/{n}" for n in nums],
        *[f"refs/pull/{n}/head" for n in watch]).splitlines())}
    git("fetch", "-q", "--no-tags", "origin", *refs.values())
    verdicts = {}
    for n in nums:
        tip = refs.get(f"refs/heads/verdict/{n}")
        rows = [(float(ct), churn_guard.parse_verdict(s)) for ct, _, s in
                (ln.partition("\t") for ln in (git("log", "--format=%ct%x09%s", tip).splitlines() if tip else []))]
        verdicts[n] = sorted(ct for ct, v in rows if v and v[0] == "merge")
    holds = lambda n, t: any(ct <= t for ct in verdicts.get(n, []))  # noqa: E731
    h0 = {}
    for n in watch:
        chain = [ln.split() for ln in git("log", "--first-parent", "--format=%H %ct", "-n", "400",
                                          refs[f"refs/pull/{n}/head"]).splitlines()]
        before = [h for h, ct in chain if float(ct) < t0]
        h0[n] = before[0] if before else chain[-1][0]
    try:
        rref = roster_lib.reader_ref(str(ROOT), None)
        roster, crit = roster_lib.show_roster(str(ROOT), rref), roster_lib.critical_path_groups(str(ROOT), rref) or set()
    except Exception:
        roster, crit = {"groups": []}, set()
    tier = {}
    for m in moves:
        if m["pr"]:
            gid = roster_lib.group_for_branch(roster, m["branch"] or "") or roster_lib.group_for_pr(roster, m["pr"])
            tier[m["pr"]] = roster_lib.dispatch_rank(roster, gid, crit) if gid else roster_lib.RANK_OTHER
    files = {}

    def changed(h: str) -> "list[str]":
        if h not in files:
            files[h] = git("diff", "--no-renames", "--name-only", f"{base0}...{h}").split()
        return files[h]
    oracle = BlastOracle(run)
    rank = {m["sha"]: i for i, m in enumerate(moves)}
    claim_attr = lambda f: git("check-attr", "merge", "--", f).strip().endswith(": claimnotes")  # noqa: E731

    def simulate(blast: bool):
        tip, seq, merged = base0, [], set()
        seen = {p: set(conflicts(run, tip, h0[p]) or []) for p in watch}
        counts = {p: [0, 0] for p in watch}
        left = list(moves)
        for i, slot in enumerate(moves):
            mv = slot
            if blast and slot["pr"]:
                pool = [m for m in left if m["pr"] and oracle.onto(tip, m["head"])[0] is not None]
                cands = [m for m in pool if m is slot or holds(m["pr"], slot["t"])] or pool[:1]
                mv = cands[0] if cands else next(m for m in left if m["pr"])
                if len(cands) > 1:
                    prs = {m["pr"]: {"head": m["head"], "files": changed(m["head"]), "state": "ready"} for m in cands}
                    prs.update({p: {"head": h0[p], "files": changed(h0[p]),
                                    "state": "near" if holds(p, slot["t"]) else "open"}
                                for p in watch if p not in merged and p not in prs})
                    inter = blast_sets(oracle.onto, tip, prs, [m["pr"] for m in cands])
                    mv = min(cands, key=lambda m: (tier[m["pr"]], blast_key(m["pr"], prs, inter), rank[m["sha"]]))
            left.remove(mv)
            seq.append(mv["pr"] or mv["sha"][:8])
            new = mv["sha"] if not blast else oracle.onto(tip, mv["head"])[0]
            if new is None:
                raise RuntimeError(f"slot {i}: {mv['sha'][:8]} conflicts with the simulated tip")
            tip = new
            if mv["pr"] in counts:
                merged.add(mv["pr"])
            for p in watch:
                if p in merged:
                    continue
                now = set(conflicts(run, tip, h0[p]) or [])
                added = now - seen[p]
                if added:
                    counts[p][0] += 1
                    counts[p][1] += bool(holds(p, slot["t"]) and "does not carry" in dirty_repair(
                        sorted(added), [f for f in added if claim_attr(f)]))
                    seen[p] = now
        return counts, seq
    old, seq_old = simulate(False)
    new, seq_new = simulate(True)
    out(f"BLAST-REPLAY {since} .. {until}: {len(moves)} main moves, base {base0[:10]}")
    out("ORDER old " + " ".join(f"#{s}" if isinstance(s, int) else s for s in seq_old))
    out("ORDER new " + " ".join(f"#{s}" if isinstance(s, int) else s for s in seq_new))
    for p in watch:
        out(f"PR #{p} head {h0[p][:8]}: old re-merges={old[p][0]} verdicts-lost={old[p][1]}; "
            f"new re-merges={new[p][0]} verdicts-lost={new[p][1]}")
    return {"old": old, "new": new, "seq_old": seq_old, "seq_new": seq_new}


def queue_batches(raw) -> "list[list[dict]]":
    """The queue file as batches, in order: a list of entries is ONE batch (the
    format every caller wrote before, run exactly as before); a list of
    non-empty lists of entries is several. A pull request in two places, or
    any other shape, is a ValueError naming the rule."""
    if isinstance(raw, list) and raw and all(isinstance(b, list) for b in raw):
        if not all(b and all(isinstance(e, dict) for e in b) for b in raw):
            raise ValueError("queue: every batch is a non-empty list of entries")
        batches = [list(b) for b in raw]
    elif isinstance(raw, list) and all(isinstance(e, dict) for e in raw):
        batches = [list(raw)]
    else:
        raise ValueError("queue: a list of entries (one batch) or a list of lists of entries (batches, in order)")
    try:
        prs = [int(e["pr"]) for b in batches for e in b]
    except (KeyError, TypeError, ValueError):
        raise ValueError("queue: every entry names its pull request as an integer `pr`") from None
    twice = sorted({n for n in prs if prs.count(n) > 1})
    if twice:
        raise ValueError(f"queue: {', '.join('#%d' % n for n in twice)} queued twice; a pull request lands once")
    return batches


@contextlib.contextmanager
def queue_lock(state: Path):
    state.mkdir(parents=True, exist_ok=True)
    with open(state / QUEUE_LOCK, "a") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


# PC-1113-16 (carry 5 (b); 2026-11-14T00:57Z): with a train live under one state
# dir, an automatic add started a second in the default state dir, because the
# pidfile and QUEUE_LOCK are per state dir. One train per repository: a train on
# main holds REPO_TRAINS/<owner>__<name> under an exclusive flock for its whole
# life (the kernel drops it with the process, so no stale holder survives a
# kill) and writes "<pid> <state dir>" into it; a second train on main for the
# repository is refused whatever its state dir; `add --auto` and `sweep` given
# no --state-dir read the live train's dir from it (`resolve_state_dir`).
REPO_TRAINS = "merge_train.repos"


def state_root() -> Path:
    return Path(os.environ.get("HPO_STATE_DIR") or os.path.expanduser("~/.local/state/hpo"))


def repo_train_file(repo: str) -> Path:
    """The repository's train lock, beside the default state dir."""
    return state_root() / REPO_TRAINS / repo.replace("/", "__")


@contextlib.contextmanager
def repo_train(repo: str, state: "str | Path"):
    """Hold <repo>'s train lock while the body runs: yields None, or, when another
    process holds it, the refusal naming that train's pid and state dir."""
    f = repo_train_file(repo)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.touch(exist_ok=True)
    with open(f, "r+") as fh:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)  # mut:repolock
        except OSError:
            yield f"one train per repository: a live train holds {repo} ({fh.read().strip() or 'unread'})"
            return
        fh.truncate(0)
        fh.write(f"{os.getpid()} {os.path.abspath(state)}\n")
        fh.flush()
        try:
            yield None
        finally:  # the content is left: `live_train_dir` reads it only under a holder, who truncated it
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def live_train_dir(repo: str) -> "str | None":
    """The state dir of <repo>'s live train, None when no train holds its lock."""
    try:
        fh = open(repo_train_file(repo))
    except OSError:
        return None
    with fh:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_SH | fcntl.LOCK_NB)
        except OSError:
            held = fh.read().split(" ", 1)
            return held[1].strip() or None if len(held) == 2 else None
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
        return None


def resolve_state_dir(a) -> str:
    """--state-dir as given; else, for `add --auto` and `sweep`, the live train's
    (`live_train_dir`); else the default under state_root()."""
    if a.state_dir is not None:
        return a.state_dir
    live = live_train_dir(a.repo) if a.cmd == "sweep" or (a.cmd == "add" and a.auto) else None
    return live or str(state_root() / "merge_train")


def read_pid(path: Path) -> "int | None":
    try:
        return int(path.read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return None


def pid_alive(pid: "int | None") -> bool:
    if not pid:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def spool_read(state: Path) -> "tuple[list[dict], list[str]]":
    """(entries, unreadable lines) of the spool; call it under the lock."""
    try:
        text = (state / QUEUE_SPOOL).read_text()
    except OSError:
        return [], []
    good, bad = [], []
    for ln in text.splitlines():
        try:
            e = json.loads(ln)
            int(e["pr"])
            good.append(e)
        except (ValueError, TypeError, KeyError):
            if ln.strip():
                bad.append(ln)
    return good, bad


def spool_append(state: Path, entry: dict) -> None:
    """Append one entry; call it under the lock."""
    with open(state / QUEUE_SPOOL, "a") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


def spool_line_pr(ln: str) -> "int | None":
    """The pull request a spool line names, or None (unreadable)."""
    try:
        return int(json.loads(ln)["pr"])
    except (ValueError, TypeError, KeyError):
        return None


def spool_rewrite(state: Path, lines: "list[str]") -> None:
    """Replace the spool with <lines>, unreadable ones kept where they were;
    call it under the lock. Written aside and renamed, so a reader never sees
    half a spool."""
    tmp = state / (QUEUE_SPOOL + ".tmp")
    tmp.write_text("".join(ln + "\n" for ln in lines))
    os.replace(tmp, state / QUEUE_SPOOL)


def spool_order(state: Path) -> str:
    """The spool's order, READ BACK from the file (P112); call it under the lock."""
    return " ".join("#%d" % int(e["pr"]) for e in spool_read(state)[0]) or "(empty)"


def spool_edit(t: "Train", pr: int, op: str) -> int:
    """`add --front <pr>` (op "front") on a spooled pull request, or `add --remove
    <pr>` (op "remove"): reorder or drop its spool line under QUEUE_LOCK, every
    other line byte-identical and in order (P112: #2753 reordered and #2804
    removed by hand edits). Each prints the spool order read back. A pull
    request not in the spool is refused (rc 1) and the spool is not written."""
    with queue_lock(t.state):
        return spool_edit_locked(t, pr, op)


def spool_edit_locked(t: "Train", pr: int, op: str) -> int:
    """`spool_edit`'s body; call it under the lock."""
    try:
        raw = (t.state / QUEUE_SPOOL).read_text().splitlines()
    except OSError:
        raw = []
    mine = [ln for ln in raw if spool_line_pr(ln) == pr]
    if not mine:
        t.log(f"{op.upper()} REFUSED #{pr}: not in the live train's spool ({QUEUE_SPOOL}); "
              f"nothing changed; spool: {spool_order(t.state)}")
        return 1
    rest = [ln for ln in raw if spool_line_pr(ln) != pr]
    if op == "front":  # the line keeps first place at the drain too (`Train.drain_order`)
        mine = [json.dumps({**json.loads(ln), "front": True}, sort_keys=True) for ln in mine]
    spool_rewrite(t.state, (mine + rest) if op == "front" else rest)
    t.log(f"{'FRONT' if op == 'front' else 'REMOVED'} #{pr}: spool read back: {spool_order(t.state)}")
    return 0


def bus_registry() -> Path:
    """bus.sh's worker registry, `$S/dispatched`, where `S=${HPO_BUS_STATE:-$HOME/.zcode/bus}`."""
    return Path(os.environ.get("HPO_BUS_STATE") or Path.home() / ".zcode" / "bus") / "dispatched"


def dispatch_order(registry: str, pr: int, head: str, nonce: str) -> "tuple[str, int] | None":
    """(utc, line index) of <nonce>'s FIRST record for <pr> at <head> in bus.sh's
    registry (`<pr> <head> <reviewer> <nonce> <utc> <model>`), its mint: a
    `--nonce` re-record later is the same dispatch. None when no such record
    exists or it predates the utc field. The registry is append-only, so the
    index orders a same-second pair. A mint with no time is not dated by a
    later re-record: the dispatch happened before that."""
    for i, ln in enumerate(registry.splitlines()):
        f = ln.split() + ["", ""]  # a short line reads as empty fields, never an IndexError
        if f[:2] == [str(pr), head] and f[3] == nonce:
            try:  # bus.sh writes `date -u +%FT%TZ`; anything else is no time
                datetime.datetime.strptime(f[4], "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                return None
            return f[4], i
    return None


def stale_merge(pr: int, head: str, merge: "str | None", blocked: "list[str | None]", registry: str) -> "str | None":
    """P393 (triage batch 127): the merge verdict at <head>, nonce <merge>, is
    refused when a blocked verdict at the same head carries a different nonce
    dispatched after it (a later reviewer's finding stands), and refused with
    the reason when either dispatch time is missing. A blocked verdict posted
    under the merge's own nonce is that reviewer's revision; None admits."""
    for b in blocked:
        if merge is not None and b == merge:
            continue
        mt = dispatch_order(registry, pr, head, merge) if merge else None
        bt = dispatch_order(registry, pr, head, b) if b else None
        if mt is None or bt is None:
            return (f"stale merge verdict undecidable: a blocked verdict at {head[:12]} carries nonce "
                    f"{(b or 'none')[:8]} and the merge verdict {(merge or 'none')[:8]}; "
                    f"{'the merge' if mt is None else 'the blocked'} verdict's dispatch time is not in "
                    f"bus.sh's registry ({bus_registry()})")
        if mt < bt:
            return (f"stale merge verdict: its nonce {merge[:8]} was dispatched at {mt[0]}, before the blocked "
                    f"verdict's {b[:8]} at {bt[0]}, at the same head {head[:12]}: the later finding stands")
    return None


def already_held(pr: int, verdict: "str | None", seen: dict, spooled: "set[int]",
                 live_head=None) -> "str | None":
    """THE admission rule `add` (`train_add`) and the drain (`Train.queue_take`)
    both apply (P129, P189, P291): None admits <pr> at <verdict>, else why it
    is ALREADY held. `seen` is the live train's record (QUEUE_SEEN): per pull
    request the verdict it entered at and its state -- `pending` (still to run:
    the running or a later batch), `merged`, `ran` (a batch completed it
    without a merge, a rehearsal) or `skipped` (with the skip class). Held: a
    spooled entry, a pending one, one this train merged or ran, and one it
    skipped at this same verdict -- unless that skip's class is the
    environment's (READMIT_SAME_VERDICT). A skipped entry at a new verdict is
    admitted: a skip is not pending. P690: nor is one skipped at this verdict
    whose recorded skipped head is no longer the pull request's head
    (`live_head()`, read only then): a merge-main bot push or a clean main merge
    moved it, and `admit_add`'s carry rule decides whether the verdict reaches
    the new head. A record with no head, or an unread live head, holds as before."""
    if pr in spooled:
        return "spooled for the live train's next batch"
    rec = seen.get(str(pr))
    if rec is None:
        return None
    state = rec.get("state")
    if state == "pending":
        return "still to run in this train"
    if state == "skipped":
        if str(verdict or "") != str(rec.get("verdict") or ""):
            return None
        if rec.get("class") in READMIT_SAME_VERDICT:
            return None
        now = live_head() if live_head is not None and is_sha(rec.get("head") or "") else None
        if is_sha(now or "") and now != rec["head"]:
            return None
        return (f"skipped by this train at this same verdict {str(verdict)[:12]}"
                + (f" [{rec['class']}]" if rec.get("class") else "") + "; a new verdict head re-admits it")
    return "merged by this train" if state == "merged" else "run by this train"


def skipped_head(s: Stop, item: dict) -> "str | None":
    """The head a skipped entry stopped at, for `Train.skip`'s QUEUE_SEEN record
    (P690): a HeadRed's own head, else the recarry head the entry carried
    (`rc_head`), else None -- a record with no head keeps the same-verdict hold."""
    return getattr(s, "head", None) or item.get("rc_head")


def queue_seen_read(state: Path) -> dict:
    """The live train's QUEUE_SEEN; call it under the lock. A train started
    before the file existed wrote QUEUE_PENDING only: read those as pending."""
    try:
        return json.loads((state / QUEUE_SEEN).read_text())
    except (OSError, ValueError):
        pass
    try:
        return {str(int(n)): {"state": "pending"} for n in json.loads((state / QUEUE_PENDING).read_text())}
    except (OSError, ValueError, TypeError):
        return {}


def queue_seen_write(state: Path, seen: dict) -> None:
    """QUEUE_SEEN and the QUEUE_PENDING view derived from it; call it under the lock."""
    (state / QUEUE_SEEN).write_text(json.dumps(seen, indent=2, sort_keys=True) + "\n")
    (state / QUEUE_PENDING).write_text(
        json.dumps(sorted(int(n) for n, r in seen.items() if r.get("state") == "pending")) + "\n")


def launch_detached(argv: "list[str]", state: Path) -> "tuple[int, str]":
    """Start train.sh detached (its own session: `add` returns, the train goes
    on) and wait up to ADD_SETTLE_SECONDS for it to take train.pid. (pid, "")
    once it holds it; (0, <its output's tail>) when it exited first -- a
    refusal of train.sh's own -- or never took it."""
    log = state / "add-launch.log"
    with open(log, "w") as fh:
        p = subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=fh,
                             stderr=subprocess.STDOUT, start_new_session=True)
    end = time.monotonic() + ADD_SETTLE_SECONDS
    while time.monotonic() < end and p.poll() is None and read_pid(state / "train.pid") != p.pid:
        time.sleep(0.1)
    if read_pid(state / "train.pid") == p.pid and p.poll() is None:
        return p.pid, ""
    tail = (log.read_text(errors="replace").strip().splitlines() or ["(no output)"])[-1]
    return 0, f"rc {p.poll()}: {tail[:200]}"


def detach(argv: "list[str]", log: Path) -> str:
    """Start <argv> in its own session, stdin DEVNULL, stdout and stderr appended
    to <log>, no other fd inherited: never a PIPE, on which `Train._run` would
    wait for EOF. "" once started, else why."""
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "a") as fh:
            subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
                             start_new_session=True, close_fds=True)
    except OSError as e:
        return f"{e.__class__.__name__}: {e}"
    return ""


def is_draft(t: "Train", pr: int) -> bool:
    return t.out("gh", "pr", "view", str(pr), "--repo", t.repo, "--json", "isDraft", "--jq", ".isDraft") == "true"


def undraft(t: "Train", pr: int, h: str, item: dict) -> None:
    """Merge step, after the verdict carry, CI, row, tree grade and approval:
    undraft a head RECORDED AS A DRAFT AT ADMISSION (`item["draft"]`, set by
    `add`). A head drafted after admission is left alone. Stops, never
    continues, when `gh pr ready` fails or the head is a draft again."""
    if not item.get("draft") or not is_draft(t, pr):
        return
    t.log(f"UNDRAFT #{pr} {h[:12]}")
    code, said = t.run(["gh", "pr", "ready", str(pr), "--repo", t.repo])
    if code:
        raise Stop("undraft", f"gh pr ready #{pr} failed: {said.strip()[-160:]}")
    if is_draft(t, pr):
        raise Stop("undraft", f"#{pr} is a draft again after gh pr ready")


STILL_DRAFT = re.compile(r"still a draft", re.I)
ROLLUP_PENDING = ("QUEUED", "IN_PROGRESS", "PENDING", "WAITING", "REQUESTED")


def rollup_states(entries) -> "dict[str, str]":
    """One state per context of a `statusCheckRollup`, never by list order
    (P608: #3445 listed four FAILURE gates then an older SUCCESS last, and
    last-listed-wins read green while GitHub blocked on the red). A context
    with any unfinished entry is PENDING; otherwise the entry newest by
    `completedAt`, else `startedAt`, stands (an equal stamp keeps the later
    listed entry)."""
    best: dict = {}
    pending: set = set()
    for i, c in enumerate(entries):
        name = c.get("name") or c.get("context") or "?"
        state = (c.get("conclusion") or c.get("state") or c.get("status") or "").upper()
        if (c.get("status") or state).upper() in ROLLUP_PENDING or state in ROLLUP_PENDING:
            pending.add(name)
        # GitHub's zero time (0001-...) on an unfinished run is no stamp
        stamps = [x for x in (c.get("completedAt"), c.get("startedAt")) if x and not x.startswith("0001")]
        stamp = stamps[0] if stamps else ""
        if name not in best or (stamp, i) >= best[name][0]:
            best[name] = ((stamp, i), state)
    return {n: ("PENDING" if n in pending else v[1]) for n, v in best.items()}


def rollup_red_after_pass(entries, name: str) -> bool:
    """True when every `name` entry that passed AND the newest failed one carry a
    stamp (`completedAt`, else `startedAt`) and the failure is strictly newer than
    every pass: a red that landed after the last green, never a deferral."""
    def stamp(c):
        xs = [x for x in (c.get("completedAt"), c.get("startedAt")) if x and not x.startswith("0001")]
        return xs[0] if xs else ""
    passes, fails = [], []
    for c in entries:
        if (c.get("name") or c.get("context") or "?") != name:
            continue
        st = (c.get("conclusion") or c.get("state") or c.get("status") or "").upper()
        (passes if st == "SUCCESS" else fails if st in POLICY_RED else []).append(stamp(c))
    return bool(fails and passes and all(passes) and all(fails) and max(fails) > max(passes))


APPROVER_BOT = "hpo-approver[bot]"
WAIT_GATES = (GATE, RAISE_GATE)


def post_approval_wait(t: "Train", pr: int, head: str, poll: float, budget_s: float) -> int:
    """`add --wait-post-approval`: block until <head> may be added. Polls every
    <poll> s (t.sleep) for the approver App's `Fix review: merge <head>` comment
    and its APPROVED review at <head>; `refs/pull/<pr>/head` must still be
    <head> (else `HEAD MOVED, not adding`, rc 1); then every `gate` /
    RAISE_GATE run started at or after the approval's submitted_at must have
    completed -- a run that started before it does not count, and none yet is
    a wait. Red (failure/cancelled) -> `GATE RED AFTER APPROVAL`, rc 2. Green:
    `gh pr ready` on a draft, rc 0. <budget_s> spent (t.clock) -> `WAIT BUDGET
    SPENT`, rc 3."""
    start = t.clock()
    while True:
        code, ref = t.run(["gh", "api", f"repos/{t.repo}/git/ref/pull/{pr}/head", "--jq", ".object.sha"])
        if code == 0 and ref.strip() != head:
            t.log(f"HEAD MOVED, not adding #{pr}: refs/pull/{pr}/head is {ref.strip()[:12]}, not {head[:12]}")
            return 1
        why = "the ref could not be read" if code else ""
        if not why:
            try:
                revs = t._reviews(pr, "the post-approval wait")
            except Stop as s:
                revs, why = [], s.why
            at = max((r.get("submitted_at") or "" for r in revs if (r.get("user") or {}).get("login") == APPROVER_BOT
                      and r.get("state") == "APPROVED" and r.get("commit_id") == head), default="")
            code, cs, _ = t.pages(f"repos/{t.repo}/issues/{pr}/comments")
            said = code == 0 and any((c.get("user") or {}).get("login") == APPROVER_BOT
                                     and (c.get("body") or "").startswith(f"Fix review: merge {head}") for c in cs)
            runs = t._check_runs(head) or []
            mine = [c for c in runs if c.get("name") in WAIT_GATES and at and (c.get("started_at") or "") >= at]
            if not (at and said):
                why = why or "no approval review and verdict comment at the head yet"
            elif any(c.get("status") == "completed" and c.get("conclusion") in ("failure", "cancelled") for c in mine):
                t.log(f"GATE RED AFTER APPROVAL, not adding #{pr}")
                return 2
            elif not mine or any(c.get("status") != "completed" for c in mine):
                why = "the gate re-run after the approval has not completed"
            else:
                if is_draft(t, pr) and t.run(["gh", "pr", "ready", str(pr), "--repo", t.repo])[0]:
                    t.log(f"gh pr ready #{pr} failed, not adding")
                    return 2
                return 0
        if t.clock() - start >= budget_s:
            t.log(f"WAIT BUDGET SPENT for #{pr}: {why}; not adding")
            return 3
        t.log(f"WAIT #{pr}: {why}")
        t.sleep(poll)


def train_add(t: "Train", item: dict, train_argv: "list[str]", launch=launch_detached,
              settle: float = ADD_SETTLE_SECONDS, front: bool = False, ready: "list[dict] | None" = None,
              only: bool = False) -> int:
    """`add`: load one verdicted pull request into the state dir's live train,
    or start that train. Under QUEUE_LOCK, in order: a pull request already in
    the live train's running or later batches, or already spooled, is a no-op
    (`ALREADY`, rc 0 -- a backstop sweep calls this safely; `already_held`, the
    drain's rule too, so the two never disagree); `Train.admit_add`
    must pass (`ADD REFUSED #<pr> <rule>: <why>`, rc 1); a live train gets the
    entry in its spool, which it drains as its NEXT batch (`ADDED`); with none,
    `<train_argv> --queue <file>` starts one over the entry (and anything a
    stopped train left spooled), the lock held until train.sh owns train.pid,
    so a concurrent add finds it live (`STARTED`), in `Train.drain_order` (P312,
    the live drain's order). A train.sh still closing is
    waited out, never raced: one train per state dir. rc 2: no train could start.
    <front> (`add --front`, P112): the entry goes FIRST in the next batch -- a
    spooled one is moved there (`spool_edit`), a new one is spooled or queued
    first -- and the spool order is printed read back.
    Carry 15: a record pull request outside a `--stamp` add is HELD-FOR-STAMP,
    rc 0, nothing added. Carry 14: a started train's first batch is every
    ready pull request (`Train.ready_batch`; <ready>, the sweep's queue), unless
    <only> (`add --only`): then it is the entry and the spooled leftovers alone.
    An entry the live train skipped at this verdict for the environment's cause
    is re-read first (`Train.readmit_refusal`), refused while that cause holds."""
    if os.environ.get("HPO_SEAT_GEN"):  # a superseded seat's lingering job adds nothing
        import seat_gen
        gen_rc, gen_msg = seat_gen.check_env()
        if gen_rc:
            t.log(f"ADD REFUSED #{item.get('pr')} {gen_msg}")
            return 1
    pr = item.get("pr")
    stamp_why = t.held_for_stamp(int(pr)) if str(pr).isdigit() else None
    if stamp_why:
        t.log(f"HELD-FOR-STAMP #{pr}: {stamp_why}; nothing added")
        return 0
    with queue_lock(t.state):
        live = read_pid(t.state / QUEUE_OPEN)
        live = live if pid_alive(live) else None
        spooled, _bad = spool_read(t.state)
        if front and str(pr).isdigit() and int(pr) in {int(e["pr"]) for e in spooled}:
            return spool_edit_locked(t, int(pr), "front")
        held = (already_held(int(pr), item.get("verdict"), queue_seen_read(t.state) if live else {},
                             {int(e["pr"]) for e in spooled}, lambda: t.live_head(int(pr)))
                if str(pr).isdigit() else None)
        if held:
            t.log(f"ALREADY #{pr}: {held} ({'live train pid %d' % live if live else 'no live train'}); nothing added")
            return 0
        why = t.admit_add(item)
        if not why and live and str(pr).isdigit():
            why = t.readmit_refusal(item, queue_seen_read(t.state).get(str(pr)) or {})
        if why:
            t.log(f"ADD REFUSED #{pr} {why}")
            return 1
        entry = {k: item[k] for k in ("pr", "verdict", "verdict_comment", "issues", "priority") if item.get(k) is not None}
        entry["pr"] = int(pr)
        if is_draft(t, int(pr)):
            entry["draft"] = True
        if front:
            entry["front"] = True
        if live:
            spool_append(t.state, entry)
            if front:
                raw = (t.state / QUEUE_SPOOL).read_text().splitlines()
                spool_rewrite(t.state, raw[-1:] + raw[:-1])
            t.log(f"ADDED #{pr} to the live train (pid {live}); it joins the batch after the one running"
                  + (f"; spool read back: {spool_order(t.state)}" if front else ""))
            return 0
        end = time.monotonic() + settle
        while pid_alive(read_pid(t.state / "train.pid")) and time.monotonic() < end:
            time.sleep(0.1)  # a train.sh still exiting after its train closed the queue
        closing = read_pid(t.state / "train.pid")
        if pid_alive(closing):
            t.log(f"ADD REFUSED #{pr} one-train: train.sh pid {closing} holds train.pid with no queue open; "
                  "nothing started beside it")
            return 2
        # P312 here too: the first batch is the leftovers plus the entry in drain_order,
        # the order queue_take drains a live spool in; a fronted entry leads its tier.
        others = [] if only else t.ready_batch(ready, {int(e["pr"]) for e in spooled} | {entry["pr"]})
        queue = t.drain_order([entry] + spooled + others if front else spooled + [entry] + others)  # mut:start
        qf = t.state / f"add-queue-{time.strftime('%Y%m%d-%H%M%S', time.gmtime())}-{pr}.json"
        qf.write_text(json.dumps(queue, indent=2) + "\n")
        (t.state / QUEUE_SPOOL).unlink(missing_ok=True)
        pid, why = launch([*train_argv, "--queue", str(qf)], t.state)
        if not pid:
            for e in spooled:  # what a stopped train left stays for the next one
                spool_append(t.state, e)
            t.log(f"ADD REFUSED #{pr} start: train.sh did not start ({why})")
            return 2
        (t.state / QUEUE_OPEN).write_text(f"{pid}\n")
        queue_seen_write(t.state, {str(int(e["pr"])): {"verdict": e.get("verdict"), "state": "pending"}
                                   for e in queue})
        t.log(f"STARTED train.sh pid {pid} over {' '.join('#%d' % int(e['pr']) for e in queue)}; queue {qf.name}")
        return 0


# Quiet output hides only this named chatter: every other line is a key line (a
# merge, an OWED obligation, a failing check name, a SKIP the throughput reader
# parses) and prints, so a line a later edit adds shows by default.
QUIET_CHATTER = (
    (r"beat: waiting ", "beat: waiting for CI (poll 3, t+720s, required: 4, concluded: 2/4)"),
    (r"merge_train: ", "merge_train: git fetch origin main: retry 2 after rc=128"),
    (r"wait: gate red at \S+ is a deferral", "wait: gate red at abcd1234 is a deferral while run(s) 55 are running"),
    (r"#\d+ recarry START", "#12 recarry START (branch fix/x)"),
    (r"#\d+ recarry: ", "#12 recarry: main merged, head abcd1234; pushed"),
    (r"#\d+ overlap: recarry start", "#12 overlap: recarry start"),
    (r"#\d+ \w+ platform gate=green", "#12 abcd1234 platform gate=green: all rollups green"),
    (r"(released|deleted) ", "released worktree wt-12"),
    (r"grade \S+ \S+: ok", "grade batch-1 abcd1234: ok (41s)"),
)
QUIET_CHATTER_RE = re.compile("|".join(f"(?:{p})" for p, _ in QUIET_CHATTER))
QUIET_TAIL = 20


def quiet_log(full: Path, out=print, tail: int = QUIET_TAIL):
    """The train's quiet log (owner card 2026-10-24): every line goes to `full`;
    stdout gets every line but the named chatter (QUIET_CHATTER), and a
    `TRAIN STOPPED` line first prints the last `tail` chatter lines, the
    failing step's tail. `--verbose`/TRAIN_VERBOSE=1 skips it."""
    held: list[str] = []
    fh = open(full, "a", buffering=1)

    def log(m) -> None:
        m = str(m)
        fh.write(m + "\n")
        if QUIET_CHATTER_RE.match(m):
            held.append(m)
            del held[:-tail]
            return
        if "TRAIN STOPPED" in m:
            for h in held:
                out("  | " + h)
            held.clear()
        out(m)
    out(f"quiet output: the full log is {full} (--verbose or TRAIN_VERBOSE=1 prints it)")
    return log


def wire_quiet(a, opts: dict) -> None:
    """Quiet is the default; `--verbose` or TRAIN_VERBOSE=1 restores the stream."""
    if not (a.verbose or os.environ.get("TRAIN_VERBOSE") == "1"):
        opts["log"] = quiet_log(Path(a.state_dir) / "train-full.log")


BASELINE_JOBS = 6  # completed same-name runs the one-job pulse takes its p50 and max from


def one_job_pulse(runs, now: float, history=()) -> "str | None":
    """`CI waits on 1 job: <name> <e>m of p50 <p>m / max <m>m (normal)` when exactly
    one run of the listing is unfinished, else None. The baseline is the p50 and
    max duration of the last BASELINE_JOBS completed runs of the same name in the
    listing and `history` (a proof wait passes the check runs of earlier proofs,
    `Train.proof_history`: a proof's own listing never holds a completed run of
    its one slow job); a name with none completed prints `no baseline`. Elapsed over the max reads `over max`, never a verdict to
    cancel (2026-11-11: two near-complete 2173-3623 s python jobs were cancelled
    as hung)."""
    runs = list(runs or ())
    open_ = [r for r in runs if r.get("status") != "completed"]
    if len(open_) != 1:
        return None
    job = open_[0]
    name = job.get("name", "?")

    def ts(v):
        try:
            return datetime.datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
        except (AttributeError, ValueError):
            return None

    def secs(r):
        a, b = ts(r.get("started_at")), ts(r.get("completed_at"))
        return None if a is None or b is None else b - a

    done = sorted((r for r in [*history, *runs] if r.get("name") == name and r.get("status") == "completed"
                   and secs(r) is not None), key=lambda r: r.get("completed_at") or "")  # mut:history
    durs = sorted(secs(r) for r in done[-BASELINE_JOBS:])
    start = ts(job.get("started_at"))
    if start is None:
        return f"CI waits on 1 job: {name} (not started)"
    el = max(0.0, now - start)
    if not durs:
        return f"CI waits on 1 job: {name} {el / 60:.0f}m, no baseline"
    p50 = durs[(len(durs) - 1) // 2]
    return (f"CI waits on 1 job: {name} {el / 60:.0f}m of p50 {p50 / 60:.0f}m / "
            f"max {durs[-1] / 60:.0f}m ({'normal' if el <= durs[-1] else 'over max'})")


class Train:
    def __init__(self, repo: str, state: Path, mandate: str | None, role: str,
                 ignore: tuple[str, ...], min_runs: int, run=None, sleep=time.sleep,
                 log=print, polls: int = 24, merge_tries: int = 8, base: str = "main",
                 skip_bad: bool = False, overlap: bool = False,
                 approval_carry: bool = False, main_moved_tries: int = 0,
                 bot_prs: bool = False, pre_flight: bool = False,
                 free_holders: bool = False, critical=None, outside=None, hotfix=None, blast=None,
                 clock: "callable" = time.monotonic, wall: "callable" = time.time, stamp: bool = False,
                 detach=None, git_read=None) -> None:
        # `git_read`: a self-test's answer to `approval_carries`' git reads; the
        # gate's own reader over `root` otherwise, whatever `run` is.
        self.root, self._git_read = ROOT, git_read
        self.repo, self.state, self.mandate, self.role = repo, state, mandate, role
        if base != "main" and not base.startswith("batch/"):
            raise ValueError(f"--base {base}: main, or a batch/ rehearsal base")
        # A batch/ base is a REHEARSAL: no ruleset guards it and nothing merged
        # there reaches main, so the verdict, row, policy and approval reads --
        # which grade a merge into main -- are not made (`batch`).
        self.base, self.real = base, base == "main"
        # Carry 15: a stamp's queue (`--stamp`) admits the record pull requests
        # every other queue holds HELD-FOR-STAMP.
        self.stamp = stamp
        self.ignore, self.min_runs, self.polls, self.merge_tries = ignore, min_runs, polls, merge_tries
        self.run = run or self._run
        self.sleep, self.log, self.clock = sleep, log, clock
        self.wall = wall  # epoch seconds: the infra re-run's due time is a reset_epoch (V142)
        self.run = self._reads_retried(_jq_checked(self.run) if run and _JQ_CHECK else self.run)
        # R11-TRAIN-THROUGHPUT: postmerge's queue state Q is the beat's S
        # ($HPO_STATE_DIR, postmerge.queue_state's rule), never `state`; the
        # drain is started detached (`detach`, read at the call: the self-test's
        # `_self_test` replaces it with a recorder, so no fixture spawns a drain).
        self.queue_state = Path(os.environ.get("HPO_STATE_DIR") or Path.home() / ".local/state/hpo")
        self.detach = detach
        # `batch --skip-bad` only: a per-entry Stop is skipped and reported
        # rather than stopping the train. Default (False) stays fail-fast.
        self.skip_bad = skip_bad
        # `batch --overlap` only: main_green is log-only and the serial entries
        # are recarried up front. Default (False) is today's serial train.
        self.overlap = overlap
        # `--approval-carry`: re-post an owner approval a clean recarry moved
        # out from under, under a mandate re-read at the merge. Default (False)
        # is today's train: a budget stop stops, however clean the recarry was.
        self.approval_carry = approval_carry
        # The 2026-10-15 options (R10-TICK-TRAIN, tvofi): each 0/False here is
        # today's train; the CLI's --main-moved-tries defaults to MAIN_MOVED_TRIES.
        self.main_moved_tries, self.bot_prs = main_moved_tries, bot_prs
        self.pre_flight, self.free_holders = pre_flight, free_holders
        # P289: is an entry on the critical path (item -> bool); the roster's
        # reading by default, a fixture's in the self-test.
        self.critical = critical or self._critical
        # Is an entry an accepted outside contribution (item -> bool): its group by
        # branch, else by `resume.pr` for a fork head; the roster's by default.
        self.outside = outside or self._outside
        # Is an entry's group a hotfix (`roster_lib.is_hotfix`), the --priority
        # tier without the flag; the roster's by default.
        self.hotfix = hotfix or self._hotfix
        # The blast world of a drain (entries -> {"main", "heads", "keys"} or
        # None, `blast_world`'s shape): the live read by default, a fixture's
        # in the self-test. None is arrival order inside each tier, today's.
        self.blast = blast or self._blast_live
        self.blast_last: "dict | None" = None  # the world drain_order last read
        self.cp_read: "tuple[dict, set] | None" = None  # (roster, critical ids), read once per run
        self.skipped: list[dict] = []
        self.approved: dict[int, str] = {}  # {pr: head} this run approved (P86: never twice at one head)
        self.forks: "dict[int, tuple[str, str] | None]" = {}  # {pr: (head repository, head branch) | None}: `fork_head`
        self.contracted: dict[int, str] = {}  # {pr: head} the outside contract last held at (`outside_contract`)
        self.made_wts: list[Path] = []  # recarry worktrees THIS run created (release_worktrees)
        self.stale_reran: dict[str, set[str]] = {}  # head -> run ids `rerun_stale` posted (once per head)
        self.held = False  # this run's HOLD_REF is published (hold_refresh/hold_release)
        self.hold_armed = False  # a train/batch owns the ref; `wait-ci` never publishes one
        self.built_heads: dict = {}  # {pr: head} of the entries build_queue admitted
        # (merge tree, does the gate's selection reach the ratchet) -> red checks
        # ([] green): the overlap grade, keyed on exactly its inputs.
        self.graded: dict[tuple[str, bool], list[str]] = {}

    @staticmethod
    def _run(argv: list[str], cwd: Path = ROOT, stdin: str | None = None) -> tuple[int, str]:
        with subprocess.Popen(argv, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              stdin=None if stdin is None else subprocess.PIPE) as p:
            try:
                out, err = p.communicate(stdin)
            except BaseException:  # a stop (stop_on_signal): TERM the tool, never a bare SIGKILL
                p.terminate()
                try:
                    p.wait(TOOL_STOP_SECONDS)
                except subprocess.TimeoutExpired:
                    p.kill()
                raise
        return p.returncode, out + err

    def _reads_retried(self, run):
        """`run`, with every GitHub read under gh_read's rule: a `gh api` GET or
        `gh pr view` failing in transport, 5xx, 429 or a secondary-limit 403
        settles 5/15/45 s and reads again, and a spent budget answers its last
        failure with the attempt count. Train 8 stopped on one unretried read
        of a head commit. Every other call, and every write, is `run`'s alone."""
        def retried(argv, **kw):
            if argv[:2] in (["git", "fetch"], ["git", "push"]):  # transport, idempotent: a rejection is never retried
                return gh_read.run_git_retry(run, argv, self.sleep, lambda line: self.log(f"merge_train: {line}"), **kw)
            if not gh_read.is_read(argv):
                return run(argv, **kw)

            def attempt():
                code, o = run(argv, **kw)
                return (code, o), (o if code else None)
            (code, o), _, _, why = gh_read.retry(
                attempt, gh_read.gh_wait, self.sleep,
                lambda line: self.log(f"merge_train: {' '.join(argv)[:120]}: {line}"))
            return code, (f"{o.rstrip()} {why}" if why else o)
        return retried

    def pages(self, path: str, key: str = "") -> "tuple[int, list | None, str]":
        """Every item of the paged list at <path>, by explicit page number
        under the read rule (gh_read.read_pages): never `--paginate`, whose
        followed Link header a cloud seat's proxy refuses."""
        return gh_read.read_pages(self.run, path, key)

    def out(self, *argv: str, cwd: Path = ROOT, stdin: str | None = None) -> str:
        return self.run(list(argv), cwd=cwd, stdin=stdin)[1].strip()

    def ok(self, *argv: str, cwd: Path = ROOT) -> bool:
        return self.run(list(argv), cwd=cwd)[0] == 0

    def live_head(self, pr: int) -> "str | None":
        """<pr>'s head sha now, None when unreadable: `already_held`'s P690 read,
        which must never turn a failed read into a moved head."""
        try:
            h = self.head(pr)
        except Stop:
            return None
        return h if is_sha(h or "") else None

    def head(self, pr: int) -> str:
        return self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefOid", "--jq", ".headRefOid")

    def contains_main(self, h: str) -> bool:
        self.run(["git", "fetch", "-q", "origin", "main", h])
        return self.ok("git", "merge-base", "--is-ancestor", "origin/main", h)

    # R9-RC-AUTOFIX-GOVERNANCE. A GITHUB_TOKEN push (the autofix jobs' pin and
    # re-record commits, the merge-main bot's resolution) does create
    # pull_request runs, but they are held action_required (actor
    # github-actions[bot]) until approved -- every bot head from
    # 2026-10-15T10:23Z, e.g. Tests run 38781421410 at 720d3636: attempt 1
    # action_required, attempt 2 approved by hpo-runs[bot]. Until then the
    # required contexts only a pull_request run writes are ABSENT. On
    # 2026-10-09 no such run was created at all (63084989/#2066 and
    # a9ba0b88/#2070: 4 dispatched runs each, the same 5 of the 17 required
    # contexts of main-protect-checks absent). The autofix job's approve step
    # approves the held runs, fail-soft while its secrets are absent; bot_tip
    # reads the head's pull_request runs and refuses only while none exists or
    # one is still held action_required (an unreadable listing refuses too).
    # Dispatch cannot write those contexts: governance.yml answers
    # workflow_dispatch, but pr-contract.yml and budget-raise-gate.yml take
    # pull_request/merge_group only. An App push is a follow-up that does, and
    # the train's own recarry (step 1) is one -- so the refusal fires only where
    # the head already contains main and no recarry is possible.
    def bot_tip(self, h: str) -> "str | None":
        """The subject of <h>'s tip commit when a GITHUB_TOKEN push put it there
        (author github-actions[bot], the login every such push carries), else
        None. An unreadable head commit stops the train: a head whose author
        cannot be read is a head this check cannot clear."""
        code, o = self.run(["gh", "api", f"repos/{self.repo}/commits/{h}", "--jq",
                            '[(.author.login // .commit.author.name), '
                            '(.commit.message | split("\\n")[0])] | @tsv'])
        if code or "\t" not in o:
            raise Stop("ci", f"the head commit at {h[:8]} could not be read: {o.strip()[-160:]}")
        who, _, subject = o.strip().partition("\t")
        if who not in ("github-actions", "github-actions[bot]"):
            return None
        code, runs, _ = self.pages(f"repos/{self.repo}/actions/runs?head_sha={h}&event=pull_request", "workflow_runs")
        return subject if code or not runs_approved(runs) else None

    def bot_refusal(self, pr: int, h: str, subject: str) -> Stop:
        return Stop("ci", f"#{pr} head {h[:8]} is a GITHUB_TOKEN push (github-actions[bot]: "
                    f"'{subject}'): its pull_request runs are held action_required, so the required "
                    "contexts only they write are ABSENT until one is approved -- the head can look "
                    "settled and be unmergeable, with nothing saying why. The required follow-up is an App push at this "
                    "head: run the train again once main has moved (its recarry is one), or "
                    "have the orchestrator App-push the branch", cls=BOT_HEAD)

    def branch_holder(self, br: str) -> "str | None":
        """The worktree path that has branch <br> checked out, from
        `git worktree list --porcelain`; None when no worktree holds it (then
        the worktree add failed for a reason this class does not describe)."""
        code, o = self.run(["git", "worktree", "list", "--porcelain"])
        if code:
            return None
        path = None
        for ln in o.splitlines():
            if ln.startswith("worktree "):
                path = ln[len("worktree "):].strip()
            elif ln.startswith("branch refs/heads/") and ln[len("branch refs/heads/"):].strip() == br:
                return path
        return None

    def holder_refusal(self, wt: Path, br: str) -> Stop:
        holder = self.branch_holder(br)
        if holder is None:
            return Stop("recarry", f"could not make a worktree at {wt}")
        return Stop("recarry",
                    f"could not make a worktree at {wt}: branch {br} is already checked out in "
                    f"another worktree at {holder}. Free it: git worktree remove {holder} "
                    f"(safe when its work is pushed; verify with git -C {holder} status)",
                    cls=HOLDER)

    def freeable(self, path: str, br: str) -> "str | None":
        """None when the worktree at <path> holding <br> can be detached with
        nothing lost -- no change and no untracked file (`status --porcelain`
        empty: an untracked file is somebody's claim), and HEAD origin/<br>'s
        tip or an ancestor of it, so every commit it holds is on the remote
        (P184: s41 refused 45d08312, an ancestor of origin's 8a133f39) --
        else the reason it cannot. Keyed on commits, never a path pattern.
        Reads only."""
        code, st = self.run(["git", "-C", path, "status", "--porcelain"])
        if code or st.strip():
            return "it has uncommitted or untracked files" if not code else "its status cannot be read"
        self.run(["git", "fetch", "-q", "origin", br])
        here = self.run(["git", "-C", path, "rev-parse", "HEAD"])[1].strip()
        there = self.run(["git", "rev-parse", f"origin/{br}"])[1].strip()
        if not (is_sha(here) and is_sha(there)):
            return f"its HEAD {here[:8]} or origin/{br} {there[:8]} cannot be read (unpushed work unknown)"
        if here != there and not self.ok("git", "-C", path, "merge-base", "--is-ancestor", here, there):
            return f"its HEAD {here[:8]} has commits origin does not have (origin/{br} is {there[:8]})"
        return None

    def free_holder(self, pr: int, wt: Path, br: str) -> None:
        """`--free-holders`: the recarry's `worktree add` failed; when the
        branch is held by a worktree `freeable` clears, detach that worktree
        (its files stay; `git -C <holder> switch <br>` restores it) and add
        again. Any other case raises today's HOLDER refusal, its reason
        appended."""
        holder = self.branch_holder(br)
        why = "--free-holders is off" if not self.free_holders else (
            "no worktree holds it" if holder is None else self.freeable(holder, br))
        if why is None and self.ok("git", "-C", holder, "checkout", "-q", "--detach") \
                and self.ok("git", "worktree", "add", "-q", "-B", br, str(wt), f"origin/{br}"):
            self.log(f"#{pr} recarry [HOLDER] freed: {holder} held {br}, clean, nothing origin/{br} lacks; "
                     f"detached it (restore: git -C {holder} switch {br})")
            return
        s = self.holder_refusal(wt, br)
        if s.cls and self.free_holders:
            s.why += f" -- not freed: {why or 'the detach or the second add failed'}"
        raise s

    @staticmethod
    def carried(item: dict, h: str) -> None:
        """The carry record: THIS invocation's recarry moved the head off <h>.
        `carried_from` is the first such head, `carried_chain` every one (a
        main-moved recovery recarries again), which the approval carry reads."""
        item.setdefault("carried_from", h)
        item.setdefault("carried_chain", []).append(h)

    def sweep_bots(self) -> "int | None":
        """`--bot-prs`: merge the open record/autofix pull request NOW, in the
        train's own sequence, rather than let its CI beat merge it under a head
        the train has settled. The guard is record_row.py's own, the identical
        command the beat runs (`--automerge-check --require-green` at the head
        it judged), and the merge is pinned there by --match-head-commit; the
        ruleset still gates it (the approver App's review is the beat's to
        post). Nothing here stops the train: an unreadable lookup, a guard
        refusal (never merged), a pending check (left for the next sweep or
        the beat) and a merge GitHub refuses are logged as BOT lines, a
        refusal with `gh pr merge`'s last output line (P231). The record PR's
        number when it merged, else None."""
        if not (self.bot_prs and self.real):
            return None
        rr =[sys.executable, "-I", str(ROOT / "tools/audit/seat/record_row.py"), "--repo", self.repo]
        if not os.environ.get("GH_TOKEN"):  # record_row reads its token from the env, never argv
            code, tok = self.run(["gh", "auth", "token"])
            if code or not tok.strip():
                self.log("BOT: no gh token to read the record pull request with; not swept")
                return None
            os.environ["GH_TOKEN"] = tok.strip()
        code, o = self.run([*rr, "--find-open", "--owner", self.repo.split("/")[0]])
        n = (o.strip().splitlines() or [""])[-1].strip()
        if code or not n.isdigit():
            self.log(f"BOT: the open record pull request could not be looked up: {o.strip()[-160:]}")
            return None
        if n == "0":
            return None
        h = self.head(int(n))
        code, o = self.run([*rr, "--automerge-check", "--require-green", "--pr", n, "--head", h])
        last = (o.strip().splitlines() or ["(no output)"])[-1][:200]
        if code:
            self.log(f"BOT #{n} {'pending' if code == 3 else 'refused by the guard'} at {h[:8]}: {last}; not merged")
            return None
        _, said = self.run(["gh", "pr", "merge", n, "--repo", self.repo, "--merge", "--match-head-commit", h])
        st = self.out("gh", "pr", "view", n, "--repo", self.repo, "--json", "state,mergeCommit",
                      "--jq", '"\\(.state) \\(.mergeCommit.oid)"')
        if st.startswith("MERGED"):
            self.log(f"BOT #{n} {st}")
            return int(n)
        said = next((ln.strip() for ln in reversed(said.splitlines()) if ln.strip()), "(no output)")
        self.log(f"BOT #{n} not merged at {h[:8]} ({st[:80]}) refused: {said[:200]}")
        return None

    def _roster_group(self, item: dict) -> "tuple[str | None, set]":
        """(<item>'s roster group id or None, the critical-path ids): its branch
        mapped by roster_lib.group_for_branch, else its pull request by
        roster_lib.group_for_pr (a fork head carries no branch of ours); the
        roster and the path read once per run at the roster's reader ref. A read
        that raises is not retried per entry and is the caller's to catch."""
        import roster_lib
        if self.cp_read is None:
            self.cp_read = ({}, set())  # first: a read that raises is not retried per entry
            ref = roster_lib.reader_ref(str(ROOT), None)
            self.cp_read = (roster_lib.show_roster(str(ROOT), ref),
                            roster_lib.critical_path_groups(str(ROOT), ref) or set())
        roster, crit = self.cp_read
        gid = roster_lib.group_for_branch(roster, item.get("branch") or "")
        if not gid and item.get("pr") is not None:
            gid = roster_lib.group_for_pr(roster, item["pr"])
        return gid, crit

    def _critical(self, item: dict) -> bool:
        """P289: is <item>'s group on the critical path (`_roster_group`'s group
        against its path). Anything unread is nothing critical: today's order,
        the record PR first."""
        try:
            import roster_lib
            gid, crit = self._roster_group(item)
            return bool(gid) and roster_lib.norm_group(gid) in crit
        except Exception:
            return False

    def _roster_is(self, item: dict, pred: str) -> bool:
        """Does `roster_lib.<pred>` hold for <item>'s group (`_roster_group`'s).
        Anything unread is False: today's order."""
        try:
            import roster_lib
            gid, _ = self._roster_group(item)
            roster = self.cp_read[0]
            return bool(gid) and any(getattr(roster_lib, pred)(g) for g in roster.get("groups", [])
                                     if g.get("group") == gid)
        except Exception:
            return False

    def _outside(self, item: dict) -> bool:
        """Is <item>'s group an accepted outside contribution (owner ruling tvofi
        2026-11-07, triage P420: `roster_lib.is_outside`)."""
        return self._roster_is(item, "is_outside")

    def _hotfix(self, item: dict) -> bool:
        """Is <item>'s group a hotfix (`roster_lib.is_hotfix`: a HOTFIX name or
        kind "bug"), which outranks outside (triage P420) with or without --priority."""
        return self._roster_is(item, "is_hotfix")

    def carry_refusal(self, pr: int, verdict: str, h: str, o: str) -> Stop:
        """The `--carry` refusal, classified when its shape is the known one:
        the verdict sha is no longer an ancestor of the head (a bot push
        advanced the branch after the verdict) -- then the line carries the
        exact remedy and the delta the fresh verdict will re-read. Any other
        carry refusal is echoed exactly as today, unclassified."""
        if "is not an ancestor of" not in o:
            return Stop("carry", (o.strip().splitlines() or ["(no output)"])[-1][:200])
        self.run(["git", "fetch", "-q", "origin", verdict])
        code, d = self.run(["git", "diff", "--no-renames", "--name-only", verdict, h])
        names = d.split() if code == 0 else []
        delta = ", ".join(names[:12]) + (" ..." if len(names) > 12 else "") if names else "unreadable"
        return Stop("carry", f"#{pr} verdict {verdict[:12]} does not carry to head {h[:8]}: the branch moved "
                    f"after the verdict. Re-verdict at the live head {h[:8]}: the delta is {delta}",
                    cls=STALE_VERDICT_CARRY)

    def _api_list(self, path: str, jq: str) -> "list[dict] | None":
        """The JSON list <jq> selects from one `gh api` read of the repository's <path>; None when it is not one."""
        code, raw = self.run(["gh", "api", f"repos/{self.repo}/{path}", "--jq", jq])
        try:
            got = json.loads(raw) if code == 0 else None
        except ValueError:
            return None
        return got if isinstance(got, list) else None

    def _job_steps(self, job: int) -> "list[dict] | None":
        """One read of an Actions job's steps (introduced_at's job-step read); None when unreadable."""
        return self._api_list(f"actions/jobs/{job}", ".steps")

    def _selftest_runs(self, sha: str) -> "list[dict] | None":
        """The SELFTESTS check runs at <sha>, one filtered page; None when unreadable."""
        return self._api_list(f"commits/{sha}/{SELFTESTS_RUNS}", ".check_runs")

    def introduced(self, head: str, head_runs=None, base: "str | None" = None) -> "tuple[list[str] | None, str]":
        """introduced_at at <head>, scoped by the diff against <base>, read only
        when the head's job is red. With no <base>, the main commit CI merged
        <head> into (`ci_merge`, PR 3682 item 674dc389: a step main added after
        the merge base is in the tree CI ran, not in <head>'s, so <head>'s
        table never put it out of scope), the step table read at that merge;
        unreadable, the merge base `git merge-base origin/main <head>` and
        <head>'s table, as before. A head read that fails is a Stop, never an
        empty list, and a scope git cannot read counts every red. <head_runs>
        spares the head's check-run read a caller already made. Returns
        (names, what was read); names None while the job runs."""
        runs = self._check_runs(head) if head_runs is None else head_runs
        if runs is None:
            raise Stop("selftests", f"the check runs at {head[:12]} could not be read")
        at, tree = [base], [None]

        def git(*a):
            code, out = self.run(["git", *a])
            return None if code else out

        def scope():
            if at[0] is None:
                got = self.ci_merge(runs, head)
                if got:
                    at[0], tree[0] = got
            if at[0] is None:
                out = git("merge-base", "origin/main", head)
                at[0] = out.strip() if out and is_sha(out.strip()) else None
            return selftest_unreached(git, at[0], head, tree[0]) if at[0] else None

        def main_job():
            pushes = self._api_list(MAIN_PUSHES, "[.workflow_runs[].head_sha]")
            return main_selftest_job(pushes or [], self._selftest_runs)
        try:
            names, how = introduced_at(runs, scope, self._job_steps, main_job)
        except ValueError as e:
            raise Stop("selftests", f"{e}: an introduced red cannot be ruled out (fail closed)")
        return names, f"against {at[0] or '-'}{' merged as ' + tree[0][:12] if tree[0] else ''}: {how}"

    def ci_merge(self, runs, head: str) -> "tuple[str, str] | None":
        """(the main commit, the merge commit) of the pull_request run whose
        SELFTESTS job is the head's latest: the run's display title carries
        `sha=<github.sha>` (ci.yml run-name), the merge commit, whose first
        parent is the main commit CI merged <head> into. None when any read
        fails or the run ran <head> itself (a push or dispatch: no merge)."""
        job = selftest_job(runs)
        m = RUN_URL.search((job or {}).get("details_url") or "")
        if not m:
            return None
        code, title = self.run(["gh", "api", f"repos/{self.repo}/actions/runs/{m.group(1)}", "--jq", ".display_title"])
        sha = re.search(r"\bsha=([0-9a-f]{40})\b", title or "")
        if code or not sha or sha.group(1) == head:
            return None
        self.run(["git", "fetch", "-q", "origin", sha.group(1)])
        code, par = self.run(["git", "rev-parse", f"{sha.group(1)}^1"])
        return (par.strip(), sha.group(1)) if code == 0 and is_sha(par.strip()) else None

    def proof_history(self) -> "list[dict]":
        """The check runs of the last BASELINE_JOBS completed proof runs (ci.yml on a
        `batch/` branch): one runs listing and one check-run read per proof. []
        on any failed read: the pulse then says `no baseline`, as before."""
        code, o = self.run(["gh", "api", f"repos/{self.repo}/actions/workflows/ci.yml/runs?status=completed&per_page=50",
                            "--jq", '.workflow_runs[] | select(.head_branch | startswith("batch/")) | .head_sha'])
        if code:
            return []
        out: list = []
        for h in list(dict.fromkeys(w for w in o.split() if is_sha(w)))[:BASELINE_JOBS]:
            out += self._check_runs(h) or []
        return out

    def _check_runs(self, h: str) -> "list[dict] | None":
        """One paged read of the check runs at <h>, parsed; None on a failed
        or unparseable read (wait_ci's fetch, shared with main_green's
        log-only overlap read)."""
        code, runs, _ = self.pages(f"repos/{self.repo}/commits/{h}/check-runs", "check_runs")
        return None if code else runs

    def gate_deferred_runs(self, h: str, red: "list[str]") -> "list[tuple]":
        """The (id, status, run_started_at) of the other workflow runs at <h> still
        unfinished when the only red is GATE, else []. An edit run's gate fails by design while a
        code run at the same head is unfinished ("still being judged; their
        gate decides", gate.py `deferral`), and that run's own gate check-run
        does not exist until every unit finishes (ci.yml: gate needs
        pr-contract, which needs every unit), so the check-runs alone show a
        final red. The sibling is read from actions/runs?head_sha, never from
        check-run presence. A failed or unparseable read is [] (the red
        stands, today's skip); `wait_ci`'s polls bound the wait."""
        if red != [GATE]:
            return []
        code, runs, _ = self.pages(f"repos/{self.repo}/actions/runs?head_sha={h}", "workflow_runs")
        if code:
            return []
        return sorted((r["id"], (r.get("status") or "").strip(), (r.get("run_started_at") or "").strip())
                      for r in runs if isinstance(r.get("id"), int)
                      and (r.get("status") or "") not in ("completed", "action_required", ""))

    def _sibling_in_deadline(self, rows) -> bool:
        """Whether a deferral's deciding run is STARTED (in_progress) and still
        inside CODE_RUN_DEADLINE_SECONDS of its run_started_at: such a wait is
        bounded by that run's own deadline, not by `polls` (#3398 ran 5863 s and
        concluded success; polls=24 is ~5832 s). A run still queued, past its
        deadline, or with no readable start keeps the polls bound."""
        for _rid, st, started in rows:
            try:
                t0 = datetime.datetime.fromisoformat(started.replace("Z", "+00:00")).timestamp()
            except (ValueError, AttributeError):
                continue
            if st == "in_progress" and 0 <= self.wall() - t0 <= CODE_RUN_DEADLINE_SECONDS:
                return True
        return False

    def _gate_busy(self, h: str, check_runs) -> "Busy | None":
        """gate_busy at <h> from one ci.yml runs listing by head sha. An
        unreadable listing is None, logged: the red stands as it did before
        this read existed -- a refusal, never a wait on a guess, and never an
        empty Busy minted from runs it did not read (carry 2)."""
        code, ci_runs, _ = self.pages(f"repos/{self.repo}/actions/workflows/ci.yml/runs?head_sha={h}", "workflow_runs")
        if code:
            self.log(f"gate red at {h[:8]}: the ci.yml runs listing is unreadable, so no run reads busy")
            return None  # no reading: never an empty Busy, which states "nothing at this head is busy"
        return gate_busy(ci_runs, check_runs) or gate_rerunning(ci_runs, check_runs)

    def _sweep_busy(self, h: str, check_runs) -> "Busy | None":
        """`Busy([SWEEP_QUEUED])` while a gate-sweep.yml run created at or after
        the newest green GATE suite's `completed_at` is queued or in progress
        (GATE-SWEEP-QUEUE-WAIT: the sweep's job can sit behind the runner cap
        for ten minutes, past the settle). One listing read at <h>; no green
        suite, an unreadable listing or only completed runs read None (never an
        empty Busy, which only the gate readers mint), and the red stands after
        the settle poll."""
        end = green_gate_end(check_runs)
        if end is None:
            return None
        code, sweeps, _ = self.pages(
            f"repos/{self.repo}/actions/workflows/gate-sweep.yml/runs?created=%3E%3D{end}", "workflow_runs")
        if code or not sweeps:
            return None
        return Busy([SWEEP_QUEUED]) if any(
            (r.get("status") or "") not in ("completed", "action_required", "") for r in sweeps) else None

    def classify_at(self, h: str, runs, required) -> "tuple[str, list[str], list[str]]":
        """`classify` over <h>'s check runs with a red GATE re-read against
        `_gate_busy` (a run busy, or re-running its gate), else against
        `sweep_settling` on the wall clock: the deferral reading of the one-read
        readers (the `classify` subcommand, proof_watch), none of which re-reads
        a RED. `wait_ci`, which polls, takes the same settle as SWEEP_SETTLE_POLLS."""
        last = latest_runs(runs or ())
        state = classify(last, required, FINAL)
        if GATE not in state[2]:
            return state
        busy = (self._sweep_busy(h, runs) or self._gate_busy(h, runs)
                or (Busy(["sweep"]) if sweep_settling(runs, self.wall()) else None))
        return classify(last, required, busy) if busy else state

    def main_reading(self, mruns=None) -> "dict[str, str] | None":
        """main's tip's latest completed run per context, as head_ready.class_red
        reads it ({name: "green" | "red" | "cancelled"}), over <mruns> when a
        caller already read them, else read here; None when unreadable."""
        if mruns is None:
            tip = self.out("gh", "api", f"repos/{self.repo}/commits/{self.base}", "--jq", ".sha")
            mruns = self._check_runs(tip) if is_sha(tip) else None
        if mruns is None:
            return None
        done = latest_runs([c for c in mruns if c.get("status") == "completed"])
        return {n: "cancelled" if c.get("conclusion") == "cancelled" else run_state(c) for n, c in done.items()}

    def pr_body(self, pr: int) -> "str | None":
        """#<pr>'s body; None when unreadable."""
        code, body = self.run(["gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "body", "--jq", ".body"])
        return None if code else body

    def readiness_facts(self, sha: str, pr: int, runs=None, req=None, row=None, main=None, body=None,
                        ciproxy_lane: bool = False):
        """THE gathering of head_ready's facts at <sha>, the head of <pr>
        (R11-INSTR-head-readiness, R12-DESIGN-REVIEW-READINESS): takes NO `stage`
        so callers memoize across stages."""
        return _build_readiness_facts(self, sha, pr, runs, req, row, main, body, ciproxy_lane)

    def readiness(self, sha: str, pr: int, stage: str, runs=None, req=None, row=None, main=None, body=None,
                  ciproxy_lane: bool = False):
        """`readiness_facts` at <sha> answered for <stage>: (head_ready.Answer,
        legacy classify state, pending, red)."""
        facts, state, pending, red = self.readiness_facts(sha, pr, runs, req, row, main, body,
                                                          ciproxy_lane=ciproxy_lane)
        return stage_answer(facts, stage), state, pending, red

    def wait_ci(self, h: str, only: "list[str] | None" = None,
                beat: "str | None" = None) -> list[str]:
        """The names whose latest run at <h> is not green, once every run completed.

        Green is a fixed list -- success, skipped, neutral -- so a conclusion
        GitHub adds later, or `action_required` and `stale` today, reads red.
        With `only`, those names alone are waited for and judged, and each must
        have a run: a batch proof judges the required contexts (`required`).
        A red GATE among them is re-read against one ci.yml runs listing at
        <h> (`_gate_busy`) and waited on while gate.py's `busy` names a run.

        `beat` is the phrase after "waiting" in the heartbeat line (default
        "CI at <sha[:8]>"; a proof passes "proof <branch>"): every
        HEARTBEAT_SECONDS of elapsed wait one `beat:` line goes out through
        self.log, so a silent phase is distinguishable from a dead process
        (tvofi, 2026-10-13: two healthy trains killed after 2+ hours of
        silence). The beat is time-based -- computed from the wait's start
        against the poll clock -- never poll-based, so a poll cadence slower
        or faster than HEARTBEAT_SECONDS cannot hide it. Log only: no return
        value, gate or wait duration changes. One write rides the loop: while
        the wait goes on, the train-hold ref is refreshed before each sleep
        (`hold_refresh`), so a wait that runs to its `polls` ceiling still
        keeps the record beat held; a wait that settles writes nothing."""
        start = self.clock()
        due = start + HEARTBEAT_SECONDS
        what = beat or f"CI at {h[:8]}"
        graced = False
        held: list = []
        settle = 0
        k, deferring, last_def = 0, [], 0
        hist = None  # a proof wait's baseline, read at its first beat (`proof_history`)
        while k < self.polls or (last_def and not deferring and k <= last_def + 2) or self._sibling_in_deadline(deferring):
            k += 1
            deferring = []
            runs = self._check_runs(h)
            self.pause_poll(runs, h)
            last = latest_runs(runs or ())
            if runs is not None and stale_poll(k) and any(
                    run_state(c) == "pending" for n, c in last.items() if only is None or n in only):
                self.rerun_stale(h, runs)  # P671: a check-run stale over a completed run never concludes
            if only is not None and runs is not None:
                state = classify(last, only, FINAL)
                if GATE in state[2]:
                    busy = self._sweep_busy(h, runs) or self._gate_busy(h, runs)
                    if not busy and settle < SWEEP_SETTLE_POLLS and any(
                            run_state(c) == "green" for c in gate_suites(runs)):
                        settle += 1
                        busy = Busy(["sweep"])
                    if busy != held:
                        held = busy
                        if busy == [SWEEP_QUEUED]:
                            self.log(f"gate red at {h[:8]}: a gate-sweep.yml run created after the green gate is "
                                     "queued or in progress: waiting for its re-run")
                        elif busy == ["sweep"]:
                            self.log(f"gate red at {h[:8]} beside a green gate suite, no ci.yml run busy: "
                                     f"waiting {SWEEP_SETTLE_POLLS} poll(s) for gate-sweep's re-run")
                        elif busy:
                            self.log(f"gate red at {h[:8]} is a deferral while ci.yml run(s) {busy} "
                                     "are unfinished: waiting (gate.py busy)")
                    if busy:  # a deferral reading; none (or an unread listing) keeps the red above
                        state = classify(last, only, busy)
                _, pending, red = state
                if not pending:
                    rows = self.gate_deferred_runs(h, red)
                    sib = [r[0] for r in rows]
                    deferring = rows
                    last_def = k if rows else last_def
                    if sib:
                        graced = True
                    elif graced and red == [GATE]:
                        # the deciding run finished: gate.py re-runs the deferring gates
                        # (its rerun cascade), which lists a beat later -- one more poll
                        graced = False
                    else:
                        return red
                    if sib:
                        self.log(f"wait: gate red at {h[:8]} is a deferral while run(s) {sib} at this head are unfinished; waiting")
            if only is None and runs and len(runs) >= self.min_runs and all(
                    c.get("status") == "completed" for c in runs):
                red = sorted(n for n, c in last.items() if c["conclusion"] not in GREEN)
                # Every unit concluded, so gate.py's `busy` names no run; the
                # sweep's re-run of a deferred red takes the train's settle.
                if GATE in red and self._sweep_busy(h, runs):
                    self.log(f"gate red at {h[:8]}, every run concluded: a gate-sweep.yml run is queued or in "
                             "progress: waiting for its re-run")
                elif not (GATE in red and settle < SWEEP_SETTLE_POLLS
                          and any(run_state(c) == "green" for c in gate_suites(runs))):
                    return red
                else:
                    settle += 1
                    self.log(f"gate red at {h[:8]} beside a green gate suite, every run concluded: "
                             f"waiting {SWEEP_SETTLE_POLLS} poll(s) for gate-sweep's re-run")
            now = self.clock()
            # A poll slower than the beat prints ONE beat, whose elapsed names
            # the true wait; a boundary-exact tick never prints twice.
            while now >= due:
                if only is not None:
                    req = len(only)
                    done = sum(last.get(n, {}).get("status") == "completed" for n in only)
                else:
                    req = len(runs or ())
                    done = sum(c.get("status") == "completed" for c in runs or ())
                self.log(f"beat: waiting {what} (poll {k}, t+{int(now - start)}s, "
                         f"required: {req}, concluded: {done}/{req})")
                if hist is None:
                    hist = self.proof_history() if (beat or "").startswith("proof ") else []
                pulse = one_job_pulse(runs, self.wall(), hist)
                if pulse:
                    self.log(pulse)
                due = now + HEARTBEAT_SECONDS
            # Sleep only until the next beat is due: POLL_SECONDS (300) behind
            # HEARTBEAT_SECONDS (240) held the first beat to the second poll,
            # t+305s (tvofi, 2026-10-14) -- a beat never waits on a poll.
            # Before the wait the hold is refreshed (R10-TRAIN-HOLD): a wait is
            # the longest silence a train has, so the beat's bound prices the
            # refresh gap, not a whole wait. Returning above (CI settled) costs
            # no write.
            self.hold_refresh()
            self.sleep(min(POLL_SECONDS, HEARTBEAT_SECONDS))
        return ["TIMEOUT"]

    def cross_check(self, pr, h: str) -> None:
        """A5 item 3: the train has read GATE green at <h>; GitHub's own
        required-check evaluation must say the same, or the entry stops. A
        rollup that cannot be read is no agreement."""
        owner, name = self.repo.split("/")
        def fetch(cursor):
            argv = ["gh", "api", "graphql", "-f", f"query={ROLLUP_Q}", "-F", f"pr={pr}",
                    "-f", f"o={owner}", "-f", f"n={name}"] + (["-f", f"after={cursor}"] if cursor else [])
            code, o = self.run(argv)
            if code:
                raise OSError(o.strip()[-160:])
            return json.loads(o)
        try:
            state, why = platform_gate(rollup_walk(fetch, h), h)
        except OSError as e:
            state, why = "unread", str(e)
        except ValueError:
            state, why = "unread", "the rollup answer is not JSON"
        self.log(f"#{pr} {h[:8]} platform gate={state}: {why}")
        if state != "green":
            raise Stop("ci", f"the train reads gate green at {h[:8]}, GitHub's required-check evaluation "
                       f"reads {state} ({why}): a disagreement is a refusal (A5)")

    def policy_paths(self, files: list[str]) -> list[str]:
        _pl = ROOT / ".claude/workflows/policy_lint.mjs"
        if not _pl.is_file():
            _pl = ROOT / "tools/policy/policy_lint.mjs"
        filt = ["node", str(_pl), "--corpus-filter"]
        probe = self.run(filt, stdin="CLAUDE.md\ntools/audit/not-a-policy-path.zzz\n")[1].split()
        if probe != ["CLAUDE.md"]:
            raise Stop("policy", "policy_lint.mjs --corpus-filter failed its sentinel probe, so what is policy is undefined here")
        return self.run(filt, stdin="".join(f + "\n" for f in files))[1].split()

    def _mandate_read(self, cid: int) -> "tuple[dict | None, list[dict]]":
        """The cited comment (None on GitHub's 404) and every record issue's
        comments since it was written, where a revocation would be --
        budget_raise_gate._mandate's routes, run through `self.run` so the
        self-test answers them and nothing here touches the remote elsewhere."""
        g = _mandate_gate()
        code, o = self.run(["gh", "api", f"repos/{self.repo}/issues/comments/{cid}"])
        if code:
            if "HTTP 404" in o:
                return None, []
            raise Stop("policy", f"mandate {cid} could not be read: " + o.strip()[-160:])
        comment = json.loads(o)
        if not g.on_record_issue(comment):
            return comment, []
        thread = []
        for n in g.RECORD_ISSUES:
            code, cs, why = self.pages(f"repos/{self.repo}/issues/{n}/comments?since={comment.get('created_at')}")
            if code:
                raise Stop("policy", f"the mandate thread on #{n} could not be read: " + why.strip()[-160:])
            thread += cs
        return comment, thread

    def policy_gate(self, pr: int, h: str, files: list[str], posting: "dict | None" = None) -> "str | None":
        """THE policy decision, ONE function so the run pass and the batch
        cannot drift (step 5; tvofi's ruling of 2026-10-09, #201 comment
        6083743563: the train lands policy under a valid mandate and falls
        back to refusing when there is none -- after the window closes the
        pre-mandate refusal returns with no code edit). A head changing no
        policy file (as `policy_paths` decides, sentinel probe unchanged)
        is not stopped. A head changing one lands only when BOTH hold, each
        re-read at the merge moment by the caller (`land`; batch admission
        calls this too, as an early refusal that costs no proof):

          1. the owner's APPROVED review sits at this head, or at a commit
             whose approval carries to it because the pull request's own diff
             is unchanged (`budget_raise_gate.approval_carries`, #4546); any
             other move is refused, and policy content that moved after the
             review is refused as that change: the review is the substitute
             for the human the stop existed to keep in the loop;
          2. a mandate covering policy merging is in force AT THE MERGE,
             read by budget_raise_gate's own rules (mandate_state: the
             pinned owner's grammar comment on the tracking issue, its
             window open now, never edited, not revoked, scope `all`), and
             cited by id in that head's owner approval -- the citation is
             how the stop knows which mandate the owner pointed at, and it
             keeps the landing from reading as self-approval.

    Every refusal names which of these it found, and returns None; success
    returns the mandate's own line for the log. <posting>: the review
    `policy_approve` would post at <h> (`policy_admits`, the pre-flight's
    read), judged after the reviews read, as GitHub would list it."""
        pol = self.policy_paths(files)
        if not pol:
            return None
        head_pol = f"policy paths changed ({', '.join(pol)})"
        g = _mandate_gate()
        now = datetime.datetime.now(datetime.timezone.utc)
        at = now.strftime("%Y-%m-%dT%H:%M:%SZ")

        def merge_mandate(review, cid, comment, thread):
            return g.mandate_state(cid, comment, thread, now, at, "merge",
                                   g.MANDATE_COVERS_POLICY, "policy merging")
        read: dict = {}

        def mandate_fn(cid):
            if cid not in read:
                read[cid] = self._mandate_read(cid)
            return read[cid]
        try:
            code, reviews, why = self.pages(f"repos/{self.repo}/pulls/{pr}/reviews")
            if code:
                raise Stop("policy", head_pol + ": the reviews could not be read: " + why.strip()[-160:])
            reviews += [posting] if posting else []
            ok, why = g.approval(reviews, h, mandate_fn, merge_mandate, carries=self._carries_to(h))
            if not ok:
                raise Stop("policy", head_pol + ": " + (self._policy_move(h, pol, reviews) or why))
            cited = {int(a or b) for r in reviews
                     if g._is_owner(r.get("user")) and r.get("state") == "APPROVED"
                     and self._carries_to(h)(r.get("commit_id"))[0]
                     for a, b in g.MANDATE_CITE.findall(r.get("body") or "")}
            if not cited:
                raise Stop("policy", head_pol + ": the owner's approval at this head cites no mandate "
                           "id, and the train lands policy only under a mandate in force named by it")
            states = [merge_mandate(None, cid, *mandate_fn(cid)) for cid in sorted(cited)]
            live = next((why for w, why in states if w), None)
            if live is None:
                raise Stop("policy", head_pol + ": " + "; ".join(why for _, why in states))
            return live
        except Stop:
            raise
        except Exception as e:  # fail closed: an unread approval or mandate lands nothing
            raise Stop("policy", head_pol + f": the policy read failed "
                       f"({str(e).splitlines()[0][:160] if str(e) else type(e).__name__}); "
                       "an unread mandate grants nothing") from None

    def _carries_to(self, h: str):
        """`budget_raise_gate.approval_carries` bound to head <h>, this train's
        `git_read` and origin/main: the one rule for an owner approval given on
        another commit, asked by every gate below that compares one with a head.
        origin/main is fetched first when the commit is another one: a head that
        merged a main this clone has not seen would read as edited."""
        def carries(commit) -> "tuple[bool, str]":
            if commit != h:
                self.run(["git", "fetch", "-q", "origin", "main"])
            return _mandate_gate().approval_carries(commit, h, "origin/main", self.git_read)
        return carries

    def git_read(self, *a: str) -> tuple[int, str]:
        """(rc, stdout) by the gate's one reader, never `run`, whose answer has stderr behind it."""
        return (self._git_read or _mandate_gate().git_reader(self.root))(*a)

    def _policy_move(self, h: str, pol: list[str], reviews: list[dict]) -> str:
        """When the approval read refused, name whether the policy CONTENT
        moved after the owner's last approval: fetch the reviewed commit and
        diff it to the merge head. A moved policy file is the case the stop
        was written for -- fresh review or nothing. '' when the diff says
        otherwise or cannot be read: the caller then names approval()'s own
        refusal (a head moved only by blobs that did not touch policy is
        still 'not this head' -- the train does not re-review)."""
        g = _mandate_gate()
        last = next((r for r in reversed(reviews)
                     if g._is_owner(r.get("user")) and r.get("state") == "APPROVED"), None)
        c = str((last or {}).get("commit_id") or "")
        if not is_sha(c) or c == h or not self.ok("git", "fetch", "-q", "origin", c):
            return ""
        code, o = self.run(["git", "diff", "--no-renames", "--name-only", c, h])
        if code:
            return ""
        moved = [f for f in o.split() if f in pol]
        return (f"policy content changed after the owner's review at {c[:12]} "
                f"({', '.join(moved)}): a fresh owner review, not a carry") if moved else ""

    def _reviews(self, pr: int, what: str) -> list[dict]:
        code, reviews, why = self.pages(f"repos/{self.repo}/pulls/{pr}/reviews")
        if code:
            raise Stop("approve", f"the reviews could not be read for {what}: " + why.strip()[-160:])
        return reviews

    def _body(self, pr: int) -> str:
        """The pull request's body; an unreadable one stops (a raise's
        justification that cannot be read justifies nothing)."""
        code, o = self.run(["gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "body", "--jq", ".body"])
        if code:
            raise Stop("approve", "the body could not be read for the raise justification: " + o.strip()[-160:])
        return o

    def _measured_score(self, g, h: str) -> str:
        """score.py's report line for <h> against origin/main, the gate's own
        measured_score: the figure a mandated raise's body must name, judged at
        the merge as the budget-raise-gate check judges it at the head."""
        return g.measured_score("origin/main", h)

    def fork_head(self, pr: int) -> "tuple[str, str] | None":
        """(head repository, head branch) when <pr>'s head is cross-repository,
        None when it is a branch of ours: outside.py's own reading of the pulls
        API object, which the train neither re-types nor guesses (decision
        0017). Read once per pull request per invocation -- a pull request
        cannot change its head repository. Both names are GitHub's, of the
        contributor's choosing: they travel as argv and log text only, never
        inside a shell string. A pull request, or a fork's name, that cannot be
        read is a Stop: an unread head is never taken for ours. The outside.py
        executed is origin/main's blob or none (`outside_is_mains`, asked
        before the read): a checkout's copy answering "ours" would otherwise
        never reach the contract's own comparison."""
        if pr in self.forks:
            return self.forks[pr]
        self.outside_is_mains((OUTSIDE_PATH,))  # main's copy is the one executed below, or none is
        code, o = self.run(["gh", "api", f"repos/{self.repo}/pulls/{pr}"])
        try:
            pull = json.loads(o) if code == 0 else None
        except ValueError:
            pull = None
        if not isinstance(pull, dict) or not isinstance(pull.get("head"), dict):
            raise Stop("outside", f"#{pr} could not be read from the pulls API ({o.strip()[-120:] or 'no output'}); "
                       "an unread head is never taken for ours")
        try:
            facts = _outside_gate().pull_facts(self.repo, pr, pull)
            cross = _outside_gate().cross_repository(facts, self.repo)
        except Stop:
            raise
        except Exception as e:  # fail closed: outside.py's answer, or none
            raise Stop("outside", f"{OUTSIDE_PATH} could not say whether #{pr}'s head is cross-repository "
                       f"({str(e).splitlines()[0][:160] if str(e) else type(e).__name__})") from None
        fork = None
        if cross:
            name, ref = str(facts["head_repo"] or ""), str(facts["head_ref"] or "")
            if not FORK_REPO.fullmatch(name) or name == self.repo or not ref or ref != ref.strip():
                raise Stop("outside", f"#{pr}'s head is cross-repository and the pulls API names no head "
                           f"repository and branch for it ('{name[:60]}', '{ref[:60]}'): deleted, or unread", cls=OUTSIDE)
            fork = (name, ref)
        self.forks[pr] = fork
        return fork

    def outside_is_mains(self, rels: "tuple[str, ...]" = OUTSIDE_MAIN_COPIES) -> None:
        """The outside contract runs from origin/main's copies or not at all
        (carry 23): origin/main is fetched HERE, and every file of <rels>
        (OUTSIDE_MAIN_COPIES for the contract, outside.py alone before
        `fork_head` executes it) in this checkout must be byte-equal to main's
        blob of that path. Never the head's copy -- nothing of a fork head is
        executed or imported on this machine -- and never a stale seat's."""
        code, o = self.run(["git", "fetch", "-q", "origin", "main"])
        if code:
            raise Stop("outside", "origin/main could not be fetched for the outside contract: " + o.strip()[-160:])
        for rel in rels:
            c1, want = self.run(["git", "rev-parse", f"origin/main:{rel}"])
            c2, have = self.run(["git", "hash-object", "--", rel])
            if c1 or c2 or not is_sha(want.strip()) or want.strip() != have.strip():
                raise Stop("outside", f"{rel} in this checkout is not origin/main's copy "
                           f"(main {want.strip()[:12] or 'unread'}, here {have.strip()[:12] or 'unread'}): the "
                           "outside contract is main's or it is not run; run the train from a checkout at main",
                           cls=OUTSIDE)

    def outside_contract(self, pr: int, h: str, fork: "tuple[str, str]") -> str:
        """outside.py's WHOLE contract for the cross-repository <pr> at the
        landing head <h>, from main's copy (carry 23): allowlist, repository
        and base, the path rule, the head ref name, no other pull request of
        any state at <h>, the manifest version, and class O -- the owner's
        approving review at the head or his machinery's under a mandate in
        force NOW. Read on every call, before any approval and whatever
        CODEOWNERS says: class O holds paths under tests/ no CODEOWNERS line
        owns, on which app_approve.sh answers "app", and the owner's revocation
        of the mandate since adoption must park the head here. A refusal, or a
        contract that cannot be read, is a Stop naming the fork; the reason
        returned is outside.py's own."""
        self.contracted.pop(pr, None)
        self.outside_is_mains()
        try:
            # `check`: rc 0 admitted, 1 refused, 3 not an outside pull request (no allowlist entry),
            # on a fork head a refusal too. It reads the live head, so the admission must name <h>.
            rc, lines = _outside_gate().check(self.repo, pr, "origin/main")
            why = "; ".join(str(ln) for ln in lines)
            ok = rc == 0 and any(str(ln).startswith("OUTSIDE: ") and f" at {h}: " in str(ln) for ln in lines)
            if rc == 0 and not ok:
                why = f"it admitted a head other than {h[:12]}: {why}"
        except Stop:
            raise
        except Exception as e:  # fail closed: an unread contract admits nothing
            ok, why = False, f"the contract could not be read ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__})"
        if ok is not True:
            raise Stop("approve", f"the outside contract refuses #{pr} at {h[:12]} (head {fork[0]}:{fork[1]}): "
                       f"{str(why)[:400]}; parked for the owner's review at the head, or the fork's own fix "
                       "(decision 0017)", cls=OUTSIDE)
        self.contracted[pr] = h
        return str(why)

    def no_fork_post(self, pr: int, what: str) -> None:
        """Stop before <what> is posted on a cross-repository head. The train's
        approvals under the owner's account are posted after, and on the basis
        of, the adopted verdict, which on a fork head the contributor's
        reviewer wrote: there class O is outside.py's approve subcommand alone,
        run by our own class-O read seat (decision 0017, (E))."""
        fork = self.fork_head(pr)
        if fork is not None:
            raise Stop("approve", f"{what} is never posted on a cross-repository head ({fork[0]}:{fork[1]}): the "
                       "verdict it would rest on is the contributor's reviewer's; class O is outside.py's approve "
                       "subcommand, from our own read of the class-O diff (decision 0017)", cls=OUTSIDE)

    def raise_hold(self, pr: int, h: str, files: "list[str]") -> "tuple[list[str], bool, str]":
        """(raises, held, why) for <pr> at <h>: the train's ONE reading of a
        budget raise, shared by `approve` and queue_pre_flight.py.

        The raises are budget_raise_gate's own `raises_between` from the merge
        base with origin/main -- the direction CI's budget-raise-gate reads,
        never a `*_budgets.json` path: a budget file that only gains rows
        (#2401) raises nothing, ([], True, why), and takes the ordinary
        approve path. A raise holds only under the owner's approval at <h> as
        the gate's `decide` judges it -- `approval` with the gate's own
        `justification` of the body, read on this branch alone -- its mandate
        judged AT THE MERGE rather than at the review's submission. GitHub
        re-anchors an approval's commit_id across a clean merge of the base
        (#2209: review 5526967770 names 8a8e66e7 in its body, the API reports
        the recarried 8876da3b), so after a recarry the owner's approval can
        already name the live head; it is the owner's there, and nothing is
        re-posted. `why` is the gate's own reason either way. A read that
        fails, or a budget path the diff names that neither tree holds, is a
        Stop: an unread budget is never a routine one."""
        g = _mandate_gate()
        if not any(f.endswith(g.SUFFIX) for f in files):
            return [], True, "no budget file changed"
        trees: dict[str, set[str]] = {}

        def read(argv: "list[str]") -> str:
            code, o = self.run(argv)
            if code:
                raise Stop("approve", f"the budget read failed ({' '.join(argv)[:80]}: {o.strip()[-160:]}); "
                           "an unread budget is never a routine one")
            return o

        def ls(sha: str) -> "list[str]":
            trees[sha] = set(read(["git", "ls-tree", "-r", "--name-only", sha]).splitlines())
            return sorted(trees[sha])

        def show(sha: str, path: str) -> "str | None":
            return read(["git", "show", f"{sha}:{path}"]) if path in trees[sha] else None
        base = read(["git", "merge-base", "origin/main", h]).strip()
        if not is_sha(base):
            raise Stop("approve", f"the budget read failed: the merge base reads '{base[:60]}'")
        try:
            _paths, raises = g.raises_between(base, h, ls, show)
        except Stop:
            raise
        except Exception as e:  # fail closed: a budget the gate cannot read raises everything
            raise Stop("approve", f"the budget read failed ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__})") from None
        unseen = [f for f in files if f.endswith(g.SUFFIX) and not any(f in t for t in trees.values())]
        if unseen:
            raise Stop("approve", f"the budget read failed: the diff names {', '.join(unseen)}, which neither "
                       f"{base[:12]} nor {h[:12]} lists; an unread budget is never a routine one")
        if not raises:
            return [], True, "no budget raise (budget_raise_gate.raises_between: 0); the ordinary path"
        now = datetime.datetime.now(datetime.timezone.utc)
        at = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            ok, why = g.approval(self._reviews(pr, "the owner's approval"), h, self._mandate_read,
                                 lambda _r, cid, c, t: g.mandate_state(cid, c, t, now, at, "merge"),
                                 justify=lambda: g.justified(self._body(pr), lambda: self._measured_score(g, h)),
                                 carries=self._carries_to(h))
        except Stop:
            raise
        except Exception as e:  # fail closed: an unread approval is none
            raise Stop("approve", f"the owner-approval read failed ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__})") from None
        head = f"{len(raises)} budget raise(s), first {raises[0]}"
        return raises, ok, (f"{head}: {why}" if ok else f"{head}: a raise is the owner's (0013): {why}")

    def _owner_approval_at(self, pr: int, shas: "list[str]") -> "tuple[dict | None, int | None]":
        """The owner's latest APPROVED review when it names one of <shas>
        exactly and its body cites exactly one mandate comment -- (review,
        cited id); else (None, None). A review citing no mandate, two mandates
        (one does not decide, the gate's own rule), or sitting on another
        commit qualifies for nothing."""
        g = _mandate_gate()
        reviews = self._reviews(pr, "the carry")
        prior = next((r for r in reversed(reviews)
                      if g._is_owner(r.get("user")) and r.get("state") == "APPROVED"), None)
        if prior is None or prior.get("commit_id") not in shas:
            return None, None
        cited = {int(a or b) for a, b in g.MANDATE_CITE.findall(prior.get("body") or "")}
        return (prior, cited.pop()) if len(cited) == 1 else (None, None)

    def _post_carry(self, pr: int, h: str, body: str) -> str:
        """Post <body> as an approval at <h> and READ IT BACK: the newest review
        at <h> must carry this body byte-for-byte, or the post is a Stop, not a
        pass -- a carried approval nobody can read back approves nothing.
        Never on a cross-repository head (`no_fork_post`): over a class-O
        approval the carried body would repeat the outside-read line under a
        second citation, and app_approve.sh's carry already takes that
        approval across main's commits."""
        self.no_fork_post(pr, "a carried owner approval")
        bf = self.state / f"carry{pr}.md"
        bf.write_text(body)
        if self.head(pr) != h:
            raise Stop("approve", "head moved before the carried approval", cls=HEAD_MOVED)
        code, o = self.run(["gh", "pr", "review", str(pr), "--repo", self.repo, "--approve",
                            "--body-file", str(bf)])
        if code:
            raise Stop("approve", "the carried review was refused: " + o[-200:])
        code, back, _ = self.pages(f"repos/{self.repo}/pulls/{pr}/reviews")
        back = [] if code else back
        if not any(r.get("state") == "APPROVED" and r.get("commit_id") == h
                   and (r.get("body") or "") == body for r in back):
            raise Stop("approve", "the carried approval did not read back byte-identical; "
                       "a failed read-back is a Stop, not a pass")
        return "carry"

    def _carry_owner_approval(self, pr: int, h: str, item: dict, files: list[str]) -> "str | None":
        """`--approval-carry`: a clean recarry moved the head h0 -> h under an
        owner approval that still names h0; re-post that approval at h. None
        means NO carry and the caller stops exactly as today. Every condition
        is the owner's (2026-10-12): the recarry of THIS invocation moved the
        head; the h0..h delta names no branch-own file (a conflict resolution
        is branch-own by definition and re-reviews); the owner's latest
        APPROVED review sits at h0 citing one mandate; and that mandate is
        RE-READ in force at the merge moment -- `self.mandate_read` here, never
        an admission's cached answer, `mandate_state`'s own rules. h0 is any
        head this invocation's recarries moved through (`carried_chain`: a
        main-moved recovery recarries more than once), the one the approval
        names; the delta is read from it. Each None leaves its reason in
        item["carry_refused"], which a policy park names."""
        def no(why: str) -> None:
            item["carry_refused"] = why
        if not self.approval_carry or not self.mandate:
            return no("--approval-carry or --mandate is not given")
        if self.fork_head(pr) is not None:
            return no("the head is cross-repository, where the train carries no owner approval (decision 0017)")
        chain = [c for c in item.get("carried_chain") or [item.get("carried_from")] if is_sha(c or "") and c != h]
        if not chain:
            return no("this run's recarry did not move the head")
        try:
            prior, cid = self._owner_approval_at(pr, chain)
            if prior is None:
                return no("no owner APPROVED review citing one mandate sits at a head this run's recarry "
                          "moved off (an App or agent review carries nothing)")
            h0 = prior["commit_id"]
            code, out = self.run(["git", "diff", "--no-renames", "--name-only", h0, h])
            if code:
                raise Stop("approve", f"the recarry delta {h0[:12]}..{h[:12]} could not be "
                           "read: " + out.strip()[-160:])
            own = [f for f in out.split() if f in files]
            if own:  # a branch-own file moved: a resolution, and a resolution re-reviews
                return no(f"the recarry delta {h0[:8]}..{h[:8]} names branch-own {', '.join(own[:4])} "
                          "(a conflict resolution re-reviews)")
            g = _mandate_gate()
            now = datetime.datetime.now(datetime.timezone.utc)
            comment, thread = self._mandate_read(cid)  # fresh, at the merge: never admission's read
            live, why = g.mandate_state(cid, comment, thread, now,
                                        now.strftime("%Y-%m-%dT%H:%M:%SZ"), "merge")
            if not live:
                return no(f"mandate {cid} is not in force at the merge: {why}")
        except Stop:
            raise
        except Exception as e:  # fail closed: an unread carry grants nothing
            raise Stop("approve", f"the carry read failed ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__}); "
                       "an unread carry grants nothing") from None
        body = (str(prior.get("body") or "").rstrip()
                + f"\n\nCarried by the train's clean recarry from {h0} (delta: main's commits only); "
                  f"prior owner review {prior.get('id')}; "
                  f"mandate re-read in force at merge: {self.mandate}.\n")
        return self._post_carry(pr, h, body)

    def pre_approve(self, serial: "list[dict]", lead: bool, req: "list[str]") -> None:
        """P628 (R10-TRAIN-REVIEW-PRESETTLE, carry 1): at batch start, after any
        up-front recarry, step 6's approval for each serial entry that lands
        after another entry (`lead`: a batch entry lands first; else the first
        serial entry has none before it) and passes steps 1-5 now
        (`pre_approval_refusal`), so its `CI review` run runs while the earlier
        entries merge. `approve` is once per head: at the entry's turn it finds
        this approval and posts nothing; a head that moved is approved afresh
        there. An entry refused here is left to step 6 unchanged."""
        for a in serial if lead else serial[1:]:
            pr, h = a["pr"], a.get("rc_head") or a["head"]
            why = self.pre_approval_refusal(a, h, req)
            self.log(f"#{pr} not pre-approved at {h[:8]}: {why}" if why else
                     f"#{pr} pre-approved at batch start ({self.approve(pr, h, a, a['files'])})")

    def pre_approval_refusal(self, a: dict, h: str, req: "list[str]") -> "str | None":
        """Why <a> at <h> takes no approval at batch start, or None: steps 1-5 read
        once, nothing waited for -- verdicted, the live head, main inside (a
        recarry still owed moves the head; under a ruleset requiring no up-to-date
        branch, Card 5's `merges_as_is` lands it unmoved), classify_at GREEN, CARRY yes, no
        policy path (its approval is `policy_approve`'s, at the merge) and no
        budget raise (`raise_hold`)."""
        pr = a["pr"]
        if BOT_ROUTE in a["route"]:
            return "a bot tip: its recarry at its turn is the App push"
        if not is_sha(a.get("verdict") or ""):
            return "unverdicted"
        if self.head(pr) != h:
            return "the head moved"
        if not a.get("rc_head") and not self.contains_main(h) and self.strict_update() is not False:
            return "main is not inside and the ruleset requires an up-to-date branch: its recarry moves the head"
        runs = self._check_runs(h)
        state = "unread" if runs is None else self.classify_at(h, runs, req)[0]
        if state != "green":
            return f"not GREEN ({state})"
        if "CARRY: yes" not in self.run(["bash", tool("app_approve"), "--carry", a["verdict"], h])[1]:
            return "CARRY no"
        if self.policy_paths(a["files"]):
            return "a policy head: its approval is posted under the mandate at its turn"
        if self.raise_hold(pr, h, a["files"])[0]:
            return "a budget raise: the owner's approval at its turn"
        return None

    def approve(self, pr: int, h: str, item: dict, files: list[str]) -> str:
        """Step 6, ONCE per head (R10-TRAIN-UPGRADE, triage P86): every approval
        starts a `CI review` run of ci.yml that the merge then waits on, and
        app_approve.sh posts on every call -- so a head this run approved, or
        one the approver App already approved, is not approved again. A head
        that moved is a new head and is approved afresh.

        A cross-repository head first passes outside.py's whole contract at
        <h> (`outside_contract`), on EVERY call and before either shortcut
        below: an approval already at the head says nothing of a mandate
        revoked since."""
        fork = self.fork_head(pr)
        if fork is not None:
            self.log(f"#{pr} outside contract holds at {h[:8]} ({fork[0]}:{fork[1]}): "
                     f"{self.outside_contract(pr, h, fork)[:200]}")
        if self.approved.get(pr) == h:
            return "already, at this head, by this train"
        if any(r.get("state") == "APPROVED" and r.get("commit_id") == h
               and (r.get("user") or {}).get("login") == APPROVER_LOGIN for r in self._reviews(pr, "step 6")):
            self.approved[pr] = h
            return f"already, at this head, by {APPROVER_LOGIN}"
        how = self._approve(pr, h, item, files)
        self.approved[pr] = h
        return how

    def _approve(self, pr: int, h: str, item: dict, files: list[str]) -> str:
        fork = self.fork_head(pr)
        if fork is not None and self.contracted.get(pr) != h:
            self.outside_contract(pr, h, fork)  # never an approval path without the contract at this head
        code, o = self.run(["bash", tool("app_approve"), self.repo, str(pr), h])
        if code == 0 and "REFUSE" not in o:
            return "app"
        # Only app_approve.sh's own code-owned refusal line, anchored and for this
        # pull request: a blocked verdict's echoed reason can carry the same words.
        owned = re.search(r"(?m)^app_approve: REFUSE: #%d touches code-owned paths \(([^)]*)\);" % pr, o)
        if owned is None:
            raise Stop("approve", "app_approve.sh refused: " + (o.splitlines() or ["(no output)"])[-1][:200])
        if fork is not None:
            # ONE path for a code-owned cross-repository head (decision 0017, (E)): the
            # contract above held at <h>, class O with it, so the approval the ruleset's
            # code-owner rule wants is already there -- the owner's, or outside.py's under
            # his mandate. Never `raise_hold`, the carry or a post of the train's own.
            self.log(f"#{pr} code-owned ({owned.group(1).strip()}) on a cross-repository head: "
                     "the class-O approval at the head is the approval")
            return "owner"
        if not self.mandate:
            raise Stop("approve", f"code-owned ({owned.group(1).strip()}) and no --mandate given: the owner's review")
        raises, held, why = self.raise_hold(pr, h, files)
        if raises:
            if held:
                self.log(f"#{pr} the owner's approval is at the head: {why}")
                return "owner"
            carried = self._carry_owner_approval(pr, h, item, files)
            if carried is None:
                raise Stop("approve", f"code-owned and {why}")
            return carried
        # A bare id reads "under <id>", which budget_raise_gate.MANDATE_CITE does not take as a citation.
        under = f"mandate comment {self.mandate}" if re.fullmatch(r"\d{6,}", self.mandate) else self.mandate
        self._post_agent_approval(pr, h, item, "code-owned", owned.group(1).split(), under, "approve")
        return "mandate"

    def _agent_approval_body(self, h: str, item: dict, what: str, paths: "list[str]", under: str) -> str:
        """The body `_post_agent_approval` posts, and the one `policy_admits` judges unposted."""
        listed = ", ".join(f"`{p}`" for p in paths)
        return (f"Agent approval for {what} {listed}, given by {self.role} under {under}, at head {h}.\n\n"
                f"Basis: `Fix review: merge {item['verdict']}` (comment {item.get('verdict_comment', '?')}), carried to {h} "
                f"by `app_approve.sh --carry` (the pull request's patch is the verdicted one's). CI at {h} is green"
                + (f" apart from {', '.join('`%s`' % n for n in self.ignore)}, which grade main." if self.ignore else ".") + "\n")

    def _post_agent_approval(self, pr: int, h: str, item: dict, what: str, paths: "list[str]",
                             under: str, name: str) -> None:
        """THE one writer of an agent approval the train posts under a mandate
        (the code-owned approval of step 6 and the policy approval of step 5,
        R10-TRAIN-UPGRADE): its body names the paths, the role, the mandate it
        is given under, the verdict and the head; the head is re-checked right
        before the post, and a refused post is a Stop. Never on a
        cross-repository head (`no_fork_post`)."""
        self.no_fork_post(pr, f"an agent approval for {what} paths")
        body = self._agent_approval_body(h, item, what, paths, under)
        bf = self.state / f"{name}{pr}.md"
        bf.write_text(body)
        if self.head(pr) != h:
            raise Stop("approve", "head moved before the mandate approval", cls=HEAD_MOVED)
        code, o = self.run(["gh", "pr", "review", str(pr), "--repo", self.repo, "--approve", "--body-file", str(bf)])
        if code:
            raise Stop("approve", "the mandate review was refused: " + o[-200:])

    def mandate_id(self) -> "int | None":
        """The mandate comment --mandate names: a bare id, or a label the gate's
        own MANDATE_CITE reads exactly one id from; None for a label naming
        none (or two), which grants no policy approval."""
        label = (self.mandate or "").strip()
        if re.fullmatch(r"\d{6,}", label):
            return int(label)
        cited = {int(a or b) for a, b in _mandate_gate().MANDATE_CITE.findall(label)}
        return cited.pop() if len(cited) == 1 else None

    def policy_approval_due(self, pr: int, h: str, files: list[str]) -> "tuple[int | None, list[str], str]":
        """Whether `policy_approve` posts step 5's approval at <h>: (mandate id,
        policy paths, why). The id is None when nothing is posted, and <why>
        then says why ('' when there is nothing to say: no policy path, no
        --mandate, or the owner's approval already at <h>; or a refusal: the
        owner's own latest CHANGES_REQUESTED, or a `gh` account that is not
        the owner's). A read only -- the
        one decision `policy_approve` posts on and `policy_admits` (the
        pre-flight) judges with, so the two cannot drift."""
        cid = self.mandate_id()
        pol = self.policy_paths(files) if cid else []
        if not pol:
            return None, pol, ""
        if self.fork_head(pr) is not None:
            # Policy paths are class R: adoption refused this head, and `policy_gate` stops it.
            return None, pol, "the head is cross-repository, where the train posts no approval (decision 0017)"
        g = _mandate_gate()
        if any(f.endswith(g.SUFFIX) for f in files):
            # A budget file beside the policy: whether it raises is the owner's
            # (0013, `raise_hold`), and this post must never stand in for that.
            return None, pol, "the head changes a budget file, which stays the owner's"
        if any(g._is_owner(r.get("user")) and r.get("state") == "APPROVED"
               and (r.get("commit_id") == h
                    or cid in {int(a or b) for a, b in g.MANDATE_CITE.findall(r.get("body") or "")}
                    and self._carries_to(h)(r.get("commit_id"))[0])
               for r in self._reviews(pr, "the policy approval")):
            # At the head already, or carried to it: never re-posted. A carried one
            # must cite this mandate, or `policy_gate` would refuse it at the merge.
            return None, pol, ""
        own = [r for r in self._reviews(pr, "the policy approval")
               if g._is_owner(r.get("user")) and not g.AGENT_DECLARED.search(r.get("body") or "")
               and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")]
        if own and own[-1].get("state") == "CHANGES_REQUESTED":
            # `budget_raise_gate.approval`'s rule, which refuses a mandated approval over it.
            return None, pol, (f"{g.OWNER_LOGIN}'s own latest decisive review is CHANGES_REQUESTED, "
                               "which a mandated approval does not override")
        code, login = self.run(["gh", "api", "user", "--jq", ".login"])
        if code or login.strip() != g.OWNER_LOGIN:
            # The post is the owner's review and the pre-flight judges it as the owner's: a
            # `gh` account that is not the owner posts one `policy_gate` refuses at the merge.
            return None, pol, (f"the gh account is {login.strip()[:40] or 'unreadable'}, not {g.OWNER_LOGIN}"
                               if not code else "the gh account could not be read")
        now = datetime.datetime.now(datetime.timezone.utc)
        try:
            live, why = g.mandate_state(cid, *self._mandate_read(cid), now, now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                        "merge", g.MANDATE_COVERS_POLICY, "policy merging")
        except Exception as e:  # fail closed: an unread mandate posts nothing, and policy_gate stops it
            live, why = False, f"mandate {cid} could not be read ({str(e).splitlines()[0][:160] if str(e) else type(e).__name__})"
        return (cid if live else None), pol, why

    def policy_approve(self, pr: int, h: str, item: dict, files: list[str]) -> None:
        """Step 5's approval, posted (R10-TRAIN-UPGRADE, triage P84): a head
        changing policy paths lands only on the owner's APPROVED review at that
        head, or carried to it, citing a mandate in force (`policy_gate`), and before
        this nothing in the train posted one -- so a policy head left the train
        for a hand-run merge loop. Under a --mandate naming one comment id that
        `mandate_state` reads in force NOW for policy merging, with no owner
        approval at <h> yet (`policy_approval_due`), the train posts one as the
        `gh` account, citing `mandate comment <id>` (MANDATE_CITE's form). Every
        other case posts nothing and `policy_gate` -- unchanged, the only judge,
        re-read at the merge -- stops it exactly as before."""
        cid, pol, why = self.policy_approval_due(pr, h, files)
        if cid is None:
            if why:
                self.log(f"#{pr} no policy approval posted: {why}")
            return
        self._post_agent_approval(pr, h, item, "policy", pol, f"mandate comment {cid}", "policy")
        self.log(f"#{pr} policy approval posted at {h[:8]} under {why}")

    def policy_admits(self, pr: int, h: str, item: dict, files: list[str]) -> "str | None":
        """The pre-flight's policy read (R10-HOTFIX-TRAIN-POLICY-MANDATE, #3366):
        `policy_gate` as admission will reach it, AFTER `policy_approve` -- with
        the review the train is due to post (`policy_approval_due`) judged as
        though posted, under the gh account the post would use, read as the
        owner's as `policy_approve` itself relies on. Before this the train's
        `--pre-flight` ran policy_gate alone, so a policy head the --mandate
        carries PARKED on "no decisive review" before any approval could be
        posted, and the re-add's re-run of the pre-flight refused it again at
        the same verdict. Posts nothing; `land` re-reads the real reviews at
        the merge. A refusal while a --mandate is set but posts nothing names
        the mandate's own reason beside the gate's."""
        cid, pol, why = self.policy_approval_due(pr, h, files)
        posting = None
        if cid is not None:
            g = _mandate_gate()
            posting = {"user": {"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE},
                       "state": "APPROVED", "commit_id": h,
                       "submitted_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "body": self._agent_approval_body(h, item, "policy", pol, f"mandate comment {cid}")}
        try:
            return self.policy_gate(pr, h, files, posting=posting)
        except Stop as s:
            if cid is None and why:
                s.why = f"{s.why}; the train posts no approval under its --mandate: {why}"
            raise

    def recarry(self, item: dict) -> str:
        """Step 1: the pull request's head, with `origin/main` merged in by
        `remerge_main.sh` when the head does not contain it (pushed by
        `app_push.sh --recarry`, whose prepr line is logged). A conflict or a
        push that did not land stops the train. The recarry worktree is the
        pull request's BRANCH checked out at `origin/<branch>` (-B, so an
        existing local branch is reset), never a detached HEAD:
        `app_push.sh` pushes only a committed tip, and a detached auto-merge
        sha is not the committed tip of anything (#1943).

        A cross-repository head (`fork_head`) that does not contain main is
        never recarried: no identity of ours merges into, pushes to or
        `update-branch`es a contributor's fork (tvofi, 2026-11-22: "DO NOT MERGE
        ANYTHING ON ANOTHER USERS FORK"). The entry parks [OUTSIDE] naming the
        fork, before any fetch, worktree or call to remerge_main.sh, until the
        contributor has merged main into their own branch."""
        pr, v = int(item["pr"]), item["verdict"]
        if not is_sha(v):
            raise Stop("queue", f"verdict '{v}' is not a 40-hex sha")
        if self.bot_prs and self.critical(item):
            # P289 (tvofi, 2026-10-29): critical-path entries jump the record
            # step; `serial` sweeps after this entry's merge instead.
            item["sweep_after"] = True
            self.log(f"#{pr} critical path: the record sweep waits for its merge")
        else:
            self.sweep_bots()  # a record PR merged now is inside this recarry, not under it
        h = self.head(pr)
        if not is_sha(h):
            raise Stop("head", f"could not read the head: {h[:120]}")
        item.pop("nr_base", None)
        if not self.contains_main(h) and not self.merges_as_is(item, h):
            self.hold_refresh()  # a recarry is 5-15 min in app_push's prepr; --overlap's up-front loop is not a wait
            fork = self.fork_head(pr)
            if fork:
                raise Stop("recarry", f"the fork head {fork[0]}:{fork[1]} does not contain main; parked: no identity of ours "
                           "merges into, pushes to or updates a contributor's fork, so the contributor brings the branch up "
                           "to date with main, and the new head is verdicted by their reviewer (decision 0017)", cls=OUTSIDE)
            br = item.get("branch") or self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefName", "--jq", ".headRefName")
            wt = Path(item.get("worktree") or self.state / "wt" / str(pr))
            if not wt.exists():
                self.run(["git", "fetch", "-q", "origin", br])
                # The worktree must hold the pull request's BRANCH, not a
                # detached HEAD: remerge_main.sh's app_push pushes only a
                # committed tip (HEAD == refs/heads/<branch>), and a detached
                # auto-merge sha is nobody's committed tip -- #1893, #1894,
                # #1896 all stopped there. -B, not -b: the orchestrator's
                # checkout often already holds the branch, and the recarry
                # wants it reset to origin's state before the merge.
                if not self.ok("git", "worktree", "add", "-q", "-B", br, str(wt), f"origin/{br}"):
                    self.free_holder(pr, wt, br)
                if not item.get("worktree"):
                    self.made_wts.append(wt)
            body = self.state / f"rb{pr}.md"
            body.write_text(self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "body", "--jq", ".body") + "\n")
            # The recarry itself takes 5-15 min inside app_push's prepr and logs
            # only on completion; this line makes it visible mid-flight.
            self.log(f"#{pr} recarry START (branch {br})")
            code, o = self.run(["bash", tool("remerge_main"), str(pr), str(wt), br, str(body)])
            if "MERGE CONFLICT" in o:
                raise Stop("recarry", "main does not merge without a resolution; that is a fixer's, and a re-review")
            failed = next((ln.strip() for ln in o.splitlines() if ln.startswith("REMERGE FAILED")), None)
            if failed:  # carry f7d2bf7c: git failed before any conflict, so nothing is owed a fixer
                red = re.search(r"(?m)^app_push: REFUSE: --recarry: the merged tree failed (.+?) \(rc=", o)
                then = (f"the merged tree is red at `{red[1]}`: the head goes back to its fixer, or main's red "
                        "is fixed first") if red else "run the train again once git answers"
                raise Stop("recarry", f"{failed}; {then}")
            if "PUSHED" not in o:
                # R9-RC-RECARRY-READBACK: app_push.sh --recarry confirms a race
                # inside its own bounded read-back, so no PUSHED here is a real
                # refusal -- OR a lag that outran app_push's budget (rare, but
                # the cost of a false stop is the whole pass: #2071 died here and
                # took four other verdicted pull requests, rc=1). Re-read the
                # head ONCE after a settle before declaring a stop: the recarry
                # moves the head, so a head that is no longer the pre-recarry h
                # proves the push landed despite the refusal. Nothing is proved
                # by the moved head EXCEPT that the branch advanced, which is the
                # only question a recarry refusal leaves open.
                self.sleep(RECARRY_RESETTLE)
                moved = self.head(pr)
                if not (is_sha(moved) and moved != h):
                    # The refusal is several lines (each prepr step, then
                    # app_push's die). The last 200 characters were only the die.
                    raise Stop("recarry", "the main merge pushed nothing: " + o.strip()[-2000:])
                self.carried(item, h)
                h = moved
                self.log(f"#{pr} recarry: app_push refused but the head moved to {h[:8]}; the push landed, not a stop")
            else:
                self.carried(item, h)
                h = self.head(pr)
            # app_push.sh --recarry's one line: prepr SKIPPED or RUNS, and why.
            path = next((ln.strip() for ln in o.splitlines() if "RECARRY:" in ln), "no RECARRY line")
            self.log(f"#{pr} recarry: main merged, head {h[:8]}; {path}")
        bot = self.bot_tip(h)  # after any recarry: the App push it makes cures a bot head
        if bot:
            raise self.bot_refusal(pr, h, bot)
        return h

    def merges_as_is(self, item: dict, h: str) -> bool:
        """Card 5 (tvofi, 2026-11-07): whether <h>, which lacks origin/main,
        merges as it stands -- no recarry and no fresh CI run. True only when
        RULESET requires no up-to-date branch (`strict_update` False: a strict
        or unreadable policy recarries as before), no grade holds the car (a
        held red is answered by a recarry and CI), git's merge of origin/main
        and <h> is clean (a conflict is the one content reason to recarry), and
        <h> is no GITHUB_TOKEN tip (whose cure is the recarry's App push). Then
        item["nr_base"] is the merge base, the tree <h>'s CI read, and the
        merge is graded against it at the merge (`grade_merge`)."""
        pr = item["pr"]
        if item.get("grade_held") or self.strict_update() is not False:
            return False
        got = self.merge_tree(self.git("rev-parse", "origin/main"), h)
        if got is None or got[1] or self.bot_tip(h):
            return False
        item["nr_base"] = self.git("merge-base", "origin/main", h)
        self.log(f"#{pr} no recarry: {h[:8]} merges with origin/main cleanly (merge tree {got[0][:8]}) and "
                 f"{RULESET} requires no up-to-date branch; the proven head merges, graded at the merge")
        return True

    def one(self, item: dict) -> None:
        self.hold_refresh()  # per item: a long item must not age the hold stale
        h = self.recarry(item)
        self.serial(item, h, item.get("nr_base"))

    def serial(self, item: dict, h: str, rb: "str | None") -> None:
        """`at_head`, recovering a MainMoved up to --main-moved-tries times: a
        foreign merge moved main under the settled head (step 4, or the guard
        before a merge), so the entry is re-carried onto the new main and every
        step from the CI wait on runs again at the new head -- the carry, the
        approval and --match-head-commit all re-read there. Past the bound, the
        stop is today's. The head wait judges the contexts a pull request's
        head carries (P34), read here, so no caller can hand it main's set."""
        req = self.required(pr_head=True)
        for n in range(self.main_moved_tries + 1):
            try:
                self.at_head(item, h, rb, req)
                if item.pop("sweep_after", False):
                    self.sweep_bots()  # P289: the record PR merges after the critical-path entry
                return
            except MainMoved as s:
                if n == self.main_moved_tries:
                    if n:
                        s.why += f" ({n} recarr{'y' if n == 1 else 'ies'} onto a moved main spent: --main-moved-tries)"
                    raise
                self.log(f"#{item['pr']} [MAIN-MOVED] {s.step}: {s.why}; recarry "
                         f"{n + 1}/{self.main_moved_tries} onto the new main, then CI again")
                h = self.recarry(item)
                rb = item.get("nr_base")
            except Stop:
                if item.pop("sweep_after", False):
                    self.sweep_bots()  # the entry stopped: the record PR waits no longer
                raise

    def one_overlap(self, item: dict) -> None:
        """`--overlap`'s serial step for one entry: its head was re-carried UP
        FRONT (a dropped entry, routed only by the proof, re-carries here at
        its turn), so its pull_request runs fired with the others' and this
        waits only for ITS required contexts. The queue's order holds: the
        caller lands entries one at a time, an earlier still-pending entry
        never jumped by a later eligible one."""
        h = item.get("rc_head") or self.recarry(item)
        self.serial(item, h, item.get("rc_base") or item.get("nr_base"))

    def at_head(self, item: dict, h: str, rb: "str | None", req: "list[str] | None") -> None:
        """Steps 2-7 at a settled head: wait its CI, carry the verdict, land
        it. `rb` None is today's serial guard (the head contains main). `rb`
        set (--overlap, recarried up front onto `rb`): the merge's guard is
        that main advanced only by this batch's own merges -- every earlier
        entry landed onto a main descending from `rb`, so an `rb` that is no
        longer main's ancestor is a change nobody graded. The file list is the
        three-dot diff either way: a head recarried up front meets current
        main exactly at `rb`, its merge-base. And an `rb` the world moved past
        still admits the merge -- the batch's own merges keep it an ancestor --
        so the tree ABOUT TO LAND is graded before the approvals and again at
        the merge itself (`grade_merge`); a red is held and recarried."""
        # R9-ADMIT-REQ: the head wait judges the ruleset's required contexts
        # only, as admission and settle/proof do -- a non-required lane (e.g.
        # the 180-min composed-proof) must never hold a landing whose
        # required set is green.
        red = [n for n in self.wait_ci(h, only=req) if n not in self.ignore]
        self.log(f"#{item['pr']} {h[:8]} ci red={red}")
        if red:
            raise HeadRed("red at the head: " + ", ".join(red), h, red)
        if GATE in req:
            self.cross_check(item["pr"], h)
        self.run(["git", "fetch", "-q", "origin", h])
        o = self.run(["bash", tool("app_approve"), "--carry", item["verdict"], h])[1]
        if "CARRY: yes" not in o:
            raise self.carry_refusal(item["pr"], item["verdict"], h, o)
        if rb is None and not self.contains_main(h):
            raise MainMoved("main", "origin/main moved during CI and is not in the head; run the train again")
        code, base = self.run(["git", "merge-base", "origin/main", h])
        if code or not is_sha(base.strip()):
            raise Stop("files", "git merge-base failed: " + base.strip()[-160:])
        # --no-renames: a rename lists both paths, so moving a policy file out of
        # the corpus still names the policy path it left.
        code, out = self.run(["git", "diff", "--no-renames", "--name-only", base.strip(), h])
        if code:
            raise Stop("files", "git diff failed: " + out.strip()[-160:])
        files = out.split()
        row = f"{ROW_DIR}/{item['pr']}.md"
        if row not in files:
            raise Stop("row", f"#{item['pr']} has no {row} in the three-dot diff; "
                       "the train writes none and the stamp's --require-rows "
                       "bar refuses an unrowed merge. Remedy: add the row on-branch "
                       "(moves the head: fresh verdict owed) or a separate row PR "
                       "(2158-pattern)", cls=ROW_MISSING)
        # THE OVERLAP GRADE, before the approvals: a car whose base the batch's
        # own merges moved is about to land on a tree no CI has read, so the
        # tree is graded first and a red posts no approval at all.
        self.grade_merge(item, h, rb, files)
        def guard() -> None:
            if rb is not None:
                self.run(["git", "fetch", "-q", "origin", "main"])
                if not self.ok("git", "merge-base", "--is-ancestor", rb, "origin/main"):
                    raise MainMoved("merge", "origin/main moved outside this batch before the merge; run the train again")
                # ... and the tree about to land, re-read at the merge itself:
                # a cached grade costs one merge-tree, a moved base is graded.
                self.grade_merge(item, h, rb, files)
                return
            if not self.contains_main(h):
                raise MainMoved("merge", "origin/main moved before the merge; run the train again")
            self.grade_merge(item, h, None, files)
        try:
            self.land(item["pr"], h, item, files, guard)
        except MainMoved:
            raise
        except Stop as s:
            # Serial only (a batch's proved heads never contain main): every
            # attempt refused AND main has moved past the head -- the #2290
            # shape, recarried up front onto a main the batch's own merges
            # then moved -- is answered by a recarry, not a stop.
            if s.step == "merge" and s.why.startswith("not merged after") and not self.contains_main(h):
                raise MainMoved("merge", s.why + "; origin/main has moved past the head") from None
            raise

    def land(self, pr: int, h: str, item: dict, files: list[str], guard) -> str:
        """Approve, preflight and merge <pr> at <h>, `guard()` raising Stop before
        each attempt when the base is not where the merge expects it; the merge sha."""
        if self.head(pr) != h:
            raise Stop("approve", "head moved", cls=HEAD_MOVED)
        fork = self.fork_head(pr)
        if fork is not None and not self.real:
            # A rehearsal merges the head into a branch of ours too: a fork head is put to the
            # contract on every base (on main, by `approve` below), and its base rule refuses it here.
            self.outside_contract(pr, h, fork)
        if self.real:
            self.policy_approve(pr, h, item, files)
            under = self.policy_gate(pr, h, files)  # step 5, re-read at the merge itself
            if under:
                self.log(f"#{pr} policy head lands under {under}")
            self.log(f"#{pr} approved ({self.approve(pr, h, item, files)})")
        undraft(self, pr, h, item)
        title = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "title", "--jq", ".title")
        pf = self.run(["bash", tool("preflight"), *map(str, item.get("issues", []))], stdin=title + "\n")[1]
        if re.search(r"(?m)^\s*REFUSE\b", pf) or not re.search(r"(?m)^\s*clean\b", pf):
            raise Stop("preflight", "the title did not pass preflight.sh: " + pf.strip()[-200:])
        self.unstale(h)
        said, carried, undrafted = "(no output)", False, False
        swept = []

        def sweep(k: "int | None") -> None:
            """P191, once per landing: a record PR that turned green mid-batch merges
            now and the existing recovery recarries this entry. P562: never on a
            non-policy refusal's attempt 1 (<k>), and for a policy refusal only
            below its reading (<k> None), so a refusal that clears in the same
            loop (#3405, 2026-11-11: a green proof voided) merges no record PR."""
            if swept or not self.bot_prs or k == 1:
                return
            swept.append(k)
            bot = self.sweep_bots()
            if bot:
                raise MainMoved("merge", f"the record PR #{bot} merged under the batch")
        k = waits = 0
        while k < self.merge_tries:
            k += 1
            if k == 1 and not waits:
                self.review_settle(pr, h)
            else:
                self.sleep(30)
            self.stamp_hold_wait()
            guard()
            code, whole = self.run(["gh", "pr", "merge", str(pr), "--repo", self.repo, "--merge",
                                    "--match-head-commit", h])
            said = " ".join(whole.split())[-240:] or "(no output)"
            st = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "state,mergeCommit",
                          "--jq", '"\\(.state) \\(.mergeCommit.oid)"')
            if st.startswith("MERGED"):
                self.log(f"#{pr} {st}")
                self.seen_mark(pr, "merged")
                break
            # Every refusal is logged with GitHub's own words (train-b5, #2290:
            # eight silent attempts, "not merged" and no reason). One that says
            # the base moved is a MainMoved -- the recovery's to answer.
            self.log(f"#{pr} merge attempt {k}/{self.merge_tries} refused (rc={code}): {said}")
            if BASE_MOVED.search(said):
                raise MainMoved("merge", f"GitHub refused the merge because the base moved: {said}")
            if STILL_DRAFT.search(said):
                # P609: a draft is a state, not a race. Admitted as a draft: the
                # train readies it once and attempts again; any other draft was
                # drafted after admission (its author's) and is left as a hold.
                if not item.get("draft") or undrafted:
                    raise Stop("merge", f"#{pr} drafted after admission: left as a hold")
                undrafted = True
                undraft(self, pr, h, item)
                continue
            policy = bool(BRANCH_POLICY_SAID.search(said))
            if not policy:
                sweep(k)
            if policy:
                why, wait, approval = self.policy_refusal(pr, h)
                self.log(f"#{pr} base-branch policy refusal, whole: {' '.join(whole.split()) or '(no output)'}; "
                         f"read: {why}")
                if wait:
                    # Carry 5 (d): a required context still pending is a wait, not a
                    # spent attempt; the waits are bounded by `polls`, wait_ci's cap.
                    if waits >= self.polls:
                        raise Stop("merge", f"not merged after {k} attempt(s) and {waits} wait(s), each refusal "
                                   f"read as a wait: {why}; the last refusal: {said}", cls=BRANCH_POLICY)
                    waits, k = waits + 1, k - 1
                    continue
                if approval and not carried:
                    carried = True
                    how = self._carry_owner_approval(pr, h, item, files)
                    if how:
                        self.log(f"#{pr} approved ({how}) at {h[:8]} after the policy refusal")
                        continue
                    why += f"; no approval carried: {item.get('carry_refused', 'unread')}"
                sweep(None)  # the refusal is neither a wait nor a carriable approval: the s44 shape
                raise Stop("merge", f"not merged after {k} attempt(s): parked, {why}; the last refusal: {said}",
                           cls=BRANCH_POLICY)
        else:
            raise Stop("merge", f"not merged after {self.merge_tries} attempts; the last refusal: {said}",
                       cls=BRANCH_POLICY if BRANCH_POLICY_SAID.search(said) else None)
        owner, name = self.repo.split("/")
        q = ('query={repository(owner:"%s",name:"%s"){pullRequest(number:%d){closingIssuesReferences(first:10)'
             "{nodes{number state}}}}}" % (owner, name, pr))
        self.log(f"#{pr} closes {self.out('gh', 'api', 'graphql', '-f', q)[-160:]}")
        if self.real:
            self.run(["bash", tool("worktree_gc"), self.repo])
            self.post_merge(pr)
        return st.split()[-1]

    def post_merge(self, pr: int) -> None:
        """The post-merge bookkeeping, by `postmerge.py` (the record-issue line, the
        roster stage, main's suite state), off the merge path: the merge is
        spooled (`--defer`) under the queue state and a detached `drain` runs
        it, so the next entry never waits on the roster write
        (R11-TRAIN-THROUGHPUT). A spool refusal runs the synchronous form, as
        before: its OWED lines are logged and never undo or stop the merge; the
        tool itself opens the ledger's `postmerge-owed` event for a step that
        failed."""
        pm, q = [sys.executable, "-I", tool("postmerge")], str(self.queue_state)
        code, o = self.run([*pm, str(pr), "--repo", self.repo, "--queue-state", q, "--defer"])  # mut:postmerge
        if code == 0:
            self.log(f"#{pr} postmerge SPOOLED")
            why = (self.detach or detach)([*pm, "drain", "--queue-state", q], self.queue_state / "postmerge.drain.log")
            if why:
                self.log(f"#{pr} postmerge drain not started ({why}); the beat's postmerge-drain row drains it")
            return
        self.log(f"#{pr} postmerge spool refused (rc={code}: {o.strip()[-160:]}); running it now")
        code, o = self.run([*pm, str(pr), "--repo", self.repo, "--queue-state", q])
        for ln in o.splitlines()[-6:]:
            if ln.startswith(("OWED", "set-stage owed", "main ")):
                self.log(f"#{pr} {ln}")
        if code != 0:
            self.log(f"#{pr} post-merge steps OWED (rc={code}); the merge stands")

    def policy_refusal(self, pr: int, h: str) -> "tuple[str, bool, bool]":
        """Why GitHub's base-branch policy refused <pr> at <h> (carries 1-3,
        P34), read from `gh pr view --json mergeStateStatus,reviewDecision,
        statusCheckRollup` against the head's required contexts: (reason,
        wait, approval). `wait` -- a required context still pending or not
        yet reported, or the state unreadable -- retries as before; anything
        else parks the entry with the reason, never 8 blind attempts. A
        required context red names it; `approval` marks the refusal an
        approval can answer (REVIEW_REQUIRED, or BLOCKED with every required
        context green: the ruleset's extra approval at the moved head)."""
        code, o = self.run(["gh", "pr", "view", str(pr), "--repo", self.repo, "--json",
                            "mergeStateStatus,reviewDecision,statusCheckRollup"])
        try:
            d = json.loads(o) if code == 0 else None
            req = self.required(pr_head=True)
        except (ValueError, Stop):
            d = None
        if not isinstance(d, dict):
            return f"the merge state could not be read ({o.strip()[-120:] or 'no output'})", True, False
        entries = d.get("statusCheckRollup") or ()
        last = rollup_states(entries)
        seen: dict = {}
        for c in entries:
            nm = c.get("name") or c.get("context") or "?"
            seen.setdefault(nm, set()).add((c.get("conclusion") or c.get("state") or c.get("status") or "").upper())
        # A deferral gate (gate.py `deferral`) fails at once beside a gate that
        # passed (a CI review run's), and collapsing by name hides it (P590):
        # the same-named contexts are read together, and a failing GATE beside
        # a passing one, or while `_gate_busy` (classify_at's reading: gate.py's
        # `busy` over the ci.yml runs, not any unfinished workflow) names a run,
        # is a deferral. A failure stamped strictly newer than every pass is a
        # real red (P608: #3445). The deferral is only the gate's own: the other
        # required contexts are read below, so a red beside it is still named.
        deferral = bool(GATE in req and GATE not in self.ignore and seen.get(GATE, set()) & set(POLICY_RED)
                        and ((("SUCCESS" in seen[GATE]) and not rollup_red_after_pass(entries, GATE))
                             or self._gate_busy(h, self._check_runs(h))))
        red = [n for n in req if n not in self.ignore and last.get(n) in POLICY_RED and not (deferral and n == GATE)]
        pending = [n for n in req if n not in self.ignore and n not in red
                   and (last.get(n) not in ("SUCCESS", "SKIPPED", "NEUTRAL") or (deferral and n == GATE))]
        ms, rd = d.get("mergeStateStatus") or "?", d.get("reviewDecision") or "none"
        state = f"mergeStateStatus {ms}, reviewDecision {rd}"
        if red:
            return f"required context(s) red at {h[:8]}: {', '.join(red)} ({state})", False, False
        if pending:
            why = " -- gate is a deferral: its deciding run settles it" if deferral else ""
            return f"required context(s) not yet green at {h[:8]}: {', '.join(pending)}{why} ({state})", True, False
        if rd in ("REVIEW_REQUIRED", "CHANGES_REQUESTED") or ms == "BLOCKED":
            if self.review_run_settling(pr, h):
                return (f"{state}: every required context is green and the approver's approval sits at "
                        f"{h[:8]}, whose `CI review` run is unfinished or ended under {REVIEW_SETTLE_SECONDS} s "
                        "ago: the policy has not caught up"), True, False
            if rd == "APPROVED":  # a review exists: only its last-push rule can be unmet
                return (f"{state}: every required context is green and a review exists, so the missing "
                        f"requirement is an approval of the last push, at the moved head {h[:8]}"), False, True
            return (f"{state}: every required context is green, so the missing requirement is a review "
                    f"at {h[:8]}"), False, rd != "CHANGES_REQUESTED"
        return f"{state}, every required context green: no cause read", False, False

    def review_runs(self, h: str) -> "list[tuple[str, str, float | None]] | None":
        """The `CI review` runs (ci.yml on `pull_request_review`) at <h>:
        (id, status, updated epoch or None); None when the listing is unreadable."""
        code, o = self.run(["gh", "api", f"repos/{self.repo}/actions/runs?event=pull_request_review"
                            f"&head_sha={h}&per_page=20", "--jq",
                            '.workflow_runs[] | "\\(.id) \\(.status) \\(.updated_at)"'])
        if code != 0:
            return None
        runs = []
        for ln in o.splitlines():
            f = ln.split()
            if len(f) in (2, 3):
                try:
                    at = datetime.datetime.fromisoformat(f[2].replace("Z", "+00:00")).timestamp() if len(f) == 3 else None
                except ValueError:
                    at = None
                runs.append((f[0], f[1], at))
        return runs

    def review_run_settling(self, pr: int, h: str) -> bool:
        """P331 (2): a `CI review` run at <h> is unfinished or concluded under
        REVIEW_SETTLE_SECONDS ago AND the approver App's APPROVED review sits at
        exactly <h>. The policy that refused is then the run's lag, not a missing
        review; `land`'s merge_tries x 30-s loop bounds the wait. Unreadable: no."""
        runs = self.review_runs(h)
        if not runs:
            return False
        now = self.wall()
        fresh = any(st != "completed" or (at is not None and now - at < REVIEW_SETTLE_SECONDS)
                    for _, st, at in runs)  # mut:settling
        if not fresh:
            return False
        try:
            return any(r.get("state") == "APPROVED" and r.get("commit_id") == h
                       and (r.get("user") or {}).get("login") == APPROVER_LOGIN
                       for r in self._reviews(pr, "the review-run settle"))
        except (Stop, ValueError):
            return False

    def actions_mark(self) -> "str | None":
        """The newest `updated_at` among the completed runs of the repository's 30
        newest-created workflow runs: one listing. The reading after a poll that
        equals the one before it means no run in the repository completed between
        them -- Actions measurably stalled (TRAIN-WAIT-CAP-OUTAGE; 2026-11-11
        20:12-21:09Z, 218 jobs queued). "" when none of the 30 has completed; None
        when the listing is unreadable."""
        code, o = self.run(["gh", "api", f"repos/{self.repo}/actions/runs?per_page=30", "--jq",
                            '[.workflow_runs[] | select(.status == "completed") | .updated_at] | max // ""'])
        return o.strip() if code == 0 else None

    def counted_poll(self, readable: bool, mark: list) -> bool:
        """Whether a wait's poll counts toward `wait_cap_s`: it read its own
        listing, and `actions_mark` read a value other than the previous poll's
        (`mark`, [] before the first reading, updated in place; a first reading
        has nothing to equal, so it counts). An unread poll adds no GitHub call."""
        if not readable:
            return False
        now = self.actions_mark()
        if now is None:
            return False
        moved = not mark or mark[0] != now  # mut:stalled
        mark[:] = [now]
        return moved

    def review_settle(self, pr: int, h: str) -> None:
        """Before the FIRST merge attempt (P86, P331): the approval's `CI review`
        run at <h> must conclude, or base-branch policy refuses the merge. It is
        bounded by `wait_cap_s` of COUNTED wait: the 5-s grain for the first
        `polls` reads, then POLL_SECONDS (the CI-wait budget; measured p50 91 s,
        p90 2388 s, p95 5549 s). A poll that cannot read the listing, or reads
        while Actions is stalled (`counted_poll`), adds nothing and neither ends
        the wait nor counts toward the cap (TRAIN-WAIT-CAP-OUTAGE). The
        still-running line is logged at most once per POLL_SECONDS of counted
        wait. At the cap the merge proceeds as before."""
        waited = last_logged = 0.0
        cap, mark, n = self.wait_cap_s(), [], 0
        while waited < cap:
            grain = REVIEW_POLL_SECONDS if n < self.polls else POLL_SECONDS
            n += 1
            self.sleep(grain)
            runs = self.review_runs(h)
            open_ = [r[0] for r in runs or () if r[1] != "completed"]
            if runs is not None and not open_:
                return
            if not self.counted_poll(runs is not None, mark):
                self.log(f"#{pr} review-run wait at {h[:8]}: " + (
                    "the listing is unreadable" if runs is None else "no run in the repository completed "
                    "since the previous poll (Actions stalled)") + f"; not counted ({int(waited)} s of {cap} s)")
                continue
            waited += grain
            if not last_logged or waited - last_logged >= POLL_SECONDS:
                last_logged = waited
                self.log(f"#{pr} review run(s) {', '.join(open_)} at {h[:8]} still running; the merge waits "
                         f"({int(waited)} s of {cap} s)")

    def release_worktrees(self, pr: "int | None" = None) -> None:
        """Before the run's closing line (and again, a no-op, in `train`/`batch`'s
        finally), remove the recarry worktrees THIS run created under
        its state dir, so the next run's pre-flight does not find the train's
        own worktree holding a branch (train-b5, #2290: PARKed by
        ~/hpo-orch/train-b5/wt/2290). Never forced: one with changes stays,
        logged NOT released; a queue entry's own `worktree` is never touched.
        With <pr>, only that entry's (`skip`, P655: #3464's branch stayed
        checked out in wt/3464 after its skip, so update_pr.sh exited 75 BUSY)."""
        mine = [wt for wt in self.made_wts if pr is None or Path(wt) == self.state / "wt" / str(pr)]
        if not mine:
            return
        lc, listed = self.run(["git", "worktree", "list", "--porcelain"])
        reg = {str(Path(ln[9:]).resolve()) for ln in listed.splitlines() if ln.startswith("worktree ")}
        for wt in mine:
            if lc == 0 and str(Path(wt).resolve()) not in reg and not Path(wt).exists():
                self.log(f"released {wt} (already collected)")  # worktree_gc.sh took it with the merged branch
                continue
            code, o = self.run(["git", "worktree", "remove", str(wt)])
            self.log(f"released {wt}" if code == 0 else
                     f"NOT released {wt} (rc={code}: {o.strip()[-160:]}); remove it by hand")
        self.made_wts = [wt for wt in self.made_wts if wt not in mine]

    def hold_refresh(self) -> None:
        """Publish, or refresh, the record-beat hold ref (R10-TRAIN-HOLD).

        The ref points at a commit made NOW, through the API and never a
        `git push`: its committer date is the publication time the record
        beat reads as the hold's age, and creating the ref through the API
        starts no push-triggered run. A failure is logged and the train runs
        on -- the pre-fix behaviour -- because the hold guards a bookkeeping
        beat, and stopping a merge train for it is the worse failure."""
        if not (self.real and self.hold_armed):
            return
        tip = self.out("git", "rev-parse", "origin/main")
        tree = self.out("git", "rev-parse", tip + "^{tree}") if is_sha(tip) else ""
        if not (is_sha(tip) and is_sha(tree)):
            self.held = False
            self.log(f"NOT held: origin/main is unreadable ({tip[:40]!r}); the record beat is not held")
            return
        code, said = self.run(
            ["gh", "api", "--method", "POST", f"repos/{self.repo}/git/commits",
             "--input", "-", "--jq", ".sha"],
            stdin=json.dumps({"message": f"train hold pid={os.getpid()}",
                              "tree": tree, "parents": [tip]}))
        sha = next((w for w in said.split() if is_sha(w)), "")  # not said.strip(): a gh warning may trail it
        if code or not is_sha(sha):
            self.held = False
            self.log(f"NOT held: the hold commit was refused (rc={code}: {said.strip()[-160:]})")
            return
        # A hold this run owns is a PATCH; the first one is a create, and a
        # stale ref a crashed train left is taken over by the PATCH fallback.
        method = "PATCH" if self.held else "POST"
        ref_url = (f"repos/{self.repo}/git/refs/heads/train-hold" if method == "PATCH"
                   else f"repos/{self.repo}/git/refs")
        payload = {"sha": sha, "force": True} if method == "PATCH" else {"ref": HOLD_REF, "sha": sha}
        code, said = self.run(["gh", "api", "--method", method, ref_url, "--input", "-"],
                              stdin=json.dumps(payload))
        if code and method == "POST":
            code, said = self.run(
                ["gh", "api", "--method", "PATCH", f"repos/{self.repo}/git/refs/heads/train-hold",
                 "--input", "-"], stdin=json.dumps({"sha": sha, "force": True}))
        if code:
            self.held = False
            self.log(f"NOT held: the hold ref was refused (rc={code}: {said.strip()[-160:]})")
            return
        if method == "POST":  # a create, or a crashed train's take-over; a refresh is silent  # mut:holdlog
            self.log(f"TRAIN HOLD {HOLD_REF} {sha[:8]}: the record beat waits")
        self.held = True

    def hold_release(self) -> None:
        """Delete the hold ref at the closing line, so the record beat resumes.

        Idempotent: every closing path calls it, the last one finding the ref
        already gone. A refused delete is logged with the expiry that bounds
        the damage, never raised -- the train's merges have already landed."""
        if not self.held:
            return
        self.held = False
        code, said = self.run(["gh", "api", "--method", "DELETE",
                               f"repos/{self.repo}/git/refs/heads/train-hold"])
        self.log("TRAIN HOLD released" if not code else
                 f"NOT released: {HOLD_REF} stays (rc={code}: {said.strip()[-160:]}); "
                 "it expires at the beat's own bound, or delete it by hand")

    def stamp_hold_age(self) -> "float | None":
        """Seconds since the stamp hold commit was made, or None when no hold
        stands or its age is unknowable (unreadable, or dated ahead of this
        clock). A negative age is returned as is: the caller reads it as live and
        bounds it by its own poll count, since this hold guards main against a
        merge and a slow train clock must not read a just-taken hold as absent.
        Two reads: the ref, then its commit date."""
        sha = self.out("gh", "api", f"repos/{self.repo}/git/ref/{STAMP_HOLD_REF.removeprefix('refs/')}",
                       "--jq", ".object.sha").strip()
        if not is_sha(sha):
            return None
        stamp = self.out("gh", "api", f"repos/{self.repo}/git/commits/{sha}", "--jq", ".committer.date").strip()
        try:
            age = time.time() - datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None
        return age

    def stamp_hold_wait(self) -> None:
        """Before a merge attempt: wait while a stamp holds main (STAMP-HOLD).
        A hold at or past STAMP_HOLD_MAX_AGE_S is a dead holder's: taken over
        and logged, not deleted. Only a real train (it merges into main) waits."""
        if not self.real:
            return
        waited = 0
        while True:
            age = self.stamp_hold_age()
            if age is None:
                return
            # a future-dated hold (a slower clock here) is live; the wait's own
            # elapsed time bounds it where its age never would
            if max(age, waited) >= STAMP_HOLD_MAX_AGE_S:
                self.log(f"STAMP-HOLD taken over: {STAMP_HOLD_REF} is {int(max(age, waited))}s old, past "
                         f"{STAMP_HOLD_MAX_AGE_S}s; its holder is dead")
                return
            self.log(f"STAMP-HOLD: a stamp is running ({int(age)}s old); no merge until it exits")
            self.hold_refresh()  # the record beat reads train-hold stale at HOLD_MAX_AGE_S; this wait runs to 7200
            self.sleep(STAMP_HOLD_POLL_S)
            waited += STAMP_HOLD_POLL_S

    def unwind(self) -> None:
        """The closing lines of a train or batch, run once a stop is already
        unwinding it: release the worktrees, then the hold, ignoring a second stop."""
        with stop_ignored():
            self.release_worktrees()
            self.hold_release()
            self.pause_resume("train exit")

    # --- the CI pause (ci_pause.py: pause the lowest-priority PR's CI while the head's job queues) ---
    def ci_pause(self):
        """The train's one CiPause, built on first use; None when the module cannot load."""
        if getattr(self, "_ci_pause", None) is None:
            try:
                if str(Path(__file__).resolve().parent) not in sys.path:
                    sys.path.insert(0, str(Path(__file__).resolve().parent))
                import ci_pause
                self._ci_pause = ci_pause.CiPause(self)
            except Exception as e:  # noqa: BLE001 - the pause is an optimisation, never a gate
                self.log(f"PAUSE unavailable: {str(e)[:120]}")
                self._ci_pause = False
        return self._ci_pause or None

    def protected_prs(self) -> "set[int]":
        """Pull requests the pause may never touch: in the train's batches, in its spool, or seen with a verdict."""
        out: set = set()
        for batch in (getattr(self, "_queue", None) or {}).get("batches") or []:
            out |= {int(e["pr"]) for e in batch if isinstance(e, dict) and str(e.get("pr", "")).isdigit()}
        out |= {int(e["pr"]) for e in spool_read(self.state)[0]}
        out |= {int(k) for k, v in (getattr(self, "_seen", None) or {}).items()
                if str(k).isdigit() and isinstance(v, dict) and v.get("verdict")}
        return out

    def pause_poll(self, runs, h: str) -> None:
        cp = self.ci_pause()
        if cp is not None:
            try:
                cp.poll(runs, h)
            except Exception as e:  # noqa: BLE001
                self.log(f"PAUSE error: {str(e)[:120]}")

    def hold_reruns(self, h: str, what: str) -> None:
        """Carry 6 (ii): before a re-run at <h>, wait while `CiPause.hold` names a queued priority
        run (logged HOLD once, HOLD-END when it clears), at most HOLD_POLLS polls (HOLD-EXPIRED).
        No pause module, or a hold that raises, waits for nothing."""
        cp = self.ci_pause()
        for k in range(HOLD_POLLS if cp is not None else 0):
            try:
                why = cp.hold(h)
            except Exception as e:  # noqa: BLE001
                self.log(f"HOLD error: {str(e)[:120]}")
                return
            if not why:
                if k:
                    self.log(f"HOLD-END {what} at {h[:8]} after {k} poll(s)")
                return
            if not k:
                self.log(f"HOLD {what} at {h[:8]}: {why}")
            self.sleep(POLL_SECONDS)
        if cp is not None:
            self.log(f"HOLD-EXPIRED {what} at {h[:8]} after {HOLD_POLLS} poll(s): re-running")

    def pause_resume(self, why: str) -> None:
        cp = self.ci_pause()
        if cp is not None:
            try:
                cp.resume_all(why)
            except Exception as e:  # noqa: BLE001
                self.log(f"RESUME error: {str(e)[:120]}")

    def train(self, queue: list[dict]) -> int:
        try:
            return self._train(queue)
        finally:
            self.unwind()

    def _train(self, queue: list[dict]) -> int:
        self.log(f"TRAIN pid={os.getpid()} queue={len(queue)} "
                 f"({' '.join('#%d' % int(i['pr']) for i in queue) or 'empty'})")
        self.state.mkdir(parents=True, exist_ok=True)
        self.pause_resume("train start")
        self.hold_armed = True
        self.hold_refresh()  # before anything can merge: the record beat waits
        for item in self.preflight(queue):
            try:
                self.one(item)
            except Stop as s:
                self.release_worktrees()  # before the closing line, which stays last
                self.hold_release()
                self.log(f"TRAIN STOPPED #{item.get('pr')} {s.step}: {classified(s)}")
                return 1
        self.release_worktrees()
        self.hold_release()
        self.log("TRAIN DONE")
        return 1 if self.skipped else 0

    def pre_flight_reader(self):
        """The one PreFlight construction `preflight` and `preflight_entry` share."""
        sys.modules.setdefault("merge_train", sys.modules[__name__])  # one Stop class, not two
        if str(Path(__file__).resolve().parent) not in sys.path:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
        import queue_pre_flight
        return queue_pre_flight.PreFlight(self.repo, train=self, checkout=ROOT, bot_cured=True,
                                          free_holders=self.free_holders)

    def preflight_entry(self, item: dict) -> "tuple[str, str, str]":
        """(status, step, why) of one entry under the same construction `preflight` uses."""
        return self.pre_flight_reader().entry(item)

    def readmit_refusal(self, item: dict, rec: dict) -> "str | None":
        """`add`'s re-read of an entry the live train skipped (<rec>, its QUEUE_SEEN
        record) at this same verdict, which `already_held` admitted as the
        environment's: None admits it, else `<rule>: <why>`. A pre-flight park
        re-runs the pre-flight (carries 3/18); a READMIT_ON_GREEN skip needs the
        live head GREEN (`classify`'s reading) and the verdict carrying to it
        (review_carry.py: CARRY). Any other record reads nothing."""
        if rec.get("state") != "skipped" or str(item.get("verdict") or "") != str(rec.get("verdict") or ""):
            return None
        cls = rec.get("class")
        if cls == PREFLIGHT_PARK:
            status, step, why = self.preflight_entry(item)
            return None if status == "PASS" else f"{step}: {why} (the pre-flight park at this verdict still holds)"
        if cls not in READMIT_ON_GREEN:
            return None
        pr, v = int(item["pr"]), str(item.get("verdict") or "")
        h = self.head(pr)
        if not is_sha(h):
            return f"readmit: [{cls}] skip at this verdict; could not read #{pr}'s live head: {h[:120]}"
        try:
            code, line = self.live_classify(h, pr)
        except Stop as s:
            code, line = None, s.why
        if code != 0:
            return (f"readmit: [{cls}] skip at this verdict; the live head {h[:12]} is not GREEN: "
                    f"{(line.splitlines() or [''])[0][:200]}")
        self.run(["git", "fetch", "-q", "origin", self.base, v, h])
        code, o = self.run(["python3", "-I", tool("review_carry"), v, h, "--main", f"origin/{self.base}",
                            "--verdict-only"])
        return None if code == 0 else (
            f"readmit: [{cls}] skip at this verdict; the verdict {v[:12]} does not carry to the live head "
            f"{h[:12]} ({(o.strip().splitlines() or ['no output'])[-1][:160]}): a new verdict re-admits it")

    def live_classify(self, h: str, pr: int) -> "tuple[int, str]":
        """`classify`'s reading of pull request <pr>'s head <h>: (0 GREEN, 1 RED, 3 WAIT, 4 APPROVAL-OWED; its line)."""
        return classify_cmd(self, h, pr, False)

    def record_drafts(self, queue: list[dict]) -> None:
        """P609: `item["draft"]` is `undraft`'s only licence and `add` alone set
        it, so a `--queue` file or `build_queue` entry never carried it. One
        `is_draft` read per entry lacking the key, at batch start (= admission);
        a head drafted after this read is its author's and is left alone."""
        if not self.real:
            return
        for item in queue:
            if "draft" not in item:
                item["draft"] = is_draft(self, int(item["pr"]))

    def preflight(self, queue: list[dict]) -> list[dict]:
        """`--pre-flight`: queue_pre_flight.py's admission reads over the whole
        queue before anything waits or merges; a PARK or FAIL entry is logged
        `PARK #<pr> <step>: <why>`, left out and reported in skipped.json
        (phase `pre-flight`) instead of stopping the train at its turn. The
        reads are the train's own methods on THIS train; the two the train now
        cures itself pass -- a bot tip (its recarry is the App push) and, under
        --free-holders, a holder `freeable` clears. A rehearsal reads none."""
        if not (self.pre_flight and self.real):
            return list(queue)
        pf = self.pre_flight_reader()
        keep = []
        for item in queue:
            status, step, why = pf.entry(item)
            if status == "PASS":
                keep.append(item)
                continue
            self.log(f"PARK #{item.get('pr')} {step}: {why}")
            row = {"pr": item.get("pr"), "phase": "pre-flight", "reason": f"{step}: {why}",
                   "verdict": item.get("verdict")}
            # PreFlight parks at `recarry` for one cause, the worktree holder
            # (`worktree_holder`): the environment's, so P189's exception reaches it.
            cls = HOLDER if step == "recarry" else PREFLIGHT_PARK
            row["class"] = cls
            self.skipped.append(row)
            self.seen_mark(item.get("pr"), "skipped", cls)
        (self.state / "skipped.json").write_text(json.dumps(self.skipped, indent=2) + "\n")
        self.log(f"PRE-FLIGHT: {len(keep)} of {len(queue)} admitted")
        return keep

    # ------------------------------------------------------ the queue builder
    def held_for_stamp(self, n: int) -> "str | None":
        """Carry 15 at `add`: why <n> waits for the stamp (HELD_FOR_STAMP), else
        None -- under `--stamp`, for a production pull request, and for a file
        list that could not be read (the fail-open direction: a record merged
        singly costs one gate run; a production PR held would wait a stamp)."""
        if self.stamp:
            return None
        code, o = self.run(["gh", "pr", "view", str(n), "--repo", self.repo, "--json", "files",
                            "--jq", ".files[].path"])
        return HELD_FOR_STAMP if code == 0 and record_pr(o.split()) else None

    def ready_batch(self, ready: "list[dict] | None", have: "set[int]") -> "list[dict]":
        """Carry 14 (tvofi 2026-11-01: batch by default): when an `add` starts a
        train, every other ready verdicted pull request (`build_queue`, or the
        sweep's own <ready>) joins its first batch, so one ready PR alone is the
        only single-PR start. <have>: the add's entry and the spooled leftovers.
        An unreadable queue starts over what the add holds, logged BATCH-READ."""
        if ready is None:
            try:
                ready = self.build_queue()
            except Stop as s:
                self.log(f"BATCH-READ {s.step}: {s.why}; the train starts over what the add holds")
                return []
        return [dict(e) for e in ready if int(e["pr"]) not in have]

    def build_queue(self) -> list[dict]:
        """`queue`: the train's queue, written from what is already machine-read
        (R10-FLOW-AUTOTRAIN) instead of assembled by hand in an agent's turn.
        Every open pull request, oldest (lowest number) first, is one line --
        `QUEUE #<pr> ...` when `admit_verdict` admits it, else `LEFT #<pr>:
        <why>`. Files are not read: a budget, policy or workflow head is
        queued like any other and goes to the serial route the batch's own
        admission applies (`file_class`, `raise_hold`, the policy gate), so
        the builder holds no second copy of those rules. A record pull request
        (`record_pr`, from the list's own files) is HELD-FOR-STAMP outside a
        `--stamp` queue (carry 15). An unreadable pull
        request list, approver identity or bus listing stops it: a queue built
        on a read that failed is a queue nobody read."""
        code, o = self.run(["gh", "pr", "list", "--repo", self.repo, "--state", "open", "--limit", "200",
                            "--json", "number,headRefOid,headRefName,files"])
        try:
            prs = json.loads(o) if code == 0 else None
        except ValueError:
            prs = None
        if not isinstance(prs, list):
            raise Stop("queue", f"the open pull requests could not be read: {o.strip()[-160:]}")
        sys.modules.setdefault("merge_train", sys.modules[__name__])  # proof_watch imports the train
        import proof_watch
        allow = proof_watch.verdict_allowlist(ROOT / "tools/pr/app_approve.sh")
        if allow is None:
            raise Stop("queue", "no VERDICT_AUTHORS / VERDICT_AUTHOR_ID in tools/pr/app_approve.sh")
        code, o = self.run(["git", "ls-remote", "origin", "refs/heads/verdict/*"])
        if code:
            raise Stop("queue", f"the verdict bus could not be listed: {o.strip()[-160:]}")
        tips = {}
        for ln in o.splitlines():
            sha, _, ref = ln.partition("\t")
            n = ref.strip().rpartition("/")[2]
            if is_sha(sha) and n.isdigit():
                tips[int(n)] = sha
        queue = []
        for pr in sorted(prs, key=lambda p: int(p.get("number") or 0)):
            got = self.admit_verdict(pr, tips.get(int(pr.get("number") or 0)), allow)
            if isinstance(got, str):
                self.log(f"LEFT #{pr.get('number')}: {got}")
                continue
            if not self.stamp and record_pr([f.get("path", "") for f in pr.get("files") or ()]):
                self.log(f"HELD-FOR-STAMP #{got['pr']}: {HELD_FOR_STAMP}")
                continue
            self.log(f"QUEUE #{got['pr']} verdict {got['verdict'][:12]} comment {got['verdict_comment']}"
                     + ("" if got["verdict"] == pr["headRefOid"] else f", carried to {pr['headRefOid'][:12]}"))
            queue.append(got)
            self.built_heads[got["pr"]] = pr["headRefOid"]
        return queue

    def admit_verdict(self, pr: dict, tip: "str | None", allow: "tuple[set, int]") -> "dict | str":
        """The queue entry for one open pull request, or why it has none. In
        order: not the record branch (`--bot-prs` merges that one, behind its
        own guard); `posted_verdict`; and its head is the verdict's, or
        `app_approve.sh --carry` says the verdict carries to it."""
        sys.modules.setdefault("merge_train", sys.modules[__name__])  # record_row imports the train
        import record_row  # the record branch's one spelling, as --bot-prs looks it up
        n, h = int(pr.get("number") or 0), pr.get("headRefOid") or ""
        if pr.get("headRefName") == record_row.RECORD_BRANCH:
            return f"the record pull request ({record_row.RECORD_BRANCH}): --bot-prs merges it"
        if not is_sha(h):
            return f"its head could not be read: {h[:60]!r}"
        got = self.posted_verdict(n, tip, allow)
        if isinstance(got, str):
            return got
        verdict, comment = got
        if verdict != h:
            self.run(["git", "fetch", "-q", "origin", verdict, h])
            o = self.run(["bash", tool("app_approve"), "--carry", verdict, h])[1]
            if "CARRY: yes" not in o:
                return f"the verdict {verdict[:12]} does not carry to head {h[:12]}: " \
                    + (o.strip().splitlines() or ["(no output)"])[-1][:160]
        return {"pr": n, "verdict": verdict, "verdict_comment": comment}

    def same_tree_posting(self, n: int, tip: str, body: str) -> bool:
        """The comment's `bus: verdict/<n> at <sha>,` names a commit that is not the tip
        but stands for it: bus.sh signs `<pr> <tree>`, so a tree posts once whatever
        commit carries it. True iff <sha> is an ancestor of <tip> and the two trees are
        equal (the objects from a fetch of verdict/<n>); a failed fetch or read is False."""
        m = re.search(rf"^bus: verdict/{n} at ([0-9a-f]{{40}}),", body, re.M)
        if not m or m.group(1) == tip:
            return False
        sha = m.group(1)
        if self.run(["git", "fetch", "-q", "origin", f"verdict/{n}"])[0]:
            return False
        if self.run(["git", "merge-base", "--is-ancestor", sha, tip])[0]:
            return False
        try:
            tree = self.tree(sha)
            return bool(tree) and tree == self.tree(tip)
        except Stop:
            return False

    def posted_verdict(self, n: int, tip: "str | None", allow: "tuple[set, int]") -> "tuple[str, str] | str":
        """(the merge verdict's head, its comment id) for pull request <n>, or
        why there is none: a confirmed verdict on the bus (`verdict/<n>`, at
        <tip>); the approver App's NEWEST `Fix review:` comment is that tip's
        posting -- its `bus: verdict/<n> at <tip>,` line, which bus.sh's post
        writes, so a confirmed-unposted or a superseded tip waits -- and is
        `merge`. The comment id rides the entry: the mandate approval quotes it
        and app_approve.sh's evidence gate reads it."""
        sys.modules.setdefault("merge_train", sys.modules[__name__])  # proof_watch imports the train
        import proof_watch  # the verdict grammar's one Python reader
        if tip is None:
            return f"no confirmed verdict on the bus (verdict/{n})"
        authors, vid = allow
        code, cs, why = self.pages(f"repos/{self.repo}/issues/{n}/comments")
        if code:
            return f"its comments could not be read: {why.strip()[-120:]}"
        vs = [c for c in cs if (c.get("user") or {}).get("login") in authors
              and (c.get("user") or {}).get("id") == vid and (c.get("body") or "").startswith("Fix review:")]
        if not vs:
            return f"verdict/{n} at {tip} is confirmed and not posted"
        v = max(vs, key=lambda c: (c.get("created_at") or "", c.get("id") or 0))
        body = v.get("body") or ""
        if f"\nbus: verdict/{n} at {tip}," not in body and not self.same_tree_posting(n, tip, body):
            return f"the newest posted verdict (comment {v.get('id')}) is not verdict/{n}'s tip {tip}"
        first = body.split("\n", 1)[0].rstrip("\r")
        got = proof_watch.parse_verdict(first)
        if got is None or got[0] != "merge":
            return f"the newest verdict is {got[0] if got else 'unparsed'}: {first[:120]}"
        why = self.stale_verdict(n, tip, got[1])
        if why:
            return why
        return got[1], str(v.get("id"))

    def stale_verdict(self, n: int, tip: str, head: str) -> "str | None":
        """P393: None, or why the merge verdict at verdict/<n>'s <tip> is stale. Every
        older `blocked <head>` commit on verdict/<n> is a finding at the same head;
        `stale_merge` rules on their bus-nonces (VERDICT.md, which each verdict
        commit carries as its review tree) against bus.sh's dispatch registry. An
        unreadable history refuses: it is never read as no blocked verdict."""
        import proof_watch
        if self.run(["git", "fetch", "-q", "origin", f"verdict/{n}"])[0]:
            return f"stale merge verdict undecidable: verdict/{n}'s history could not be read (fetch failed)"
        code, o = self.run(["git", "log", "--format=%H%x00%s", tip])
        if code:
            return f"stale merge verdict undecidable: verdict/{n}'s history could not be read: {o.strip()[-120:]}"
        blocked = []
        for ln in o.splitlines():
            c, _, subj = ln.partition("\x00")
            m = re.match(rf"verdict: #{n} (.*)$", subj)
            if c != tip and m and proof_watch.parse_verdict(m.group(1)) == ("blocked", head):
                blocked.append(c)
        if not blocked:
            return None

        def nonce(c: str) -> "str | None":
            code, o = self.run(["git", "show", f"{c}:VERDICT.md"])
            return None if code else proof_watch.verdict_nonce(o)

        try:
            registry = bus_registry().read_text()
        except OSError:
            registry = ""
        return stale_merge(n, head, nonce(tip), [nonce(c) for c in blocked], registry)

    # ------------------------------------------------------------- the batch
    def git(self, *argv: str) -> str:
        code, o = self.run(["git", *argv])
        if code:
            raise Stop("git", f"git {' '.join(argv)[:80]}: {o.strip()[-160:]}")
        return o.strip()

    def tree(self, rev: str) -> str:
        return self.git("rev-parse", f"{rev}^{{tree}}")

    def _checks_rule(self) -> "tuple[bool, dict]":
        """RULESET's required_status_checks rule's parameters, read live through
        `gh_read.ruleset_checks`: both reads conditional, their ETag and body shared
        with every process under the same $HPO_STATE_DIR (`gh_read.etag_dir`; a 304
        costs no core-bucket call)."""
        return gh_read.ruleset_checks(self.run, self.repo, RULESET)

    def strict_update(self) -> "bool | None":
        """Whether RULESET requires a branch up to date before its merge
        (`strict_required_status_checks_policy`), read live; None unreadable."""
        ok, params = self._checks_rule()
        got = params.get("strict_required_status_checks_policy")
        return got if ok and isinstance(got, bool) else None

    def required(self, pr_head: bool = False) -> list[str]:
        """The ruleset's required contexts, read live; less PR_ONLY unless
        <pr_head> (a pull request's head carries those; main and a proof never)."""
        ok, params = self._checks_rule()
        names = sorted(gh_read.required_contexts(params) - set(() if pr_head else PR_ONLY))
        if not ok or not names:
            raise Stop("proof", f"could not read {RULESET}'s required contexts; no proof is judged against a guessed list")
        return names

    def fetch_head(self, pr: int, h: str) -> None:
        """<h>, the head of <pr>, fetched into this clone, checked: the train's
        admission and queue_pre_flight.py's `entry` read it locally, and a head
        just pushed, or a fork's (only under refs/pull/<pr>/head), is absent
        until fetched, which a merge-base read misreports as `PARK files`
        (R11-INSTR-head-readiness part D). A Stop when neither fetch lands it."""
        if not self.run(["git", "fetch", "-q", "origin", h])[0]:
            return
        code, out = self.run(["git", "fetch", "-q", "origin", f"refs/pull/{pr}/head"])
        if code or self.run(["git", "cat-file", "-e", f"{h}^{{commit}}"])[0]:
            raise Stop("head", f"could not fetch #{pr}'s head {h[:12]} from origin: {out.strip()[-160:]}")

    def admit(self, item: dict, base: str, graders: list[str], mf, head_req: list[str]) -> dict:
        """The pull request as a batch entry: its head, its own files, and the
        merge_fastpath classes that route it serial (empty: it joins the batch).
        <head_req> is the required set a pull request's head carries
        (`required(pr_head=True)`), never main's."""
        pr, v = int(item["pr"]), item["verdict"]
        if not is_sha(v):
            raise Stop("queue", f"verdict '{v}' is not a 40-hex sha")
        h = self.head(pr)
        if not is_sha(h):
            raise Stop("head", f"could not read the head: {h[:120]}")
        target = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "baseRefName", "--jq", ".baseRefName")
        if target != self.base:
            raise Stop("base", f"#{pr} targets {target}, not {self.base}")
        # A GITHUB_TOKEN tip cannot join a proof (its pull_request runs are held,
        # so its required contexts may be ABSENT) but the SERIAL path cures it: its recarry at its
        # turn, once the batch's own merges moved main, is the App push. A head
        # still containing main then is refused there, as before.
        bot = self.bot_tip(h)
        self.fetch_head(pr, h)
        files = self.git("diff", "--no-renames", "--name-only", self.git("merge-base", base, h), h).split()
        measured = self.structure_measured(pr, h, base, files)
        route = sorted({c for f in files if (c := mf.file_class(f, graders, measured))} | ({BOT_ROUTE} if bot else set()))
        a = dict(item, pr=pr, head=h, files=files, route=route)
        if route:
            self.log(f"#{pr} serial: {', '.join(route)}")
            return a
        # R9-ADMIT-REQ: admission waits the ruleset's required contexts only,
        # as settle/proof already does -- a non-required lane (e.g. the 180-min
        # composed-proof) must never hold a batch whose required set is green.
        # Abort immediately on an initial verified ciproxy FAIL before burning wait_ci polls.
        if os.environ.get("HPO_IGNORE_CIPROXY") != "1":
            cp0 = _probe_ciproxy(self.run, f"origin/{self.base}", pr, h)
            if cp0["state"] == "fail":
                cp_names = sorted(cp0["reds"]) or ["ciproxy"]
                raise HeadRed(f"#{pr} red via ciproxy at its head: " + ", ".join(cp_names), h, cp_names)
        red = [n for n in self.wait_ci(h, only=head_req) if n not in self.ignore]
        if red:
            raise HeadRed(f"#{pr} red at its head: " + ", ".join(red), h, red)
        if self.real:
            ans, _st, _pend, _red = self.readiness(h, pr, "train", req=head_req, ciproxy_lane=False)
            if ans.answer == "not-ready":
                if ans.cause in ("moved", "conflict"):
                    raise Stop("readiness", f"#{pr} {ans.cause}: {ans.suffix()}")
                blocking = [n for n, d in sorted(ans.reds_detail.items())
                            if d.get("source") in ("ciproxy", "both") or n not in self.ignore]
                if blocking:
                    desc = ", ".join(f"{n}({ans.reds_detail[n]['source']})" for n in blocking)
                    raise HeadRed(f"#{pr} not ready ({ans.cause}): {desc}", h, blocking)
            o = self.run(["bash", tool("app_approve"), "--carry", v, h])[1]
            if "CARRY: yes" not in o:
                s = self.carry_refusal(pr, v, h, o)
                if s.cls is None:  # the unclassified echo keeps today's `#<pr>` prefix
                    s.why = f"#{pr} {s.why}"
                raise s
            if f"{ROW_DIR}/{pr}.md" not in files:
                raise Stop("row", f"#{pr} has no {ROW_DIR}/{pr}.md in the three-dot diff. "
                           "Remedy: add the row on-branch (moves the head: fresh verdict "
                           "owed) or a separate row PR (2158-pattern)", cls=ROW_MISSING)
            self.policy_approve(pr, h, item, files)
            under = self.policy_gate(pr, h, files)  # early refusal; land re-reads at the merge
            if under:
                self.log(f"#{pr} policy head admitted under {under}")
            # P86: approve now, while the proof and the earlier merges run, so the
            # approval's review-event CI run is over before this entry's merge.
            self.log(f"#{pr} approved at admission ({self.approve(pr, h, item, files)})")
        self.log(f"#{pr} admitted at {h[:8]}")
        return a

    def structure_measured(self, pr: int, h: str, base: str, files: "list[str]") -> frozenset:
        """The `measured` set `admit` hands `merge_fastpath.file_class` (carry 3):
        the structure budgets' closure unit, so a head whose only budget change
        is STRUCTURE_BUDGETS joins the batch, exactly when budget_raise_gate
        reads no raise at <h> (`raise_hold`, the train's one reading of a
        raise) and the gate's own selection runs structure.py over the head's
        merge with <base> (`structure_reaches` on `merge_tree`), so the batch
        proof grades every cap against the combined tree: a lowered cap beside
        another entry's growth reddens the proof and drops to serial. Any raise,
        an unread budget, a conflicting or unread merge, or a selection missing
        structure.py: the empty set, and the file routes serial as before."""
        if STRUCTURE_BUDGETS not in files:
            return frozenset()
        try:
            if self.raise_hold(pr, h, files)[0]:
                return frozenset()
            m = self.merge_tree(base, h)
            if m is None or m[1] or not self.structure_reaches(m[0], files):
                return frozenset()
        except Stop:
            return frozenset()
        return frozenset({_fastpath().closure.unit_of(STRUCTURE_BUDGETS)})

    def build(self, base: str, entries: list[dict]) -> tuple[list[dict], list[str], list[dict]]:
        """Proof commits over <base>: P_i is the merge GitHub will make of P_(i-1)
        and entry i's head -- git's own text merge in place of every driver
        the clone configures (`text_merge`), since GitHub runs none. An entry that does
        not merge cleanly onto the entries before it is returned to go serial,
        which covers every pairwise conflict and the three-way ones besides."""
        drivers = text_merge(self.run)
        if drivers is None:
            raise Stop("build", "git config could not be read: no proof is built under an unknown merge driver")
        kept, proofs, conflicted, last = [], [], [], base
        for a in entries:
            code, o = self.run(["git", *drivers, "merge-tree", "--write-tree", last, a["head"]])
            if code == 1:
                self.log(f"#{a['pr']} serial: conflict onto {last[:8]}")
                conflicted.append(a)
                continue
            tree = o.split()[0] if o.split() else ""
            if code or not is_sha(tree):
                raise Stop("build", f"git merge-tree on #{a['pr']}: {o.strip()[-160:]}")
            last = self.git("commit-tree", tree, "-p", last, "-p", a["head"], "-m",
                            f"batch proof: #{a['pr']} at {a['head'][:12]} onto {last[:12]}")
            kept.append(a)
            proofs.append(last)
        return kept, proofs, conflicted

    def launch(self, branch: str, sha: str) -> None:
        """Push <sha> to <branch> as the App and dispatch every required context's workflow on it."""
        wt = self.state / "batch-wt"
        if wt.exists():
            self.git("-C", str(wt), "checkout", "-q", "-B", branch, sha)
        elif not self.ok("git", "worktree", "add", "-q", "-B", branch, str(wt), sha):
            raise Stop("proof", f"could not make the proof worktree at {wt}")
        o = self.run(["bash", tool("app_push"), "--branch-only", self.repo, str(wt), branch])[1]
        self.branches.append(branch)
        if "PUSHED" not in o:
            raise Stop("proof", f"the App did not push {branch}: {o.strip()[-300:]}")
        for wf, extra in DISPATCH:
            code, o = self.run(["gh", "workflow", "run", wf, "--repo", self.repo, "--ref", branch, *extra])
            if code:
                raise Stop("proof", f"dispatching {wf} on {branch} was refused: {o.strip()[-160:]}")
        self.log(f"proof {branch} at {sha[:8]}: pushed, {len(DISPATCH)} workflows dispatched")

    def culprit(self, sha: str, base: str, kept: list[dict], red: list[str]) -> int | None:
        """The one entry whose own files lie in the closure of every script the
        proof's failing jobs name, under main's table or the proof's; None when
        no script is named (a job with no script) or more than one entry owns them."""
        code, runs, _ = self.pages(f"repos/{self.repo}/commits/{sha}/check-runs", "check_runs")
        runs = [] if code else runs
        scripts: set[str] = set()
        for c in runs:
            if c.get("name") in red and c.get("conclusion") not in GREEN:
                scripts |= set(FAILED_SCRIPT.findall(job_log(self.run, self.repo, c["id"]) or ""))
        if not scripts:
            return None
        unit = _fastpath().closure.unit_of
        tables = [json.loads(self.git("show", f"{rev}:tests/closures.json"))["closures"] for rev in (base, sha)]
        owners = {a["pr"] for a in kept for s in scripts for t in tables
                  if {unit(f) for f in a["files"]} & set(t.get(s, ()))}
        self.log(f"proof {sha[:8]} failing scripts {sorted(scripts)}, owned by {sorted(owners)}")
        return owners.pop() if len(owners) == 1 else None

    def merge_tree(self, base: str, head: str) -> "tuple[str, list[str]] | None":
        """The tree GitHub's own merge of <base> and <head> makes -- git's text
        merge in place of every driver this clone configures (`text_merge`),
        which is the merge `build` proves a batch with and never the ledger's
        -- and the paths it conflicts on ([] for a clean merge); None when git
        could not answer."""
        drivers = text_merge(self.run)
        if drivers is None:
            return None
        code, o = self.run(["git", *drivers, "merge-tree", "--write-tree", "--name-only", "--no-messages",
                            base, head])
        lines = [x.strip() for x in o.splitlines() if x.strip()]
        if not lines or not is_sha(lines[0]) or code not in (0, 1) or (code == 1) != (len(lines) > 1):
            return None
        return lines[0], lines[1:]

    def structure_reaches(self, tree: str, touched: "list[str]") -> bool:
        """Whether the gate's own selection would run structure.py for what
        this merge changes. `tests/closure.py select` reads the table at the
        tree it grades, so the grade reads the same table AT THE MERGE TREE,
        over every file that differs from the tree the head's CI read -- the
        car's own files plus whatever the base gained since. An unreadable
        table stops: a selection graded on a guess is not a grade."""
        try:
            closures = json.loads(self.git("show", f"{tree}:{GRADE_CLOSURES}"))["closures"]
            reached = set(closures[GRADE_STRUCTURE])
        except (Stop, ValueError, KeyError, TypeError) as e:
            raise Stop("grade", f"{GRADE_CLOSURES} at merge tree {tree[:8]} could not be read "
                       f"({str(e).splitlines()[0][:120] if str(e) else type(e).__name__}): structure.py's "
                       "selection is unknown, and the merge tree is not graded on a guess") from None
        unit = _fastpath().closure.unit_of
        return bool({unit(f) for f in touched} & reached)

    def grade_tree(self, tree: str, base: str, head: str, touched: "list[str]",
                   structure: "bool | None" = None) -> list[str]:
        """Run the gate's whole-tree checks over <tree>, the tree GitHub would
        make of <base> and <head>: the red checks, [] green. The tree is
        materialised as a throwaway worktree at a commit of that tree -- both
        checks read FILES, and each derives its root from its own path, so the
        worktree is the only thing either can read -- and removed before this
        returns, a killed train's own leftover included. `structure` is whether
        the gate's selection reaches the ratchet; None asks (`structure_reaches`)
        and a caller that already asked passes its answer, because that answer
        is the other half of the grade's cache key."""
        code, said = self.run(["git", "commit-tree", tree, "-p", base, "-p", head, "-m",
                               f"merge-train grade: {head[:12]} onto {base[:12]}"])
        commit = said.strip()
        if code or not is_sha(commit):
            raise Stop("grade", f"git commit-tree of merge tree {tree[:8]} refused (rc={code}): {commit[-160:]}")
        wt = self.state / "grade-wt"
        if wt.exists():  # a train killed mid-grade leaves one, and it is ours to replace
            self.run(["git", "worktree", "remove", "--force", str(wt)])
            self.run(["git", "worktree", "prune"])
        code, said = self.run(["git", "worktree", "add", "-q", "--detach", str(wt), commit])
        if code:
            raise Stop("grade", f"the grade worktree {wt} could not be made (rc={code}): {said.strip()[-160:]}")
        red: list[str] = []
        try:
            if structure is None:
                structure = self.structure_reaches(tree, touched)
            checks = [("policy_lint", ["node", POLICY_LINT_REL])]
            if structure:
                checks.append(("structure.py", ["python3", GRADE_STRUCTURE]))
            for name, argv in checks:
                started = self.clock()
                code, o = self.run(argv, cwd=wt)
                took = self.clock() - started
                tail = grade_reason(o)
                self.log(f"grade {name} {tree[:8]}: {'RED' if code else 'ok'} ({took:.0f}s)"
                         + (f" {tail}" if code else ""))
                if code:
                    red.append(f"{name} ({tail})")
            names = self.undefined_collisions(commit, base, head)
            self.log(f"grade undefined-names {tree[:8]}: " + (f"RED {'; '.join(names)}" if names else "ok"))
            if names:
                red.append(f"undefined-names ({'; '.join(names)[:200]})")
        finally:
            code, said = self.run(["git", "worktree", "remove", "--force", str(wt)])
            if code:
                self.log(f"grade: NOT removed {wt} (rc={code}: {said.strip()[-160:]}); the next run's "
                         "worktree_gc.sh prunes it")
        return red

    def undefined_collisions(self, merge: str, base: str, head: str) -> "list[str]":
        """Carry dd8248c8 (#3661), the merge-time undefined-name detector: for
        each .py file both <base> and <head> changed since their merge base,
        `collision_names` over the file at <merge>, <base> and <head>, as
        `<path>: <name>, ...`. A merge base or diff git cannot read is a Stop
        (`Train.git`), as every grade read: never a green on a guess.""" 
        mb = self.git("merge-base", base, head)
        if not is_sha(mb):
            return []
        sides = [set(self.git("diff", "--no-renames", "--name-only", mb, x).split()) for x in (base, head)]

        def show(at, path):
            code, o = self.run(["git", "show", f"{at}:{path}"])
            return None if code else o
        out = []
        for path in sorted(sides[0] & sides[1]):
            if path.endswith(".py"):
                names = collision_names(show(merge, path), show(base, path), show(head, path))
                if names:
                    out.append(f"{path}: {', '.join(names)}")
        return out

    def grade_merge(self, item: dict, h: str, rb: "str | None", files: list[str]) -> None:
        """Grade the tree <h> would land on, before a merge (R10-TRAIN-OVERLAP-GRADE).

        Under --overlap a serial car is re-carried onto `rb` at batch start and
        merged later, so the batch's OWN merges move the base under it: the
        tree that lands is a merge no CI has read, and the ruleset is
        non-strict -- #2586, the third instance after 6077bf70e and 143e2d0ac.
        Nothing is graded while the base is still `rb`: the head contains it,
        the merge is a fast-forward, and tree(h) is exactly what h's CI read.

        A red is HELD: the first time it is `MainMoved`, so `serial` re-carries
        onto the current base and CI judges the new head (the recarry-and-wait
        path). A clean recarry of the same car reproduces the same merge tree,
        so the second encounter is a plain stop -- a recarry must not launder
        a graded red back into a merge. The car stays `grade_held` until it
        merges, so that second encounter is reachable.

        `rb` None is the post-recarry path, graded only for a car this already
        held; the plain serial train grades nothing, because its guard already
        requires the head to contain main.
        """
        held = item.get("grade_held")
        if rb is None and held is None:
            return
        # The tree about to land is read from origin/main AS IT IS NOW: the
        # batch's own last merge is not in the local ref until it is fetched,
        # and a grade of a stale base grades a tree nobody is about to make.
        self.run(["git", "fetch", "-q", "origin", self.base])
        tip = self.out("git", "rev-parse", f"origin/{self.base}")
        if not is_sha(tip):
            raise Stop("grade", f"origin/{self.base} could not be read: {tip[:80]}")
        if tip == rb:
            return  # the batch moved nothing: tree(h) is the tree h's CI read
        got = self.merge_tree(tip, h)
        if got is None:
            raise Stop("grade", f"git could not build the merge tree of origin/{self.base} {tip[:8]} "
                       f"and {h[:8]}; no merge lands on a tree the train could not read")
        tree, conflicts = got
        if conflicts:
            why = (f"the batch's own merges moved origin/{self.base} past {rb[:8]} and #{item['pr']} no "
                   f"longer merges cleanly ({', '.join(conflicts[:6])})" if rb is not None else
                   f"#{item['pr']} still conflicts on the recarried base ({', '.join(conflicts[:6])})")
            raise MainMoved("grade", why + "; recarry and wait CI")
        touched = files
        if rb is not None:
            # --no-renames lists both sides of a rename; a superset only widens the gate's selection, never drops a check.
            touched = files + self.git("diff", "--no-renames", "--name-only", rb, tip).split()
            self.log(f"#{item['pr']} grade: origin/{self.base} moved {rb[:8]} -> {tip[:8]} by the batch's "
                     f"own merges since the recarry; grading the merge tree {tree[:8]}")
        # The grade's ANSWER is a function of two things and nothing else: the
        # tree (both checks read it) and whether the gate's selection reaches
        # the ratchet for the merge's files. Those two are the cache key, so a
        # second encounter with one tree costs no checks -- and a car that meets
        # a tree another car was graded on with a selection that DID reach the
        # ratchet is graded, never handed the earlier car's narrower green.
        structure = self.structure_reaches(tree, touched)
        red = self.graded.get((tree, structure))
        if red is None:
            red = self.grade_tree(tree, tip, h, touched, structure)
            self.graded[(tree, structure)] = red
        if not red:
            self.log(f"#{item['pr']} grade: merge tree {tree[:8]} green")
            return
        why = (f"the merge tree {tree[:8]} (origin/{self.base} {tip[:8]} with {h[:8]}) is red at "
               f"{', '.join(red)}")
        if held == tree:
            raise Stop("grade", why + "; the recarry produced the same tree, so the car is held, not recarried again")
        item["grade_held"] = tree
        raise MainMoved("grade", why + "; recarry and wait CI")

    def settle(self, tag: str, base: str, kept: list[dict], req: list[str],
               pushed=None) -> tuple[list[dict], list[str], list[dict]]:
        """The entries whose proof is green, their proofs, and the entries dropped
        to go serial. B: two or more are proved; D: one merges unproved.
        `pushed` (batch: the serial entries' pre-approval, once) runs right after
        the first proof's push, before its wait, so the approvals' `CI review`
        runs start beside the proof's jobs; with no proof (D, or nothing to
        prove) it runs before the return, ahead of any merge (R11-TRAIN-THROUGHPUT 3a)."""
        dropped: list[dict] = []
        n = 0
        while True:
            kept, proofs, conflicted = self.build(base, kept)
            dropped += conflicted
            if len(kept) < 2:
                if pushed:
                    pushed()
                return kept, proofs, dropped
            n += 1
            branch = f"batch/{tag}-{n}"
            self.launch(branch, proofs[-1])
            if pushed:
                pushed()  # mut:pushfirst
            red = self.wait_ci(proofs[-1], only=req, beat=f"proof {branch}")
            self.log(f"proof batch/{tag}-{n} {proofs[-1][:8]} red={red}")
            if "TIMEOUT" in red:
                raise Stop("proof", f"batch/{tag}-{n} never completed its required contexts; nothing merged")
            if not red:
                return kept, proofs, dropped
            pr = self.culprit(proofs[-1], base, kept, red)
            if pr is None and len(kept) == 2:
                pr = kept[1]["pr"]  # two sets of one: D merges the first unproved
            if pr is not None:
                self.log(f"#{pr} dropped to serial: the proof is red at {', '.join(red)}")
                dropped += [a for a in kept if a["pr"] == pr]
                kept = [a for a in kept if a["pr"] != pr]
                continue
            # Every all-but-one set, proved side by side; the green set dropping
            # the latest entry wins, so the queue's order keeps its priority.
            subs = []
            for a in kept:
                sub, p, c = self.build(base, [b for b in kept if b is not a])
                if not c and p:
                    n += 1
                    sbranch = f"batch/{tag}-{n}"
                    self.launch(sbranch, p[-1])
                    subs.append((a, sub, p, sbranch))
            green = [(a, sub, p) for a, sub, p, sbranch in subs
                     if not self.wait_ci(p[-1], only=req, beat=f"proof {sbranch}")]
            if not green:
                raise Stop("proof", f"red at {', '.join(red)} with every one of "
                           f"{', '.join('#%d' % a['pr'] for a in kept)} dropped; nothing merged: take them through run")
            a, sub, p = green[-1]
            self.log(f"#{a['pr']} dropped to serial: the set without it is green at {p[-1][:8]}")
            return sub, p, dropped + [a]

    def main_green(self, tip: str, req: list[str], why: str) -> None:
        """Stop unless every required context at the base's tip completed green.
        D's bound -- main's FULL push run, reverted first -- names one merge only
        on a base that was green under it; a proof is only red for its entries
        on such a base (review of #2044: a red main D-merged the wrong entry).
        Under `--overlap` the read is LOG-ONLY (the owner's P7 decision: do not
        wait on main's CI before a merge) -- a red base is logged, and the
        batch's own proofs and each head's own required contexts remain the
        gates that hold."""
        # R9-ADMIT-REQ: under --overlap the read is ONE pass, non-blocking --
        # the loop below would hold every batch through main's push-run window
        # (40-60 min measured) before admission, the wait the flag exists to
        # drop. The state is logged and the batch starts: a context still in
        # flight is a wait, never red, and only RED carries `why` (K15).
        if self.overlap:
            runs = self._check_runs(tip)
            state, pending, red = classify(latest_runs(runs or ()), req, FINAL)
            if runs is None:
                self.log(f"OVERLAP: {self.base} at {tip[:12]}: check runs unreadable; --overlap does not wait")
            elif state == "red":
                self.log(f"OVERLAP: {self.base} at {tip[:12]} is RED ({', '.join(red)}) {why}; "
                         "--overlap logs it and does not wait")
                self.infra_rerun(latest_runs(runs), red)
            elif state == "wait":
                self.log(f"OVERLAP: {self.base} at {tip[:12]} is still running ({', '.join(pending)}): "
                         "a wait, not red; --overlap does not wait")
            return
        red = self.wait_ci(tip, only=req)
        if red and self.infra_rerun(latest_runs(self._check_runs(tip) or ()), red):
            self.sleep(POLL_SECONDS)  # the re-run's check runs exist before the next read
            red = self.wait_ci(tip, only=req)
        if red:
            raise Stop("main", f"{self.base} at {tip[:12]} is not green ({', '.join(red)}) {why}; nothing more lands")

    def infra_rerun(self, latest: dict, red: list[str]) -> bool:
        """V142, in both main_green arms: each red context's workflow run whose
        failure is infrastructure alone (`infra_due`) is re-run once, failed
        jobs only, no sooner than its due time, and logged INFRA-RERUN; before
        then INFRA-RED names the due time and the red stands. Any read that
        fails leaves today's red. True when a re-run was requested."""
        done: set[str] = set()
        reran = False
        for name in red:
            m = RUN_URL.search((latest.get(name) or {}).get("details_url") or "")
            if not m or m.group(1) in done:
                continue
            rid = m.group(1)
            done.add(rid)
            code, att = self.run(["gh", "api", f"repos/{self.repo}/actions/runs/{rid}", "--jq", ".run_attempt"])
            if code or att.strip() != "1":
                continue
            code, jobs, _ = self.pages(f"repos/{self.repo}/actions/runs/{rid}/jobs?filter=latest", "jobs")
            failed = [] if code else [j for j in jobs if j.get("conclusion") == "failure"]
            logs = {j.get("id"): job_log(self.run, self.repo, j.get("id")) for j in failed}
            got = infra_due(1, failed, logs)
            if got is None:
                continue
            due, matched = got
            if self.wall() < due:
                at = datetime.datetime.fromtimestamp(due, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                self.log(f"INFRA-RED {name} run {rid}: rate-limited, re-run due at {at}")
                continue
            code, o = self.run(["gh", "api", "-X", "POST", f"repos/{self.repo}/actions/runs/{rid}/rerun-failed-jobs"])
            self.log(f"INFRA-RERUN {name} run {rid} attempt 1 ({', '.join(matched)})"
                     + (f"; the re-run request failed (rc={code}): {o.strip()[-120:]}" if code else ""))
            reran = reran or code == 0
        return reran

    def rerun_stale(self, h: str, runs=None) -> "dict[str, str]":
        """K15 (b)'s re-run half: {name: run id} for each check-run at <h> queued
        or in progress over a workflow run that has completed. Each such run is
        re-run once per head for the life of this Train (`stale_reran`), logged
        with its run id; a later call at the same head names it again and posts
        nothing. <runs> spares a check-run read the caller already made; an
        unreadable run is left out (GitHub's own merge refusal follows)."""
        reran: dict[str, str] = {}
        done = self.stale_reran.setdefault(h, set())
        posted = False
        for name, c in latest_runs((self._check_runs(h) if runs is None else runs) or ()).items():
            m = RUN_URL.search(c.get("details_url") or "")
            if run_state(c) != "pending" or not m:
                continue
            code, st = self.run(["gh", "api", f"repos/{self.repo}/actions/runs/{m.group(1)}", "--jq", ".status"])
            if code or not stale(c, st.strip()):
                continue
            if m.group(1) not in done:
                if not posted:
                    self.hold_reruns(h, "stale re-run")
                posted = True
                # #3885 L7: failed and cancelled jobs only; the whole run only when GitHub
                # refuses that (no failed or cancelled job to re-run).
                code, o = self.run(["gh", "api", "-X", "POST",
                                    f"repos/{self.repo}/actions/runs/{m.group(1)}/rerun-failed-jobs"])
                if code:
                    code, o = self.run(["gh", "api", "-X", "POST", f"repos/{self.repo}/actions/runs/{m.group(1)}/rerun"])
                self.log(f"STALE {name} at {h[:8]}: check-run {c.get('id')} {c.get('status')} over completed "
                         f"run {m.group(1)}; re-run once (rc={code}{': ' + o.strip()[-120:] if code else ''})")
                done.add(m.group(1))
            reran[name] = m.group(1)
        return reran

    def unstale(self, h: str) -> None:
        """K15 (b), before a merge attempt: `rerun_stale` at <h> (two recurrences
        on 2026-10-21, #2559 and #2567: a third goes to a root-cause seat), then
        each re-run name re-read until it concludes; still red or unconcluded is
        a stop. `wait_ci` runs the same re-run half while it waits (P671), so a
        run it already re-ran at this head is waited on, not posted again."""
        reran = self.rerun_stale(h)
        if reran:
            red = self.wait_ci(h, only=sorted(reran), beat=f"stale re-run at {h[:8]}")
            if red:
                raise Stop("ci", f"red at the head after the stale re-run of run(s) "
                           f"{', '.join(sorted(set(reran.values())))}: {', '.join(red)}")

    def is_merged(self, pr: int) -> bool:
        """Whether GitHub already reports <pr> MERGED -- the post-merge test for
        `--skip-bad`: a Stop that arrives after the merge API call must never be
        answered by retrying the entry (the merge may already have landed)."""
        return self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "state,mergeCommit",
                        "--jq", '"\\(.state) \\(.mergeCommit.oid)"').startswith("MERGED")

    def skip(self, pr: int, phase: str, why: str, cls: "str | None" = None,
             head: "str | None" = None) -> None:
        """`--skip-bad`: record one skipped entry -- logged as
        `SKIP #<pr> <phase>: <reason>` (the reason echoed verbatim from the Stop
        that would otherwise have printed `TRAIN STOPPED`, its block class in
        brackets when the shape is a known one) and collected for skipped.json.
        A red main is never skippable: the caller re-raises it. <head>, the head
        the entry stopped at when the caller knows it, is kept in QUEUE_SEEN for
        `already_held`'s moved-head re-admission (P690)."""
        self.log(f"SKIP #{pr} {phase}: " + (f"[{cls}] {why}" if cls else why))
        row = {"pr": pr, "phase": phase, "reason": why,
               "verdict": (getattr(self, "_seen", {}).get(str(pr)) or {}).get("verdict")}
        if cls:
            row["class"] = cls
        self.skipped.append(row)
        self.seen_mark(pr, "skipped", cls, head)  # out of the pending layer: a skip is not still to run (P189)
        self.release_worktrees(pr)  # P655: the skip ends the train's use of the entry's recarry worktree

    def seen_mark(self, pr, state: str, cls: "str | None" = None, head: "str | None" = None) -> None:
        """Record <pr>'s new state in the live train's QUEUE_SEEN (and its
        QUEUE_PENDING view) under the lock; a no-op outside `batch`'s queue."""
        rec = getattr(self, "_seen", {}).get(str(pr))
        q = getattr(self, "_queue", None)
        if rec is None or not q or q["closed"]:
            return
        rec["state"] = state
        rec.pop("class", None)
        rec.pop("head", None)
        if cls:
            rec["class"] = cls
        if head and is_sha(head):
            rec["head"] = head
        with queue_lock(self.state):
            if read_pid(self.state / QUEUE_OPEN) == os.getpid():
                queue_seen_write(self.state, self._seen)

    def rejoin_candidate(self, item: dict, s: Stop, rejoin: list) -> None:
        """Card 1: queue a skip for `rejoin` when its Stop is a head red holding
        GATE -- the deferral-shaped red a later read can turn GREEN; any other
        skip is final, as before. The entry is kept as queued: a recarry it
        rejoins with is its own."""
        if isinstance(s, HeadRed) and GATE in s.red:
            keep = {k: v for k, v in item.items() if k not in ("rc_head", "rc_base", "nr_base")}
            rejoin.append((keep, s.head, self.clock()))

    def wait_cap_s(self) -> int:
        """The train's one wait cap in seconds, `polls` x (REVIEW_POLL_SECONDS +
        POLL_SECONDS): the review-run wait's ceiling and the rejoin's bound."""
        return self.polls * (REVIEW_POLL_SECONDS + POLL_SECONDS)

    def rejoin(self, waiting: "list[tuple[dict, str, float]]", req: "list[str]") -> None:
        """Card 1 (tvofi, 2026-11-07): each entry this batch SKIPped on a red
        GATE rejoins the train, through the serial path, once its skipped head
        classifies GREEN (`classify_at`, the reading `classify` prints) -- no
        add and no merge seat. RED stays skipped (a real red never rejoins), and
        so does a head still WAIT `wait_cap_s` after its skip, or one the branch
        moved off (a new head owes a new verdict). It runs after the batch's own
        merges, so no wait here holds one; a rejoin refused again is skipped
        again, its earlier row replaced."""
        cap, mark, idle, seen = self.wait_cap_s(), [], {}, {}
        while waiting:
            later, counted = [], None  # one `actions_mark` read per round, shared by its entries
            for item, h, since in waiting:
                pr = int(item["pr"])
                if self.head(pr) != h:
                    self.log(f"REJOIN #{pr}: the head moved off {h[:8]}; stays skipped")
                    continue
                runs = self._check_runs(h)
                state = "wait" if runs is None else self.classify_at(h, runs, req)[0]
                if state == "wait" and runs is not None and counted is None:
                    counted = self.counted_poll(True, mark)
                if state == "green":
                    self.log(f"REJOIN #{pr}: GREEN at {h[:8]}, {int(self.clock() - since)} s after its skip; "
                             "it rejoins this train")
                    try:
                        self.one(item)
                    except Stop as s:
                        if s.step == "main":
                            raise
                        self.skipped = [r for r in self.skipped if r["pr"] != pr]
                        self.skip(pr, "post-merge" if self.is_merged(pr) else s.step, f"#{pr} {s.why}", s.cls)
                elif state == "red":
                    self.log(f"REJOIN #{pr}: RED at {h[:8]}; stays skipped (a real red never rejoins)")
                else:
                    # TRAIN-WAIT-CAP-OUTAGE: the time since this entry's previous read counts toward
                    # the cap only when this read read its runs and Actions moved since the last.
                    now = self.clock()
                    if runs is None or not counted:
                        idle[pr] = idle.get(pr, 0.0) + now - seen.get(pr, since)
                    seen[pr] = now
                    if now - since - idle.get(pr, 0.0) >= cap:
                        self.log(f"REJOIN #{pr}: still WAIT at {h[:8]} past the {cap} s cap; stays skipped")
                    else:
                        later.append((item, h, since))
            waiting = later
            if waiting:
                self.hold_refresh()  # the rejoin's wait is a train wait: the record beat stays held
                self.sleep(min(POLL_SECONDS, HEARTBEAT_SECONDS))

    def skip_report(self, total: int) -> None:
        """`--skip-bad`'s closing report: the skipped list under the state dir
        and one line the orchestrator's tooling can grep. An entry this train
        skipped and later merged (re-added, P291) is cured: its rows leave the
        list, the report and `batch`'s rc. Called past `_batch`'s last
        `self.skipped[mine:]` read, so no batch's offset moves under it."""
        seen = getattr(self, "_seen", {})
        cured = sorted({int(s["pr"]) for s in self.skipped
                        if (seen.get(str(s["pr"])) or {}).get("state") == "merged"})
        if cured:
            self.log("CURED " + " ".join("#%d" % n for n in cured) + ": skipped earlier, merged by this train")
            self.skipped = [s for s in self.skipped if int(s["pr"]) not in cured]
        (self.state / "skipped.json").write_text(json.dumps(self.skipped, indent=2) + "\n")
        self.log(f"SKIP REPORT: {len(self.skipped)} skipped of {total}")

    def batch(self, queue: list, tag: str) -> int:
        """Every batch of the queue in order (`queue_batches`), then each the
        spool yields between batches (`queue_take`), one `_batch` at a time --
        its own admission, proof and merges. A batch that stops ends the train:
        what was still to run is logged NOT RUN, and spooled entries stay for
        the next train. One batch with an empty spool is the train as it was."""
        try:
            batches = queue_batches(queue)
            self.queue_open(batches)
        except (ValueError, Stop) as e:
            self.log(f"TRAIN STOPPED {e}")
            return 1
        self.skipped = []
        total = 0
        self.pause_resume("train start")  # a pause a dead train left (ci_pause.py)
        self._queue = {"batches": batches, "next": 0, "closed": False}
        try:
            while True:
                k = self._queue["next"]
                name = tag if k == 0 else f"{tag}-b{k + 1}"
                total += len(batches[k])
                self._queue["next"] = k + 1  # a stop inside names the batches after this one
                try:
                    stopped = self._batch(batches[k], name, total)
                finally:
                    self.unwind()
                if stopped:
                    return 1
                for e in batches[k]:  # neither merged nor skipped: ran (a rehearsal), no longer pending
                    if self._seen.get(str(int(e["pr"])), {}).get("state") == "pending":
                        self.seen_mark(int(e["pr"]), "ran")
                if not self.queue_take(batches, k + 1):
                    self.log("TRAIN DONE")
                    return 1 if self.skipped else 0
                self.log(f"BATCH DONE {name}: {len(batches) - k - 1} more batch(es) on this train, next "
                         + " ".join("#%d" % int(e["pr"]) for e in batches[k + 1]))
        finally:
            self.queue_close()

    def queue_open(self, batches: "list[list[dict]]") -> None:
        """Take the state dir's queue for this train: refused while QUEUE_OPEN
        names another live train (`add` writes the train.sh it started there,
        this process's parent), so a second train never runs beside one."""
        with queue_lock(self.state):
            held = read_pid(self.state / QUEUE_OPEN)
            if held not in (None, os.getpid(), os.getppid()) and pid_alive(held):
                raise Stop("queue", f"a live train (pid {held}) holds {self.state / QUEUE_OPEN}; one train per state dir")
            (self.state / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
            self._seen = {str(int(e["pr"])): {"verdict": e.get("verdict"), "state": "pending"}
                          for b in batches for e in b}
            queue_seen_write(self.state, self._seen)

    def drain_order(self, added: "list[dict]") -> "list[dict]":
        """P312: a spool drains into the next batch in an explicit order: entries
        added with `--priority` (HOTFIX), a roster hotfix (`self.hotfix`) or
        `--front` (P112: the entry the spool puts first) first, in spool order,
        then outside entries (`self.outside`) and critical-path entries
        (`self.critical`, the branch read only when two or more wait) as one
        rank, unordered between them (owner rulings tvofi 2026-11-07, triage
        P420, and 2026-11-08), then arrival order. An entry maps to its group by
        branch, else by its pull request. Python's sort is stable, so ties keep
        the spool's order."""
        if len(added) < 2:
            return added
        def item(e: dict) -> dict:
            b = e.get("branch") or self.out("gh", "pr", "view", str(e["pr"]), "--repo", self.repo,
                                           "--json", "headRefName", "--jq", ".headRefName").strip()
            return {"branch": b, "pr": e["pr"]}
        items = {id(e): item(e) for e in added}
        self.blast_last = w = self.blast(added)
        keys = (w or {}).get("keys") or {}
        return sorted(added, key=lambda e: ((not (e.get("priority") or e.get("front")
                                                  or self.hotfix(items[id(e)])),  # mut:drain-hotfix
                                             not (self.outside(items[id(e)])  # mut:drain-outside
                                                  or self.critical(items[id(e)]))),  # mut:drain
                                            keys.get(int(e["pr"]), ())))  # mut:blast-fence

    def drain_batches(self, added: "list[dict]") -> "list[list[dict]]":
        """`drain_order`'s entries as batches: the order walked onto the base
        (`blast_batch`) is one batch, and the entries conflicting with its
        accumulated tip are the next, logged `BLAST LEFT` with the paths, so
        main moves once per batch no member of which breaks another. An entry
        conflicting with the base itself stays in the first batch at its place.
        No blast world read is the one batch of today."""
        order = self.drain_order(added)
        w = self.blast_last if len(order) > 1 else None
        if not w:
            return [order] if order else []
        # an entry conflicting with the base itself conflicts with every tip:
        # it is not walked, so it keeps its place in its tier, never moved behind a lower one
        _, _, left = blast_batch(w["onto"], w["main"], w["heads"],
                                 [int(e["pr"]) for e in order if int(e["pr"]) in w["heads"]
                                  and w["onto"](w["main"], w["heads"][int(e["pr"])])[0] is not None])  # mut:blast-base
        for n, files in left.items():
            self.log(f"BLAST LEFT #{n}: conflicts with the batch tip in {', '.join(files[:4]) or '(unnamed)'}; next batch")
        return [b for b in ([e for e in order if int(e["pr"]) not in left],
                            [e for e in order if int(e["pr"]) in left]) if b]

    def _blast_live(self, entries: "list[dict]") -> "dict | None":
        """`blast_world` over the drained entries; None (logged) when any
        read fails, so an unread world is today's arrival order."""
        try:
            return self.blast_world({int(e["pr"]) for e in entries})
        except Exception as e:
            self.log(f"BLAST unread ({str(e)[:160]}): arrival order inside each tier")
            return None

    def blast_world(self, ready: "set[int]") -> dict:
        """The blast read over every open pull request: {"main", "heads",
        "keys": {pr: blast_key} for each candidate in <ready> (never a record
        pull request, `record_pr`, nor one already conflicting with the base),
        "inter", "prs", "onto"}. A ready-set member is "ready"; another is
        "near" when its newest verdict (`churn_guard.parse_verdict` over
        verdict/<pr>) is `merge` at its live head or `review_carry.classify`
        carries it there. Raises on any failed read."""
        import churn_guard
        import review_carry
        code, o = self.run(["gh", "pr", "list", "--repo", self.repo, "--state", "open", "--limit", "200",
                            "--json", "number,headRefOid,headRefName"])
        raw = json.loads(o) if code == 0 else None
        if not isinstance(raw, list):
            raise RuntimeError(f"open pull requests unread: {o.strip()[-160:]}")
        code, o = self.run(["git", "ls-remote", "origin", f"refs/heads/{self.base}", "refs/heads/verdict/*"])
        if code:
            raise RuntimeError(f"ls-remote: {o.strip()[-160:]}")
        refs = {r.strip(): sha for sha, _, r in (ln.partition("\t") for ln in o.splitlines())}
        main = refs.get(f"refs/heads/{self.base}")
        heads = {int(p["number"]): p["headRefOid"] for p in raw}
        vtips = {n: refs[f"refs/heads/verdict/{n}"] for n in heads if f"refs/heads/verdict/{n}" in refs}
        code, o = self.run(["git", "fetch", "-q", "--no-tags", "origin", main, *heads.values(), *vtips.values()])
        if code or not main:
            raise RuntimeError(f"fetch: {o.strip()[-160:]}")
        prs = {}
        for p in raw:
            n = int(p["number"])
            code, o = self.run(["git", "diff", "--no-renames", "--name-only", f"{main}...{heads[n]}"])
            if code:
                raise RuntimeError(f"diff #{n}: {o.strip()[-160:]}")
            prs[n] = {"head": heads[n], "files": [x for x in o.splitlines() if x], "branch": p.get("headRefName")}
        oracle = BlastOracle(self.run)
        cands = [n for n in sorted(ready) if n in prs and not record_pr(prs[n]["files"])
                 and oracle.onto(main, heads[n])[0] is not None]
        inter = blast_sets(oracle.onto, main, prs, cands)
        for n in {b for a in inter.values() for b in a["hard"]} | set(cands):
            prs[n]["state"] = "ready" if n in ready else self._near(n, heads[n], vtips.get(n), main,
                                                                     churn_guard, review_carry)
        for n in cands:
            item = {"branch": prs[n]["branch"], "pr": n}
            try:
                gid, crit = self._roster_group(item)
                roster = self.cp_read[0]
                st = churn_guard.standing(roster, crit, {n: gid}, {}, n)
                prs[n]["dependents"] = st["cp_dependents"] + st["other_dependents"]
            except Exception:  # an unread roster: no dependents, as `_critical` reads nothing critical
                prs[n]["dependents"] = 0
        keys = {n: blast_key(n, prs, inter) for n in cands}
        keys.update({n: (float("inf"),) for n in ready if n in prs and n not in keys})
        return {"main": main, "heads": heads, "keys": keys, "inter": inter, "prs": prs, "onto": oracle.onto}

    def _near(self, n: int, head: str, vtip: "str | None", main: str, churn_guard, review_carry) -> str:
        """"near" when <n>'s newest parsed verdict is `merge` at <head> or
        carries to it (`review_carry.classify`), else "open"."""
        if not vtip:
            return "open"
        code, o = self.run(["git", "log", "--format=%s", vtip])
        v = next((x for x in map(churn_guard.parse_verdict, o.splitlines() if code == 0 else []) if x), None)
        if not v or v[0] != "merge":
            return "open"
        if v[1] == head:
            return "near"
        try:
            return "near" if review_carry.classify(str(ROOT), v[1], head, main)[0] == "CARRY" else "open"
        except Exception:
            return "open"

    def queue_take(self, batches: "list[list[dict]]", k: int) -> bool:
        """Between batches: drain the spool into ONE new batch after those still
        to run (an entry `already_held` -- the rule `add` applied -- is logged
        ALREADY, never run twice). True when batch <k> is there to run; False
        closes the queue in the same locked step, so an add after it starts a
        train of its own."""
        with queue_lock(self.state):
            added, bad = spool_read(self.state)
            (self.state / QUEUE_SPOOL).unlink(missing_ok=True)
            for ln in bad:
                self.log(f"ADD UNREADABLE (dropped): {ln[:160]}")
            fresh = []
            for e in added:
                held = already_held(int(e["pr"]), e.get("verdict"), self._seen, set(),
                                    lambda n=int(e["pr"]): self.live_head(n))
                if held:
                    self.log(f"ALREADY #{e['pr']}: {held}; not queued twice")
                    continue
                self._seen[str(int(e["pr"]))] = {"verdict": e.get("verdict"), "state": "pending"}
                fresh.append(e)
            for b in self.drain_batches(fresh):
                batches.append(b)
                self.log(f"ADDED {' '.join('#%d' % int(e['pr']) for e in b)}: batch {len(batches)} of this train")
            if k >= len(batches):
                for f in (QUEUE_OPEN, QUEUE_PENDING, QUEUE_SEEN):
                    (self.state / f).unlink(missing_ok=True)
                return False
            queue_seen_write(self.state, self._seen)
            return True

    def queue_close(self) -> None:
        """The train's end, whatever ended it (once; a no-op outside `batch`): the
        queue no longer accepts adds; batches not run are named, and spooled
        entries stay for the next train."""
        q = getattr(self, "_queue", None)
        if not q or q["closed"]:
            return
        q["closed"] = True
        batches, k = q["batches"], q["next"]
        with queue_lock(self.state):
            if read_pid(self.state / QUEUE_OPEN) == os.getpid():
                for f in (QUEUE_OPEN, QUEUE_PENDING, QUEUE_SEEN):
                    (self.state / f).unlink(missing_ok=True)
            left, _bad = spool_read(self.state)
        for b in batches[k:]:
            self.log("NOT RUN " + " ".join("#%d" % int(e["pr"]) for e in b) + ": the train stopped before this batch")
        if left:
            self.log("NOT RUN " + " ".join("#%d" % int(e["pr"]) for e in left)
                     + f": added, still in {QUEUE_SPOOL}; the next train runs them")

    def admit_add(self, item: dict) -> "str | None":
        """THE admission an `add` runs before it accepts an entry (R10-TRAIN-UPGRADE;
        R10-FLOW-AUTOTRAIN extends it): None, or `<rule>: <why>`. The batch
        re-reads every one of these at its own admission and at the merge; this
        is the early refusal, so a backstop sweep never loads what would stop
        the train. Rules: `shape`, `open`, `base`, `verdict` (on main: the
        newest posted verdict is merge at the added one, `add_verdict`),
        `carry` (the verdict at the head, or app_approve.sh --carry saying
        CARRY: yes), `row`,
        `budget-raise` (raise_hold: a raise only with the owner's approval held;
        the batch routes it serial), `policy` (an owner approval at the head,
        or a --mandate id `policy_approve` can post under)."""
        pr, v = item.get("pr"), str(item.get("verdict") or "")
        if not str(pr).isdigit() or int(pr) <= 0:
            return f"shape: pr '{pr}' is not a pull request number"
        if not is_sha(v):
            return f"shape: verdict '{v[:60]}' is not a 40-hex sha"
        if item.get("verdict_comment") is not None and not str(item["verdict_comment"]).isdigit():
            return f"shape: verdict_comment '{item['verdict_comment']}' is not a comment id"
        pr = int(pr)
        try:
            code, o = self.run(["gh", "pr", "view", str(pr), "--repo", self.repo, "--json",
                                "state,baseRefName,headRefOid"])
            try:
                view = json.loads(o) if code == 0 else None
            except ValueError:
                view = None
            if not isinstance(view, dict):
                return f"open: #{pr} could not be read: {o.strip()[-160:]}"
            if view.get("state") != "OPEN":
                return f"open: #{pr} is {view.get('state')}"
            if view.get("baseRefName") != self.base:
                return f"base: #{pr} targets {view.get('baseRefName')}, not {self.base}"
            h = str(view.get("headRefOid") or "")
            if not is_sha(h):
                return f"open: #{pr}'s head could not be read: {h[:60]}"
            why = self.add_verdict(pr, v, item) if self.real else None
            if why:
                return f"verdict: {why}"
            ans, _st, _pend, _red = self.readiness(h, pr, "train", ciproxy_lane=False)
            if ans.answer == "not-ready":
                return f"readiness: {ans.cause}: {ans.suffix()}"
            self.run(["git", "fetch", "-q", "origin", "main", h, *([v] if v != h else [])])
            if v != h:
                o = self.run(["bash", tool("app_approve"), "--carry", v, h])[1]
                if "CARRY: yes" not in o:
                    return (f"carry: the verdict {v[:12]} does not carry to head {h[:12]}: "
                            + (o.strip().splitlines() or ["(no output)"])[-1][:160])
            files = self.git("diff", "--no-renames", "--name-only", self.git("merge-base", "origin/main", h), h).split()
            if f"{ROW_DIR}/{pr}.md" not in files:
                return f"row: #{pr} has no {ROW_DIR}/{pr}.md in the three-dot diff"
            raises, held, why = self.raise_hold(pr, h, files)
            if raises and not held:
                return f"budget-raise: {why}"
            pol = self.policy_paths(files)
            if pol and not self.mandate_id():
                g = _mandate_gate()
                if not any(g._is_owner(r.get("user")) and r.get("state") == "APPROVED"
                           and self._carries_to(h)(r.get("commit_id"))[0]
                           for r in self._reviews(pr, "the policy admission")):
                    return (f"policy: {', '.join(pol)} changed, with no owner approval at {h[:12]} and no "
                            "--mandate id to post one under")
        except Stop as s:
            return f"{s.step}: {s.why}"
        return None

    def bus_posted(self, pr: int) -> "tuple[str, str] | str":
        """`posted_verdict` at verdict/<pr>'s tip on the bus: the add check's read,
        which `posted-verdict` gives merge_pr.sh."""
        sys.modules.setdefault("merge_train", sys.modules[__name__])  # proof_watch imports the train
        import proof_watch
        allow = proof_watch.verdict_allowlist(ROOT / "tools/pr/app_approve.sh")
        if allow is None:
            return "no VERDICT_AUTHORS / VERDICT_AUTHOR_ID in tools/pr/app_approve.sh"
        code, o = self.run(["git", "ls-remote", "origin", f"refs/heads/verdict/{pr}"])
        if code:
            return f"the verdict bus could not be read: {o.strip()[-160:]}"
        tip = next((ln.split()[0] for ln in o.splitlines() if ln.split() and is_sha(ln.split()[0])), None)
        return self.posted_verdict(pr, tip, allow)

    def add_verdict(self, pr: int, v: str, item: dict) -> "str | None":
        """`admit_add`'s `verdict` rule, the queue builder's own read: the newest
        posted verdict on <pr> is verdict/<pr>'s tip and `merge` at <v>
        (`posted_verdict`). An add naming no comment gets that verdict's id,
        which the mandate approval quotes; one naming another is refused."""
        got = self.bus_posted(pr)
        if isinstance(got, str):
            return got
        if got[0] != v:
            return f"the newest posted merge verdict names {got[0][:12]}, not the added {v[:12]}"
        if item.get("verdict_comment") is None:
            item["verdict_comment"] = got[1]
        elif str(item["verdict_comment"]) != got[1]:
            return f"comment {item['verdict_comment']} is not the newest posted verdict, comment {got[1]}"
        return None

    def _batch(self, queue: list[dict], tag: str, total: "int | None" = None) -> bool:
        """One batch, as the train ran before it held several: True when it
        stopped (its TRAIN STOPPED line logged), False when it completed."""
        total = len(queue) if total is None else total
        # The banner is the FIRST output, before any blocking call: a
        # daemonized launch is attributable from the log's first line even if
        # everything after it hangs (tvofi, 2026-10-14, tag traintest).
        self.log(f"BATCH {tag} pid={os.getpid()} base={self.base} queue={len(queue)} "
                 f"({' '.join('#%d' % int(i['pr']) for i in queue) or 'empty'})"
                 f"{' --overlap' if self.overlap else ''}{' --skip-bad' if self.skip_bad else ''}")
        self.state.mkdir(parents=True, exist_ok=True)
        self.hold_armed = True
        self.hold_refresh()  # before the sweep: the record beat waits for the batch
        self.branches: list[str] = []
        mine = len(self.skipped)  # this batch's skips start here: an earlier batch's never filter a re-added entry
        rejoin: "list[tuple[dict, str, float]]" = []  # card 1: (entry, head, skipped at) per red-GATE skip
        try:
            mf = _fastpath()
            # P289: a batch holding a critical-path entry reads its base without
            # the record sweep and sweeps after its merges.
            cp = self.bot_prs and any(self.critical(i) for i in queue)
            if cp:
                self.log("critical path in the batch: the record sweep waits for its merges")
            else:
                self.sweep_bots()  # before the base is read: a record PR merged now is under every proof
            self.run(["git", "fetch", "-q", "origin", self.base])
            base = self.git("rev-parse", f"origin/{self.base}")
            req = self.required()
            self.main_green(base, req, "before admission")
            self.record_drafts(queue)
            admitted = self.preflight(queue)
            graders = mf.grader_specs(mf.workflow_texts(base, git=lambda *a: self.git(*a)))
            # --skip-bad stops at the ENTRY: an admission refusal (a red head, a
            # bot tip, a policy or budget refusal) skips that pull request, with
            # its reason echoed as printed today, and the rest are still
            # admitted. A red main stopped above, before any entry was read.
            # An entry's head is judged on the contexts a pull request's head
            # carries (P34's sibling seam, #2992): main's set drops PR_ONLY.
            head_req = self.required(pr_head=True)
            entries = []
            for item in admitted:
                if not self.skip_bad:
                    entries.append(self.admit(item, base, graders, mf, head_req))
                    continue
                try:
                    entries.append(self.admit(item, base, graders, mf, head_req))
                except Stop as s:
                    if s.step == "main":
                        raise
                    self.skip(int(item["pr"]), s.step, s.why, s.cls, skipped_head(s, item))
                    self.rejoin_candidate(item, s, rejoin)
            serial = [a for a in entries if a["route"]]
            # --overlap: re-carry every serial entry UP FRONT, before anything
            # merges, pushing each branch so all their pull_request runs fire
            # concurrently (the ruleset still waits on each head's own required
            # contexts at its recarry head; the flag overlaps that wait, it
            # cannot bypass it). Entries land later, one at a time, in queue
            # order (`one_overlap`).
            if self.overlap and serial:
                self.run(["git", "fetch", "-q", "origin", self.base])
                rb = self.git("rev-parse", f"origin/{self.base}")
                # A bot-routed head still contains main now; it recarries at its turn.
                todo = [a for a in serial if a["pr"] not in {s["pr"] for s in self.skipped[mine:]}
                        and BOT_ROUTE not in a["route"]]
                self.log(f"OVERLAP: recarrying {', '.join('#%d' % a['pr'] for a in todo)} up front, "
                         "their pull_request runs fire together")
                for a in todo:
                    self.log(f"#{a['pr']} overlap: recarry start")
                    try:
                        a["rc_head"] = self.recarry(a)
                        a["rc_base"] = a.get("nr_base") or rb
                    except Stop as s:
                        if s.step == "main" or not self.skip_bad:
                            raise
                        self.skip(a["pr"], s.step, s.why, s.cls, skipped_head(s, a))
            once: list = []

            def pushed() -> None:
                # P628's batch-start approvals, once per batch, after the proof push
                if once or not (self.real and serial):
                    return
                once.append(1)
                skipped = {s["pr"] for s in self.skipped[mine:]}
                self.pre_approve([a for a in serial if a["pr"] not in skipped],
                                 len(entries) > len(serial), head_req)
            kept, proofs, dropped = self.settle(tag, base, [a for a in entries if not a["route"]], req, pushed)
            lone = kept[0]["pr"] if len(kept) == 1 else None  # the unproved merge, by number
            if lone:
                self.log(f"#{kept[0]['pr']} D: a batch of one merges at its verdicted head, unproved; "
                         f"{self.base}'s FULL push run is its gate, and a red there is reverted first")
            prev, tip, first, moves, recover = base, base, True, 0, True
            todo = list(zip(kept, proofs))
            while todo:
                a, p = todo.pop(0)

                def guard(prev=prev, pr=a["pr"], first=first) -> None:
                    self.run(["git", "fetch", "-q", "origin", self.base])
                    now = self.git("rev-parse", f"origin/{self.base}")
                    if self.tree(now) != self.tree(prev):
                        raise MainMoved("merge", f"{self.base} moved: its tree is not the one #{pr}'s proof was built on; run the batch again")
                    # Later merges land on a tree this batch's own green proof graded.
                    if first:
                        self.main_green(now, req, f"right before #{pr}'s merge")
                # --skip-bad at the merge: a Stop is fatal for THIS entry only.
                # One that arrives after the merge API call is logged post-merge
                # and the entry is never retried -- the merge may already have
                # landed, and merging it again is not an option GitHub offers.
                # A red main (the guard's re-read) stays global.
                try:
                    self.land(a["pr"], a["head"], a, a["files"], guard)
                    self.run(["git", "fetch", "-q", "origin", self.base])
                    tip = self.git("rev-parse", f"origin/{self.base}")
                    if self.tree(tip) != self.tree(p):
                        raise Stop("tree", f"after #{a['pr']} {self.base} is {tip[:12]}, whose tree is not proof {p[:12]}'s; "
                                   "read that merge before anything else lands")
                    self.log(f"#{a['pr']} {self.base} {tip[:8]} tree == proof {p[:8]}")
                    prev, first = p, False
                except Stop as s:
                    # A FOREIGN merge (the batch's own leave main's tree equal
                    # to the proof's) moved main before this entry's merge: P_i
                    # were built on a main that is gone, so what is left is
                    # rebuilt and re-proved on the new one, its first merge
                    # re-reading main green -- never merged on the old proof.
                    # Not after a post-merge skip: that tree is the batch's own
                    # unexplained one, and nothing lands on it unread.
                    if isinstance(s, MainMoved) and recover and moves < self.main_moved_tries:
                        moves += 1
                        self.run(["git", "fetch", "-q", "origin", self.base])
                        prev = self.git("rev-parse", f"origin/{self.base}")
                        rest = [a] + [b for b, _ in todo]
                        self.log(f"[MAIN-MOVED] before #{a['pr']}'s merge: re-proving "
                                 f"{', '.join('#%d' % b['pr'] for b in rest)} on {prev[:8]} "
                                 f"({moves}/{self.main_moved_tries})")
                        k2, p2, d2 = self.settle(f"{tag}-m{moves}", prev, rest, req)
                        dropped += d2
                        if len(k2) == 1:
                            lone = k2[0]["pr"]
                            self.log(f"#{lone} D: alone after the re-proof, it merges unproved")
                        todo, first = list(zip(k2, p2)), True
                        continue
                    if isinstance(s, MainMoved) and moves:
                        s.why += f" ({moves} re-proof(s) on a moved main spent: --main-moved-tries)"
                    if not self.skip_bad or s.step == "main":
                        raise
                    phase = "post-merge" if self.is_merged(a["pr"]) else s.step
                    recover = recover and phase != "post-merge"
                    self.skip(a["pr"], phase, s.why, s.cls, skipped_head(s, a))
            if cp:
                self.sweep_bots()  # P289: after the batch's merges, before its serial entries recarry
            order = {int(item["pr"]): i for i, item in enumerate(queue)}
            bad = {s["pr"] for s in self.skipped[mine:]}
            later = sorted([a for a in serial + dropped if a["pr"] not in bad], key=lambda a: order[a["pr"]])
            if lone and later and self.real:
                # A red push run must point at one merge: the unproved one is graded alone.
                self.main_green(tip, req, f"after #{lone}'s unproved merge: revert it first")
            if later and not self.real:
                self.log(f"rehearsal: serial {', '.join('#%d' % a['pr'] for a in later)} not run")
            elif later:
                self.log(f"serial: {', '.join('#%d' % a['pr'] for a in later)}")
                for a in later:
                    try:
                        self.one_overlap(a) if self.overlap else self.one(a)
                    except Stop as s:
                        if s.step == "main" or not self.skip_bad:
                            raise Stop(s.step, f"#{a['pr']} {s.why}", cls=s.cls) from None
                        self.skip(a["pr"], "post-merge" if self.is_merged(a["pr"]) else s.step,
                                  f"#{a['pr']} {s.why}", s.cls, skipped_head(s, a))
                        self.rejoin_candidate(a, s, rejoin)
            if rejoin and self.real:
                self.rejoin(rejoin, head_req)
        except Stop as s:
            self.release_worktrees()  # before the closing lines, which stay last
            self.hold_release()
            self.queue_close()  # its NOT RUN lines before the closing one, which stays last
            self.log(f"TRAIN STOPPED {s.step}: {classified(s)}")
            if self.skip_bad:
                self.skip_report(total)
            return True
        self.release_worktrees()
        if self.branches:  # the proofs are spent; their shas are in the log above
            code, out = self.run(["git", "push", "-q", "origin", "--delete", *self.branches])
            names = ", ".join(self.branches)
            self.log(f"deleted {names}" if code == 0 else
                     f"NOT deleted {names} (rc={code}: {out.strip()[-160:]}); the merges stand, delete them by hand")
        if self.skip_bad:
            self.skip_report(total)
        self.hold_release()
        return False


# ----------------------------------------------------------------- self-test
# THE SWEEP (R10-FLOW-AUTOTRAIN, re-scoped by tvofi, 2026-10-24). Loading the
# train is event-driven: bus.sh's post of a merge verdict -- the dispatch seat's
# confirmation -- runs `add --auto` for that pull request. The sweep is the slow
# backstop beside it, one per `tick_loop.sh --sweep` interval: every entry the
# queue builder admits goes through `train_add` (one flock, ALREADY for what the
# live train or its spool holds, `Train.admit_add`, one train per state dir), so
# a sweep may start the first train and never a second. A pull request is swept
# once per head (SWEEP_SEEN): a train that stopped on it is not refed it every
# pass, and a new head is a new entry. Every merge stays the train's, which
# approves before it merges: a posted merge verdict is not an approval.
# The recommended flag set (tvofi, 2026-10-28, P269): train.sh runs it by default,
# each flag switched off by --no-<flag>, and the sweep's started train is a bare
# launch. The merge seat's contract names it by reference; train.sh reads this line.
RECOMMENDED = ("--overlap", "--approval-carry", "--skip-bad", "--free-holders", "--bot-prs", "--pre-flight")
SWEEP_SEEN = "sweep-added.json"  # {pr: the head the sweep handed to `add`}


AUTO_LEASE_SECONDS = 12 * 3600


def auto_train_argv(repo: str, state: "str | Path", mandate: "str | None", *,
                    now: "float | None" = None) -> "list[str]":
    """The train.sh a sweep's or an event's `add` starts when none is live: a bare
    launch carrying a loop lease (honouring HPO_LOOP_* when set), so it runs
    RECOMMENDED and reads the state dir's mandate file itself."""
    argv = ["bash", str(ROOT / "tools/audit/seat/train.sh"), "--repo", repo, "--state-dir", str(state),
            *(["--mandate", mandate] if mandate else [])]
    lease = os.environ.get("HPO_LOOP_LEASE", "").strip()
    if lease:
        argv += ["--lease", lease]
    else:
        ts = time.time() if now is None else now
        owner = os.environ.get("HPO_LOOP_OWNER", "").strip() or "merge-train-auto"
        end_t = (os.environ.get("HPO_LOOP_END_TIME", "").strip()
                 or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts + AUTO_LEASE_SECONDS)))
        effect = os.environ.get("HPO_LOOP_EFFECT", "").strip() or "merge-completed"
        argv += ["--owner-session", owner, "--end-time", end_t, "--sign-of-effect", effect]
    for env_k, flag in (("HPO_LOOP_PINNED_HEAD", "--pinned-head"),
                        ("HPO_LOOP_HEAD_REF", "--head-ref"),
                        ("HPO_LOOP_LIVE_HEAD", "--live-head")):
        v = os.environ.get(env_k, "").strip()
        if v:
            argv += [flag, v]
    return argv


def open_train_stops(ledger_log: "str | None" = None) -> list:
    """The obligations ledger's open `train-stop` rows (ledger.fold's (kind, subject, sha, when,
    line) tuples), oldest first; raises ledger.Unreadable. The one read of the rule "an open
    train-stop holds every autonomous add": the sweep and churn_guard.py's front add call it."""
    sys.modules.setdefault("merge_train", sys.modules[__name__])  # ledger imports the train
    import ledger
    log = ledger_log or ledger.default_log()
    return [ob for ob in ledger.fold(ledger.events(Path(log).parent, log))[0] if ob[0] == "train-stop"]


def sweep(t: Train, train_argv: "list[str]", add=train_add, ledger_log: "str | None" = None) -> int:
    """One backstop sweep; its last line is `SWEEP HELD|REFUSED|DONE ...`. HELD:
    the obligations ledger holds an open `train-stop` (a stopped train is read
    before anything reloads it: standing-merge.md). Otherwise each entry
    `build_queue` admits is handed to `add`, unless an earlier sweep handed it
    over at the same head. rc 2 on REFUSED: an unreadable ledger or pull request
    list, or an `add` that could not start a train."""
    import ledger
    try:
        stops = open_train_stops(ledger_log)
    except ledger.Unreadable as e:
        t.log(f"SWEEP REFUSED ledger: {e}")
        return 2
    if stops:
        _, subj, sha, when, _ = stops[0]
        t.log(f"SWEEP HELD: the ledger holds an open train-stop ({subj} {sha[:12]}, {when}); read it, then "
              f"`ledger.py close train-stop {subj} {sha}`")
        return 0
    try:
        queue = t.build_queue()
    except Stop as s:
        t.log(f"SWEEP REFUSED {s.step}: {s.why}")
        return 2
    seen_f = t.state / SWEEP_SEEN
    try:
        seen = json.loads(seen_f.read_text())
    except (OSError, ValueError):
        seen = {}
    handed = again = refused = 0
    for e in queue:
        pr, head = e["pr"], t.built_heads.get(e["pr"])
        if seen.get(str(pr)) == head:
            t.log(f"SWEPT #{pr} at {str(head)[:12]} before; not added again")
            again += 1
            continue
        rc = add(t, dict(e), train_argv, ready=queue)
        if rc == 2:
            t.log(f"SWEEP REFUSED start: #{pr}'s add started no train")
            return 2
        if rc:
            refused += 1
            continue
        seen[str(pr)] = head
        seen_f.write_text(json.dumps(seen, indent=2, sort_keys=True) + "\n")
        handed += 1
    t.log(f"SWEEP DONE: {len(queue)} admitted, {handed} handed to add, {again} swept before at that head, "
          f"{refused} refused by admit_add")
    return 0


_DETACHED: list = []  # the self-test's record of each detached start: (argv, log)


def _self_test() -> int:
    global detach
    detach = lambda argv, log: _DETACHED.append((list(argv), str(log))) and ""  # noqa: E731
    global _JQ_CHECK
    _JQ_CHECK = True
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_env, throwaway_git_init
    passed = failed = 0
    H0, H1, H2, V = "a" * 40, "b" * 40, "9" * 39 + "a", "c" * 40
    BOT_SUBJ = "ci: pin killed mutants"
    # The figure a mandated raise's body must name is the gate's measured_score (a
    # scorer run on a worktree); the world below answers with one fixed line.
    MEASURED = ["Architecture score: dS +0.4000 IMPROVES"]
    Train._measured_score = lambda self, g, h: MEASURED[0]
    # Whether a head is a fork's is tools/pr/outside.py's reading of a pulls API
    # object no fixture below answers: every case here is a branch of ours, and
    # `_outside_self_test` puts the real reader back for the cross-repository cases.
    real_fork_head, Train.fork_head = Train.fork_head, lambda self, pr: None
    # No fixture below reads a blast world (gh, ls-remote, fetch): each drains in
    # arrival order inside its tier, and `_blast_self_test` injects its own.
    real_blast_live, Train._blast_live = Train._blast_live, lambda self, entries: None

    def check(name: str, cond: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + cond, failed + (not cond)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")


    def fake(world: dict):
        calls: list[list[str]] = []

        def run(argv, cwd=ROOT, stdin=None):
            calls.append(argv)
            a = " ".join(argv)
            if argv[:2] == ["git", "ls-tree"] and world.get("ls_fail"):
                return 128, "fatal: not a tree object"
            if argv[:2] == ["git", "show"] and world.get("show_fail") and argv[2].endswith("_budgets.json"):
                return 128, "fatal: unable to read 0123abcd"
            got = budget_fixture(world.get("budgets"), argv, world.get("base", (0, "e" * 40 + "\n"))[1].strip())
            if got is not None:
                return got
            if argv[:2] == ["gh", "api"] and len(argv) == 3 and re.fullmatch(r"repos/o/r/pulls/\d+", argv[2]):
                return world.get("pull", (0, ""))  # `fork_head`'s read: unanswered unless the case says
            if argv == ["git", "fetch", "-q", "origin", "main"]:  # `outside_is_mains`
                return world.get("main_fetch", (0, ""))
            if argv[:2] == ["git", "rev-parse"] and argv[2].startswith("origin/main:"):
                return 0, "f" * 40
            if argv[:2] == ["git", "hash-object"]:  # `stale`: the one path this checkout holds another copy of
                return 0, ("0" if argv[-1] == world.get("stale") else "f") * 40
            if argv[:3] == ["git", "worktree", "add"] and "wt_add" in world:
                return world["wt_add"]
            if "record_row.py" in a:  # --bot-prs: the record PR lookup and its guard
                if "--find-open" in argv:  # a merged record PR is no longer open
                    return (0, "0") if 9 in world.get("bot_merged", ()) else world.get("bot_find", (0, "0"))
                world.setdefault("bot_guarded", []).append(argv[argv.index("--head") + 1])
                g = world.get("bot_guard", (0, "AUTOMERGE OK #9"))
                return (g.pop(0) if len(g) > 1 else g[0]) if isinstance(g, list) else g  # a list: one per sweep
            # THE RECORD-BEAT HOLD (issue #2302): the commit the hold ref points
            # at, and the ref create/update. `hold_sha` empty (the default) is
            # the API refusing, which the train must survive.
            if argv[:2] == ["gh", "api"] and "/git/commits" in a:
                world.setdefault("hold_commits", []).append(json.loads(stdin or "{}"))
                return world.get("hold_commit", (0, world.get("hold_sha", "")))
            if argv[:2] == ["gh", "api"] and "/git/refs" in a:
                world.setdefault("hold_refs", []).append(argv)
                if "/git/refs/heads/train-hold" in a:  # PATCH or DELETE an existing ref
                    return world.get("hold_update", (0, "{}"))
                return world.get("hold_create", (0, "{}"))
            if argv[:3] == ["gh", "auth", "token"]:
                return 0, "tok"
            if argv[:3] == ["gh", "pr", "ready"]:
                world.setdefault("readied", []).append(argv[3])
                if "ready_rc" in world:
                    return world["ready_rc"]
                world["is_draft"] = world.get("redraft", False)
                return 0, ""
            if "isDraft" in argv:
                return 0, "true" if world.get("is_draft") else "false"
            if argv[:3] == ["gh", "pr", "view"] and argv[3] == "9":  # the record PR
                return 0, ("e" * 40 if "headRefOid" in a else
                           "MERGED " + "9" * 40 if 9 in world.get("bot_merged", ()) else "OPEN None")
            if argv[:3] == ["gh", "pr", "merge"] and argv[3] == "9":
                if "bot_merge_out" in world:  # GitHub refuses the record PR (P231)
                    world.setdefault("bot_refused", []).append(9)
                    return world["bot_merge_out"]
                world.setdefault("bot_merged", []).append(9)
                return 0, ""
            if "mergeStateStatus" in a:  # the policy refusal's diagnosis read
                return world.get("policy_state", (1, "HTTP 502"))
            if argv[:3] == ["gh", "pr", "view"] and "--json" in argv and argv[argv.index("--json") + 1] == "body":
                return 0, world.get("pr_body", "")
            if argv[:3] == ["gh", "pr", "merge"] and world.get("merge_outs"):
                return world["merge_outs"].pop(0)
            if argv[:3] == ["gh", "pr", "view"] and "state,headRefOid" in a:  # pre-flight's read
                return 0, json.dumps({"state": "OPEN", "headRefOid": world["heads"][0],
                                      "headRefName": "fix/x"})
            if argv[:2] == ["git", "show"]:  # pre-flight's row status read
                return 0, world.get("row_text", "- [#7](https://example.test/7) — **open**, t")
            if argv[:3] == ["gh", "pr", "view"] and "headRefOid" in a:
                h = world["heads"].pop(0) if len(world["heads"]) > 1 else world["heads"][0]
                world["_last_head"] = h
                return 0, h
            got = carry_fixture(world, argv)
            if got is not None:
                return got
            if "merge-base --is-ancestor" in a:
                return (0 if world["contains"].pop(0) else 1) if world["contains"] else 0, ""
            if "remerge_main.sh" in a:
                return 0, world.get("remerge", "PUSHED")
            if argv[:2] == ["gh", "api"] and "actions/runs?per_page=30" in a:  # `actions_mark`
                n = world["mark_reads"] = world.get("mark_reads", 0) + 1
                return world.get("marks", lambda n: (0, f"2026-11-11T20:{n:02d}:00Z"))(n)
            if argv[:2] == ["gh", "api"] and a.endswith(("/rerun", "/rerun-failed-jobs")):  # K15 (b)'s re-run
                if a.endswith("/rerun-failed-jobs") and world.get("failed_only_refused"):
                    return 1, "HTTP 403: This workflow run cannot be rerun"
                world.get("on_rerun", lambda: None)()
                return 0, ""
            wf = re.search(r"/actions/runs/(\d+)\b", a)
            if argv[:2] == ["gh", "api"] and wf:  # a workflow run's status
                st = world.get("wf_runs", {}).get(wf.group(1))
                return (0, st) if st else (1, "gh: Not Found (HTTP 404)")
            if "statusCheckRollup" in a:  # A5's platform cross-check
                world["rollup_reads"] = world.get("rollup_reads", 0) + 1
                if "rollup_pages" in world:  # a paged listing: the answer follows the `after=` cursor asked
                    cur = next((x[6:] for x in argv if x.startswith("after=")), None)
                    world.setdefault("rollup_cursors", []).append(cur)
                    world.setdefault("rollup_queries", []).append(next((x[6:] for x in argv if x.startswith("query=")), ""))
                    return world["rollup_pages"](cur)
                return world.get("rollup", (1, "HTTP 502"))
            if "actions/workflows/ci.yml/runs" in a:  # the deferral read (R10-HOTFIX-TRAIN-DEFER-WAIT)
                world["ci_list_reads"] = world.get("ci_list_reads", 0) + 1
                return world.get("ci_runs_out") or (0, "\n".join(json.dumps(r) for r in world.get("ci_runs", [])))
            if "check-runs" in a:
                # `pending_reads`: the first N reads report in_progress, so a
                # wait that outlives one poll can be driven without a clock.
                reads = world["ci_reads"] = world.get("ci_reads", 0) + 1
                if world.get("frames"):  # a scene: the Nth read sees frame N (the last one holds)
                    world.update(world["frames"][min(reads, len(world["frames"])) - 1])
                runs = world.get("runs", [])
                if reads <= world.get("pending_reads", 0):
                    runs = [dict(c, status="in_progress") for c in runs]
                return 0, "\n".join(json.dumps(c) for c in runs)
            if argv[:2] == ["gh", "api"] and "event=pull_request" in a:  # bot_tip's runs read, post-jq
                return world.get("bot_runs", (0, ""))
            if argv[:2] == ["gh", "api"] and "/commits/" in a:  # bot_tip's read, post-jq
                sha = a.split("/commits/")[1].split()[0].split("?")[0].split("/")[0]
                subj = world.get("bot_tips", {}).get(sha)
                return 0, f"{'github-actions[bot]' if subj else 'tvofi'}\t{subj or 'fix: x'}"
            if argv[:3] == ["git", "rev-parse", "origin/main"]:  # the hold's parent
                return 0, world.get("main_tip", "d" * 40)
            if argv[:2] == ["git", "rev-parse"] and argv[2].endswith("^{tree}"):
                return 0, world.get("main_tree", "e" * 40)
            if argv[:3] == ["git", "merge-base", "origin/main"]:
                return world.get("base", (0, "e" * 40 + "\n"))
            if argv[:2] == ["git", "diff"] and len(argv) > 4 and argv[4] == world.get("reviewed"):
                return 0, "\n".join(world.get("content_diff", []))
            if argv[:2] == ["git", "diff"] and world.get("carry_delta") \
                    and argv[4:6] == list(world["carry_delta"][:2]):
                return 0, world["carry_delta"][2]  # the recarry's h0..h tree delta
            if "--carry" in a:
                return 0, world.get("carry", "CARRY: yes")
            if argv[:2] == ["git", "diff"]:
                if "diff_fail" in world:
                    return world["diff_fail"]
                if "renamed" in world:  # git lists a rename's old path only with --no-renames
                    old, new = world["renamed"]
                    names = f"{old}\n{new}" if "--no-renames" in argv else new
                    return 0, names + f"\n{ROW_DIR}/7.md"
                return 0, "\n".join(world.get(
                    "files",
                    ["custom_components/x.py", f"{ROW_DIR}/7.md",
                     f"{ROW_DIR}/8.md"]))
            if "--corpus-filter" in a:
                if world.get("broken_filter"):
                    return 0, ""
                return 0, "\n".join(f for f in (stdin or "").split() if f in ("CLAUDE.md", "AGENTS.md", "dev/governance/roles/fixer.md"))
            if argv[:2] == ["gh", "api"] and "/pulls/" in a and "/reviews" in a:
                return 0, _jl(world.get("reviews", []))
            if argv[:2] == ["gh", "api"] and "/issues/comments/" in a:
                return (0, json.dumps(world["mandate"])) if world.get("mandate") \
                    else (1, "gh: Not Found (HTTP 404)")
            if argv[:2] == ["gh", "api"] and any(f"/issues/{n}/comments" in a for n in _mandate_gate().RECORD_ISSUES):
                # every record issue is read; the fixture's thread is #201's
                return 0, _jl(world.get("thread", []) if "/issues/201/" in a else [])
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", world.get("required", "fast\n"))
            if "app_approve.sh" in a:
                return world.get("approve", (0, "APPROVED"))
            if argv[:3] == ["gh", "api", "user"]:  # the acting account
                return 0, world.get("post_user", {"login": "orchestrator"})["login"]
            if argv[:3] == ["gh", "pr", "review"]:
                # What GitHub would hold after the post: the next reviews read
                # returns it -- unless the read-back is meant to fail.
                if "--approve" in argv and not world.get("drop_posted"):
                    world.setdefault("reviews", []).append(
                        {"user": world.get("post_user", {"login": "orchestrator", "id": 1, "type": "User"}),
                         "state": "APPROVED", "commit_id": world.get("_last_head", H0),
                         "body": Path(argv[argv.index("--body-file") + 1]).read_text(), "id": 987654321})
                return 0, "reviewed"
            if "preflight.sh" in a:
                return 0, world.get("preflight", "  clean    no refusal")
            if "state,mergeCommit" in a:
                return 0, world["merge"].pop(0) if world.get("merge") else "MERGED " + "d" * 40
            if argv[:2] == ["gh", "api"] and re.search(r"/issues/\d+/comments", a):  # pre-flight's findings read
                return 0, _jl(world.get("verdict_comments", []))
            return 0, ""
        return run, calls

    green = [{"name": "fast", "status": "completed", "conclusion": "success", "started_at": "1"},
             {"name": "nightly-status", "status": "completed", "conclusion": "failure", "started_at": "1"}]
    item = {"pr": 7, "verdict": V, "verdict_comment": "42", "worktree": "/nonexistent-wt", "branch": "fix/x"}

    def go(world: dict, mandate: str | None = None, q=None, min_runs: int = 1,
           wrap=None, approval_carry: bool = False, base: str = "main",
           **opts) -> tuple[int, list[str], list[list[str]]]:
        world.setdefault("heads", [H0])
        world.setdefault("contains", [])
        world.setdefault("runs", green)
        opts.setdefault("critical", lambda it: False)  # never the live roster in a fixture
        opts.setdefault("outside", lambda it: False)
        lines: list[str] = []
        timeline: list[tuple[str, str]] = []  # calls and log lines, in order
        run, calls = fake(world)
        if wrap:
            run = wrap(run)
        base_run = run

        def run_traced(argv, cwd=ROOT, stdin=None):
            timeline.append(("call", " ".join(argv)))
            return base_run(argv, cwd=cwd, stdin=stdin)

        def logline(s: str) -> None:
            lines.append(s)
            timeline.append(("log", s))

        gate_was, reader_was = globals()["_outside_gate"], Train.fork_head
        if "gate" in world:  # a pulls object is answered: the real reader, over a stubbed outside.py
            globals()["_outside_gate"], Train.fork_head = (lambda: world["gate"]), real_fork_head
        with tempfile.TemporaryDirectory() as d:
            rc = Train("o/r", Path(d), mandate, "the orchestrator", ("nightly-status",), min_runs,
                       run=run_traced, git_read=lambda *a: run_traced(["git", *a]), sleep=lambda s: None, log=logline, polls=opts.pop("polls", 2), merge_tries=3,
                       approval_carry=approval_carry, base=base, **opts).train(q or [dict(item)])
            for key, name in (("approve_body", "approve7.md"), ("carry_body", "carry7.md")):
                f = Path(d) / name
                world[key] = f.read_text() if f.exists() else ""
        globals()["_outside_gate"], Train.fork_head = gate_was, reader_was
        world["timeline"] = timeline
        return rc, lines, calls

    def merged(calls) -> bool:
        return any(c[:3] == ["gh", "pr", "merge"] for c in calls)

    def approved(calls) -> bool:
        return any(c[:3] == ["gh", "pr", "review"] for c in calls)

    D = dict(item, draft=True)
    ud = lambda ln: [x for x in ln if x.startswith("UNDRAFT")]
    rc, lines, calls = go({"is_draft": True}, q=[dict(D)])
    check("a head recorded as a draft at admission is undrafted once and merges",
          rc == 0 and merged(calls) and ud(lines) == [f"UNDRAFT #7 {H0[:12]}"])
    rc, lines, calls = go({}, q=[dict(D)])
    check("undraft null: a non-draft head at the same step merges with no UNDRAFT line",
          rc == 0 and merged(calls) and not ud(lines) and not any(c[:3] == ["gh", "pr", "ready"] for c in calls))
    rc, lines, calls = go({"is_draft": True}, q=[dict(item)])
    check("undraft null: a head drafted after admission (no draft:true in the item) is not undrafted",
          not ud(lines) and not any(c[:3] == ["gh", "pr", "ready"] for c in calls))
    rc, lines, calls = go({"is_draft": True, "carry": "CARRY: no"}, q=[dict(D)])
    check("undraft null: a draft whose verdict does not carry to the head is not undrafted",
          rc == 1 and not ud(lines) and not merged(calls))
    rc, lines, calls = go({"is_draft": True, "runs": [{"name": "fast", "status": "in_progress", "started_at": "1"}],
                           "pending_reads": 99}, q=[dict(D)])
    check("undraft null: a draft with a pending required context is not undrafted",
          rc == 1 and not ud(lines) and not merged(calls))
    rc, lines, calls = go({"is_draft": True, "ready_rc": (1, "boom")}, q=[dict(D)])
    # Keyed on each arm's own Stop: the failed ready's fixture leaves isDraft true, so
    # the re-read arm would stop it too, under the same `undraft:` phase.
    check("a failed gh pr ready is its own undraft Stop, naming the call and its output, no merge",
          rc == 1 and "undraft: gh pr ready #7 failed: boom" in lines[-1] and not merged(calls))
    rc, lines, calls = go({"is_draft": True, "redraft": True}, q=[dict(D)])
    check("a head re-drafted after the call stops the run before the merge, as a draft again",
          rc == 1 and "undraft: #7 is a draft again after gh pr ready" in lines[-1] and not merged(calls))
    rc, lines, calls = go({})
    check("a green, carried, non-policy pull request merges (null control)", rc == 0 and merged(calls) and lines[-1] == "TRAIN DONE")
    check("a wait that settles on its first poll beats nothing (heartbeat null control)",
          not any(ln.startswith("beat:") for ln in lines))
    rc, lines, calls = go({"files": ["custom_components/x.py"]})
    check(f"a pull request with no {ROW_DIR}/<N>.md row is refused",
          rc == 1 and "row:" in lines[-1] and f"{ROW_DIR}/7.md" in lines[-1]
          and not merged(calls))
    check("the row refusal is self-describing: class ROW-MISSING and both remedies in the line",
          "[ROW-MISSING]" in lines[-1] and "add the row on-branch" in lines[-1]
          and "2158-pattern" in lines[-1])
    check("nightly-status red is ignored by default", "red=[]" in " ".join(lines))
    rc, lines, calls = go({"runs": [{"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"}]})
    check("a red required check stops the train before any approval", rc == 1 and "ci:" in lines[-1] and not merged(calls)
          and not any("app_approve.sh" in " ".join(c) and "--carry" not in c for c in calls))
    rc, lines, calls = go({"runs": [{"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"},
                                    {"name": "fast", "status": "completed", "conclusion": "success", "started_at": "2"}]})
    check("a re-run that went green supersedes the earlier red", rc == 0 and merged(calls))
    rc, lines, calls = go({"runs": [{"name": "fast", "status": "in_progress", "conclusion": None, "started_at": "1"}]})
    check("CI that never completes stops it as TIMEOUT", rc == 1 and "TIMEOUT" in lines[-1])
    # THE HEARTBEAT (tvofi, 2026-10-13): two healthy trains were killed after
    # 2+ hours of silence in wait_ci and the overlap recarry phase. One beat
    # line per HEARTBEAT_SECONDS of ELAPSED wait -- time-based against the
    # stubbed clock, never poll-based, so a poll cadence off the beat cadence
    # still beats exactly on time.
    hang = [{"name": "fast", "status": "in_progress", "conclusion": None, "started_at": "1"}]
    def hung_run(argv, cwd=ROOT, stdin=None):
        # The pair wraps the whole conditional: `return 0, X if c else (0, "")`
        # made a non-check-runs call answer `(0, (0, ""))`, a tuple where the
        # trainer reads a string (found by the R10-TRAIN-HOLD session/arming
        # mutant, which is the only reader to reach it).
        return (0, "\n".join(json.dumps(c) for c in hang)) if "check-runs" in " ".join(argv) else (0, "")
    ticks = iter([0, 100, 240, 300, 480, 700, 960, 1100])
    lines: list[str] = []
    with tempfile.TemporaryDirectory() as d:
        t = Train("o/r", Path(d), None, "", (), 1, run=hung_run, sleep=lambda s: None,
                  log=lines.append, polls=7, clock=lambda: next(ticks))
        red = t.wait_ci(H0)
    beats = [ln for ln in lines if ln.startswith("beat:")]
    check("the heartbeat beats once per HEARTBEAT_SECONDS of elapsed wait, not per poll "
          "(clock jumps 100/240/300/480/700/960: beats at t+240, t+480, t+960), and the "
          "wait still times out exactly as before",
          red == ["TIMEOUT"] and len(beats) == 3
          and beats[0] == f"beat: waiting CI at {H0[:8]} (poll 2, t+240s, required: 1, concluded: 0/1)"
          and beats[1] == f"beat: waiting CI at {H0[:8]} (poll 4, t+480s, required: 1, concluded: 0/1)"
          and beats[2] == f"beat: waiting CI at {H0[:8]} (poll 6, t+960s, required: 1, concluded: 0/1)")
    # R10-CI-PRIORITY-PAUSE: wait_ci feeds each poll's check-runs to the pause; unwind resumes.
    import ci_pause as _cp
    import datetime as _dt
    pnow = 1_800_000_000.0
    qrun = [{"name": "tests", "status": "queued", "conclusion": None, "id": 1,
             "started_at": _dt.datetime.fromtimestamp(pnow - 600, _dt.timezone.utc).isoformat().replace("+00:00", "Z")}]
    pposts: list[str] = []

    def pause_run(argv, cwd=None, stdin=None):
        c = " ".join(argv)
        if "-X POST" in c:
            pposts.append(c.split("repos/o/r/")[1])
            return 0, ""
        if "check-runs" in c:
            return 0, "\n".join(json.dumps(x) for x in qrun)
        if "/pulls?state=open" in c:
            return 0, json.dumps({"n": 5, "sha": "b" * 40, "ref": "fix/low", "fork": False})
        if "/comments" in c:
            return 0, json.dumps([[{"body": "hi"}]])
        if "/actions/runs?head_sha=" in c:
            return 0, "77"
        if "/pulls/5" in c:
            return 0, json.dumps({"head": {"sha": "b" * 40}})
        return 0, ""
    with tempfile.TemporaryDirectory() as d:
        t = Train("o/r", Path(d), None, "", (), 1, run=pause_run, sleep=lambda s: None, log=lambda s: None,
                  polls=1, wall=lambda: pnow)
        t._ci_pause = _cp.CiPause(t, {**__import__("ci_priority").load_setting(), "priority_cancel": True},
                                  ({"groups": [{"group": "LOW", "resume": {"branch": "fix/low"}, "class": "instrument"}]}, set()))
        t.wait_ci(H0)
        cancelled = list(pposts)
        pposts.clear()
        t.unwind()
        resumed = list(pposts)
        t_off = Train("o/r", Path(d), None, "", (), 1, run=pause_run, sleep=lambda s: None, log=lambda s: None,
                      polls=1, wall=lambda: pnow)
        pposts.clear()
        t_off._ci_pause = False
        t_off.wait_ci(H0)
    check("wait_ci feeds its poll to the pause: a head job queued 10 min cancels the victim's run; "
          "unwind re-runs its failed jobs; with the pause unavailable nothing is cancelled",
          cancelled == ["actions/runs/77/cancel"] and resumed == ["actions/runs/77/rerun-failed-jobs"] and pposts == [])
    hang[0]["status"], hang[0]["conclusion"] = "completed", "success"
    # one-job pulse (R10-TICK-RESIDUE-P2 carry 0): the baseline is the same listing's completed same-name runs
    def jr(name, st, a, b=None):
        iso = lambda sec: datetime.datetime.fromtimestamp(sec, datetime.timezone.utc).isoformat()
        return {"name": name, "status": st, "started_at": iso(a), "completed_at": iso(b) if b is not None else None}
    # completed in index order, so the 9000 s run is the OLDEST: the BASELINE_JOBS window drops it
    hist = [jr("codeql / Analyze (python)", "completed", 10000 * i, 10000 * i + d)
            for i, d in enumerate([9000, 2400, 2800, 3000, 3600, 2900, 2700])]
    live = jr("codeql / Analyze (python)", "in_progress", 50000)
    pl = one_job_pulse(hist + [live, jr("tests", "completed", 0, 60)], 50000 + 2460)
    check("a one-unfinished listing prints the job, elapsed and its same-name p50/max baseline "
          "(last 6 of 7: the oldest, 9000 s run falls out of the window, so max stays 60m)",
          pl == "CI waits on 1 job: codeql / Analyze (python) 41m of p50 47m / max 60m (normal)")
    check("elapsed past the max reads over max, a name with no completed run reads no baseline",
          one_job_pulse(hist + [live], 50000 + 4000).endswith("(over max)")
          and one_job_pulse([live], 50000 + 600) == "CI waits on 1 job: codeql / Analyze (python) 10m, no baseline")
    check("3b: a proof's own listing holds no completed run of its one slow job; the earlier proofs' "
          "check runs (history) give the p50/max baseline",
          one_job_pulse([live], 50000 + 2460, hist) == "CI waits on 1 job: codeql / Analyze (python) 41m of p50 47m / max 60m (normal)"
          and one_job_pulse([live], 50000 + 2460, ()) == "CI waits on 1 job: codeql / Analyze (python) 41m, no baseline")
    t_h = Train("o/r", Path("."), None, "", (), 1, sleep=lambda s: None, log=lambda ln: None, polls=1,
                run=lambda argv, cwd=ROOT, stdin=None: (0, "\n".join(["a" * 40, "b" * 40, "a" * 40] + [c * 40 for c in "cdefg"])))
    t_h._check_runs = lambda h: [{"name": "x", "sha": h}]
    got = [r["sha"][0] for r in t_h.proof_history()]
    t_h.run = lambda argv, cwd=ROOT, stdin=None: (1, "HTTP 502")
    check("3b: proof_history reads the check runs of the last six distinct proof heads, [] on a failed listing",
          got == list("abcdef") and t_h.proof_history() == [])
    check("null control: two unfinished jobs print no such line, and none unfinished neither",
          one_job_pulse(hist + [live, jr("tests", "queued", 50000)], 51000) is None
          and one_job_pulse(hist, 51000) is None)
    # wait_ci itself logs the pulse beside the beat (a pulse built and never logged reads nothing)
    iso0 = lambda sec: datetime.datetime.fromtimestamp(sec, datetime.timezone.utc).isoformat()
    hang = [{"name": "fast", "status": "completed", "conclusion": "success", "started_at": iso0(0), "completed_at": iso0(600)},
            {"name": "fast", "status": "in_progress", "conclusion": None, "started_at": iso0(5000), "completed_at": None}]
    ticks = iter([0, 240, 500])
    lines = []
    with tempfile.TemporaryDirectory() as d:
        t = Train("o/r", Path(d), None, "", (), 1, run=hung_run, sleep=lambda s: None, log=lines.append,
                  polls=2, clock=lambda: next(ticks), wall=lambda: 5000 + 1200)
        t.wait_ci(H0)
    check("wait_ci logs the one-job pulse right after its beat, from the same listing",
          len(lines) == 4 and lines[0].startswith("beat:") and lines[2].startswith("beat:")
          and lines[1] == lines[3] == "CI waits on 1 job: fast 20m of p50 10m / max 10m (over max)")
    hang = [{"name": "fast", "status": "completed", "conclusion": "success", "started_at": "1"}]
    ticks = iter([0, 240, 480, 700])
    lines = []
    with tempfile.TemporaryDirectory() as d:
        t = Train("o/r", Path(d), None, "", (), 1, run=hung_run, sleep=lambda s: None,
                  log=lines.append, polls=3, clock=lambda: next(ticks))
        red = t.wait_ci(H0, only=["fast", "tests"], beat="proof batch/t-1")
    beats = [ln for ln in lines if ln.startswith("beat:")]
    check("a proof wait beats with the proof branch in the line and names its own "
          "concluded count among the required contexts",
          red == ["TIMEOUT"] and len(beats) == 2
          and beats[0] == "beat: waiting proof batch/t-1 (poll 1, t+240s, required: 2, concluded: 1/2)"
          and beats[1] == "beat: waiting proof batch/t-1 (poll 2, t+480s, required: 2, concluded: 1/2)")
    # THE BEAT LEADS THE POLL (tvofi, 2026-10-14, tag traintest): a beat due
    # mid-interval fired only at the NEXT poll boundary -- POLL_SECONDS (300)
    # behind HEARTBEAT_SECONDS (240), so the first beat landed at t+305s
    # (measured at main 981a45802: main_green's required-only wait, 11/14
    # concluded) and every one of them sat in a block buffer. The poll sleeps
    # only until the next beat is due: a beat never waits on a poll, and a
    # silent interval never exceeds HEARTBEAT_SECONDS.
    hang[0]["status"], hang[0]["conclusion"] = "in_progress", None
    clk = [0.0]
    lines = []
    with tempfile.TemporaryDirectory() as d:
        t = Train("o/r", Path(d), None, "", (), 1, run=hung_run,
                  sleep=lambda s: clk.__setitem__(0, clk[0] + s),
                  log=lines.append, polls=3, clock=lambda: clk[0])
        red = t.wait_ci(H0)
    beats = [ln for ln in lines if ln.startswith("beat:")]
    check("a beat is never held behind a poll boundary: the poll sleeps to the next beat, "
          "so beats land at t+240 and t+480 (not t+300/t+600 behind POLL_SECONDS)",
          red == ["TIMEOUT"] and len(beats) == 2
          and beats[0] == f"beat: waiting CI at {H0[:8]} (poll 2, t+240s, required: 1, concluded: 0/1)"
          and beats[1] == f"beat: waiting CI at {H0[:8]} (poll 3, t+480s, required: 1, concluded: 0/1)")
    # THE ENTRY IS UNBUFFERED (tvofi, 2026-10-14, tag traintest): the train ran
    # 8+ minutes healthy under a daemonizing wrapper whose dup2 made stdout a
    # file -- block-buffered -- so every beat sat in an 8KB buffer the kill
    # dropped, and a log with only the wrapper's launch line read as dead. The
    # entry point reconfigures stdout line-buffered before any queue read; the
    # instrument is self-sufficient and cannot rely on the launcher's flags.
    sys.stdout.reconfigure(line_buffering=False)
    try:
        main(["batch", "/nonexistent/queue.json"])
    except FileNotFoundError:
        pass
    check("the entry point reconfigures stdout line-buffered before reading the queue, so a "
          "redirected launch's beats reach the log as they print",
          getattr(sys.stdout, "line_buffering", None) is True)
    rc, lines, calls = go({"carry": "CARRY: no a -> b: a commit of the branch's own"})
    check("a verdict that does not carry stops it", rc == 1 and "carry:" in lines[-1] and not merged(calls))
    # BLOCK CLASS STALE-VERDICT-CARRY: app_approve --carry's ancestor line names
    # the shape -- the branch moved after the verdict (a bot push) -- so the
    # stop carries the class, the remedy and the delta the fresh verdict reads.
    rc, lines, calls = go({"carry": f"REFUSE: {V} is not an ancestor of {H0}"})
    check("a carry refusal whose shape is the stale-verdict ancestor line carries its "
          "class, the re-verdict remedy and the delta",
          rc == 1 and "[STALE-VERDICT-CARRY]" in lines[-1]
          and "verdict at the live head" in lines[-1] and H0[:8] in lines[-1]
          and "custom_components/x.py" in lines[-1] and not merged(calls))
    # BLOCK CLASS HOLDER: all eight entries of train-batch3 stopped here -- the
    # branch was still checked out in a previous session's worktree. The line
    # names the holder path and the exact freeing commands.
    def held(base_run):
        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "worktree add" in a:
                return 1, "fatal: '" + "fix/x" + "' is already used by worktree at '/other/wt'"
            if "worktree list" in a:
                return 0, ("worktree /repo\nHEAD 0000000000000000000000000000000000000000\n"
                           "branch refs/heads/main\n\n"
                           "worktree /other/wt\nHEAD 1111111111111111111111111111111111111111\n"
                           "branch refs/heads/fix/x\n")
            return base_run(argv, cwd=cwd, stdin=stdin)
        return run
    rc, lines, calls = go({"contains": [False], "heads": [H0]}, wrap=held)
    check("HOLDER: a recarry whose branch is checked out in another worktree names the "
          "holder path and the exact freeing remedy, classified",
          rc == 1 and "[HOLDER]" in lines[-1] and "recarry" in lines[-1]
          and "another worktree at /other/wt" in lines[-1]
          and "git worktree remove /other/wt" in lines[-1]
          and "git -C /other/wt status" in lines[-1])
    rc, lines, calls = go({"contains": [False], "heads": [H0]},
                          wrap=lambda br: (lambda argv, cwd=ROOT, stdin=None:
                                           (1, "fatal: cannot lock ref") if "worktree add" in " ".join(argv)
                                           and "worktree list" not in " ".join(argv) else br(argv, cwd=cwd, stdin=stdin)))
    check("a worktree add that fails with no holder stays today's plain refusal, unclassified",
          rc == 1 and "could not make a worktree" in lines[-1] and "[HOLDER]" not in lines[-1])
    rc, lines, calls = go({"contains": [True, False]})
    check("main moving during CI stops it", rc == 1 and "main:" in lines[-1] and not merged(calls))
    # MAIN MOVED (R10-TICK-TRAIN, tvofi 2026-10-15: #2284 was green 14/14 and
    # stopped because a record PR auto-merged). The recovery re-carries onto
    # the new main and waits CI again, up to --main-moved-tries; every guard
    # is re-read at the new head.
    def remerges(calls) -> int:
        return sum("remerge_main.sh" in " ".join(c) for c in calls)
    rc, lines, calls = go({"contains": [False, False, False, True], "heads": [H0, H1, H1, H2]},
                          main_moved_tries=1)
    check("main moving during CI is recovered: a second recarry onto the new main, CI again, "
          "and the merge pinned at the new head",
          rc == 0 and remerges(calls) == 2 and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H2 for c in calls)
          and not any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H1 for c in calls)
          and any(ln.startswith("#7 [MAIN-MOVED] main:") and "recarry 1/1" in ln for ln in lines)
          and sum("check-runs" in " ".join(c) for c in calls) >= 2)
    rc, lines, calls = go({"contains": [False, False, False, False], "heads": [H0, H1, H1, H2]},
                          main_moved_tries=1)
    check("the recovery is bounded: main moving again past --main-moved-tries stops as today, "
          "naming the spent bound", rc == 1 and remerges(calls) == 2 and not merged(calls)
          and lines[-1].startswith("TRAIN STOPPED #7 main: [MAIN-MOVED] origin/main moved during CI")
          and "1 recarry onto a moved main spent" in lines[-1])
    rc, lines, calls = go({"contains": [False, False], "heads": [H0, H1]})
    check("--main-moved-tries 0 (the constructor's default) is today's train: one recarry, then the stop",
          rc == 1 and remerges(calls) == 1 and not merged(calls) and lines[-1] ==
          "TRAIN STOPPED #7 main: [MAIN-MOVED] origin/main moved during CI and is not in the head; run the train again")
    rc, lines, calls = go({"contains": [True, True, False, False, True], "heads": [H0, H0, H0, H1]},
                          main_moved_tries=1)
    check("main moving between the approval and the merge is recovered too: recarried, CI again, "
          "re-approved and merged at the new head only",
          rc == 0 and remerges(calls) == 1 and [c[-1] for c in calls if c[:3] == ["gh", "pr", "merge"]] == [H1]
          and sum("app_approve.sh" in " ".join(c) and "--carry" not in c for c in calls) == 2
          and any("[MAIN-MOVED] merge:" in ln for ln in lines))
    # --bot-prs: the record/autofix pull request merges in the train's own
    # sequence, before the recarry, behind record_row.py's own guard.
    had_token = os.environ.get("GH_TOKEN")
    rc, lines, calls = go({"bot_find": (0, "9")}, bot_prs=True)
    order = [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]]
    check("--bot-prs: the open record PR passing record_row.py's guard at its head merges FIRST, "
          "pinned there, and the queue then lands",
          rc == 0 and order == ["9", "7"] and any(ln.startswith("BOT #9 MERGED") for ln in lines)
          and any(c[:4] == ["gh", "pr", "merge", "9"] and c[-1] == "e" * 40 for c in calls)
          and any("--automerge-check" in c and "--require-green" in c and c[c.index("--head") + 1] == "e" * 40
                  for c in calls))
    # Directive [7] (tvofi, 2026-10-25): a record PR rides the train on the
    # guard alone -- no review verdict, carry or app_approve.sh is read for it,
    # while the queued #7 still pays all three (the null control).
    check("--bot-prs admits the record PR with no review verdict: app_approve.sh runs for the "
          "queued #7, never for #9",
          rc == 0 and not any("app_approve.sh" in " ".join(c) and "9" in c for c in calls)
          and any("app_approve.sh" in " ".join(c) and "7" in c for c in calls))
    for code, word in ((3, "pending"), (1, "refused by the guard")):
        rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": (code, "AUTOMERGE X #9: y")}, bot_prs=True)
        check(f"--bot-prs: a guard exit {code} never merges the record PR ({word}), and the train goes on",
              rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7"]
              and any(ln.startswith(f"BOT #9 {word}") for ln in lines))
    rc, lines, calls = go({"bot_find": (0, "0")}, bot_prs=True)
    check("--bot-prs with no open record PR (the lookup answers 0) guards nothing and merges nothing "
          "but the queue",
          rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7"]
          and not any("--automerge-check" in c for c in calls) and not any(ln.startswith("BOT") for ln in lines))
    rc, lines, calls = go({"bot_find": (0, "9")})
    check("without --bot-prs no record PR is looked up (the default is today's train)",
          rc == 0 and not any("record_row.py" in " ".join(c) for c in calls))
    # P231 (#2893): GitHub's refusal of the record PR's merge is named in the
    # BOT line, gh's last non-empty output line; the MERGED arm above is the null.
    WHY = "At least 1 approving review is required by reviewers with write access."
    rc, lines, calls = go({"bot_find": (0, "9"), "bot_merge_out": (
        1, "X Pull request o/r#9 is not mergeable\nGraphQL: Repository rule violations found\n\n" + WHY + "\n\n")},
        bot_prs=True)
    check("P231: a record PR GitHub refuses logs `BOT #9 not merged ... refused: <gh's last line>`, "
          "verbatim, and the queue still lands",
          rc == 0 and any(ln.startswith("BOT #9 not merged at ") and ln.endswith("refused: " + WHY) for ln in lines)
          and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["9", "7"])
    # P191: a refused attempt (not BASE_MOVED) sweeps the record PR once; one
    # that turned green merges and the main-moved recovery recarries the entry.
    REF7 = (1, "X Pull request tvofi/r#7 is not mergeable: the merge commit cannot be cleanly created.")
    PEND, OK9 = (3, "AUTOMERGE PENDING #9"), (0, "AUTOMERGE OK #9")
    rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": [REF7, REF7],
                           "merge": ["OPEN None", "OPEN None", "MERGED " + "e" * 40],
                           "contains": [True, True, True, True, False, True], "heads": [H0, H0, H0, H1]},
                          bot_prs=True, main_moved_tries=1)
    check("P191: a second refused attempt with a record PR now green merges it (BOT MERGED) and recovers "
          "through MAIN-MOVED: recarried, merged at the new head",
          rc == 0 and [(c[3], c[-1]) for c in calls if c[:3] == ["gh", "pr", "merge"]]
          == [("7", H0), ("7", H0), ("9", "e" * 40), ("7", H1)]
          and any(ln.startswith("BOT #9 MERGED") for ln in lines) and remerges(calls) == 1
          and any("[MAIN-MOVED] merge: the record PR #9 merged under the batch" in ln for ln in lines))
    for find, guard, word in (((0, "0"), OK9, "no open record PR"), ((0, "9"), PEND, "a record PR still pending")):
        rc, lines, calls = go({"bot_find": find, "bot_guard": guard, "merge_outs": [REF7] * 3,
                               "merge": ["OPEN None"] * 3}, bot_prs=True, main_moved_tries=1)
        check(f"P191 null ({word}): the refused attempts go on as today -- three attempts, one sweep "
              "past the recarry's, no MAIN-MOVED",
              rc == 1 and sum(c[:4] == ["gh", "pr", "merge", "7"] for c in calls) == 3
              and sum("--find-open" in c for c in calls) == 2 and remerges(calls) == 0
              and "not merged after 3 attempts" in lines[-1] and not any("MAIN-MOVED" in ln for ln in lines)
              and (find[1] == "0" or sum(ln.startswith("BOT #9 pending") for ln in lines) == 2))
    # P562 (S14-TRAIN-BOT-PR-VOIDS-PROOF): attempt 1's refusal sweeps nothing,
    # and a policy refusal read as a wait sweeps nothing; a parked one still does.
    POLREF = (1, "X Pull request tvofi/r#7 is not mergeable: the base branch policy prohibits the merge.")
    for outs, what in (([REF7], "a refusal at attempt 1"), ([POLREF], "a policy refusal read as a wait")):
        rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": list(outs),
                               "merge": ["OPEN None", "MERGED " + "d" * 40]}, bot_prs=True, main_moved_tries=1)
        check(f"P562: {what} with a green record PR open merges the entry at the next attempt, no BOT merge "
              "(the #3405 shape: a green proof is not voided)",
              rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7", "7"]
              and not any(ln.startswith("BOT #9 MERGED") for ln in lines))
    rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": [POLREF],
                           "policy_state": (0, json.dumps({"mergeStateStatus": "BLOCKED", "reviewDecision": "APPROVED",
                                                           "statusCheckRollup": [{"name": "fast", "status": "COMPLETED", "conclusion": "FAILURE"}]})),
                           "merge": ["OPEN None", "OPEN None", "MERGED " + "e" * 40],
                           "contains": [True, True, True, False, True], "heads": [H0, H0, H0, H1]},
                          bot_prs=True, main_moved_tries=1)
    check("P562: a policy refusal that parks (neither a wait nor a carriable approval) still sweeps the green "
          "record PR first and recovers through MAIN-MOVED (the s44 shape, P191)",
          any(ln.startswith("BOT #9 MERGED") for ln in lines)
          and any("[MAIN-MOVED] merge: the record PR #9 merged under the batch" in ln for ln in lines))
    rc, lines, calls = go({"bot_find": (0, "9"), "merge_outs": [REF7] * 3, "merge": ["OPEN None"] * 3})
    check("P191 null: without --bot-prs a refused attempt sweeps nothing",
          rc == 1 and not any("record_row.py" in " ".join(c) for c in calls))
    # P289 (tvofi, 2026-10-29): a critical-path entry jumps the record step;
    # the record PR merges after it, before the next entry.
    q78 = [dict(item), dict(item, pr=8, branch="fix/y")]
    for cp, want in ((lambda it: it["pr"] == 7, ["7", "9", "8"]), (lambda it: False, ["9", "7", "8"])):
        rc, lines, calls = go({"bot_find": (0, "9")}, q=[dict(i) for i in q78], bot_prs=True, critical=cp)
        check(f"P289 serial: {'a critical-path #7 merges, then the record PR, then #8' if want[0] == '7' else 'null, nothing critical: the record PR merges FIRST, as today'}",
              rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == want
              and (want[0] != "7" or any(ln == "#7 critical path: the record sweep waits for its merge"
                                         for ln in lines)))
    rc, lines, calls = go({"bot_find": (0, "9")}, bot_prs=True, critical=lambda it: True)
    check("P289 serial, a critical-path entry alone: the record PR still merges, after it (the run's end)",
          rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7", "9"])
    # R3 (#2992 review): serial's `except Stop:` sweep -- a critical-path entry
    # that STOPS (red at its head) still lets the record PR merge.
    rc, lines, calls = go({"bot_find": (0, "9"), "runs": [
        {"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"}]},
        bot_prs=True, critical=lambda it: True)
    check("P289 serial, a critical-path entry that stops at ci: the record PR still merges, the entry does not",
          rc == 1 and "ci:" in lines[-1] and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["9"])
    # R8 (#2992 review): the LIVE critical-path read, `Train._critical`, over a
    # stub roster_lib: the branch -> group -> critical mapping, read once per
    # run; a read that raises is nothing critical and is not retried per entry.
    import types
    rl_calls: list[str] = []

    def rl_stub(raises: bool):
        m = types.ModuleType("roster_lib")
        m.reader_ref = lambda root, ref: (rl_calls.append("ref"), "origin/main")[1]

        def show(root, ref):
            rl_calls.append("show")
            if raises:
                raise OSError("roster unreadable")
            return {"groups": [{"group": "R10-A", "branch": "fix/a"}, {"group": "R10-B", "branch": "fix/b"}]}
        m.show_roster = show
        m.critical_path_groups = lambda root, ref: {"r10-a"}
        m.group_for_branch = lambda roster, br: next(
            (g["group"] for g in roster.get("groups", ()) if g["branch"] == br), None)
        m.norm_group = lambda gid: gid.lower()
        return m
    had_rl = sys.modules.get("roster_lib")
    try:
        for raises in (False, True):
            rl_calls.clear()
            sys.modules["roster_lib"] = rl_stub(raises)
            tc = Train("o/r", Path("."), None, "", (), 1, run=lambda *a, **k: (0, ""), log=lambda s: None)
            got = [tc._critical({"branch": b}) for b in ("fix/a", "fix/b", "fix/none")]
            if not raises:
                check("R8 _critical: the live read maps fix/a (critical group) True, fix/b and an unmapped "
                      "branch False, the roster read once for three entries",
                      got == [True, False, False] and rl_calls.count("show") == 1)
            else:
                check("R8 _critical null: a roster read that raises is nothing critical for every entry, "
                      "and is not retried per entry",
                      got == [False, False, False] and rl_calls.count("show") == 1)
    finally:
        if had_rl is None:
            sys.modules.pop("roster_lib", None)
        else:
            sys.modules["roster_lib"] = had_rl
    if had_token is None:
        os.environ.pop("GH_TOKEN", None)
    # --pre-flight: queue_pre_flight's reads first; a failing entry PARKs.
    bad = dict(item, pr=6, verdict="f" * 39 + "g")
    rc, lines, calls = go({}, q=[bad, dict(item)], pre_flight=True)
    check("--pre-flight: an entry the pre-flight refuses is PARKed and left out; the rest lands; rc 1",
          rc == 1 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7"]
          and any(ln.startswith("PARK #6 queue:") for ln in lines) and lines[-1] == "TRAIN DONE")
    seen_pf: list = []
    with tempfile.TemporaryDirectory() as d:
        pf_q = [bad, dict(item)]
        got = Train("o/r", Path(d), None, "", (), 1, run=lambda argv, cwd=ROOT, stdin=None: (seen_pf.append(argv), (0, ""))[1],
                    base="batch/r", pre_flight=True).preflight(pf_q)
    check("--pre-flight on a batch/ rehearsal reads nothing and parks nothing: its reads grade a "
          "merge into main, which a rehearsal never makes",
          got == pf_q and seen_pf == [])
    rc, lines, calls = go({}, q=[bad, dict(item)])
    check("... without --pre-flight the same entry stops the train at its turn (null control)",
          rc == 1 and not merged(calls) and "queue:" in lines[-1])
    rc, lines, calls = go({"bot_tips": {H0: BOT_SUBJ}, "contains": [False], "heads": [H0, H1]}, pre_flight=True)
    check("--pre-flight passes a bot tip the train cures itself (its recarry is the App push)",
          rc == 0 and merged(calls) and not any(ln.startswith("PARK") for ln in lines))
    # --free-holders: a clean holder at origin/<branch> is detached, nothing else.
    seen: list[list[str]] = []

    def holding(state: str, at: str, here: str = "1" * 40, behind: bool = False):
        seen.clear()

        def wrap(base_run):
            freed = []
            def run(argv, cwd=ROOT, stdin=None):
                seen.append(argv)
                a = " ".join(argv)
                if "worktree add" in a:
                    return (0, "") if freed else (1, "fatal: 'fix/x' is already used by worktree at '/other/wt'")
                if "worktree list" in a:
                    return 0, "worktree /other/wt\nHEAD " + "1" * 40 + "\nbranch refs/heads/fix/x\n"
                if argv[:4] == ["git", "-C", "/other/wt", "status"]:
                    return 0, state
                if argv[:4] == ["git", "-C", "/other/wt", "rev-parse"]:
                    return (0 if is_sha(here) else 128), here
                if argv[:3] == ["git", "rev-parse", "origin/fix/x"]:
                    return (0 if is_sha(at) else 128), at
                if argv[:4] == ["git", "-C", "/other/wt", "checkout"]:
                    freed.append(1)
                    return 0, ""
                if argv[:6] == ["git", "-C", "/other/wt", "merge-base", "--is-ancestor", here]:
                    return (0 if behind else 1), ""  # P184: is the holder's HEAD inside origin/<br>
                return base_run(argv, cwd=cwd, stdin=stdin)
            return run
        return wrap
    detached = lambda _calls: any(c[:4] == ["git", "-C", "/other/wt", "checkout"] for c in seen)
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, wrap=holding("", "1" * 40), free_holders=True)
    check("--free-holders: a clean holder at origin/<branch> is detached, logged with its restore, "
          "and the recarry goes on to the merge",
          rc == 0 and merged(calls) and detached(calls)
          and any("[HOLDER] freed: /other/wt" in ln and "switch fix/x" in ln for ln in lines))
    for st, at, why in ((" M x.py\n", "1" * 40, "uncommitted or untracked"),
                        ("?? note.md\n", "1" * 40, "uncommitted or untracked"),
                        ("", "2" * 40, "commits origin does not have")):
        rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, wrap=holding(st, at), free_holders=True)
        check(f"--free-holders refuses a holder with {why} ({st.strip() or 'HEAD off origin'}): "
              "today's HOLDER stop, the reason appended, nothing detached",
              rc == 1 and "[HOLDER]" in lines[-1] and f"not freed: " in lines[-1] and why in lines[-1]
              and not detached(calls) and not merged(calls))
    UNREAD = "fatal: not a git repository"
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, wrap=holding("", UNREAD, here=UNREAD),
                          free_holders=True)
    check("--free-holders refuses a holder whose HEAD and origin/<branch> both fail to read: two "
          "equal failures are no sha, and nothing is detached",
          rc == 1 and "[HOLDER]" in lines[-1] and "unpushed work" in lines[-1]
          and not detached(calls) and not merged(calls))
    # P184 (s41 refused 45d08312, an ancestor of origin's 8a133f39): a clean
    # holder BEHIND origin/<branch> loses nothing, so it is freed; the arm
    # above (HEAD 1.., origin 2.., not an ancestor) is its refusing twin.
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, wrap=holding("", "2" * 40, behind=True),
                          free_holders=True)
    check("P184 --free-holders: a clean holder whose HEAD is an ancestor of origin/<branch> is freed, "
          "logged, and the recarry goes on to the merge",
          rc == 0 and merged(calls) and detached(calls)
          and any("[HOLDER] freed: /other/wt" in ln and "nothing origin/fix/x lacks" in ln for ln in lines))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, wrap=holding("", "2" * 40),
                          free_holders=True)
    check("P184 null: a clean holder AHEAD of origin/<branch> refuses naming the commits origin does not have",
          rc == 1 and "[HOLDER]" in lines[-1] and "has commits origin does not have" in lines[-1]
          and not detached(calls) and not merged(calls))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, wrap=holding("", "1" * 40))
    check("without --free-holders even a freeable holder stops exactly as today (null control)",
          rc == 1 and "[HOLDER]" in lines[-1] and "not freed" not in lines[-1] and not detached(calls))
    _g, owner_review, mandate, revoke = policy_fixture_builders()
    NOW = datetime.datetime.now(datetime.timezone.utc)
    POL = {"files": ["custom_components/x.py", f"{ROW_DIR}/7.md", "dev/governance/roles/fixer.md"]}
    no_app = lambda: not any("app_approve.sh" in " ".join(c) and "--carry" not in c for c in calls)
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW)})
    check("a policy head whose owner approval at this exact head cites a mandate in force lands",
          rc == 0 and merged(calls) and lines[-1] == "TRAIN DONE"
          and any("policy" in ln and f"mandate {MID}" in ln for ln in lines))
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW, cite=False)], "mandate": mandate(NOW)})
    check("a policy head with NO mandate is refused as before -- the approval is at the head, "
          "so the refusal names the mandate, not the review (the fallback is the point)",
          rc == 1 and "policy:" in lines[-1] and "dev/governance/roles/fixer.md" in lines[-1]
          and "cites no mandate" in lines[-1] and not approved(calls) and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [], "mandate": mandate(NOW)})
    check("a policy head with a mandate but no owner approval at its head is refused, named as the review",
          rc == 1 and "policy:" in lines[-1] and "no decisive review" in lines[-1]
          and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW, until_min=-1)})
    check("a mandate whose window has passed behaves as no mandate (expiry arm)",
          rc == 1 and "policy:" in lines[-1] and "expired" in lines[-1]
          and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW),
                           "thread": [revoke()]})
    check("a revoked mandate refuses the policy head, named as revoked",
          rc == 1 and "policy:" in lines[-1] and "revoked" in lines[-1] and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW, scope="budget-raise")})
    check("a mandate scoped budget-raise does not cover policy merging",
          rc == 1 and "policy:" in lines[-1] and "does not cover policy merging" in lines[-1]
          and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW, scope="code-owned")})
    check("a code-owned mandate licenses approvals, not the train landing policy (MANDATE_COVERS_POLICY is `all`)",
          rc == 1 and "policy:" in lines[-1] and "does not cover policy merging" in lines[-1]
          and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [owner_review("f" * 40, NOW)], "mandate": mandate(NOW),
                           "reviewed": "f" * 40, "content_diff": ["dev/governance/roles/fixer.md"]})
    check("policy content that moved after the owner's review is refused and named as that change",
          rc == 1 and "policy:" in lines[-1] and "changed after the owner's review" in lines[-1]
          and not merged(calls) and no_app())
    rc, lines, calls = go({**POL, "reviews": [owner_review("f" * 40, NOW)], "mandate": mandate(NOW),
                           "reviewed": "f" * 40, "content_diff": ["custom_components/y.py"]})
    check("an approval not at this exact head is refused as that, when the policy blobs did not move",
          rc == 1 and "policy:" in lines[-1] and "not this head" in lines[-1]
          and not merged(calls) and no_app())
    C = "f" * 40
    rc, lines, calls = go({**POL, "reviews": [owner_review(C, NOW)], "mandate": mandate(NOW), "carried": C})
    check("policy_gate: an approval at another commit whose own diff is unchanged carries, and lands",
          rc == 0 and merged(calls))
    rc, lines, calls = go({**POL, "reviews": [owner_review(C, NOW), dict(owner_review(H0, NOW), body="ok")],
                           "mandate": mandate(NOW)})
    check("policy_gate: a mandate cited only by an approval that does not carry is not this head's",
          rc == 1 and "cites no mandate" in lines[-1] and not merged(calls))
    asked: list = []

    def reads(argv, **_kw):
        asked.append(argv[1:3])
        return carry_fixture({"carried": C}, argv) or (0, "")
    with tempfile.TemporaryDirectory() as d:
        ask = Train("o/r", Path(d), None, "", (), 1, run=reads, git_read=lambda *a: reads(["git", *a]))._carries_to("d" * 40)
    check("_carries_to: origin/main is fetched before a read (null control: a commit it cannot place does not carry)",
          ask(C)[0] is True and asked[0] == ["fetch", "-q"] and ["diff", "--no-ext-diff"] in asked
          and ask("9" * 40)[0] is False)
    asked.clear()
    check("_carries_to: an approval at the head carries and reads nothing",
          ask("d" * 40)[0] is True and asked == [])
    with tempfile.TemporaryDirectory() as d:
        shas = noisy_driver_merge(d)
        t = Train("o/r", Path(d), None, "", (), 1, log=lambda s: None,
                  run=lambda argv, **kw: Train._run(argv, **{**kw, "cwd": d}))
        t.root = Path(d)  # no reader is handed over: the one the train makes for itself is under test
        ask = t._carries_to(shas["merged"])
        check("_carries_to, the train's real reader over a real merge whose driver writes to stderr: the clean merge "
              "of main carries (null controls: the driver did write, and a branch commit on top does not carry)",
              ask(shas["approved"]) == (True, f"the pull request's own diff is unchanged since {shas['approved'][:12]}")
              and "noisy driver" in shas["stderr"]
              and t._carries_to(shas["edited"])(shas["approved"])[0] is False)
    # STEP 5'S APPROVAL, POSTED (R10-TRAIN-UPGRADE, triage P84): under a --mandate
    # naming one comment id in force for policy merging, a policy head with no
    # owner approval at it gets one, citing that id; policy_gate, unchanged,
    # then reads it. `post_user` is the account `gh` posts as: the owner's.
    OWNER = {"login": _g.OWNER_LOGIN, "id": _g.OWNER_ID, "type": _g.OWNER_TYPE}
    posts = lambda calls: sum(c[:3] == ["gh", "pr", "review"] for c in calls)  # noqa: E731
    w = {**POL, "reviews": [], "mandate": mandate(NOW), "post_user": OWNER}
    rc, lines, calls = go(w, mandate=str(MID))
    pb = next((r["body"] for r in w["reviews"]), "")
    check("policy post: a policy head with no owner approval at it, under --mandate <id> in force for policy "
          "merging, gets ONE approval citing `mandate comment <id>`, and policy_gate lands it",
          rc == 0 and merged(calls) and posts(calls) == 1 and f"under mandate comment {MID}," in pb
          and "`dev/governance/roles/fixer.md`" in pb and f"at head {H0}" in pb
          and {int(a or b) for a, b in _g.MANDATE_CITE.findall(pb)} == {MID} and bool(_g.AGENT_DECLARED.search(pb))
          and any(ln.startswith("#7 policy approval posted at") for ln in lines))
    for name, over, mand in (
            ("no --mandate", {}, None),
            ("a --mandate label naming no comment id", {}, "the orchestrator's mandate"),
            ("a mandate out of its window", {"mandate": mandate(NOW, until_min=-1)}, str(MID)),
            ("a mandate scoped code-owned, which does not cover policy merging",
             {"mandate": mandate(NOW, scope="code-owned")}, str(MID)),
            ("a budget file beside the policy (a raise stays the owner's)",
             {"files": POL["files"] + ["tests/structure_budgets.json"]}, str(MID))):
        rc, lines, calls = go({**POL, "reviews": [], "mandate": mandate(NOW), "post_user": OWNER, **over},
                              mandate=mand)
        check(f"policy post null: {name} posts nothing, and the policy stop is today's",
              rc == 1 and posts(calls) == 0 and "policy:" in lines[-1] and "no decisive review" in lines[-1]
              and not merged(calls))
    # Carries 7/11 and 8/12 (R10-TRAIN-RESIDUE): the post and the pre-flight's simulation share
    # `policy_approval_due`, so one refusal each covers both.
    rc, lines, calls = go({**POL, "reviews": [], "mandate": mandate(NOW),
                           "post_user": {"login": "someone-else", "id": 9, "type": "User"}}, mandate=str(MID))
    check("policy post: a gh account that is not the owner posts nothing, and the stop names the account",
          rc == 1 and posts(calls) == 0 and not merged(calls) and any("gh account is someone-else" in ln for ln in lines))
    rc, lines, calls = go({**POL, "reviews": [{**owner_review(H0, NOW), "state": "CHANGES_REQUESTED", "body": ""}],
                           "mandate": mandate(NOW), "post_user": OWNER}, mandate=str(MID))
    check("policy post: the owner's own latest CHANGES_REQUESTED posts no mandated approval",
          rc == 1 and posts(calls) == 0 and not merged(calls) and "CHANGES_REQUESTED" in lines[-1])
    rc, lines, calls = go({**POL, "reviews": [owner_review(H0, NOW)], "mandate": mandate(NOW), "post_user": OWNER},
                          mandate=str(MID))
    check("policy post: an owner approval already at the head is not re-posted, and it lands",
          rc == 0 and merged(calls) and posts(calls) == 0)
    for label, over, want in (
            ("a carried approval citing this mandate is not re-posted", {"carried": "f" * 40}, 0),
            ("one that does not carry is re-posted", {}, 1),
            ("a carried one citing another mandate is re-posted", {"carried": "f" * 40, "cite": MID + 7}, 1)):
        prior = owner_review("f" * 40, NOW)
        prior["body"] = prior["body"].replace(str(MID), str(over.get("cite", MID)))
        rc, lines, calls = go({**POL, "reviews": [prior], "mandate": mandate(NOW), "post_user": OWNER, **over},
                              mandate=str(MID))
        check(f"policy_approval_due: {label}", posts(calls) == want and (want == 1 or rc == 0 and merged(calls)))
    rc, lines, calls = go({"reviews": [], "mandate": mandate(NOW), "post_user": OWNER}, mandate=str(MID))
    check("policy post: a head changing no policy path posts nothing (the app approval path, as today)",
          rc == 0 and merged(calls) and posts(calls) == 0)
    check("mandate_id: a bare id and a label citing exactly one are read; two, or none, are no id",
          [Train("o/r", Path("."), m, "", (), 1).mandate_id() for m in
           (str(MID), f"mandate {MID} (tvofi, #201)", f"mandate {MID} and mandate {MID + 1}", "label", None)]
          == [MID, MID, None, None, None])
    rc, lines, calls = go({"reviews": [{"user": {"login": APPROVER_LOGIN, "id": 2, "type": "Bot"},
                                        "state": "APPROVED", "commit_id": H0, "body": "ok"}]})
    check("P86: an approver App approval already at the head is not posted again: app_approve.sh is not "
          "asked, and the head merges", rc == 0 and merged(calls) and no_app()
          and any("approved (already, at this head, by hpo-approver[bot])" in ln for ln in lines))
    rc, lines, calls = go({"reviews": [{"user": {"login": APPROVER_LOGIN, "id": 2, "type": "Bot"},
                                        "state": "APPROVED", "commit_id": "f" * 40, "body": "ok"}]})
    check("P86 null: an approver approval at ANOTHER head (the head moved) is no approval of this one: "
          "app_approve.sh approves afresh", rc == 0 and merged(calls) and not no_app())
    rc, lines, calls = go({"heads": [H0, H1]})
    check("a head that moves before the approval stops it", rc == 1 and "head moved" in lines[-1]
          and not approved(calls) and not merged(calls))
    rc, lines, calls = go({"broken_filter": True})
    check("a policy filter that fails its sentinel probe stops it", rc == 1 and "sentinel" in lines[-1] and not merged(calls))
    owned = (1, "app_approve: REFUSE: #7 touches code-owned paths (tests/run.sh .github/workflows/tests.yml); the owner's GitHub review approves it")
    rc, lines, calls = go({"approve": owned})
    check("code-owned without --mandate stops it", rc == 1 and "no --mandate" in lines[-1] and not approved(calls))
    w = {"approve": owned}
    rc, lines, calls = go(w, mandate="mandate 5951564627 (tvofi, #201)")
    check("code-owned with --mandate approves and merges", rc == 0 and approved(calls) and merged(calls))
    b = w["approve_body"]
    check("the mandate body names the label, role, paths, verdict comment and head",
          all(s in b for s in ("mandate 5951564627 (tvofi, #201)", "the orchestrator", "`tests/run.sh`", "comment 42", H0, V)))
    for mand, cited, name in (("5951564627", {5951564627}, "a bare numeric --mandate id"),
                              ("https://github.com/o/r/issues/201#issuecomment-5951564627", {5951564627},
                               "null control: a --mandate given as an issuecomment URL")):
        w2 = {"approve": owned}
        go(w2, mandate=mand)
        b2 = w2["approve_body"]
        check(f"the code-owned approval body for {name} is read by MANDATE_CITE as that comment id"
              + (" and is worded `mandate comment <id>`" if mand.isdigit() else ", the label unchanged"),
              {int(a or c) for a, c in _mandate_gate().MANDATE_CITE.findall(b2)} == cited
              and (f"under mandate comment {mand}," in b2 if mand.isdigit() else f"under {mand}," in b2))
    rc, lines, calls = go({"approve": owned, "budgets": RAISE_FIXTURE,
                           "files": ["tests/structure_budgets.json", f"{ROW_DIR}/7.md"]},
                          mandate="m")
    check("code-owned with a budget RAISE is not mandate-approved", rc == 1 and "budget" in lines[-1] and not approved(calls))
    # --approval-carry: the recarry moved an owner-approved head, the owner
    # approved a budget raise there, and the orchestrator no longer re-posts it
    # by hand. `carry` is the fully-qualifying world; each arm below breaks
    # exactly one safety condition and demands today's stop back.
    RID = 4100000002
    CB = "mandate 5951564627 (tvofi, #201)"
    BUDGET = ["tests/structure_budgets.json", f"{ROW_DIR}/7.md"]

    def carry_world(**over):
        # The fully-qualifying carry world, fresh per arm: the mutable keys
        # (contains, heads) must never be shared between `go` calls -- a
        # recarry consumes them.
        return dict({"approve": owned, "files": BUDGET, "budgets": RAISE_FIXTURE, "contains": [False],
                     "heads": [H0, H1],
                     "carry_delta": (H0, H1, "docs/a-main-only-file.md\n")}, **over)

    w = carry_world(reviews=[dict(owner_review(H0, NOW), id=RID)], mandate=mandate(NOW))
    rc, lines, calls = go(w, mandate=CB, approval_carry=True)
    check("approval-carry fires: the clean recarry's head gets the owner's approval re-posted "
          "with the carry line, and the entry merges",
          rc == 0 and merged(calls) and any("approved (carry)" in ln for ln in lines)
          and all(x in w["carry_body"] for x in (
              "Agent approval", "Carried by the train's clean recarry from " + H0,
              "(delta: main's commits only)", f"prior owner review {RID}",
              f"mandate re-read in force at merge: {CB}")))
    # R10-TICK (f), #2209: GitHub RE-ANCHORS an approval across a clean base
    # merge -- review 5526967770's body names 8a8e66e7, the API reports its
    # commit_id as the recarried 8876da3b -- so at the carry the owner's
    # approval named h, not h0, and `prior.commit_id != h0` returned no carry.
    # An owner approval already at the live head is the owner's (the gate's
    # raise reading, its mandate re-read at the merge): nothing to re-post.
    JUST = JUSTIFIED_BODY
    for flag in (True, False):
        w = carry_world(reviews=[dict(owner_review(H1, NOW), id=RID)], mandate=mandate(NOW), pr_body=JUST)
        rc, lines, calls = go(w, mandate=CB, approval_carry=flag)
        check(f"#2209's shape (approval-carry {'on' if flag else 'off'}): the owner's approval GitHub "
              "re-anchored to the recarried head is the owner's at that head -- the budget entry "
              "lands with nothing re-posted",
              rc == 0 and merged(calls) and any("approved (owner)" in ln for ln in lines)
              and not approved(calls) and w["carry_body"] == "")
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H1, NOW), id=RID)],
                                      mandate=mandate(NOW, until_min=-1), pr_body=JUST), mandate=CB, approval_carry=True)
    check("#2209's shape MUTATION (the mandate re-read at the merge): a re-anchored approval "
          "under an expired mandate stops exactly as today",
          rc == 1 and "a raise is the owner's" in lines[-1] and not merged(calls))
    # The value, not only the shape (#3045 round 1: dS +0.0012 claimed, +0.0000 true).
    planted_ds = JUST.replace("dS +0.4 IMPROVES", "dS +0.0012 IMPROVES")
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H1, NOW), id=RID)], mandate=mandate(NOW),
                                      pr_body=planted_ds), mandate=CB, approval_carry=True)
    check("a mandated raise whose body quotes a dS the scorer did not measure stops, as budget-raise-gate "
          "refuses it (the train reads budget_raise_gate.justified, its measured figure)",
          rc == 1 and "a raise is the owner's" in lines[-1] and "measures dS +0.4000 IMPROVES" in lines[-1]
          and not merged(calls) and not approved(calls))
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H1, NOW), id=RID)], mandate=mandate(NOW),
                                      pr_body=JUST.replace("Payments tried", "Paid")), mandate=CB, approval_carry=True)
    check("#2209's shape MUTATION (the gate's own justification): a mandated approval at the head "
          "whose body lacks the raise justification's payment line is not the owner's -- it stops "
          "exactly as today, as budget-raise-gate would refuse it",
          rc == 1 and "a raise is the owner's" in lines[-1] and not merged(calls) and not approved(calls))
    w = carry_world(reviews=[dict(owner_review(H0, NOW), id=RID)], mandate=mandate(NOW),
                    contains=[False, False, False, True], heads=[H0, H1, H1, H2],
                    carry_delta=(H0, H2, "docs/a-main-only-file.md\n"))
    rc, lines, calls = go(w, mandate=CB, approval_carry=True, main_moved_tries=1)
    check("approval-carry across a main-moved recovery: the owner's approval at the FIRST head "
          "carries to the second recarry's head, its delta read from that first head",
          rc == 0 and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H2 for c in calls)
          and "Carried by the train's clean recarry from " + H0 in w["carry_body"])
    # The MIDDLE head (R11): #2209's re-anchor put the owner's approval on the
    # first recarry's head H1, then main moved during CI and a second recarry
    # made H2. H1 is neither the first head nor the live one.
    w = carry_world(reviews=[dict(owner_review(H1, NOW), id=RID)], mandate=mandate(NOW),
                    contains=[False, False, False, True], heads=[H0, H1, H1, H2],
                    carry_delta=(H1, H2, "docs/a-main-only-file.md\n"))
    rc, lines, calls = go(w, mandate=CB, approval_carry=True, main_moved_tries=1)
    check("approval-carry from the MIDDLE of the carry chain: an approval re-anchored to the first "
          "recarry's head carries to the second's, its delta read from that middle head",
          rc == 0 and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H2 for c in calls)
          and "Carried by the train's clean recarry from " + H1 in w["carry_body"])
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H0, NOW), id=RID)],
                                      mandate=mandate(NOW),
                                      carry_delta=(H0, H1, f"{ROW_DIR}/7.md\ntests/structure_budgets.json\n")),
                          mandate=CB, approval_carry=True)
    check("approval-carry MUTATION (the diff-empty check): a recarry delta naming a branch-own "
          "file is a conflict resolution, and it stops exactly as today",
          rc == 1 and "a raise is the owner's" in lines[-1] and not approved(calls) and not merged(calls))
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H0, NOW), id=RID)],
                                      mandate=mandate(NOW, until_min=-1)), mandate=CB, approval_carry=True)
    check("approval-carry MUTATION (the mandate in-force check): a mandate expired before the "
          "merge re-reads as none, and it stops exactly as today",
          rc == 1 and "a raise is the owner's" in lines[-1] and not approved(calls) and not merged(calls))
    rc, lines, calls = go(carry_world(reviews=[], mandate=mandate(NOW)), mandate=CB, approval_carry=True)
    check("approval-carry with no owner APPROVED review at h0 behaves as today", rc == 1
          and "a raise is the owner's" in lines[-1] and not approved(calls) and not merged(calls))
    # Carries 1-3 (#2577, P4 s4, P34): "base branch policy prohibits the
    # merge" is diagnosed from the merge state, the review decision and the
    # check rollup, and the car PARKS with that reason instead of 8 retries.
    POL_REF = (1, "X Pull request tvofi/r#7 is not mergeable: the base branch policy prohibits the merge.\n"
                  "To have the pull request merged after all the requirements have been met, add --auto.")

    def pstate(ms="BLOCKED", rd="APPROVED", fast=("COMPLETED", "SUCCESS")):
        return 0, json.dumps({"mergeStateStatus": ms, "reviewDecision": rd, "statusCheckRollup": [
            {"__typename": "CheckRun", "name": "fast", "status": fast[0], "conclusion": fast[1]},
            {"__typename": "StatusContext", "context": "nightly-status", "state": "FAILURE"}]})
    n7 = lambda calls: sum(c[:4] == ["gh", "pr", "merge", "7"] for c in calls)
    rc, lines, calls = go({"merge_outs": [POL_REF] * 3, "merge": ["OPEN None"] * 3,
                           "policy_state": pstate(fast=("COMPLETED", "FAILURE"))})
    check("policy refusal with a required context red at the head: ONE attempt, parked [BRANCH-POLICY] "
          "naming it, and the whole refusal logged",
          rc == 1 and n7(calls) == 1 and "[BRANCH-POLICY] not merged after 1 attempt(s): parked, "
          "required context(s) red at aaaaaaaa: fast" in lines[-1]
          and any("policy refusal, whole: X Pull request" in ln and "add --auto." in ln for ln in lines))
    rc, lines, calls = go({"merge_outs": [POL_REF] * 3, "merge": ["OPEN None"] * 3})
    check("policy refusal null: an unreadable merge state is a wait (policy_refusal), retried with no attempt "
          "spent up to `polls` (2) waits, then stopped naming the reading: three merges",
          rc == 1 and n7(calls) == 3 and "[BRANCH-POLICY] not merged after 1 attempt(s) and 2 wait(s)" in lines[-1]
          and "the merge state could not be read" in lines[-1])
    rc, lines, calls = go({"merge_outs": [POL_REF], "merge": ["OPEN None", "MERGED " + "e" * 40],
                           "policy_state": pstate(fast=("IN_PROGRESS", None))})
    check("policy refusal with a required context still running waits: the next attempt merges",
          rc == 0 and n7(calls) == 2 and any("not yet green at aaaaaaaa: fast" in ln for ln in lines))
    rc, lines, calls = go({"merge_outs": [POL_REF] * 3, "merge": ["OPEN None"] * 3,
                           "policy_state": pstate(rd="REVIEW_REQUIRED")})
    check("policy refusal for a missing review, no --approval-carry: parked at once with the reason",
          rc == 1 and n7(calls) == 1 and "reviewDecision REVIEW_REQUIRED" in lines[-1]
          and "no approval carried: --approval-carry or --mandate is not given" in lines[-1])
    # A required context GitHub reports SKIPPED or NEUTRAL is green to the
    # ruleset: it is no pending check, so the missing review parks at once.
    for concl in ("SKIPPED", "NEUTRAL"):
        rc, lines, calls = go({"merge_outs": [POL_REF] * 3, "merge": ["OPEN None"] * 3,
                               "policy_state": pstate(rd="REVIEW_REQUIRED", fast=("COMPLETED", concl))})
        check(f"policy refusal with the required context {concl} and a missing review: parked at once, "
              "the context read as green, not pending",
              rc == 1 and n7(calls) == 1 and "every required context is green" in lines[-1])
    # An --ignore'd required context (nightly-status, red in every pstate)
    # grades main, so it parks nothing: the other one still running waits.
    rc, lines, calls = go({"required": "fast\nnightly-status\n", "merge_outs": [POL_REF],
                           "merge": ["OPEN None", "MERGED " + "e" * 40],
                           "policy_state": pstate(fast=("IN_PROGRESS", None))})
    check("policy refusal null (--ignore): an ignored red required context parks nothing; "
          "the running one waits and the next attempt merges",
          rc == 0 and n7(calls) == 2 and not any("red at" in ln for ln in lines))

    def pol_world(**over):  # fresh per arm: a clean recarry H0 -> H1 of a non-code-owned entry
        return dict({"contains": [False], "heads": [H0, H1], "merge_outs": [POL_REF] * 3,
                     "merge": ["OPEN None", "MERGED " + "e" * 40],
                     "carry_delta": (H0, H1, "docs/a-main-only-file.md\n"),
                     "policy_state": pstate(rd="REVIEW_REQUIRED"),
                     "reviews": [dict(owner_review(H0, NOW), id=RID)], "mandate": mandate(NOW)}, **over)
    w = pol_world()
    rc, lines, calls = go(w, mandate=CB, approval_carry=True)
    check("carry 2: a policy refusal for the owner approval a clean recarry left behind is answered by "
          "the approval carry, and the next attempt merges",
          rc == 0 and n7(calls) == 2 and any("approved (carry) at " + H1[:8] in ln for ln in lines)
          and "Carried by the train's clean recarry from " + H0 in w["carry_body"])
    # The carry is offered once per landing: a second approval-class refusal
    # after a carried approval parks, naming no second carry.
    rc, lines, calls = go(pol_world(merge=["OPEN None"] * 3), mandate=CB, approval_carry=True)
    check("carry 2: a second policy refusal after a carried approval parks without a second carry",
          rc == 1 and n7(calls) == 2 and "not merged after 2 attempt(s): parked" in lines[-1]
          and sum("approved (carry)" in ln for ln in lines) == 1)
    APPR = {"login": APPROVER_LOGIN, "id": 2, "type": "Bot"}
    for over, why in (({"carry_delta": (H0, H1, f"{ROW_DIR}/7.md\n")}, "names branch-own"),
                      ({"reviews": [dict(owner_review(H0, NOW), id=RID, user=APPR)]}, "no owner APPROVED review"),
                      ({"mandate": mandate(NOW, until_min=-1)}, "is not in force at the merge")):
        rc, lines, calls = go(pol_world(**over), mandate=CB, approval_carry=True)
        check(f"carry 2 null ({why}): no carry, parked [BRANCH-POLICY] after one attempt with that reason",
              rc == 1 and n7(calls) == 1 and "[BRANCH-POLICY]" in lines[-1] and "parked" in lines[-1]
              and why in lines[-1] and not any("approved (carry)" in ln for ln in lines))
    # R5 (#2992 review): CHANGES_REQUESTED is a review refusal no approval
    # carry answers; it parks at once, with no carry attempted.
    rc, lines, calls = go(pol_world(policy_state=pstate(rd="CHANGES_REQUESTED")), mandate=CB, approval_carry=True)
    check("carry 2 null (CHANGES_REQUESTED): parked [BRANCH-POLICY] after one attempt, no approval carried",
          rc == 1 and n7(calls) == 1 and "[BRANCH-POLICY]" in lines[-1] and "reviewDecision CHANGES_REQUESTED" in lines[-1]
          and "no approval carried" not in lines[-1] and not any("approved (carry)" in ln for ln in lines))
    # R9 (#2992 review): BLOCKED with the review APPROVED and every required
    # context green is the ruleset's extra approval at the moved head --
    # carried under --approval-carry, parked with the reason without it.
    rc, lines, calls = go(pol_world(policy_state=pstate()), mandate=CB, approval_carry=True)
    check("carry 2 (BLOCKED, APPROVED, all green): the approval carry answers it and the next attempt merges",
          rc == 0 and n7(calls) == 2 and sum("approved (carry)" in ln for ln in lines) == 1)
    rc, lines, calls = go(pol_world(policy_state=pstate()))
    check("carry 2 null (BLOCKED, APPROVED, all green, no --approval-carry): parked at once naming the review",
          rc == 1 and n7(calls) == 1 and "mergeStateStatus BLOCKED, reviewDecision APPROVED" in lines[-1]
          and "no approval carried: --approval-carry or --mandate is not given" in lines[-1])
    # P34: the head wait reads the required set a pull request's head carries
    # (pr_head=True). PR_ONLY is empty under the umbrella `gate`; a non-empty
    # one is the seam this arm drives.
    keep = PR_ONLY
    globals()["PR_ONLY"] = ("pr-contract",)
    try:
        for pc, red in (("failure", True), ("success", False)):
            rc, lines, calls = go({"required": "fast\npr-contract\n", "runs": green + [
                {"name": "pr-contract", "status": "completed", "conclusion": pc, "started_at": "1"}]})
            check(f"P34: pr-contract {pc} at the head ({'stops at ci naming it, no merge attempt' if red else 'null: merges'})",
                  (rc == 1 and "ci:" in lines[-1] and "pr-contract" in lines[-1] and not merged(calls)) if red
                  else (rc == 0 and merged(calls)))
    finally:
        globals()["PR_ONLY"] = keep
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review("f" * 40, NOW), id=RID)],
                                      mandate=mandate(NOW)), mandate=CB, approval_carry=True)
    check("approval-carry with the owner's approval on another commit does not carry", rc == 1
          and "a raise is the owner's" in lines[-1] and not approved(calls) and not merged(calls))
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H0, NOW, cite=False), id=RID)],
                                      mandate=mandate(NOW)), mandate=CB, approval_carry=True)
    check("approval-carry with an owner review citing no mandate does not carry", rc == 1
          and "a raise is the owner's" in lines[-1] and not approved(calls) and not merged(calls))
    w = carry_world(reviews=[dict(owner_review(H0, NOW), id=RID)], mandate=mandate(NOW))
    rc, lines, calls = go(w, mandate=CB)
    check("approval-carry FLAG OFF: the same qualifying world stops exactly as today -- the "
          "default train is byte-identical", rc == 1 and "a raise is the owner's" in lines[-1]
          and not approved(calls) and not merged(calls) and w["carry_body"] == ""
          and w["approve_body"] == "")
    w = carry_world(approve=owned, files=BUDGET, reviews=[dict(owner_review(H0, NOW), id=RID)],
                    mandate=mandate(NOW), contains=[], heads=[H0], pr_body=JUST)
    rc, lines, calls = go(w, mandate=CB, approval_carry=True)
    check("approval-carry with no recarry of this invocation (the head never moved) does not carry: "
          "the owner's approval already at the head is the owner's, and nothing is re-posted",
          rc == 0 and merged(calls) and any("approved (owner)" in ln for ln in lines)
          and not approved(calls) and w["carry_body"] == "")
    rc, lines, calls = go(carry_world(approve=owned, files=BUDGET, reviews=[], mandate=mandate(NOW),
                                      contains=[], heads=[H0]), mandate=CB, approval_carry=True)
    check("... and with no owner approval at that head it stops exactly as today (null control)",
          rc == 1 and "a raise is the owner's" in lines[-1] and not approved(calls) and not merged(calls))
    rc, lines, calls = go(carry_world(reviews=[dict(owner_review(H0, NOW), id=RID)],
                                      mandate=mandate(NOW), drop_posted=True),
                          mandate=CB, approval_carry=True)
    check("approval-carry whose re-post fails the byte-identical read-back is a Stop, not a pass",
          rc == 1 and "byte-identical" in lines[-1] and approved(calls) and not merged(calls))
    # R10-TRAIN-RAISE-HOLD (#2401: trains t11-t13 stopped while CI's
    # budget-raise-gate printed budget_raises=0 PASS). A raise is the gate's
    # DIRECTION reading (raise_hold), never a `*_budgets.json` path: a budget
    # file that only gains rows takes the ordinary mandate approval, and a
    # raise's Stop carries the gate's own reason.
    NEW_ROWS = ["tests/ci_budgets.json", f"{ROW_DIR}/7.md"]
    w = {"approve": owned, "files": NEW_ROWS, "budgets": NEW_ROWS_FIXTURE, "reviews": [], "pr_body": "## Summary\n"}
    rc, lines, calls = go(w, mandate=CB)
    check("#2401's shape: a budget file that only gains rows is no raise -- the ordinary "
          "mandate approval is posted and the entry merges, with no owner review and no "
          "raise justification owed", rc == 0 and approved(calls) and merged(calls)
          and "Agent approval for code-owned" in w["approve_body"])
    rc, lines, calls = go({"approve": owned, "files": NEW_ROWS, "budgets": NEW_ROWS_FIXTURE,
                           "reviews": [dict(owner_review(H0, NOW), id=RID)], "mandate": mandate(NOW),
                           "pr_body": "## Summary\n"}, mandate=CB)
    check("... and with #2401's own reviews (a mandated owner approval at the head, a body with no "
          "raise justification) it still merges: the justification is a raise's alone",
          rc == 0 and merged(calls))
    PLANT = {"approve": owned, "files": BUDGET, "budgets": RAISE_FIXTURE}
    rc, lines, calls = go(dict(PLANT, reviews=[dict(owner_review(H0, NOW), id=RID)], mandate=mandate(NOW),
                               pr_body="## Summary\n\n## Raise justification\n\nWe need it.\n"), mandate=CB)
    check("a planted raise whose mandated approval sits at the head but whose body is deficient "
          "stops, naming the raise and BOTH missing lines",
          rc == 1 and not merged(calls) and not approved(calls)
          and "tests/structure_budgets.json: m: 3 -> 4" in lines[-1]
          and "`Payments tried:`" in lines[-1] and "`Architecture score: dS`" in lines[-1])
    rc, lines, calls = go(dict(PLANT, reviews=[dict(owner_review(H0, NOW), id=RID)], mandate=mandate(NOW),
                               pr_body=JUST), mandate=CB)
    check("a planted raise with a healthy body under the mandate in force lands as the owner's, "
          "nothing re-posted", rc == 0 and merged(calls) and not approved(calls)
          and any("approved (owner)" in ln for ln in lines))
    for carried in ("f" * 40, None):
        rc, lines, calls = go(dict(PLANT, reviews=[dict(owner_review("f" * 40, NOW), id=RID)], carried=carried,
                                   mandate=mandate(NOW), pr_body=JUST), mandate=CB)
        check("raise_hold: a raise approved at another commit lands when the approval carries, nothing re-posted"
              if carried else "raise_hold: and stops as not this head when it does not carry",
              rc == 0 and merged(calls) and not approved(calls) if carried
              else rc == 1 and "not this head" in lines[-1] and not merged(calls))
    rc, lines, calls = go(dict(PLANT, reviews=[], mandate=mandate(NOW), pr_body=JUST), mandate=CB)
    check("a planted raise with no owner review stops, and the Stop carries the gate's why",
          rc == 1 and not merged(calls) and "a raise is the owner's" in lines[-1]
          and "no decisive review by" in lines[-1])
    rc, lines, calls = go(dict(PLANT, reviews=[dict(owner_review(H0, NOW - datetime.timedelta(minutes=30)), id=RID)],
                               mandate=mandate(NOW, until_min=-10), pr_body=JUST), mandate=CB)
    check("a planted raise approved while its mandate was in force, the mandate expired before the "
          "merge, stops: the mandate is judged AT THE MERGE, not at the review",
          rc == 1 and not merged(calls) and "expired" in lines[-1])
    rc, lines, calls = go(dict(PLANT, budgets=None, reviews=[dict(owner_review(H0, NOW), id=RID)],
                               mandate=mandate(NOW), pr_body=JUST), mandate=CB)
    check("fail closed: a budget path the diff names that neither tree holds is a Stop, never "
          "a no-raise", rc == 1 and not merged(calls) and not approved(calls)
          and "budget read failed" in lines[-1])
    rc, lines, calls = go(dict(PLANT, ls_fail=True, reviews=[dict(owner_review(H0, NOW), id=RID)],
                               mandate=mandate(NOW), pr_body=JUST), mandate=CB)
    check("fail closed: a tree that cannot be listed is a Stop", rc == 1 and not merged(calls)
          and not approved(calls) and "budget read failed" in lines[-1])
    rc, lines, calls = go(dict(PLANT, show_fail=True, reviews=[dict(owner_review(H0, NOW), id=RID)],
                               mandate=mandate(NOW), pr_body=JUST), mandate=CB)
    check("fail closed: a budget blob the tree lists but git cannot read is a Stop even under the "
          "owner's approval -- never its error text read as an unparsable file the approval then holds",
          rc == 1 and not merged(calls) and not approved(calls) and "budget read failed" in lines[-1])
    rc, lines, calls = go({"approve": (1, "REFUSE: the verdict cites no qualifying evidence: x")}, mandate="m")
    check("a missing-evidence refusal is not overridden by a mandate", rc == 1 and "app_approve.sh refused: REFUSE: the verdict cites" in lines[-1] and not approved(calls))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1], "remerge": "MERGE CONFLICT 7"})
    check("a recarry conflict stops it, named as one", rc == 1 and "without a resolution" in lines[-1] and not merged(calls))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1], "remerge": "REMERGE FAILED 7 at fetch (rc=128)"})
    check("carry f7d2bf7c: a remerge that failed before any conflict stops as a git failure -- never a "
          "conflict, never read as a push that landed",
          rc == 1 and "REMERGE FAILED 7 at fetch" in lines[-1] and "without a resolution" not in lines[-1]
          and not merged(calls))
    cmd = "bash tools/pr/prepr.sh --self-test"
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1], "remerge":
                           f"app_push: REFUSE: --recarry: the merged tree failed {cmd} (rc=1), so NOTHING was "
                           "minted, pushed or posted\nREMERGE FAILED 7 at push"})
    check("#4553: a refused merged-tree grade stops as a red tree, naming the command and who fixes it, "
          "never as git's to answer",
          rc == 1 and f"merged tree is red at `{cmd}`" in lines[-1] and "fixer" in lines[-1]
          and "main's red is fixed first" in lines[-1] and "once git answers" not in lines[-1] and not merged(calls))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1], "remerge":
                           "app_push: REFUSE: the App's push was refused\nREMERGE FAILED 7 at push"})
    check("#4553 null: an ordinary push failure keeps the git wording",
          rc == 1 and lines[-1].endswith("REMERGE FAILED 7 at push; run the train again once git answers"))
    rc, lines, calls = go({"contains": [False], "heads": [H0], "remerge": "REFUSE: body"})
    check("a recarry that pushed nothing and left the head where it was stops it (the refusal is real)",
          rc == 1 and "pushed nothing" in lines[-1] and not merged(calls))
    # R9-RC-RECARRY-READBACK: app_push now settles a race inside its own budget,
    # so a non-PUSHED output with the head MOVED means the push landed anyway
    # (a lag that outran app_push's budget). The train re-reads the head once and
    # carries on instead of stopping -- the #2071 race that killed the pass.
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1], "remerge": "REFUSE: body"})
    check("a recarry refusal whose head nonetheless moved is treated as landed, not a stop",
          rc == 0 and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H1 for c in calls)
          and any("the push landed, not a stop" in ln for ln in lines))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]})
    check("a head behind main is recarried, then merged at the new head",
          rc == 0 and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H1 for c in calls))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]})
    start_i = next((i for i, ln in enumerate(lines) if ln == "#7 recarry START (branch fix/x)"), None)
    done_i = next((i for i, ln in enumerate(lines) if "recarry: main merged" in ln), None)
    check("the recarry announces itself BEFORE remerge_main.sh runs, naming the branch "
          "(5-15 min of prepr silence is visible mid-flight)",
          rc == 0 and start_i is not None and done_i is not None and start_i < done_i)
    for way in ("SKIPPED: HEAD is the clean merge", "RUNS: HEAD has 3 parent(s)"):
        rc, lines, calls = go({"contains": [False], "heads": [H0, H1],
                               "remerge": f"app_push: RECARRY: prepr {way}\napp_push: PUSHED"})
        check(f"the recarry logs app_push's path line (prepr {way.split(':')[0]})",
              rc == 0 and any(ln.endswith(f"app_push: RECARRY: prepr {way}") for ln in lines))
    # R9-RC-AUTOFIX-GOVERNANCE: a GITHUB_TOKEN push (author github-actions[bot])
    # gets pull_request runs held action_required, so the required contexts
    # only they write are ABSENT at such a head until one is approved, and the
    # merge is refused with nothing saying why (the measurement is bot_tip's
    # comment).
    BOT = "ci: pin killed mutants"
    rc, lines, calls = go({"bot_tips": {H0: BOT}})
    check("a head whose tip is a GITHUB_TOKEN bot push is refused before CI is even read -- "
          "waiting cannot repair it; the required follow-up is an App push",
          rc == 1 and "ci:" in lines[-1] and "GITHUB_TOKEN" in lines[-1] and BOT in lines[-1]
          and "App push" in lines[-1]
          and not merged(calls) and not approved(calls)
          and not any("check-runs" in " ".join(c) for c in calls))
    check("the bot-head stop is classified BOT-HEAD in the line itself (the remedy text was already exact)",
          "[BOT-HEAD]" in lines[-1])
    rc, lines, calls = go({"bot_tips": {H0: BOT}, "contains": [False], "heads": [H0, H1]})
    check("a bot head behind main is not refused: the recarry's App push IS the follow-up, "
          "and the train goes on at the new head (null control for the refusal above)",
          rc == 0 and merged(calls) and any("recarry" in ln for ln in lines)
          and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H1 for c in calls))
    for what, runs, merges in (("approved (completed/success)", (0, _jl([{"status": "completed", "conclusion": "success"}])), True),
                               ("still held action_required", (0, _jl([{"status": "completed", "conclusion": "action_required"}])), False),
                               ("held, status form", (0, _jl([{"status": "action_required", "conclusion": None}])), False),
                               ("absent (no pull_request run)", (0, ""), False),
                               ("unreadable listing", (1, "gh: HTTP 502"), False)):
        rc, lines, calls = go({"bot_tips": {H0: BOT}, "bot_runs": runs})
        check(f"carry 3: a bot head whose pull_request runs are {what} is "
              + ("merged" if merges else "refused with the BOT-HEAD line"),
              (rc == 0 and merged(calls)) if merges else (rc == 1 and "[BOT-HEAD]" in lines[-1] and not merged(calls)))
    # The route the stubs cannot see: the real remerge_main.sh pushes with --recarry.
    rm = (ROOT / TOOLS["remerge_main"][0]).read_text()
    check("remerge_main.sh pushes the recarry with app_push.sh --recarry and passes its RECARRY line on",
          re.search(r'bash "\$_push" --recarry ', rm) is not None and "RECARRY|" in rm)
    check("remerge_main.sh refuses --head-repo before it fetches or pushes, and holds no update-branch call",
          '"${1:-}" = --head-repo' in rm and "exit 1" in rm and "/update-branch" not in rm and "expected_head_sha" not in rm)

    # DECISION 0017, PART 2: a head that is a fork's. tools/pr/outside.py is part
    # 1's and owns every fact. The train makes two calls of it: `pull_facts(repo,
    # pr, pull)`, here always the REAL module's, and `check(repo, pr, ref)`, which
    # OutsideStub answers from `answers` ((ok, why) per call) so what is pinned is
    # the train's side: which calls it makes, when, and what each answer stops.
    # The real `check` is driven below ("the real outside.py"). FORK names are
    # GitHub's, of the contributor's choosing.
    REAL_OUTSIDE = _outside_gate.__wrapped__()

    class OutsideStub:
        def __init__(self, *answers) -> None:
            self.answers = list(answers) or [(True, "class F only")]
            self.asked: list = []
            self.crossed = 0
            self.at = [H0]  # the heads an admission names, one per call, the last repeated

        def pull_facts(self, repo, pr, pull):
            self.crossed += 1
            if pull["head"].get("boom"):
                raise RuntimeError("no head repository")
            return REAL_OUTSIDE.pull_facts(repo, pr, pull)

        def cross_repository(self, facts, repo):
            return REAL_OUTSIDE.cross_repository(facts, repo)

        def check(self, repo, pr, ref, **kw):
            self.asked.append((repo, pr, ref))
            out = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
            if isinstance(out, Exception):
                raise out
            ok, why = out
            at = self.at.pop(0) if len(self.at) > 1 else self.at[0]
            return (0, [str(why), f"OUTSIDE: #{pr} by contributor (id 1) at {at}: 1 class-F and 0 class-O path(s), "
                        "none refused"]) if ok is True else (1, ["REFUSE: " + str(why)])

    def pull_of(full: str, ref: str, **head) -> "tuple[int, str]":
        return 0, json.dumps({"number": 7, "head": dict({"ref": ref, "repo": {"full_name": full}}, **head),
                              "base": {"ref": "main", "repo": {"full_name": "o/r"}}})
    FORK, FREF = "contributor/r", "fix/issue-12_a.b"
    THEIRS, OURS = pull_of(FORK, FREF), pull_of("o/r", "fix/x")
    OWNED = (1, "app_approve: REFUSE: #7 touches code-owned paths (tests/features.py); the owner's review")

    def seat(world: dict, fn, mandate: "str | None" = "4100000001", **opts):
        """<fn>(train) over fake(world) with the real `fork_head`: (its return, or the Stop it raised;
        calls; log lines)."""
        world.setdefault("heads", [H0])
        world.setdefault("contains", [])
        world.setdefault("gate", OutsideStub())
        run, calls = fake(world)
        lines: list[str] = []
        gate_was, reader_was = globals()["_outside_gate"], Train.fork_head
        globals()["_outside_gate"], Train.fork_head = (lambda: world["gate"]), real_fork_head
        try:
            with tempfile.TemporaryDirectory() as d:
                t = Train("o/r", Path(d), mandate, "the orchestrator", ("nightly-status",), 1, run=run,
                          sleep=lambda s: None, log=lines.append, critical=lambda it: False,
                          outside=lambda it: False, **opts)
                try:
                    got = fn(t)
                except Stop as stop:
                    got = stop
        finally:
            globals()["_outside_gate"], Train.fork_head = gate_was, reader_was
        return got, calls, lines

    def parked(got, *words: str) -> bool:
        return isinstance(got, Stop) and got.cls == OUTSIDE and all(w in got.why for w in words)
    FILES = ["custom_components/x.py"]
    step6 = lambda t: t.approve(7, H0, dict(item), FILES)
    app_posts = lambda calls: [i for i, c in enumerate(calls)  # step 6's own call: never the --carry read
                               if c[:1] == ["bash"] and "app_approve.sh" in c[1] and "--carry" not in c]
    asked_app = lambda calls: bool(app_posts(calls))

    w = {"pull": THEIRS, "gate": OutsideStub()}
    rc, lines, calls = go(w)
    check("fork head: a cross-repository head passes outside.py's whole contract at the landing head, read from "
          "origin/main, before app_approve.sh is asked, and merges on the App's approval with no review of the train's",
          rc == 0 and merged(calls) and not approved(calls) and asked_app(calls)
          and set(w["gate"].asked) == {("o/r", 7, "origin/main")}
          and any("outside contract holds" in ln and f"{FORK}:{FREF}" in ln for ln in lines)
          and calls.index(["git", "fetch", "-q", "origin", "main"]) < app_posts(calls)[0])
    w = {"pull": OURS, "gate": OutsideStub()}
    rc, lines, calls = go(w)
    check("fork head null control: a head of ours, read by the same reader, is asked of outside.py and never "
          "put to the outside contract",
          rc == 0 and merged(calls) and w["gate"].crossed >= 1 and w["gate"].asked == []
          and not any("outside contract" in ln for ln in lines))
    w = {"pull": THEIRS, "gate": OutsideStub((False, "tools/x.py is class R"))}
    rc, lines, calls = go(w)
    check("fork head: a contract outside.py refuses parks the entry [OUTSIDE] with outside.py's own reason and the "
          "fork's name, before app_approve.sh is asked, nothing merged",
          rc == 1 and not merged(calls) and not approved(calls) and not asked_app(calls)
          and "[OUTSIDE]" in lines[-1] and "tools/x.py is class R" in lines[-1] and f"{FORK}:{FREF}" in lines[-1])
    for name, pull in (("unreadable", (1, "gh: HTTP 502")), ("no JSON", (0, "<html>")), ("no head", (0, "{}")),
                       ("refused by outside.py", pull_of(FORK, FREF, boom=True)),
                       ("cross-repository with its fork deleted", (0, json.dumps({"number": 7, "head": {"ref": FREF, "repo": None}}))),
                       ("read for another pull request", (0, json.dumps({"number": 8, "head": {"ref": FREF, "repo": {"full_name": FORK}}})))):
        w = {"pull": pull, "gate": OutsideStub()}
        got, calls, _ = seat(w, step6)
        said = {"u": "could not be read from the pulls API", "n": "could not be read from the pulls API",
                "r": "could not say whether", "c": "names no head repository and branch"}[name[0]]
        said = "is not #7" if name.startswith("read for") else said
        check(f"fork head: a pulls object {name} is a Stop saying so -- an unread head is never taken for ours -- "
              "and nothing is approved", isinstance(got, Stop) and got.step == "outside" and said in got.why
              and not asked_app(calls) and not approved(calls))
    # Carry 8 (r11-outside-contributor-cycle-p3): the checkout's outside.py is compared with
    # origin/main's blob BEFORE `fork_head` executes it. The decisive case is a head of ours: a
    # copy that answers "ours" never reaches `outside_contract`'s comparison, so a reader that
    # ran it first let any checkout's copy say whose head it is.
    for name, pull in (("of ours", OURS), ("a fork's", THEIRS)):
        w = {"pull": pull, "gate": OutsideStub(), "stale": OUTSIDE_PATH}
        got, calls, _ = seat(w, step6)
        check(f"fork head: a checkout whose {OUTSIDE_PATH} is not origin/main's blob stops before that copy is "
              f"executed, on a head {name} too, and nothing is approved",
              parked(got, OUTSIDE_PATH, "not origin/main's copy") and w["gate"].crossed == 0
              and w["gate"].asked == [] and not asked_app(calls) and not approved(calls))
    w = {"pull": OURS, "gate": OutsideStub(), "stale": "tools/pr/app_approve.sh"}
    got, calls, _ = seat(w, lambda t: t.fork_head(7))
    check("fork head null control: a head of ours read from main's outside.py is ours, whatever another of the "
          "contract's copies says (only the executed file is compared before the read)",
          got is None and w["gate"].crossed == 1 and ["git", "fetch", "-q", "origin", "main"] in calls
          and calls.index(["git", "fetch", "-q", "origin", "main"]) < calls.index(["gh", "api", "repos/o/r/pulls/7"]))
    # Carry 9: a batch/ rehearsal merges the head into a branch of ours too, so a fork head is put to
    # the contract on that base as well -- which refuses it, the contract's base being main.
    land = lambda t: t.land(7, H0, dict(item), FILES, lambda: None)
    w = {"pull": THEIRS, "gate": OutsideStub((False, "the base is o/r:batch/x, not o/r:main"))}
    got, calls, _ = seat(w, land, base="batch/x")
    check("fork head on a batch/ base: the outside contract is asked before the pinned merge, and its refusal "
          "parks the entry [OUTSIDE] naming the fork, nothing merged",
          parked(got, "the base is o/r:batch/x", f"{FORK}:{FREF}") and w["gate"].asked == [("o/r", 7, "origin/main")]
          and not merged(calls) and not asked_app(calls))
    w = {"pull": OURS, "gate": OutsideStub((False, "never asked"))}
    got, calls, _ = seat(w, land, base="batch/x")
    check("null control: a head of ours on a batch/ base is never put to the outside contract and is merged",
          not isinstance(got, Stop) and w["gate"].asked == [] and merged(calls))
    # THE REAL tools/pr/outside.py (decision 0017, part 1): its own `pull_facts` and `check`, over this
    # tree's policy_lint.mjs, tests/closure.py and mandate gate; only its edges are answered here (the API,
    # git, and `git show` at the ref). A renamed entry point or a changed answer fails HERE, not on the train.
    def real_outside(author_id: int = 555001, paths=("custom_components/heatpump_optimizer/x.py",),
                     head: str = H0, repo: str = FORK):
        mod = _outside_gate.__wrapped__()
        pull = {"number": 7, "state": "open", "user": {"login": "contributor", "id": author_id, "type": "User"},
                "head": {"sha": head, "ref": FREF, "repo": {"full_name": repo, "owner": {"login": "contributor"}}},
                "base": {"ref": "main", "repo": {"full_name": "o/r"}}}
        files = {mod.ALLOWLIST: json.dumps({"contributors": [{"login": "contributor", "id": 555001}]}),
                 mod.CODEOWNERS: "/.github/ @tvofi\n"}

        def api(path, pages=False):
            if path.split("?")[0] == "repos/o/r/pulls/7":
                return pull
            if pages:
                return []
            raise mod.Refuse("unexpected read " + path)

        def git(*a):
            verb = a[2] if a[0] == "-c" else a[0]
            return {"fetch": "", "rev-parse": head + "\n", "merge-base": "b" * 40 + "\n",
                    "diff": "".join(p + "\n" for p in paths)}[verb]
        mod.api, mod.git, mod.show = api, git, lambda ref, path: files.get(path)
        real_check, mod.asked = mod.check, []
        mod.check = lambda *a, **k: (mod.asked.append(a), real_check(*a, **k))[1]
        return {"pull": (0, json.dumps(pull)), "gate": mod}
    w = real_outside()
    rc, lines, calls = go(w)
    check("the real outside.py: a fork head of an allowlisted author changing class-F paths only is ADMITTED by its "
          "own `check` at the landing head, and the train merges it on the App's approval",
          rc == 0 and merged(calls) and not approved(calls) and w["gate"].asked == [("o/r", 7, "origin/main")]
          and any("outside contract holds" in ln and f"{FORK}:{FREF}" in ln for ln in lines))
    w = real_outside(repo="o/r")
    rc, lines, calls = go(w)
    check("the real outside.py null control: a head of ours is read by its `pull_facts` as ours, merged, and never "
          "put to `check`", rc == 0 and merged(calls) and w["gate"].asked == []
          and not any("outside contract" in ln for ln in lines))
    for name, kw, said in (("a class-R path", {"paths": ("tools/x.py",)}, "class R: tools/x.py"),
                           ("an author on no allowlist entry (rc 3)", {"author_id": 9}, "NOT OUTSIDE: #7's author"),
                           ("an admission of another head", {"head": H1}, f"admitted a head other than {H0[:12]}")):
        w = real_outside(**kw)
        rc, lines, calls = go(w)
        check(f"the real outside.py: {name} parks the fork head [OUTSIDE] with the contract's own words, nothing "
              "merged or approved", rc == 1 and not merged(calls) and not approved(calls) and "[OUTSIDE]" in lines[-1]
              and said in lines[-1] and len(w["gate"].asked) == 1)
    for rc_said in (1, 3):
        w = {"pull": THEIRS, "gate": OutsideStub()}
        w["gate"].check = lambda *a, rc_said=rc_said, **k: (rc_said, [f"OUTSIDE: #7 by contributor (id 1) at {H0}: 1 class-F"])
        got, calls, _ = seat(w, step6)
        check(f"fork head: `check` exiting {rc_said} parks [OUTSIDE] even beside an admission-shaped line -- only rc 0 admits",
              parked(got, "the outside contract refuses") and not asked_app(calls))
    for shape, said in (("a refusal's own words", f"REFUSE: #7 at {H0}: class R: tools/x.py"),
                        ("the admission's words mid-line", f"note: OUTSIDE: #7 by contributor (id 1) at {H0}: 1 class-F")):
        w = {"pull": THEIRS, "gate": OutsideStub()}
        w["gate"].check = lambda *a, said=said, **k: (0, [said])
        got, calls, _ = seat(w, step6)
        check(f"fork head: `check` exiting 0 beside {shape} naming the head parks [OUTSIDE] -- the admission is the line "
              "that starts with outside.py's `OUTSIDE: `, not any line naming the head",
              parked(got, "the outside contract refuses", "admitted a head other than") and not asked_app(calls))
    w = {"pull": THEIRS, "gate": OutsideStub()}
    w["gate"].check = lambda *a, **k: (0, [f"OUTSIDE: #7 by contributor (id 1) at {H0}: 1 class-F"])
    got, calls, _ = seat(w, step6)
    check("... null control: the same rc 0 beside the line starting `OUTSIDE: ` at the head is admitted",
          not isinstance(got, Stop))
    # Carry 23: class O holds paths under tests/ no CODEOWNERS line owns, where app_approve.sh
    # answers "app". The contract is read again at every step 6, the shortcuts included.
    w = {"pull": THEIRS, "gate": OutsideStub((True, "class O: the mandate is in force"),
                                               (False, "class O: mandate 4100000001 was revoked"))}
    held: list = []

    def twice(t):
        first = t.approve(7, H0, dict(item), ["tests/features.py"])
        held.append(dict(t.contracted))
        try:
            t.approve(7, H0, dict(item), ["tests/features.py"])
        except Stop as stop:
            held.append(dict(t.contracted))
            return first, stop
    got, calls, _ = seat(w, twice)
    check("fork head (carry 23): an unowned class-O path, approved 'app' at adoption's head, PARKS at the next "
          "step 6 once the mandate is revoked -- the contract is read before the already-approved shortcut",
          got is not None and got[0] == "app" and parked(got[1], "mandate 4100000001 was revoked", "owner's review")
          and len(w["gate"].asked) == 2 and len(app_posts(calls)) == 1)
    check("... the head the contract held at is recorded, and the record is dropped the moment it is read again: "
          "a refusal leaves no head for `_approve` to trust", held == [{7: H0}, {}])
    check("... and the pull request is read from the pulls API once for both, a head repository being fixed",
          sum(c == ["gh", "api", "repos/o/r/pulls/7"] for c in calls) == 1 and w["gate"].crossed == 1)
    for answer, want in (((True, "class F only"), "app"), ((False, "class R"), None)):
        w = {"pull": THEIRS, "gate": OutsideStub(answer)}
        got, calls, _ = seat(w, lambda t: t._approve(7, H0, dict(item), FILES))
        check("fork head: `_approve` reached without step 6's own read still runs the contract at this head first: "
              + ("it holds, the App approves" if want else "it refuses, and app_approve.sh is never asked"),
              len(w["gate"].asked) == 1 and (got == want if want else parked(got, "class R") and not asked_app(calls)))
    w = {"pull": OURS}
    got, calls, _ = seat(w, lambda t: (t.approve(7, H0, dict(item), FILES), t.approve(7, H0, dict(item), FILES)))
    check("... null control: on a head of ours the second step 6 is the shortcut, and nothing is read for it",
          got == ("app", "already, at this head, by this train"))
    w = {"pull": THEIRS, "gate": OutsideStub(RuntimeError("the reviews could not be read"))}
    got, calls, _ = seat(w, step6)
    check("fork head: a contract that cannot be read parks, fail closed, nothing approved",
          parked(got, "the reviews could not be read") and not asked_app(calls))
    for name, world in (("a checkout whose outside.py is not origin/main's blob", {"stale": OUTSIDE_PATH}),
                        ("a checkout whose allowlist is not origin/main's blob", {"stale": OUTSIDE_MAIN_COPIES[2]}),
                        ("an origin/main that cannot be fetched", {"main_fetch": (128, "g" * 40 + "fatal: 502 " + "x" * 149)})):
        w = dict(world, pull=THEIRS, gate=OutsideStub())
        got, calls, _ = seat(w, step6)
        check(f"fork head (carry 23): {name} stops before the contract is asked of anything -- main's copy or none",
              isinstance(got, Stop) and got.step == "outside" and w["gate"].asked == [] and not asked_app(calls)
              and ("main_fetch" not in world or got.why.endswith(": fatal: 502 " + "x" * 149)))
    check("fork head (carry 23): the files the contract must hold as origin/main's own are outside.py, the mandate "
          "gate, the allowlist, CODEOWNERS, app_approve.sh, policy_lint.mjs and tests/closure.py, by path",
          OUTSIDE_MAIN_COPIES == ("tools/pr/outside.py", "tools/policy/budget_raise_gate.py",
                                  "dev/governance/config/outside_contributors.json", ".github/CODEOWNERS",
                                  "tools/pr/app_approve.sh", "tools/policy/policy_lint.mjs", "tests/closure.py"))
    # ... read off the real module: every file it opens under its own root, and the two it reads at the ref.
    src = (ROOT / OUTSIDE_PATH).read_text().split("\ndef self_test")[0]  # what the contract runs, not its self-test
    opened = set(re.findall(r'(?:root|ROOT) / "([^"]+)"', src)) | {REAL_OUTSIDE.ALLOWLIST, REAL_OUTSIDE.CODEOWNERS}
    check("... and that list is exactly what the real outside.py opens under its root or reads at the ref",
          len(opened) >= 6 and opened == set(OUTSIDE_MAIN_COPIES) - {OUTSIDE_PATH})
    # The loader itself, which every case above stubs: by path, fail closed when the file is absent.
    path_was = globals()["OUTSIDE_PATH"]
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "outside.py").write_text("def cross_repository(pull, repo):\n    return 'from the file'\n")
        globals()["OUTSIDE_PATH"] = str(Path(d) / "outside.py")
        try:
            loaded = _outside_gate.__wrapped__()
            globals()["OUTSIDE_PATH"] = str(Path(d) / "absent.py")
            try:
                absent = _outside_gate.__wrapped__()
            except Stop as stop:
                absent = stop
        finally:
            globals()["OUTSIDE_PATH"] = path_was
    check("the outside.py loader executes the file at its path and hands the module back",
          getattr(loaded, "cross_repository", lambda *a: None)(None, "") == "from the file")
    check("... and with no file there it is a Stop, never a module: an unread head is never taken for ours",
          isinstance(absent, Stop) and absent.step == "outside" and "is not in this checkout" in absent.why)
    # (E): a code-owned cross-repository head takes ONE path, and no writer of the train's posts there.
    w = {"pull": THEIRS, "approve": OWNED, "gate": OutsideStub((True, "class O: the owner's review at the head"))}
    got, calls, lines = seat(w, lambda t: t.approve(7, H0, dict(item), ["tests/features.py", "tests/structure_budgets.json"]))
    check("fork head: code-owned with class O standing returns 'owner' -- no post, no budget read (never raise_hold), "
          "no carry", got == "owner" and not approved(calls)
          and not any(c[:2] in (["git", "ls-tree"], ["git", "merge-base"]) for c in calls))
    w = {"pull": THEIRS, "approve": OWNED, "gate": OutsideStub((False, "class O: no approval at the head"))}
    got, calls, _ = seat(w, step6)
    check("fork head: code-owned with class O failing parks naming the owner's review, nothing posted",
          parked(got, "class O: no approval at the head", "owner's review") and not approved(calls))
    w = {"pull": OURS, "approve": OWNED}
    got, calls, _ = seat(w, step6)
    check("... null control: the same code-owned refusal on a head of ours still posts the mandate approval",
          got == "mandate" and approved(calls))
    posts = (("_post_agent_approval as _approve calls it",
              lambda t: t._post_agent_approval(7, H0, dict(item), "code-owned", ["tests/features.py"], t.mandate, "approve")),
             ("_post_agent_approval as policy_approve calls it",
              lambda t: t._post_agent_approval(7, H0, dict(item), "policy", ["CLAUDE.md"], "mandate comment 4100000001", "policy")),
             ("_post_carry", lambda t: t._post_carry(7, H0, "the prior owner review's body at " + H0 + "\n")))
    for name, post in posts:
        got, calls, _ = seat({"pull": THEIRS}, post)
        check(f"fork head: {name} Stops [OUTSIDE] on a cross-repository head with no --approve call",
              parked(got, "never posted on a cross-repository head", FORK) and not approved(calls))
        got, calls, _ = seat({"pull": OURS}, post)
        check(f"... null control: {name} on a head of ours still posts",
              not isinstance(got, Stop) and sum(c[:3] == ["gh", "pr", "review"] and "--approve" in c for c in calls) == 1)
    due = lambda t: t.policy_approval_due(7, H0, ["CLAUDE.md"])
    got, calls, _ = seat({"pull": THEIRS}, due)
    check("fork head: step 5 is never due on a cross-repository head (policy paths are class R), and says so",
          got[0] is None and got[1] == ["CLAUDE.md"] and "cross-repository" in got[2] and not approved(calls))
    got, calls, _ = seat({"pull": OURS}, due)
    check("... null control: on a head of ours the same read goes on to the mandate", "cross-repository" not in got[2])
    carried_item = dict(item, carried_from=H1, carried_chain=[H1])
    got, calls, _ = seat({"pull": THEIRS}, lambda t: (t._carry_owner_approval(7, H0, carried_item, FILES),
                                                      carried_item.get("carry_refused")), approval_carry=True)
    check("fork head: --approval-carry carries nothing on a cross-repository head, its reason left for the park line",
          got[0] is None and "cross-repository" in got[1] and not approved(calls))
    # The main merge: a fork head is never recarried (tvofi, 2026-11-22), a head of ours is.
    def untouched(calls):
        return not any(("remerge_main.sh" in " ".join(c) or "update-branch" in " ".join(c) or "--head-repo" in c
                        or c[:2] == ["git", "push"] or c[:3] == ["git", "worktree", "add"]
                        or (c[:2] == ["git", "fetch"] and any("refs/pull" in x for x in c))) for c in calls)
    w = {"pull": THEIRS, "gate": OutsideStub(), "contains": [False], "heads": [H0, H1]}
    rc, lines, calls = go(w)
    check("fork head recarry: a fork head that does not contain main parks [OUTSIDE] naming the fork and saying the "
          "contributor brings the branch up to date; no pull-ref fetch, worktree, remerge_main.sh, update-branch or push; "
          "nothing merged or approved",
          rc == 1 and "[OUTSIDE]" in lines[-1] and FORK in lines[-1] and "contributor brings the branch up to date" in lines[-1]
          and untouched(calls) and not merged(calls) and not approved(calls))
    for out in ("MERGE CONFLICT 7", f"REMERGE FAILED 7 at push (fork {FORK}:{FREF})"):
        rc, lines, calls = go({"pull": THEIRS, "gate": OutsideStub(), "contains": [False], "remerge": out})
        check(f"fork head recarry: whatever remerge_main.sh would answer (`{out.split(' (')[0]}`), it is never run",
              rc == 1 and "[OUTSIDE]" in lines[-1] and untouched(calls))
    rc, lines, calls = go({"pull": OURS, "gate": OutsideStub(), "contains": [False], "heads": [H0, H1]})
    rm_argv = next((c for c in calls if "remerge_main.sh" in " ".join(c)), [])
    check("... null control: a head of ours is recarried from origin/<branch> on -B, with no --head-repo",
          rc == 0 and ["git", "worktree", "add", "-q", "-B", "fix/x", "/nonexistent-wt", "origin/fix/x"] in calls
          and "--head-repo" not in rm_argv and not any("refs/pull/7/head" in " ".join(c) for c in calls))
    rc, lines, calls = go({"pull": OURS, "gate": OutsideStub(), "contains": [False], "remerge": "MERGE CONFLICT 7"})
    check("... null control: a conflict on a head of ours is the fixer's, as before, and carries no [OUTSIDE]",
          rc == 1 and "[OUTSIDE]" not in lines[-1] and "that is a fixer's, and a re-review" in lines[-1])
    # Carries 16 and 26: check runs are keyed by commit, so a second pull request at the same head,
    # open or closed, leaves runs of the same names there. Which the platform cross-check counts:
    def rollup(*conclusions: str) -> dict:
        nodes = [{"__typename": "CheckRun", "name": GATE, "status": "COMPLETED", "conclusion": c, "isRequired": True}
                 for c in conclusions]
        return {"data": {"repository": {"pullRequest": {"commits": {"nodes": [{"commit": {
            "oid": H0, "statusCheckRollup": {"contexts": {"pageInfo": {"hasNextPage": False}, "nodes": nodes}}}}]}}}}}
    check("two pull requests at one head (carries 16, 26): platform_gate counts EVERY required gate run GitHub lists "
          "at the head, so a green run another pull request left there cannot hide this one's red",
          platform_gate(rollup("FAILURE", "SUCCESS"), H0)[0] == "red" and platform_gate(rollup("SUCCESS", "FAILURE"), H0)[0] == "red")
    check("... null control: two passing runs of the name read green", platform_gate(rollup("SUCCESS", "SUCCESS"), H0)[0] == "green")
    # End-to-end absorbed-branch recarry against a REAL fixture repo (#1943):
    # the train's `git worktree add` runs for real, the remerge stub performs
    # remerge_main.sh's actual merge on that worktree, and then applies
    # app_push.sh's committed-tip gate verbatim (HEAD == refs/heads/<branch>)
    # -- the gate that stopped #1893, #1894 and #1896 on a DETACHED recarry
    # worktree, where the auto-merge sha is nobody's committed tip.
    with tempfile.TemporaryDirectory() as gd:
        g = Path(gd) / "repo"
        g.mkdir()
        def rg(*argv: str, cwd: Path | None = None) -> tuple[int, str]:
            r = subprocess.run(["git", *argv], cwd=cwd or g, capture_output=True, text=True,
                               env=throwaway_git_env())
            return r.returncode, (r.stdout + r.stderr).strip()
        throwaway_git_init(g, "-q", "-b", "main")
        rg("config", "user.email", "fixture@example.test")
        rg("config", "user.name", "fixture")
        (g / "one.txt").write_text("one\n")
        rg("add", ".")
        rg("commit", "-qm", "one")
        c1 = rg("rev-parse", "HEAD")[1]
        rg("branch", "fix/x", c1)
        (g / "two.txt").write_text("two\n")
        rg("add", ".")
        rg("commit", "-qm", "two")
        rg("update-ref", "refs/remotes/origin/fix/x", c1)
        rg("update-ref", "refs/remotes/origin/main", rg("rev-parse", "HEAD")[1])
        wt = Path(gd) / "wt"

        def gate() -> tuple[bool, str]:
            if not wt.exists():
                return False, "no worktree"
            head = rg("rev-parse", "HEAD", cwd=wt)[1]
            code, tip = rg("rev-parse", "--verify", "refs/heads/fix/x", cwd=wt)
            return (code == 0 and head == tip), head if code == 0 else f"no local branch ({tip})"

        def real_remerge() -> str:
            rg("reset", "-q", "--hard", "origin/fix/x", cwd=wt)
            if rg("merge", "--no-edit", "-q", "origin/main", cwd=wt)[0]:
                return "MERGE CONFLICT"
            good, head = gate()
            return "app_push: PUSHED" if good else \
                f"app_push: REFUSE: worktree HEAD ({head}) is not the committed tip of 'fix/x'"

        def wrap(base_run):
            def run(argv, cwd=ROOT, stdin=None):
                if argv[:2] == ["git", "worktree"]:
                    r = subprocess.run(argv, cwd=g, capture_output=True, text=True)
                    return r.returncode, r.stdout + r.stderr
                if "remerge_main.sh" in " ".join(argv):
                    return 0, real_remerge()
                return base_run(argv, cwd=cwd, stdin=stdin)
            return run

        it = dict(item, worktree=str(wt))
        rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, q=[it], wrap=wrap)
        on_branch = wt.exists() and rg("symbolic-ref", "-q", "HEAD", cwd=wt)[0] == 0
        gate_ok, why = gate()
        check("an absorbed-branch recarry lands in a real fixture repo: the worktree is the branch, the tip gate passes, the merge runs",
              rc == 0 and merged(calls) and on_branch and gate_ok)
    rc, lines, calls = go({"preflight": "  REFUSE   'Closes #12' closes #12"})
    check("a title preflight refusal stops it before the merge", rc == 1 and "preflight:" in lines[-1] and not merged(calls))
    rc, lines, calls = go({"preflight": "  REFUSE   'Closes #12' closes #12\n  clean    no refusal"})
    check("a REFUSE line stops it even beside a clean line", rc == 1 and "preflight:" in lines[-1] and not merged(calls))
    rc, lines, calls = go({"merge": ["OPEN None", "OPEN None", "MERGED " + "e" * 40]})
    check("the merge is retried until GitHub reports MERGED", rc == 0 and sum(c[:3] == ["gh", "pr", "merge"] for c in calls) == 3)
    rc, lines, calls = go({"merge": ["OPEN None"] * 3})
    check("a merge GitHub never takes stops it", rc == 1 and "merge:" in lines[-1])
    pm = lambda c: [a for a in c if any("postmerge.py" in x for x in a)]
    check("after a merge the train runs postmerge.py once, for the merged pull request and its state dir",
          rc == 1 and not pm(calls) and (lambda r: r[0] == 0 and len(pm(r[2])) == 1
                                         and pm(r[2])[0][3:5] == ["7", "--repo"])(go({})))
    _DETACHED.clear()
    rc, lines, calls = go({})
    q = os.environ.get("HPO_STATE_DIR") or str(Path.home() / ".local/state/hpo")
    check("1 defer: the merge spools its bookkeeping under Q ($HPO_STATE_DIR, never the train's state dir), "
          "logs SPOOLED and starts the drain detached -- no postmerge step runs on the merge path",
          rc == 0 and [a[3:] for a in pm(calls)] == [["7", "--repo", "o/r", "--queue-state", q, "--defer"]]
          and "#7 postmerge SPOOLED" in lines
          and _DETACHED == [([sys.executable, "-I", tool("postmerge"), "drain", "--queue-state", q],
                             str(Path(q) / "postmerge.drain.log"))])

    pm_seen: list = []  # the wrapper answers postmerge itself, so the fake's call list never holds it

    def owed_pm(base_run):
        def run(argv, cwd=ROOT, stdin=None):
            if any("postmerge.py" in a for a in argv):
                pm_seen.append(list(argv))
                if "--defer" in argv:
                    return 2, "postmerge #7 NOT SPOOLED: [Errno 28] No space left on device"
                return 1, "OWED record: the #201 comment was refused\nset-stage owed R10-X " + "e" * 40
            return base_run(argv, cwd=cwd, stdin=stdin)
        return run
    _DETACHED.clear()
    rc, lines, calls = go({}, wrap=owed_pm)
    check("1 defer null control: a spool refusal runs postmerge synchronously; an owed post-merge step is logged "
          "and never undoes the merge: rc 0, the OWED line in the log, the merge made, no drain started",
          rc == 0 and merged(calls) and any(ln.startswith("#7 OWED record:") for ln in lines)
          and any(ln.startswith("#7 set-stage owed R10-X ") for ln in lines)
          and any(ln.startswith("#7 postmerge spool refused (rc=2") for ln in lines)
          and [a[-1] for a in pm_seen] == ["--defer", q] and not _DETACHED)
    # train-b5, #2290: eight silent refusals. Each is now logged in GitHub's
    # words, the stop names the last, and a base-moved refusal is recovered.
    REF = (1, "X Pull request tvofi/r#7 is not mergeable: the merge commit cannot be cleanly created.")
    rc, lines, calls = go({"merge": ["OPEN None"] * 3, "merge_outs": [REF] * 3})
    check("every refused merge attempt is logged with GitHub's own words, and the stop names the last",
          rc == 1 and sum(ln.startswith("#7 merge attempt ") and "cannot be cleanly created" in ln
                          for ln in lines) == 3
          and "the last refusal: X Pull request" in lines[-1])
    MOVED = (1, "GraphQL: Base branch was modified. Review and try the merge again. (mergePullRequest)")
    rc, lines, calls = go({"merge": ["OPEN None", "MERGED " + "e" * 40], "merge_outs": [MOVED],
                           "contains": [True, True, True, False, True], "heads": [H0, H0, H0, H1]},
                          main_moved_tries=1)
    check("a refusal saying the base moved is a MainMoved: recarried, CI again, merged at the new head",
          rc == 0 and remerges(calls) == 1 and [c[-1] for c in calls if c[:3] == ["gh", "pr", "merge"]] == [H0, H1]
          and any("[MAIN-MOVED] merge: GitHub refused the merge because the base moved" in ln for ln in lines))
    rc, lines, calls = go({"merge": ["OPEN None"] * 3 + ["MERGED " + "e" * 40], "merge_outs": [REF] * 3,
                           "contains": [True, True, True, True, True, False, False, True],
                           "heads": [H0, H0, H0, H1]}, main_moved_tries=1)
    check("every attempt refused while main moved past the head (the #2290 shape) is recarried, not stopped",
          rc == 0 and remerges(calls) == 1 and any(c[:3] == ["gh", "pr", "merge"] and c[-1] == H1 for c in calls)
          and any("[MAIN-MOVED] merge: not merged after 3 attempts" in ln and "moved past the head" in ln
                  for ln in lines))
    rc, lines, calls = go({"merge": ["OPEN None"] * 3, "merge_outs": [REF] * 3}, main_moved_tries=1)
    check("... while the same refusals on a head that still contains main stop as before (null control)",
          rc == 1 and remerges(calls) == 0 and "not merged after 3 attempts" in lines[-1])
    # The train releases the recarry worktrees it made (train-b5 left wt/2290
    # holding the branch, and the next pre-flight PARKed the entry on it).
    own = {k: v for k, v in item.items() if k != "worktree"}
    def listing(base_run):  # the recarry worktree is registered with git, as in life
        added: list = []

        def run(argv, cwd=ROOT, stdin=None):
            if argv[:3] == ["git", "worktree", "add"]:
                added.append(argv[-2])
            if argv[:3] == ["git", "worktree", "list"]:
                return 0, "".join(f"worktree {x}\n\n" for x in added)
            return base_run(argv, cwd=cwd, stdin=stdin)
        return run
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]}, q=[dict(own)], wrap=listing)
    removed = [c for c in calls if c[:3] == ["git", "worktree", "remove"]]
    check("a recarry worktree the train made under its state dir is removed at the run's end, never forced",
          rc == 0 and len(removed) == 1 and removed[0][3].endswith("/wt/7") and "--force" not in removed[0]
          and any(ln.startswith("released ") for ln in lines))
    def release(listed, wt, remove_rc=0):
        out, calls_ = [], []

        def rrun(argv, cwd=ROOT, stdin=None):
            calls_.append(argv)
            if argv[:3] == ["git", "worktree", "list"]:
                return 0, "".join(f"worktree {x}\nHEAD {'a' * 40}\n\n" for x in listed)
            return (remove_rc, "fatal: x is not a working tree") if argv[:3] == ["git", "worktree", "remove"] else (0, "")
        t = Train("o/r", Path("/nonexistent-state"), None, "the orchestrator", ("nightly-status",), 1,
                  run=rrun, sleep=lambda s: None, log=out.append)
        t.made_wts = [Path(wt)]
        t.release_worktrees()
        return out, [c for c in calls_ if c[:3] == ["git", "worktree", "remove"]]
    out, rm = release(["/nonexistent-main"], "/nonexistent-state/wt/7")
    check("a recarry worktree worktree_gc.sh already collected (unlisted, absent) is not removed again",
          rm == [] and any("already collected" in ln for ln in out) and not any("NOT released" in ln for ln in out))
    out, rm = release(["/nonexistent-state/wt/7"], "/nonexistent-state/wt/7")
    check("... while one still registered is removed (null control)", len(rm) == 1 and out == ["released /nonexistent-state/wt/7"])
    out, rm = release(["/nonexistent-state/wt/7"], "/nonexistent-state/wt/7", remove_rc=128)
    check("... and a failed remove of a registered one still logs NOT released (null control)",
          len(rm) == 1 and any("NOT released" in ln for ln in out))

    def skip_release(pr):  # P655: a skip releases that entry's recarry worktree, and only it
        out, calls_ = [], []
        st = Path("/nonexistent-state")

        def rrun(argv, cwd=ROOT, stdin=None):
            calls_.append(argv)
            if argv[:3] == ["git", "worktree", "list"]:
                return 0, "".join(f"worktree {st}/wt/{n}\nHEAD {'a' * 40}\n\n" for n in (7, 8))
            return 0, ""
        t = Train("o/r", st, None, "the orchestrator", ("nightly-status",), 1,
                  run=rrun, sleep=lambda s: None, log=out.append)
        t.made_wts = [st / "wt" / "7", st / "wt" / "8"]
        t.skip(pr, "recarry", f"#{pr} main does not merge without a resolution")
        return out, [c[3] for c in calls_ if c[:3] == ["git", "worktree", "remove"]], t.made_wts
    out, rm, left = skip_release(7)
    check("P655: a skip releases the skipped entry's recarry worktree at the skip, never forced, and keeps "
          "the other entry's", rm == ["/nonexistent-state/wt/7"] and left == [Path("/nonexistent-state/wt/8")]
          and "released /nonexistent-state/wt/7" in out)
    out, rm, left = skip_release(9)
    check("P655 null: a skip of an entry whose worktree the run did not make (its queue entry's own) "
          "removes nothing", rm == [] and len(left) == 2 and not any("released" in ln for ln in out))
    rc, lines, calls = go({"contains": [False], "heads": [H0, H1]})
    check("... and a queue entry's own worktree is never touched (null control)",
          rc == 0 and not any(c[:3] == ["git", "worktree", "remove"] for c in calls))
    rc, lines, calls = go({}, q=[dict(item), dict(item, pr=8)])
    check("the queue runs in order", rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7", "8"])
    rc, lines, calls = go({"runs": [{"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"}]},
                          q=[dict(item), dict(item, pr=8)])
    check("the first refusal stops the queue", rc == 1 and not any(c[:4] == ["gh", "pr", "view", "8"] for c in calls))
    owned7 = (1, "app_approve: REFUSE: #7 touches code-owned paths (tests/run.sh); the owner's GitHub review approves it, not the App")
    echo = (1, "app_approve: REFUSE: the newest allowlisted verdict on #7 is 'Fix review: blocked aaaa policy: "
               "#7 touches code-owned paths (tests/run.sh); and ## Approval is missing', not 'Fix review: merge " + H0 + "'")
    rc, lines, calls = go({"approve": echo}, mandate="m")
    check("a blocked verdict echoing the code-owned words is not mandate-approved (B1)",
          rc == 1 and "app_approve.sh refused" in lines[-1] and not approved(calls) and not merged(calls))
    quoted = (1, "app_approve: REFUSE: the newest allowlisted verdict on #7 is 'Fix review: blocked x approve: "
                 "app_approve: REFUSE: #7 touches code-owned paths (tests/run.sh); the owner', not z")
    rc, lines, calls = go({"approve": quoted}, mandate="m")
    check("a blocked verdict QUOTING app_approve's own code-owned line mid-line is not mandate-approved (anchor)",
          rc == 1 and "app_approve.sh refused" in lines[-1] and not approved(calls) and not merged(calls))
    rc, lines, calls = go({"approve": owned7, "base": (0, "not-a-sha\n")}, mandate="m")
    check("a merge base that exits 0 but is not a sha stops the train", rc == 1 and "files:" in lines[-1] and not approved(calls))
    rc, lines, calls = go({"approve": owned7}, mandate="m")
    check("the anchored code-owned refusal line still takes the mandate path (null control)", rc == 0 and approved(calls))
    rc, lines, calls = go({"approve": (1, owned7[1].replace("#7 ", "#8 "))}, mandate="m")
    check("another pull request's code-owned line does not take the mandate path for this one",
          rc == 1 and "app_approve.sh refused" in lines[-1] and not approved(calls))
    rc, lines, calls = go({"approve": owned7, "heads": [H0, H0, H1]}, mandate="m")
    check("a head that moves between the App's refusal and the mandate review stops it",
          rc == 1 and "head moved before the mandate approval" in lines[-1] and not approved(calls))
    rc, lines, calls = go({"approve": owned7, "renamed": ("AGENTS.md", "docs-agents.md")}, mandate="m")
    check("a rename that moves a policy file out of the corpus is refused as policy (B2)",
          rc == 1 and "policy:" in lines[-1] and "AGENTS.md" in lines[-1] and not approved(calls))
    rc, lines, calls = go({"approve": owned7, "diff_fail": (128, "fatal: bad object")}, mandate="m")
    check("a failing git diff stops the train (B3)", rc == 1 and "files:" in lines[-1] and not approved(calls))
    rc, lines, calls = go({"approve": owned7, "base": (1, "fatal: no merge base")}, mandate="m")
    check("a failing git merge-base stops the train (B3)", rc == 1 and "files:" in lines[-1] and not approved(calls))
    rc, lines, calls = go({}, min_runs=3)
    check("the required-only head wait does not apply --min-runs: the required set is complete "
          "below it, and a head still short of non-required lanes is not held (R9-ADMIT-REQ)",
          rc == 0 and merged(calls))
    for c in ("action_required", "stale"):
        rc, lines, calls = go({"runs": [{"name": "fast", "status": "completed", "conclusion": c, "started_at": "1"}]})
        check(f"{c} is not green", rc == 1 and lines[-1].endswith("red at the head: fast") and not merged(calls))
    rc, lines, calls = go({"runs": green + [{"name": "y", "status": "completed", "conclusion": c, "started_at": "1"}
                                            for c in ("skipped",)] + [{"name": "z", "status": "completed",
                                                                        "conclusion": "neutral", "started_at": "1"}]})
    check("skipped and neutral are green (null control)", rc == 0 and merged(calls))
    check("the CI read pages past the first 100 runs",
          any(any("check-runs" in x for x in c) and any(re.search(r"[?&]page=\d+", x) for x in c) for c in calls)
          and not any("--paginate" in c for c in calls))
    rc, lines, calls = go({"contains": [True, True, False]})
    check("main moving after approval and before the merge stops it", rc == 1 and "merge:" in lines[-1] and not merged(calls))
    rc, lines, calls = go({"preflight": "  ok       policy corpus -- current"})
    check("a preflight that never says clean stops it", rc == 1 and "preflight:" in lines[-1] and not merged(calls))
    rc, lines, calls = go({}, q=[dict(item, verdict="xyz")])
    check("a queue entry with a malformed verdict sha is refused", rc == 1 and "queue:" in lines[-1])
    # THE TREE THE STUB CANNOT SEE (#1990's RCA). Every check above runs against
    # a stub that answers on a basename, so a script path that no longer exists
    # passes all of them; these read the real tree.
    for name, cands in TOOLS.items():
        check(f"the train's {name} script is in the tree ({' or '.join(cands)})",
              any((ROOT / c).is_file() for c in cands))
    check("the train's mandate reader budget_raise_gate.py is in the tree ("
          + " or ".join(GATE_PATHS) + ")", any((ROOT / c).is_file() for c in GATE_PATHS))
    check(f"the delivery-row directory the train requires, {ROW_DIR}/, is in the tree",
          (ROOT / ROW_DIR).is_dir())
    bare = re.findall(r'self\.run\(\[\s*"bash",\s*"([^"]+)"', Path(__file__).read_text())
    check("every script the train runs resolves through TOOLS, none by a bare path"
          + (f" (bare: {', '.join(bare)})" if bare else ""), not bare)
    # THE RECORD-BEAT HOLD (issue #2302). A record pull request that auto-merges
    # mid-train moves main under it (#2291/#2295/#2299, 2026-10-15, stopped or
    # re-carried #2284/#2290); CI cannot see the train's local pidfile, so the
    # train publishes refs/heads/train-hold while it is live. These read the
    # call/log timeline: the commit and ref create must precede the first merge,
    # and the delete must close the train before its closing line.
    def hold_idx(world: dict, kind: str) -> list[int]:
        stop = {"create": "/git/refs --input -", "update": "/git/refs/heads/train-hold",
                "delete": "/git/refs/heads/train-hold", "commit": "/git/commits"}
        return [i for i, (k, v) in enumerate(world["timeline"])
                if k == "call" and "gh api" in v and stop[kind] in v
                and (kind == "delete") == ("--method DELETE" in v)]

    def tl_idx(world: dict, kind: str, text: str) -> list[int]:
        return [i for i, (k, v) in enumerate(world["timeline"]) if k == kind and v == text]

    w = {"hold_sha": "f" * 40}
    rc, lines, calls = go(w)
    creates, commits = hold_idx(w, "create"), hold_idx(w, "commit")
    deletes = hold_idx(w, "delete")
    merges = [i for i, (k, v) in enumerate(w["timeline"]) if k == "call" and v.startswith("gh pr merge")]
    done = tl_idx(w, "log", "TRAIN DONE")
    check("a real train holds the record beat before its first merge and releases it "
          "before the closing line (issue #2302)",
          bool(rc == 0 and commits and creates and deletes and merges and done)
          and commits[0] < creates[0] < merges[0] < deletes[0] < done[0]
          and "TRAIN HOLD refs/heads/train-hold" in " ".join(lines)
          and "TRAIN HOLD released" in lines)
    check("3b: TRAIN HOLD is logged at the hold's creation only: every later refresh is silent",
          len(commits) >= 2 and sum(ln.startswith("TRAIN HOLD refs/heads/train-hold ") for ln in lines) == 1)
    w = {"hold_sha": "f" * 40,
         "runs": [{"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"}]}
    rc, lines, calls = go(w)
    deletes = hold_idx(w, "delete")
    stopped = [i for i, (k, v) in enumerate(w["timeline"])
               if k == "log" and v.startswith("TRAIN STOPPED")]
    check("a train stopped mid-queue still releases the hold before its closing line "
          "(a stopped train must not block the record beat)",
          bool(rc == 1 and deletes and stopped) and deletes[-1] < stopped[-1])
    w = {"hold_sha": "f" * 40}
    rc, lines, calls = go(w, q=[dict(item), dict(item, pr=8)], base="batch/rehearsal")
    check("a batch/ rehearsal publishes no hold (null control: it merges nothing into main)",
          rc == 0 and not any(k == "call" and "/git/refs" in v for k, v in w["timeline"]))
    w = {"hold_sha": "f" * 40}
    rc, lines, calls = go(w, q=[dict(item), dict(item, pr=8)])
    creates, updates = hold_idx(w, "create"), hold_idx(w, "update")
    merges = [i for i, (k, v) in enumerate(w["timeline"]) if k == "call" and v.startswith("gh pr merge")]
    check("the hold is refreshed once per queue item, so one long item cannot age it stale",
          rc == 0 and len(creates) == 1 and len(updates) == 2 and len(merges) >= 2
          and merges[0] < updates[1] < merges[1] and max(creates + updates) < hold_idx(w, "delete")[0])
    w = {}  # the API refuses the hold commit: the train must still merge
    rc, lines, calls = go(w)
    check("an unreadable hold commit does not stop the train: logged, no ref, no delete",
          rc == 0 and merged(calls) and not any(k == "call" and "/git/refs" in v
                                                for k, v in w["timeline"])
          and any(ln.startswith("NOT held:") for ln in lines))
    # A WAIT IS THE LONGEST SILENCE (review F1). One CI wait runs to 24 polls
    # of HEARTBEAT_SECONDS, and a --batch proof and a main_green wait are the
    # same loop, so the ref is refreshed from the loop itself: the bound then
    # prices the refresh gap, not a whole wait.
    w = {"hold_sha": "f" * 40, "pending_reads": 1}
    rc, lines, calls = go(w)  # polls=2: read 1 in progress, read 2 green
    reads = [i for i, (k, v) in enumerate(w["timeline"]) if k == "call" and "check-runs" in v]
    check("a CI wait that outlives one poll refreshes the hold mid-wait, so the bound "
          "can be shorter than a wait",
          rc == 0 and merged(calls) and len(reads) >= 2
          and any(reads[0] < u < reads[1] for u in hold_idx(w, "update")))
    # A recarry takes 5-15 min inside app_push's prepr, and --overlap runs one
    # per serial entry BEFORE any wait: a refresh only per item or per wait
    # would let the up-front loop age the ref stale.
    w = {"hold_sha": "f" * 40, "contains": [False]}
    rc, lines, calls = go(w)
    check("a recarry refreshes the hold, so --overlap's up-front recarry loop cannot age it",
          rc == 0 and merged(calls) and len(hold_idx(w, "update")) == 2)
    # `wait-ci` is a bare CI watch, not a train: it has no closing line to
    # release a ref, so it must never publish one.
    w = {"hold_sha": "f" * 40, "runs": green, "pending_reads": 1}
    run0, calls0 = fake(w)
    Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run0,
          sleep=lambda s: None, polls=2).wait_ci(H0)
    check("a bare wait-ci publishes no hold: only a train or batch arms the ref",
          not any("/git/refs" in " ".join(c) or "/git/commits" in " ".join(c) for c in calls0))
    _stop_self_test(check)
    _unwind_self_test(check)
    _read_retry_self_test(check)
    _git_retry_self_test(check)
    _review_settle_self_test(check)
    _pre_approve_self_test(check)
    _rollup_draft_self_test(check)
    _pending_wait_self_test(check)
    _stuck_attempt_self_test(check)
    _repo_train_self_test(check)
    _green_at_self_test(check)
    _gate_race_self_test(check)
    _gate_reader_barrier_self_test(check)
    _state_self_test(check, go, merged, throwaway_git_init)
    _infra_self_test(check)
    _batch_self_test(check)
    _ruleset_etag_self_test(check)
    _failed_marker_self_test(check)
    _add_self_test(check)
    _skip_readmit_self_test(check)
    _queue_self_test(check)
    _stale_verdict_self_test(check)
    _introduced_self_test(check)
    _inherited_step_self_test(check)
    _moved_head_readmit_self_test(check)
    _undefined_names_self_test(check)
    _blast_self_test(check, real_blast_live)
    print(f"merge_train self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def _blast_cases(m, real_blast_live=None) -> "dict[str, bool]":
    """The blast rank's cases over one throwaway repository, through module <m>
    (this one, or a mutant `_blast_self_test` loads): #1 edits lines 2 and 8 of
    x.txt, #2 line 2, #3 line 8, #4 y.txt; #5 and #6 the same line of a file a
    union `ledgermerge` driver merges; #7 and #8 files no one else touches.
    `blast_world` is read through a stub answering gh, ls-remote and fetch, with
    every other git call made in the repository. Each case is True when it holds."""
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_init
    res: "dict[str, bool]" = {}
    with tempfile.TemporaryDirectory() as d:
        env = throwaway_git_init(d, "-q", "-b", "main")

        def git(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True, text=True).stdout

        def write(path: str, text: str) -> None:
            Path(d, path).parent.mkdir(parents=True, exist_ok=True)
            Path(d, path).write_text(text)
        x = [str(i) for i in range(1, 10)]
        for path, text in (("x.txt", "\n".join(x) + "\n"), ("y.txt", "y\n"), ("v.json", "0\n"),
                           ("z.txt", "z\n"), ("w.txt", "w\n"), (".gitattributes", "v.json merge=ledgermerge\n")):
            write(path, text)
        git("config", "merge.ledgermerge.driver", "git merge-file --union %A %O %B")
        git("add", "-A")
        git("commit", "-qm", "base")
        main = git("rev-parse", "HEAD").strip()

        def branch(n: int, edits: dict) -> str:
            git("checkout", "-q", "-b", f"b{n}", main)
            for path, text in edits.items():
                write(path, text)
            git("add", "-A")
            git("commit", "-qm", f"pr {n}")
            git("checkout", "-q", "main")
            return git("rev-parse", f"b{n}").strip()
        line = lambda **kw: "\n".join(kw.get(f"l{i}", v) for i, v in enumerate(x, 1)) + "\n"  # noqa: E731
        heads = {1: branch(1, {"x.txt": line(l2="A", l8="A")}), 2: branch(2, {"x.txt": line(l2="B")}),
                 3: branch(3, {"x.txt": line(l8="C")}), 4: branch(4, {"y.txt": "d\n"}),
                 5: branch(5, {"v.json": "5\n"}), 6: branch(6, {"v.json": "6\n"}),
                 7: branch(7, {"z.txt": "7\n"}), 8: branch(8, {"w.txt": "8\n"})}
        # main2 adds q.txt; #9 adds its own q.txt (so it conflicts with main2) and edits #7's z.txt;
        # #10 changes only a programme record (`record_pr`)
        more = {9: branch(9, {"q.txt": "9\n", "z.txt": "9\n"}), 10: branch(10, {"dev/programme/HANDOVER.md": "r\n"})}
        main2 = branch(0, {"q.txt": "m\n"})
        tree = git("rev-parse", f"{main}^{{tree}}").strip()
        verdict = lambda kind, n: git("commit-tree", tree, "-m", f"Fix review: {kind} {heads[n]}").strip()  # noqa: E731

        def world(open_prs, base=None, verdicts=None):
            every = {**heads, **more}
            def run(argv, cwd=ROOT, stdin=None):
                if argv[:3] == ["gh", "pr", "list"]:
                    return 0, json.dumps([{"number": n, "headRefOid": every[n], "headRefName": f"b{n}"}
                                          for n in open_prs])
                if argv[:2] == ["git", "ls-remote"]:
                    return 0, f"{base or main}\trefs/heads/main\n" + "".join(
                        f"{v}\trefs/heads/verdict/{n}\n" for n, v in (verdicts or {}).items())
                if argv[:2] == ["git", "fetch"]:
                    return 0, ""
                p = subprocess.run(argv, cwd=d, env=env, capture_output=True, text=True)
                return p.returncode, p.stdout + p.stderr
            return run

        def train(open_prs, blast=True, cp=(), base=None, verdicts=None):
            box = []
            t = m.Train("o/r", Path(d), None, "", (), 1, run=world(open_prs, base, verdicts), log=box.append,
                        critical=lambda it: it["pr"] in cp, outside=lambda it: False, hotfix=lambda it: False,
                        blast=(lambda e: t.blast_world({int(q["pr"]) for q in e})) if blast else (lambda e: None))
            t.cp_read, t.box = ({"groups": []}, set()), box
            return t
        ents = lambda *ns, prio=(): [{"pr": n, "branch": f"b{n}", **({"priority": True} if n in prio else {})}  # noqa: E731
                                     for n in ns]
        def take(t, spooled):
            with tempfile.TemporaryDirectory() as sd:
                t.state, t._seen, batches = Path(sd), {}, [[{"pr": 99}]]
                for e in spooled:
                    spool_append(t.state, e)
                t.queue_take(batches, 1)
                return [[e["pr"] for e in b] for b in batches]
        prs = {n: {"head": heads[n], "files": git("diff", "--no-renames", "--name-only", f"{main}...{heads[n]}").split()}
               for n in heads}
        oracle = m.BlastOracle(world(()))
        try:
            inter = m.blast_sets(oracle.onto, main, prs, list(prs))
            res["blast"] = ({n: inter[n]["hard"] for n in (1, 2, 3, 4, 5)}
                            == {1: [2, 3], 2: [1], 3: [1], 4: [], 5: []} and inter[5]["soft"] == [6]
                            # the driver's null: GitHub's driver-free merge of the same pair conflicts
                            and conflicts(world(()), oracle.onto(main, heads[6])[0], heads[5]) == ["v.json"])
        except Exception:
            res["blast"] = False
        cases = {
            # inside one tier the smallest blast lands first, #1 (it breaks #2 and #3) last
            "order": lambda: [e["pr"] for e in train(range(1, 9)).drain_order(ents(1, 2, 3, 4))] == [4, 2, 3, 1],
            # a priority #1 (and a critical-path one) stays first, its blast notwithstanding
            "fence": lambda: ([e["pr"] for e in train(range(1, 9)).drain_order(ents(2, 3, 4, 1, prio=(1,)))]
                              == [1, 4, 2, 3]
                              and [e["pr"] for e in train(range(1, 9), cp=(1,)).drain_order(ents(2, 1, 4))] == [1, 4, 2]),
            # the walk onto the accumulated tip leaves out what conflicts with it, into the next batch
            "batch": lambda: ([[e["pr"] for e in b] for b in train(range(1, 9)).drain_batches(ents(1, 2, 3, 4))]
                              == [[4, 2, 3], [1]]
                              and [[e["pr"] for e in b] for b in
                                   train(range(1, 9)).drain_batches(ents(2, 3, 4, 1, prio=(1,)))] == [[1, 4], [2, 3]]),
            # a spool drained between batches lands as those batches, after the ones still to run
            "take": lambda: take(train(range(1, 9)), ents(1, 2, 3, 4)) == [[99], [4, 2, 3], [1]]
            and take(train(range(1, 9), blast=False), ents(1, 2, 3, 4)) == [[99], [1, 2, 3, 4]],
            # null control: heads sharing no file order and batch exactly as without the blast read
            "null": lambda: all([[e["pr"] for e in b] for b in train(range(1, 9)).drain_batches(ents(*q))]
                                == [[e["pr"] for e in b] for b in train(range(1, 9), blast=False).drain_batches(ents(*q))]
                                == [list(q)] for q in ((8, 4, 7), (7, 8, 4), (4, 7, 2))),
            # #1 hard-blasts #2 and #3: the key's first term counts those ready or near (a `merge`
            # verdict at the live head), never one open or `blocked` at its head
            "states": lambda: states(),
            # a `merge` verdict at an older head is near only when review_carry.classify carries it
            "carry": lambda: carry(),
            # on main2: #9 conflicts with the base, so it is no candidate and soft to #7, never hard;
            # the record #10 is no candidate; both keep the bare (inf,) key
            "base": lambda: base_case(),
            # a priority #9 that conflicts with the base stays first in the first batch
            "base-batch": lambda: [[e["pr"] for e in b] for b in
                                   train((7, 8, 9), base=main2).drain_batches(ents(7, 9, prio=(9,)))] == [[9, 7]],
        }

        def states():
            got = []
            for ready, vs, want in (({1}, {}, ("open", "open", 0)),
                                    ({1}, {2: verdict("merge", 2), 3: verdict("blocked", 3)}, ("near", "open", 1)),
                                    ({1, 2}, {3: verdict("merge", 3)}, ("ready", "near", 2))):
                w = train(range(1, 9), verdicts=vs).blast_world(ready)
                got.append((w["prs"][2]["state"], w["prs"][3]["state"], w["keys"][1][0]) == want
                           and w["keys"][1][1] == 2)
            return all(got)

        def carry():
            import churn_guard
            t, vt = train(range(1, 9)), verdict("merge", 4)
            rc = lambda out: type("RC", (), {"classify": staticmethod(out)})  # noqa: E731
            def boom(*a):
                raise RuntimeError("undecidable")
            return (t._near(2, heads[2], vt, main, churn_guard, rc(lambda *a: ("CARRY", "", 0, []))) == "near"
                    and t._near(2, heads[2], vt, main, churn_guard, rc(lambda *a: ("REVIEW", "", 1, []))) == "open"
                    and t._near(2, heads[2], vt, main, churn_guard, rc(boom)) == "open"
                    and t._near(2, heads[2], None, main, churn_guard, rc(boom)) == "open")

        def base_case():
            w = train((7, 8, 9, 10), base=main2).blast_world({7, 9, 10})
            return (w["inter"][7] == {"hard": [], "soft": [9]} and set(w["inter"]) == {7}
                    and w["keys"][9] == w["keys"][10] == (float("inf"),) and w["keys"][7] == (0, 0, 1, 0))
        for name, case in cases.items():
            try:
                res[name] = bool(case())
            except Exception:
                res[name] = False
        if real_blast_live is not None:  # an unreadable world is arrival order, logged
            t = train((1, 2))
            t.run = lambda argv, cwd=ROOT, stdin=None: (1, "gh: network down")
            res["unread"] = (real_blast_live(t, ents(1, 2)) is None and any("BLAST unread" in s for s in t.box))
    # the key's terms, in order: hard over ready/near, hard over all, soft, dependents (more first)
    st = {1: "open", 2: "open", 3: "ready", 4: "near"}
    prs = {**{n: {"state": s} for n, s in st.items()}, **{n: {} for n in range(10, 15)}, 15: {"dependents": 2}}
    inter = {10: {"hard": [1, 2], "soft": []}, 11: {"hard": [3], "soft": []}, 12: {"hard": [4], "soft": []},
             13: {"hard": [1], "soft": [2, 3]}, 14: {"hard": [1], "soft": [2]}, 15: {"hard": [1], "soft": [2]}}
    k = {n: m.blast_key(n, prs, inter) for n in inter}
    res["key"] = k[10] < k[11] == k[12] and k[14] < k[13] and k[15] < k[14]
    # a failed merge-tree is never read as a merge or a conflict, whatever it prints
    def rc(code):
        return lambda argv, cwd=ROOT, stdin=None: (code, "a" * 40 + "\nx.txt\n")
    try:
        m.BlastOracle(rc(128)).onto("t", "h")
        res["onto-fail"] = False
    except RuntimeError:
        res["onto-fail"] = m.BlastOracle(rc(1)).onto("t", "h") == (None, ["x.txt"])
    return res


def _blast_replay_cases() -> "dict[str, bool]":
    """`blast_replay` over a throwaway origin: main merges #1 (x.txt line 8)
    then #2 (y.txt); watched #3 edits line 8 and is never merged; every PR's
    merge verdict predates the window. And its null: #1 edits z.txt instead,
    so no PR shares a file and the blast order is the realized one."""
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_init, throwaway_git_clone
    res: "dict[str, bool]" = {}
    for shared in (True, False):
        with tempfile.TemporaryDirectory() as d:
            o, c = Path(d, "o"), Path(d, "c")
            env = throwaway_git_init(o, "-q", "-b", "main")

            def git(*a: str, date: str = "2010-01-01T00:00:00Z") -> str:
                e = {**env, "GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date}
                return subprocess.run(["git", *a], cwd=o, env=e, check=True, capture_output=True, text=True).stdout
            x = "".join(f"{i}\n" for i in range(1, 10))
            for path, text in (("x.txt", x), ("y.txt", "y\n"), ("z.txt", "z\n")):
                Path(o, path).write_text(text)
            git("add", "-A")
            git("commit", "-qm", "base", date="2001-01-01T00:00:00Z")
            base = git("rev-parse", "HEAD").strip()

            def branch(n: int, path: str, text: str) -> str:
                git("checkout", "-q", "-b", f"b{n}", base)
                Path(o, path).write_text(text)
                git("commit", "-qam", f"pr {n}", date="2002-01-01T00:00:00Z")
                git("checkout", "-q", "main")
                h = git("rev-parse", f"b{n}").strip()
                git("checkout", "-q", "--orphan", f"verdict/{n}")
                git("commit", "-q", "--allow-empty", "-m", f"verdict: #{n} Fix review: merge {h}", date="2002-01-01T00:00:00Z")
                git("checkout", "-q", "-f", "main")
                return h
            branch(1, "x.txt" if shared else "z.txt", x.replace("8\n", "A\n") if shared else "A\n")
            branch(2, "y.txt", "B\n")
            h3 = branch(3, "x.txt", x.replace("8\n", "C\n"))
            git("update-ref", "refs/pull/3/head", h3)
            git("config", "uploadpack.allowAnySHA1InWant", "true")
            for n in (1, 2):
                git("merge", "-q", "--no-ff", "-m", f"Merge pull request #{n} from o/b{n}", f"b{n}")
            throwaway_git_clone(o, c, "-q")

            def run(argv, cwd=None, stdin=None):
                p = subprocess.run(argv, cwd=c, env=env, capture_output=True, text=True)
                return p.returncode, p.stdout + p.stderr
            try:
                got = blast_replay(run, "2005-01-01T00:00:00Z", "2100-01-01T00:00:00Z", [3], out=lambda s: None)
            except Exception as e:
                print(f"  blast_replay fixture raised: {e}")
                got = {}
            if not shared:  # the subject grammar is topic_grammar's: a variant owner pattern reaches blast_replay
                import topic_grammar
                own, topic_grammar.MERGE_SUBJECT = topic_grammar.MERGE_SUBJECT, re.compile(r"^Merge PR #(\d+) from (\S+)")
                try:  # no subject matches, so both merges read as moves with no PR: kept slots, never [1, 2]
                    moved = blast_replay(run, "2005-01-01T00:00:00Z", "2100-01-01T00:00:00Z", [3], out=lambda s: None)
                    res["replay-owner"] = [type(n) for n in moved.get("seq_old", [])] == [str, str]
                except Exception as e:
                    print(f"  blast_replay owner fixture raised: {e}")
                    res["replay-owner"] = False
                finally:
                    topic_grammar.MERGE_SUBJECT = own
            if shared:  # #1 breaks the watched #3 in either order; the blast order lands #2 first
                res["replay"] = (got.get("seq_old") == [1, 2] and got.get("seq_new") == [2, 1]
                                 and got.get("old") == {3: [1, 1]} and got.get("new") == {3: [1, 1]})
            else:
                res["replay-null"] = (got.get("seq_old") == got.get("seq_new") == [1, 2]
                                      and got.get("old") == got.get("new") == {3: [0, 0]})
    return res


def _blast_self_test(check, real_blast_live) -> None:
    """R11-TRAIN-THROUGHPUT-P2's cases (`_blast_cases`) on this module, then on
    mutants: the source with one marked line replaced, loaded as a module of its
    own, each owing a red in the case it names."""
    got = _blast_cases(sys.modules[__name__], real_blast_live)
    check("BLAST: #1 (lines 2 and 8) breaks #2 and #3, each breaks #1, #4 none; the ledgermerge driver "
          "resolves #5 x #6, so that pair is soft, never hard", got.get("blast", False))
    check("BLAST order: inside one tier #4 (blast 0), #2, #3 (1 each, arrival), #1 (2) last", got.get("order", False))
    check("BLAST tier fence: a priority #1 and a critical-path #1 drain first, whatever their blast",
          got.get("fence", False))
    check("BLAST batch tip: #1 conflicts with the tip #4+#2+#3 and is the next batch; a priority #1 first "
          "leaves #2 and #3 out instead", got.get("batch", False))
    check("BLAST queue_take: a spool drained between batches lands as the blast batches, after the batch "
          "still to run (null: no blast read is the one batch of arrival order)", got.get("take", False))
    check("BLAST null: heads sharing no file drain in the order and the one batch of no blast read",
          got.get("null", False))
    check("BLAST unread: a failed read is None and logged, arrival order inside each tier", got.get("unread", False))
    check("BLAST states: #1's first key term counts #2/#3 ready or near (`merge` at the live head), never open "
          "or `blocked` (0, 1, 2 over three verdict sets)", got.get("states", False))
    check("BLAST near carry: a `merge` verdict at an older head is near only when review_carry.classify "
          "answers CARRY; REVIEW, a raise or no verdict ref is open", got.get("carry", False))
    check("BLAST base: a head conflicting with the base is no candidate and soft to #7, never hard; a record "
          "PR is no candidate; both keep (inf,)", got.get("base", False))
    check("BLAST base batch: a priority entry conflicting with the base stays first in the first batch",
          got.get("base-batch", False))
    check("BLAST key: hard over ready/near, then hard, then soft, then more dependents first", got.get("key", False))
    check("BLAST onto: a failing merge-tree exit raises, whatever it prints; exit 1 is the conflict",
          got.get("onto-fail", False))
    rep = _blast_replay_cases()
    check("BLAST replay: #1 re-merges the watched #3 once, its verdict lost, in either order; the blast order "
          "lands #2 first", rep.get("replay", False))
    check("BLAST replay null: no PR shares a file, so the blast order is the realized one, counts equal",
          rep.get("replay-null", False))
    check("BLAST replay subject: blast_replay reads topic_grammar's merge-subject grammar, shared with "
          "round_metrics; a variant owner pattern matching no subject leaves no PR move (null: the replay cases)",
          rep.get("replay-owner", False))
    mark = "# mut" + ":"
    src = Path(__file__).resolve().read_text().split("\n")
    def fence(body, i):  # the blast term crosses the tier fence: it becomes the outer key
        body[i - 4] = body[i - 4].replace("key=lambda e: ((", "key=lambda e: (keys.get(int(e[\"pr\"]), ()), (")
        body[i] = body[i].replace("keys.get(int(e[\"pr\"]), ())))", "()))")

    def drop(body, i):  # the blast term dropped: arrival order inside each tier
        body[i] = body[i].replace("keys.get(int(e[\"pr\"]), ())))", "()))")

    def line(repl):
        def put(body, i):
            body[i] = body[i][:len(body[i]) - len(body[i].lstrip())] + repl
        return put
    def walk_all(body, i):  # an entry conflicting with the base is walked, so left behind lower tiers
        body[i] = body[i].replace(' and w["onto"](w["main"], w["heads"][int(e["pr"])])[0] is not None]', "]")
    mutants = (("blast-fence", fence, "fence"), ("blast-fence", drop, "order"), ("blast-base", walk_all, "base-batch"),
               ("blast-hard", line("if tip and clean[b] and False:"), "blast"),
               ("blast-tip", line("if new is None and False:"), "batch"))
    for name, edit, owed in mutants:
        hit = [i for i, ln in enumerate(src) if ln.rstrip().endswith(mark + name)]
        if len(hit) != 1:
            check(f"  mutant {name}: one marked line (found {len(hit)})", False)
            continue
        body = list(src)
        edit(body, hit[0])
        if body == src:
            check(f"  mutant {name} ({edit.__name__}): the edit changed nothing", False)
            continue
        mod = type(sys)("merge_train_mutant")
        mod.__file__ = str(Path(__file__).resolve())
        try:
            exec(compile("\n".join(body), mod.__file__, "exec"), mod.__dict__)
            red = not _blast_cases(mod).get(owed, False)
        except Exception as e:
            red = False
            print(f"  mutant {name} did not load: {e}")
        check(f"  mutant {name} ({edit.__name__}): the {owed} case goes red", red)


def _ruleset_etag_self_test(check) -> None:
    """R10-GH-READ-RESIDUE-P3 item 1: the train's two ruleset reads are conditional and shared
    through the state dir (P625: 235 reads an hour from 120 processes, each reading once)."""
    calls: list = []

    def srv(argv, cwd=ROOT, stdin=None):
        calls.append(list(argv))
        return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n", "true")

    def train(d):
        return Train("o/r", Path(d), None, "", (), 1, run=srv, sleep=lambda s: None, log=lambda s: None)
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as st:
        saved = os.environ.get("HPO_STATE_DIR")
        os.environ["HPO_STATE_DIR"] = st
        try:
            first = train(d).required(pr_head=True)
            cold = len(calls)
            second = Train("o/r", Path(d), None, "", (), 1, run=srv, sleep=lambda s: None, log=lambda s: None)
            warm_names, warm_strict = second.required(pr_head=True), second.strict_update()
            warm = calls[cold:]
        finally:
            if saved is None:
                os.environ.pop("HPO_STATE_DIR", None)
            else:
                os.environ["HPO_STATE_DIR"] = saved
    check("a cold required() makes two plain ruleset reads (null control: no stored ETag, no If-None-Match)",
          first == ["fast", "pr-contract"] and cold == 2 and not any("If-None-Match" in " ".join(c) for c in calls[:2]))
    check("a second train process (a fresh object, the shared state dir) reads both rulesets conditionally "
          "and gets the same set and the strict flag from the stored bodies",
          warm_names == first and warm_strict is True and len(warm) == 4
          and all("If-None-Match" in " ".join(c) for c in warm))


#: A SELFTESTS job of four gated steps, each reading its own tools/<name>.py,
#: and its table: the scope fixture `_introduced_self_test` and review_packet's
#: self-test diff against. (workflow text, table text)
def selftest_scope_fixture() -> "tuple[str, str]":
    st = _selftest_scope()
    wf = "jobs:\n  instrument-self-tests:\n    steps:\n      - name: Choose\n        id: scope\n        run: echo\n" + "".join(
        f"      - name: {n}\n        id: {n}\n        if: ${{{{ !cancelled() && steps.scope.outputs.{n} == 'true' }}}}\n"
        f"        run: python3 tools/{n}.py\n" for n in ("census", "render", "hang", "after"))
    table = {"steps": {x.id: {"run_sha": x.run_sha, "files": [f"tools/{x.id}.py"], "probes": [], "dirs": [],
                              "index": False, "objects": False} for x in st.job_steps(wf) if x.gated}}
    return wf, json.dumps(table)


def _undefined_names_self_test(check) -> None:
    """Carry dd8248c8 (#3661): the merge-time undefined-name detector the grade runs."""
    base = "SEAT_WINDOW_MIN = 120\n\ndef idle(age):\n    return age > 1\n"
    moved = "import owatch\n\ndef idle(age):\n    return age > 1\n"  # #3651: the name moved out
    uses = base.replace("age > 1", "age > SEAT_WINDOW_MIN")                 # #3635: a read of it added
    merged = moved.replace("age > 1", "age > SEAT_WINDOW_MIN")
    check("dd8248c8: the #3661 shape -- one side removes a module name, the other adds a read -- is a collision",
          collision_names(merged, moved, uses) == ["SEAT_WINDOW_MIN"])
    check("dd8248c8 null: the hotfix's text (the read through the owner module) is no collision",
          collision_names(merged.replace("> SEAT_WINDOW_MIN", "> owatch.SEAT_WINDOW_MIN"), moved, uses) == [])
    check("dd8248c8 null: an undefined name already in a parent is that parent's, not the merge's",
          collision_names(merged, merged, uses) == [])
    check("dd8248c8: builtins, module dunders, a `global` assigned in a function, a class or def name, an "
          "import and a later module assignment are bound; a name only read is not",
          undefined_globals("import os\nclass A: pass\ndef f():\n    global G\n    G = 1\n"
                            "def g():\n    return len(__file__), os, A, f, G, LATE, Q\nLATE = 2\n") == {"Q"})
    check("dd8248c8: a star import reads as nothing undefined; a text that does not compile is None",
          undefined_globals("from os import *\nprint(path)\n") == set() and undefined_globals("def (:\n") is None)
    check("dd8248c8: a merge that stops compiling while both sides compile is `<syntax>`",
          collision_names("def (:\n", base, uses) == ["<syntax>"] and collision_names("def (:\n", "def (:\n", uses) == [])
    files = {("M", "x.py"): merged, ("B", "x.py"): moved, ("H", "x.py"): uses,
             ("M", "y.py"): "Q\n", ("B", "y.py"): "", ("H", "y.py"): ""}

    def run(argv, cwd=ROOT, stdin=None):
        if argv[:2] == ["git", "merge-base"]:
            return 0, "a" * 40 + "\n"
        if argv[:2] == ["git", "diff"]:
            return 0, {"B": "x.py\nb.py\ny.md\n", "H": "x.py\nh.py\ny.md\n"}[argv[-1]]
        if argv[:2] == ["git", "show"]:
            at, path = argv[2].split(":", 1)
            return (0, files[(at, path)]) if (at, path) in files else (128, "fatal: path does not exist")
        return 1, "unexpected"
    t = Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run, sleep=lambda s: None)
    check("dd8248c8: Train.undefined_collisions reads only .py files both sides changed, at the merge and each side",
          t.undefined_collisions("M", "B", "H") == ["x.py: SEAT_WINDOW_MIN"])
    MC = "c" * 40
    files.update({(MC, k[1]): v for k, v in list(files.items()) if k[0] == "M"})

    def grun(argv, cwd=ROOT, stdin=None):
        if argv[:2] == ["git", "commit-tree"]:
            return 0, MC + "\n"
        if argv[:2] in (["git", "worktree"], ["node", POLICY_LINT_REL]):
            return 0, ""
        return run(argv, cwd, stdin)
    with tempfile.TemporaryDirectory() as d:
        out: list[str] = []
        t = Train("o/r", Path(d), None, "", (), 1, run=grun, sleep=lambda s: None, log=out.append)
        red = t.grade_tree("e" * 40, "B", "H", ["x.py"], structure=False)
        check("dd8248c8: the merge-tree grade runs the detector and reads its finding red, beside a green policy_lint",
              red == ["undefined-names (x.py: SEAT_WINDOW_MIN)"]
              and "grade undefined-names eeeeeeee: RED x.py: SEAT_WINDOW_MIN" in out)
        files[(MC, "x.py")] = uses
        check("dd8248c8 null: the same grade over a merge text with no collision is green",
              t.grade_tree("e" * 40, "B", "H", ["x.py"], structure=False) == [])


def _moved_head_readmit_self_test(check) -> None:
    """P690 / S14-TRAIN-ADD-NO-CARRY-AFTER-SKIP: a skip records the head it
    stopped at, and `already_held` re-admits that entry at the same verdict once
    the pull request's head has moved, leaving `admit_add`'s carry rule to decide."""
    V, H0, H1 = "a" * 40, "b" * 40, "c" * 40
    rec = {"7": {"verdict": V, "state": "skipped", "head": H0}}
    check("P690: a skip at verdict v whose head has since moved (the #3386 shape) is admitted at v",
          already_held(7, V, rec, set(), lambda: H1) is None)
    check("P690 null: the same skip with the head unchanged stays ALREADY",
          "same verdict" in (already_held(7, V, rec, set(), lambda: H0) or ""))
    check("P690 null: an unreadable live head holds as before (a failed read is never a moved head)",
          "same verdict" in (already_held(7, V, rec, set(), lambda: None) or ""))

    def boom():
        raise AssertionError("live head read without a recorded head")
    check("P690 null: a record with no head keeps today's hold, and the live head is not read",
          "same verdict" in (already_held(7, V, {"7": {"verdict": V, "state": "skipped"}}, set(), boom) or ""))
    check("P690 null: a new verdict is admitted, and a pending entry still held, whatever the head",
          already_held(7, "d" * 40, rec, set(), lambda: H0) is None
          and "still to run" in already_held(7, V, {"7": {"verdict": V, "state": "pending", "head": H0}},
                                             set(), lambda: H1))
    check("P690: the skipped head is a HeadRed's own, else the entry's recarry head, else none",
          skipped_head(HeadRed("red", H0, ["gate"]), {"rc_head": H1}) == H0
          and skipped_head(Stop("approve", "head moved"), {"rc_head": H1}) == H1
          and skipped_head(Stop("approve", "head moved"), {}) is None)
    with tempfile.TemporaryDirectory() as d:
        st = Path(d)
        heads = {7: H0}
        out: list[str] = []

        def run(argv, cwd=ROOT, stdin=None):
            if "headRefOid" in argv:
                return 0, heads[7]
            return 0, "false"
        t = Train("o/r", st, None, "the orchestrator", (), 1, run=run, sleep=lambda s: None, log=out.append)
        t._seen, t._queue = {"7": {"verdict": V, "state": "pending"}}, {"closed": False}
        t.skip(7, "ci", "#7 red at its head: gate", None, H0)
        check("P690: Train.skip records the stopped head in the live train's QUEUE_SEEN record",
              t._seen["7"].get("head") == H0 and t._seen["7"]["state"] == "skipped")
        (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
        queue_seen_write(st, t._seen)
        t.held_for_stamp = lambda pr: None
        t.readmit_refusal = lambda item, rec: None

        def add(admit):
            out.clear()
            t.admit_add = lambda item: admit
            (st / QUEUE_SPOOL).unlink(missing_ok=True)
            rc = train_add(t, {"pr": 7, "verdict": V}, [], launch=lambda *a: (None, "no launch"))
            return rc, list(out)
        rc, lines = add(None)
        check("P690 null: add at v with the head unchanged is ALREADY, rc 0, nothing spooled",
              rc == 0 and lines and lines[0].startswith("ALREADY #7") and not (st / QUEUE_SPOOL).exists())
        heads[7] = H1  # a clean main merge moved the head
        rc, lines = add(None)
        check("P690: add at v after the head moved passes the hold to admit_add, whose carry says yes: ADDED",
              rc == 0 and lines and lines[0].startswith("ADDED #7") and (st / QUEUE_SPOOL).exists())
        rc, lines = add(f"carry: the verdict {V[:12]} does not carry to head {H1[:12]}")
        check("P690: a content-changing move is refused by admit_add's carry rule (ADD REFUSED carry)",
              rc == 1 and lines and lines[0].startswith("ADD REFUSED #7 carry:"))
        heads[7] = "HTTP 502: Server Error"
        check("P690: Train.live_head is None when the head read is not a sha (a failed read is never a head)",
              t.live_head(7) is None)
        heads[7] = H1
        check("P690 null: Train.live_head returns a sha head as read", t.live_head(7) == H1)
        t.seen_mark(7, "skipped", "queue")
        check("P690: a seen_mark carrying no head drops the record's earlier head (no stale head outlives its skip)",
              t._seen["7"] == {"verdict": V, "state": "skipped", "class": "queue"})
        t.seen_mark(7, "skipped", None, H1)
        check("P690 null: a seen_mark carrying a head records it", t._seen["7"].get("head") == H1)


def _introduced_self_test(check) -> None:
    """R10-INTRODUCED-REDS-BARRIER, read by scope (CI-4): a SELFTESTS step red at
    the head that the diff's scope reaches is INTRODUCED, `classify --pr` reads
    it RED, a red on a step the diff cannot reach is inherited, and no merge-base
    job is read. A scope git cannot read counts every red; an unreadable head
    input fails closed. The push-only drift step never counts."""
    H, B = "1" * 40, "2" * 40
    drift = next(iter(SELFTESTS_PUSH_ONLY))
    wf, table = selftest_scope_fixture()

    def job(i, concl="failure"):
        return {"name": SELFTESTS, "id": i, "status": "completed", "conclusion": concl}

    head_s = [{"name": "census", "conclusion": "failure"}, {"name": "render", "conclusion": "failure"},
              {"name": "after", "conclusion": "skipped"}, {"name": drift, "conclusion": "failure"}]
    check("introduced: a head red the scope reaches is the PR's; one on an unreached step is inherited",
          introduced_reds(head_s, {"render"}) == ["census"])
    check("no scope reading: every head red counts, the push-only drift step still excluded",
          introduced_reds(head_s, None) == ["census", "render"])
    check("a step skipped by scoping at the head is never counted",
          "after" not in introduced_reds(head_s, None))
    check("null: the unreached set is what clears an inherited red (an empty one clears nothing)",
          introduced_reds(head_s, set()) == ["census", "render"])

    def git_for(diff, show=True):
        def git(*a):
            if a[0] == "diff":
                return diff
            if a[0] == "show" and show:
                return wf if a[1].endswith(".yml") else table
            return None
        return git
    check("selftest_unreached: the gated steps the diff's read sets miss, by selftest_scope's select",
          selftest_unreached(git_for("M\ttools/census.py\n"), B, H) == {"render", "hang", "after"})
    check("null: a diff reaching every step leaves none out",
          selftest_unreached(git_for("".join(f"M\ttools/{n}.py\n" for n in ("census", "render", "hang", "after"))),
                             B, H) == set())
    for why, g in (("a gate file in the diff (FULL)", git_for("M\t.github/workflows/governance.yml\n")),
                   ("an empty diff (FULL)", git_for("")),
                   ("git unable to diff", git_for(None)), ("the head's table unreadable", git_for("M\tx\n", show=False))):
        check(f"selftest_unreached: {why} is None, every red counts", selftest_unreached(g, B, H) is None)

    def world(head_runs, jobs, diff="M\ttools/census.py\n", mb=B):
        calls: list = []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            if argv[:2] == ["git", "merge-base"]:
                return (0, mb + "\n") if mb else (128, "fatal: Not a valid commit name")
            if argv[:2] == ["git", "diff"]:
                return (128, "fatal: bad revision") if diff is None else (0, diff)
            if argv[:2] == ["git", "show"]:
                return 0, (wf if argv[2].endswith(".yml") else table)
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "fast")
            if f"commits/{H}/check-runs" in a:
                return (1, "HTTP 502") if head_runs is None else (0, "\n".join(json.dumps(r) for r in head_runs))
            m = re.search(r"actions/jobs/(\d+)", a)
            if m:
                st = jobs.get(int(m.group(1)))
                return (1, "HTTP 404") if st is None else (0, json.dumps(st))
            return 1, "unexpected"
        return Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run, sleep=lambda s: None), calls

    fast = {"name": "fast", "id": 5, "status": "completed", "conclusion": "success"}
    t, calls = world([fast, job(11)], {11: head_s})
    rc, out = introduced_cmd(t, H, None)
    check("introduced_cmd: rc 1, one INTRODUCED line per step the scope reaches, scoped against git merge-base origin/main",
          rc == 1 and out.splitlines()[0] == "INTRODUCED census" and len(out.splitlines()) == 2
          and f"against {B}: head job 11 failure scope leaves 3 step(s) out" in out
          and any(c.startswith("git merge-base origin/main") for c in calls)
          and any(c == f"git diff --no-renames --name-status {B}...{H}" for c in calls))
    check("the cost: one job-step read, and no read of the base's check runs or jobs",
          sum("actions/jobs/" in c for c in calls) == 1 and not any(f"commits/{B}/" in c for c in calls))
    # PR 3682 item 674dc389: CI ran <head> merged into a newer main, whose step table
    # holds a step main added after the merge base; its red is main's, not the PR's.
    MB, MC = "3" * 40, "4" * 40
    st_ = _selftest_scope()
    wf2 = wf + ("      - name: added\n        id: added\n"
                "        if: ${{ !cancelled() && steps.scope.outputs.added == 'true' }}\n"
                "        run: python3 tools/added.py\n")
    table2 = json.dumps({"steps": {x.id: {"run_sha": x.run_sha, "files": [f"tools/{x.id}.py"], "probes": [],
                                          "dirs": [], "index": False, "objects": False}
                                   for x in st_.job_steps(wf2) if x.gated}})
    added_s = [{"name": "census", "conclusion": "failure"}, {"name": "added", "conclusion": "failure"}]

    def merged_world(title):
        calls2: list = []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls2.append(a)
            if argv[:2] == ["git", "merge-base"]:
                return 0, B + "\n"
            if argv[:2] == ["git", "diff"]:
                return 0, "M\ttools/census.py\n"
            if argv[:2] == ["git", "show"]:
                at, path = argv[2].split(":", 1)
                return 0, ((wf2 if at == MC else wf) if path.endswith(".yml") else (table2 if at == MC else table))
            if argv[:2] == ["git", "fetch"]:
                return 0, ""
            if argv[:2] == ["git", "rev-parse"] and argv[2].endswith("^1"):
                return 0, MB + "\n"  # any merge's parent: only ci_merge's head guard rules out sha= the head
            if "actions/runs/555" in a:
                return (0, title) if title else (1, "HTTP 502")
            if f"commits/{H}/check-runs" in a:
                return 0, json.dumps(dict(job(11), details_url="https://github.com/o/r/actions/runs/555/job/11"))
            if "actions/jobs/11" in a:
                return 0, json.dumps(added_s)
            return 1, "unexpected"
        return Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run, sleep=lambda s: None), calls2
    tm, cm = merged_world(f"CI code pr=7 base=main sha={MC}")
    rc, out = introduced_cmd(tm, H, None)
    check("674dc389: a red on a step main added after the merge base is inherited: the scope is read at the "
          "merge CI ran, against the main commit it merged into",
          rc == 1 and out.splitlines()[0] == "INTRODUCED census" and len(out.splitlines()) == 2
          and f"against {MB} merged as {MC[:12]}" in out
          and any(c == f"git diff --no-renames --name-status {MB}...{H}" for c in cm)
          and not any(c.startswith("git merge-base") for c in cm))
    for why, title in (("an unreadable run", None), ("a run of the head itself (sha= the head)", f"CI code pr=- base=- sha={H}")):
        tm, cm = merged_world(title)
        rc, out = introduced_cmd(tm, H, None)
        check(f"674dc389 null: {why} falls back to the merge base and the head's table (the main-added step counts)",
              rc == 1 and out.splitlines()[:2] == ["INTRODUCED added", "INTRODUCED census"]
              and f"against {B}: " in out and not any(c.startswith("git rev-parse") for c in cm))
    rc, line = classify_cmd(t, H, 7, False)
    check("classify --pr reads an introduced red RED with its INTRODUCED lines, the required set green",
          rc == 1 and line.startswith(f"RED {H} pending: none red: none introduced: 1")
          and "\nINTRODUCED census" in line)
    check("null: classify without --pr is unchanged (GREEN), and so is --main",
          classify_cmd(t, H, None, False)[0] == 0 and classify_cmd(t, H, 7, True)[0] == 0)
    t, calls = world([fast, job(11)], {11: head_s}, diff="M\ttools/hang.py\n")
    check("null: a head red only on steps the diff cannot reach (inherited) is GREEN under classify --pr, introduced rc 0",
          classify_cmd(t, H, 7, False)[0] == 0 and introduced_cmd(t, H, None)[0] == 0)
    for why, w in (("git unable to diff", dict(diff=None)), ("no merge base", dict(mb=""))):
        t, calls = world([fast, job(11)], {11: head_s}, **w)
        check(f"a scope that cannot be read ({why}): every head red but the drift step is INTRODUCED",
              introduced_cmd(t, H, None)[1].count("INTRODUCED") == 2)
    t, calls = world([fast, job(11)], {11: head_s})
    check("an explicit base is the diff's left side, with no merge-base read",
          introduced_cmd(t, H, "3" * 40)[0] == 1 and not any("merge-base" in c for c in calls)
          and any(f"{'3' * 40}...{H}" in c for c in calls))
    t, calls = world([fast, job(11, "success")], {})
    check("a head whose SELFTESTS concluded success costs no read beyond its check runs",
          introduced_cmd(t, H, None)[0] == 0 and not any("actions/jobs" in c or "git " in c for c in calls))
    t, _ = world([fast, job(11)], {})
    try:
        classify_cmd(t, H, 7, False)
        closed = False
    except Stop as s_:
        closed = s_.step == "selftests"
    check("fail closed: the head's job unreadable is a Stop (rc 2), never an empty list", closed)

    # Beyond a `failure` conclusion: a hang the pull request makes concludes
    # timed_out with its running step cancelled, a cancelled step can sit in a
    # failed job, a head can carry a re-run, a job can still be running, and a
    # job-level cancelled reads nothing.
    hang = [{"name": "hang", "conclusion": "cancelled"}, {"name": "after", "conclusion": "skipped"}]
    green = [{"name": "hang", "conclusion": "success"}, {"name": "after", "conclusion": "success"}]
    t, _ = world([fast, job(11, "timed_out")], {11: hang}, diff="M\ttools/hang.py\n")
    rc, line = classify_cmd(t, H, 7, False)
    check("a hang the PR makes (job timed_out, its reached step cancelled) is RED under classify --pr, step and timeout INTRODUCED",
          rc == 1 and f"\nINTRODUCED {JOB_TIMED_OUT}" in line and "\nINTRODUCED hang" in line)
    t, _ = world([fast, job(11)], {11: hang}, diff="M\ttools/hang.py\n")
    check("a cancelled step inside a failed job is INTRODUCED",
          introduced_cmd(t, H, None)[1].splitlines()[0] == "INTRODUCED hang")
    t, _ = world([fast, job(11, "timed_out")], {11: hang}, diff="M\ttools/census.py\n")
    check("null: a timeout on a step the diff cannot reach is inherited (GREEN, introduced rc 0)",
          classify_cmd(t, H, 7, False)[0] == 0 and introduced_cmd(t, H, None)[0] == 0)
    t, _ = world([fast, job(11, "timed_out")], {11: hang}, diff=None)
    check("a timeout under an unread scope counts: the timeout and the step INTRODUCED",
          introduced_cmd(t, H, None)[1].count("INTRODUCED") == 2)
    t, _ = world([fast, job(11, "success"), job(12)], {12: hang}, diff="M\ttools/hang.py\n")
    check("a re-run at one head that went red: the latest run (highest id) is read, its red INTRODUCED",
          introduced_cmd(t, H, None)[0] == 1)
    t, calls = world([fast, job(11), job(12, "success")], {11: hang})
    check("a re-run at one head that went green reads clean at no job read",
          introduced_cmd(t, H, None)[0] == 0 and not any("actions/jobs" in c for c in calls))
    running = {"name": SELFTESTS, "id": 12, "status": "in_progress", "conclusion": None}
    t, calls = world([fast, job(11, "success"), running], {})
    rc, line = classify_cmd(t, H, 7, False)
    check("a head job still running (a hang before its timeout) is WAIT under classify --pr (rc 3), never GREEN",
          rc == 3 and line.startswith(f"WAIT {H}") and introduced_cmd(t, H, None)[0] == 3
          and not any("actions/jobs" in c for c in calls))
    t, _ = world([fast], {})
    check("null: a head with no instrument-self-tests run (the prelude skipped it) is GREEN",
          classify_cmd(t, H, 7, False)[0] == 0)
    for why, w in (("the head's job concluded cancelled", ([fast, job(11, "cancelled")], {11: hang})),
                   ("the head's job concluded startup_failure", ([fast, job(11, "startup_failure")], {})),
                   ("a red head job with no red step", ([fast, job(11)], {11: green}))):
        t, _ = world(*w)
        try:
            classify_cmd(t, H, 7, False)
            closed = False
        except Stop as s_:
            closed = s_.step == "selftests"
        check(f"fail closed: {why} is a Stop (rc 2), never a clean read", closed)


def _inherited_step_self_test(check) -> None:
    """D13-s2-01: a SELFTESTS step the diff's scope reaches and red at the head is
    inherited when the same step is red in main's latest concluded job, and
    INTRODUCED on every other reading of main. Driven through `introduced` and
    `classify --pr`; an ordinary required check is read as before."""
    H, B = "1" * 40, "2" * 40
    M = [c * 40 for c in "abcd"]  # main's pushes, newest first
    wf, table = selftest_scope_fixture()
    red = [{"name": "census", "conclusion": "failure"}, {"name": "render", "conclusion": "success"}]
    both = [{"name": "census", "conclusion": "failure"}, {"name": "render", "conclusion": "failure"}]
    other = [{"name": "census", "conclusion": "success"}, {"name": "render", "conclusion": "failure"}]

    def job(i, concl="failure"):
        return {"name": SELFTESTS, "id": i, "status": "completed" if concl else "in_progress", "conclusion": concl}

    def world(main, jobs, head=red, head_concl="failure", diff="M\ttools/census.py\n", listed=True):
        """<main>: the SELFTESTS runs at each of main's pushes, None an unreadable listing."""
        calls: list = []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            if argv[:2] == ["git", "merge-base"]:
                return 0, B + "\n"
            if argv[:2] == ["git", "diff"]:
                return 0, diff
            if argv[:2] == ["git", "show"]:
                return 0, (wf if argv[2].endswith(".yml") else table)
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "fast")
            if "actions/workflows/ci.yml/runs?branch=main&event=push" in a:
                return (0, json.dumps(M[:len(main)])) if listed else (1, "HTTP 502")
            if f"commits/{H}/check-runs" in a:
                return 0, "\n".join(json.dumps(r) for r in (job(11, head_concl), {
                    "name": "fast", "id": 5, "status": "completed", "conclusion": "success"}))
            for x, runs in zip(M, main):
                if f"commits/{x}/check-runs?check_name=" in a:
                    return (1, "HTTP 502") if runs is None else (0, runs if isinstance(runs, str) else json.dumps(runs))
            m = re.search(r"actions/jobs/(\d+)", a)
            if m:
                st = {11: head, **jobs}.get(int(m.group(1)))
                return (1, "HTTP 404") if st is None else (0, json.dumps(st))
            return 1, "unexpected"
        return Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run, sleep=lambda s: None), calls

    def names(*a, **k):
        t, calls = world(*a, **k)
        rc, out = introduced_cmd(t, H, None)
        return rc, [x[len("INTRODUCED "):] for x in out.splitlines() if x.startswith("INTRODUCED ")], out, calls

    t, _ = world([[job(21)]], {21: red})
    rc, got, out, calls = names([[job(21)]], {21: red})
    check("D13-s2-01: a reached step red at the head and at the same step of main's latest concluded job is "
          "inherited (introduced rc 0, classify --pr GREEN), the summary naming the step and main's job",
          rc == 0 and got == [] and classify_cmd(t, H, 7, False)[0] == 0 and "red on main too (job 21): census" in out)
    check("D13-s2-01 cost: one listing, one check-run read per push walked, two job-step reads",
          sum("ci.yml/runs?" in c for c in calls) == 1 and sum("check-runs?check_name=" in c for c in calls) == 1
          and sum("actions/jobs/" in c for c in calls) == 2)
    check("D13-s2-01: of two reached reds only the one main shares is inherited",
          names([[job(21)]], {21: red}, head=both, diff="M\ttools/census.py\nM\ttools/render.py\n")[1] == ["render"])
    for why, a, k in (
            ("green on main", ([[job(21, "success")]], {21: [dict(x, conclusion="success") for x in red]}), {}),
            ("red on main at another step", ([[job(21)]], {21: other}), {}),
            ("no push of main listed", ([], {}), {}),
            ("the listing of main's pushes unreadable", ([[job(21)]], {21: red}), {"listed": False}),
            ("no concluded job on main (cancelled, skipped, running, none)",
             ([[job(21, "cancelled")], [job(22, "skipped")], [job(23, None)], []], {21: red, 22: red, 23: red}), {}),
            ("main's concluded job unreadable", ([[job(21)]], {}), {}),
            ("a newer push's check runs unreadable: an older red is not read past it",
             ([None, [job(22)]], {22: red}), {}),
            ("a newer push's check runs no JSON", (["<html>", [job(22)]], {22: red}), {}),
            ("a newer push's check runs no list", (["{}", [job(22)]], {22: red}), {}),
            ("main's latest concluded job green, an older one red",
             ([[job(21, "success")], [job(22)]], {21: [], 22: red}), {})):
        check(f"D13-s2-01 null: {why} stays INTRODUCED", names(*a, **k)[1] == ["census"])
    check("D13-s2-01: a cancelled, a skipped and a running job on main are walked past to the one that concluded",
          names([[job(21, "cancelled")], [job(22, "skipped")], [job(23, None)], [job(24)]], {24: red})[0] == 0)
    check("D13-s2-01: the latest concluded job of one push is read (highest id), a re-run in flight walked past",
          names([[job(21, "success"), job(22), job(23, None)]], {21: [], 22: red})[0] == 0)
    hang = [{"name": "census", "conclusion": "cancelled"}, {"name": "render", "conclusion": "skipped"}]
    check("D13-s2-01: a head timeout stays INTRODUCED over a step main shares, the steps after it being unread",
          names([[job(21, "timed_out")]], {21: hang}, head=hang, head_concl="timed_out")[1] == [JOB_TIMED_OUT])
    for why, a, k in (("a green head", ([[job(21)]], {21: red}), {"head_concl": "success"}),
                      ("a red the diff does not reach", ([[job(21)]], {21: red}), {"diff": "M\ttools/hang.py\n"})):
        rc, _, _, calls = names(*a, **k)
        check(f"D13-s2-01 cost: {why} reads nothing of main", rc == 0 and not any("ci.yml/runs?" in c for c in calls))
    import head_ready as hr
    check("D13-s2-01 null: an ordinary check red at the head and on main is inherited, as before",
          hr.class_red("fast", "failure", {"fast": "red"}) == hr.INHERITED)


def _stale_verdict_self_test(check) -> None:
    """P393 (R10-TRAIN-STALE-VERDICT-GUARD): a merge verdict at <head> whose
    dispatch is older than a blocked verdict's at the same head is refused by
    `posted_verdict`, so by the queue builder and `admit_add` alike. The bus is a
    stubbed verdict/7 history; bus.sh's registry is a real file under a
    temporary HPO_BUS_STATE."""
    sys.modules.setdefault("merge_train", sys.modules[__name__])
    import proof_watch
    login, vid = (lambda a: (sorted(a[0])[0], a[1]))(proof_watch.verdict_allowlist(ROOT / "tools/pr/app_approve.sh"))
    H, OTHER, T, BC, MC = "1" * 40, "3" * 40, "7" * 40, "b" * 40, "a" * 40
    NM, NB = "a" * 32, "b" * 32
    tmp = tempfile.TemporaryDirectory()

    calls: list = []

    def world(registry=None, blocked_head=H, blocked_nonce=NB, merge_nonce=NM, log_code=0, fetch_code=0):
        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(argv)
            if argv[:2] == ["git", "fetch"]:
                # a successful fetch may still print (a redirect warning): its exit code decides
                return (fetch_code, "fatal: couldn't find remote ref" if fetch_code else "warning: redirecting to https://x/")
            if argv[:2] == ["git", "ls-remote"]:
                return 0, f"{T}\trefs/heads/verdict/7\n"
            if argv[:2] == ["gh", "api"] and "/comments" in a:
                return 0, _jl([{"id": 42, "created_at": "2026-11-06T23:00:00Z",
                                        "user": {"login": login, "id": vid},
                                        "body": f"Fix review: merge {H}\n\nbus: verdict/7 at {T}, confirmed\n"}])
            if argv[:2] == ["git", "log"]:  # verdict/7, newest first: the merge tip over a blocked one
                return (log_code, "fatal: bad object" if log_code else
                        f"{T}\x00verdict: #7 Fix review: merge {H}\n"
                        f"{BC}\x00verdict: #7 Fix review: blocked {blocked_head} tests: red\n"
                        f"{MC}\x00verdict: #7 Fix review: merge {OTHER}\n")
            if argv[:2] == ["git", "show"] and argv[2].endswith(":VERDICT.md"):
                n = {T: merge_nonce, BC: blocked_nonce}.get(argv[2].split(":")[0])
                # A finding quoting the OTHER verdict's nonce in prose (PR 2465's shape) is not this one's.
                quote = f"- a note on round 2's `bus-nonce: {NB if n != NB else NM}` line\n"
                return (0, f"Fix review: x\n\n{quote}\nbus-nonce: {n}\n") if n else (0, f"Fix review: x\n\n{quote}")
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps({"state": "OPEN", "baseRefName": "main", "headRefOid": H, "mergeStateStatus": "CLEAN"})
            if "check-runs" in a:
                return 0, json.dumps({"name": "fast", "status": "completed", "conclusion": "success"}) + "\n" + json.dumps({"name": "pr-contract", "status": "completed", "conclusion": "success"})
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n")
            if argv[:2] == ["git", "diff"]:
                return 0, f"a.py\n{ROW_DIR}/7.md"
            if "--corpus-filter" in a:  # admit_add's policy read: no fixture file is policy
                return 0, "\n".join(f for f in (stdin or "").split() if f == "CLAUDE.md")
            return 0, ""
        d = Path(tempfile.mkdtemp(dir=tmp.name))
        if registry is not None:
            (d / "dispatched").write_text("".join(ln + "\n" for ln in registry))
        return run, d

    def posted(**w):
        run, d = world(**w)
        was = os.environ.get("HPO_BUS_STATE")
        os.environ["HPO_BUS_STATE"] = str(d)
        try:
            t = Train("o/r", Path("."), None, "", (), 1, run=run, log=lambda m: None)
            return t.posted_verdict(7, T, ({login}, vid)), t.admit_add({"pr": 7, "verdict": H, "verdict_comment": "42"})
        finally:
            if was is None:
                os.environ.pop("HPO_BUS_STATE", None)
            else:
                os.environ["HPO_BUS_STATE"] = was

    rec = lambda n, at, h=H: f"7 {h} cmsg_R {n} {at} opus"  # noqa: E731  bus.sh dispatch's six fields
    stale, stale_add = posted(registry=[rec(NM, "2026-11-06T20:50:26Z"), rec(NB, "2026-11-06T22:13:28Z")])
    check("stale verdict: STALE -- a merge verdict dispatched before a blocked verdict at the same head is refused "
          "(PR 3232's times), by posted_verdict and as admit_add's `verdict` rule",
          isinstance(stale, str) and stale.startswith("stale merge verdict:") and "aaaaaaaa" in stale
          and "bbbbbbbb" in stale and (stale_add or "").startswith("verdict: stale merge verdict:"))
    later, later_add = posted(registry=[rec(NB, "2026-11-06T22:13:28Z"), rec(NM, "2026-11-06T23:40:00Z")])
    check("stale verdict: LATER (null control) -- the merge verdict's dispatch after the blocked one's is admitted",
          later == (H, "42") and later_add is None)
    same, same_add = posted(registry=[], blocked_nonce=NM)
    check("stale verdict: SAME (null control) -- one nonce posted both verdicts, admitted with no dispatch time read",
          same == (H, "42") and same_add is None)
    for name, w in (("the merge verdict's nonce has no registry record", {"registry": [rec(NB, "2026-11-06T22:13:28Z")]}),
                    ("the blocked verdict's nonce has no registry record", {"registry": [rec(NM, "2026-11-06T20:50:26Z")]}),
                    ("a pre-R10-ORCH-DISPATCH-REG record stops at the nonce",
                     {"registry": [f"7 {H} cmsg_R {NM}", rec(NB, "2026-11-06T22:13:28Z")]}),
                    ("a mint before the utc field is not dated by a later --nonce re-record",
                     {"registry": [f"7 {H} cmsg_R {NM}", rec(NM, "2026-11-06T23:40:00Z"),
                                   rec(NB, "2026-11-06T22:13:28Z")]}),
                    ("a malformed time is no time", {"registry": [rec(NM, "2026-11-06T25:61:00Z"),
                                                                 rec(NB, "2026-11-06T22:13:28Z")]}),
                    ("no registry file on this machine", {"registry": None}),
                    ("the blocked verdict carries no bus-nonce", {"registry": [rec(NM, "2026-11-06T23:40:00Z")],
                                                                  "blocked_nonce": None}),
                    ("a record at another head is not this nonce's dispatch",
                     {"registry": [rec(NM, "2026-11-06T23:40:00Z", OTHER), rec(NB, "2026-11-06T22:13:28Z")]})):
        got = posted(**w)[0]
        check(f"stale verdict: a missing dispatch time is refused with its reason ({name})",
              isinstance(got, str) and got.startswith("stale merge verdict undecidable:"))
    tie = posted(registry=[rec(NM, "2026-11-06T22:13:28Z"), rec(NB, "2026-11-06T22:13:28Z")])[0]
    tie_later = posted(registry=[rec(NB, "2026-11-06T22:13:28Z"), rec(NM, "2026-11-06T22:13:28Z")])[0]
    check("stale verdict: a same-second tie is ordered by the registry's append order (refused, then admitted)",
          isinstance(tie, str) and tie.startswith("stale merge verdict:") and tie_later == (H, "42"))
    skew = posted(registry=[rec(NB, "2026-11-06T22:13:28Z"), rec(NM, "2026-11-06T20:50:26Z")])[0]
    check("stale verdict: the dispatch time decides, not the registry's line order (a merge dispatch recorded "
          "after the blocked one but timed before it is refused)",
          isinstance(skew, str) and skew.startswith("stale merge verdict:"))
    calls.clear()
    other = posted(registry=None, blocked_head=OTHER)[0]
    check("stale verdict: a blocked verdict at another head is not this head's finding (admitted, no nonce read)",
          other == (H, "42") and any(c[:2] == ["git", "log"] for c in calls)  # the read ran: the null below is not vacuous
          and not any(c[:2] == ["git", "show"] for c in calls))
    unread = posted(registry=[], log_code=128)[0]
    unfetched = posted(registry=[], fetch_code=128)[0]
    check("stale verdict: an unreadable verdict/<pr> history (log or fetch) is refused, never read as no blocked verdict",
          isinstance(unread, str) and "history could not be read" in unread
          and isinstance(unfetched, str) and "could not be read (fetch failed)" in unfetched)
    tmp.cleanup()


def _failed_marker_self_test(check) -> None:
    """culprit() names a red proof's scripts from run.sh's lane report. The
    report's if/else is lifted from tests/run.sh and driven on a crash log and
    a failed-check log, and each printed line goes through FAILED_SCRIPT."""
    src = (ROOT / "tests/run.sh").read_text()
    pat = re.search(r"^SUMMARY_LINE=.*$", src, re.M)
    fn = re.search(r"^ended_before_summary\(\) \{.*?^\}", src, re.M | re.S)
    blk = re.search(r'^ *if ended_before_summary "\$WORKDIR/\$id\.log"; then\n.*?^ *fi$', src, re.M | re.S)
    check("run.sh's lane report still has the SUMMARY_LINE / ended_before_summary / if-else this check lifts",
          bool(pat and fn and blk))
    if not (pat and fn and blk):
        return
    label = "python3 tests/entities.py"
    out: dict[str, str] = {}
    with tempfile.TemporaryDirectory() as tds:
        for kind, body in (("crash", "sampling...\nTraceback\nOSError\n"),
                           ("failed", "  FAIL x\n\n2 of 9 ENTITY CHECKS FAILED\n")):
            Path(tds, f"{kind}.log").write_text(body)
            prog = f'{pat.group(0)}\n{fn.group(0)}\nWORKDIR="$1"; id="$2"; label="$3"; rc=1\n{blk.group(0)}\n'
            r = subprocess.run(["bash", "-e", "-c", prog, "x", tds, kind, label],
                               capture_output=True, text=True)
            out[kind] = r.stdout.strip()
    check("a script that crashed before its summary prints the ENDED BEFORE line, not FAILED",
          out["crash"].startswith(">>> ENDED BEFORE ITS SUMMARY: " + label))
    check("a script that failed a check keeps the plain FAILED line",
          out["failed"] == ">>> FAILED: " + label)
    check("FAILED_SCRIPT names the script from the crash line and from the failed-check line",
          all(FAILED_SCRIPT.findall(out[k]) == ["tests/entities.py"] for k in ("crash", "failed")))


def _queue_self_test(check) -> None:
    """R10-FLOW-AUTOTRAIN: the queue builder over one fixture, and the backstop
    sweep over it -- a stub `add`, then the real train_add with a stub train.
    Every read is stubbed."""
    sys.modules.setdefault("merge_train", sys.modules[__name__])
    tmp = tempfile.TemporaryDirectory()  # every state dir below, removed at the end
    import proof_watch
    import record_row
    login, vid = (lambda a: (sorted(a[0])[0], a[1]))(proof_watch.verdict_allowlist(ROOT / "tools/pr/app_approve.sh"))
    hx = lambda c: c * 40  # noqa: E731
    T = {n: hx(c) for n, c in ((11, "1"), (12, "2"), (13, "3"), (14, "4"), (15, "5"), (16, "6"), (18, "8"), (19, "9"),
                               (20, "a"))}

    def posted(n, first, tip=None, cid=None, who=login, uid=vid, at="2026-10-20T10:00:00Z"):
        return {"id": cid or 1000 + n, "created_at": at, "user": {"login": who, "id": uid},
                "body": f"{first}\n\nevidence\n\nbus: verdict/{n} at {tip or T[n]}, confirmed from r; evidence: e\n"}

    def world(**over):
        w = {
            # gh pr list answers newest first; the queue is oldest first.
            "prs": [{"number": n, "headRefOid": h, "headRefName": b} for n, h, b in (
                (20, hx("f"), "fix/r10-g20"), (19, hx("f"), "fix/r10-g19"), (18, hx("e"), "fix/r10-g18"), (17, hx("d"), "fix/r10-g17"),
                (16, hx("c"), record_row.RECORD_BRANCH), (15, hx("b"), "fix/r10-budget"),
                (14, hx("a"), "fix/r10-g14"), (13, hx("7"), "fix/r10-g13"), (12, hx("0"), "fix/r10-g12"),
                (11, hx("f")[:-1] + "1", "fix/r10-g11"))],
            "comments": {
                11: [posted(11, f"Fix review: merge {hx('f')[:-1]}1")],                  # verdicted at the head
                12: [posted(12, f"Fix review: merge {hx('2')}")],                        # carries to its head
                13: [posted(13, f"Fix review: merge {hx('3')}")],                        # the carry refuses
                14: [posted(14, f"Fix review: merge {hx('a')}", at="2026-10-19T09:00:00Z", cid=1),
                     posted(14, f"Fix review: blocked {hx('a')} tests: red at the head")],  # newest is blocked
                15: [posted(15, f"Fix review: merge {hx('b')}")],                        # a budget head
                16: [posted(16, f"Fix review: merge {hx('c')}")],                        # the record PR
                18: [posted(18, f"Fix review: merge {hx('e')}", tip=hx("7"))],           # tip not yet posted
                19: [posted(19, f"Fix review: merge {hx('f')}", who="tvofi")],           # the App's id, not its login
                20: [posted(20, f"Fix review: merge {hx('f')}", uid=1)],                 # its login, not its id
            },
            "files": {15: "tests/structure_budgets.json\n"},
            "carry": {(hx("2"), hx("0")): "CARRY: yes " + hx("2") + " -> " + hx("0") + ": main merges only",
                      (hx("3"), hx("7")): "app_approve: REFUSE: the branch's own diff differs"},
        }
        w["tips"] = {n: t for n, t in T.items()}
        w.update(over)
        return w

    def fake(w):
        calls = []

        def run(argv, cwd=ROOT, stdin=None):
            calls.append(argv)
            a = " ".join(argv)
            if argv[:3] == ["gh", "pr", "list"]:
                return w.get("list", (0, json.dumps(w["prs"])))
            if argv[:3] == ["git", "fetch", "-q"] and w.get("fetch_fail"):  # same_tree_posting's fetch
                return 128, f"fatal: couldn't find remote ref {argv[-1]}"
            if argv[:3] == ["git", "merge-base", "--is-ancestor"]:  # same_tree_posting's reads
                return (0, "") if (argv[3], argv[4]) in w.get("anc", ()) else (1, "")
            if argv[:2] == ["git", "rev-parse"] and argv[2].endswith("^{tree}"):
                return 0, w.get("trees", {}).get(argv[2][:-7], "tree-of-" + argv[2][:-7])
            if argv[:2] == ["git", "ls-remote"]:  # the whole bus, or admit_add's one verdict/<pr>
                return w.get("ls", (0, "".join(f"{t}\trefs/heads/verdict/{n}\n" for n, t in w["tips"].items()
                                               if argv[-1] in ("refs/heads/verdict/*", f"refs/heads/verdict/{n}"))))
            if argv[:3] == ["gh", "pr", "view"]:  # admit_add's read of the head
                h = next((p["headRefOid"] for p in w["prs"] if str(p["number"]) == argv[3]), "")
                return 0, json.dumps({"state": "OPEN", "baseRefName": "main", "headRefOid": h, "mergeStateStatus": "CLEAN"})
            if "check-runs" in a:
                return 0, json.dumps({"name": "fast", "status": "completed", "conclusion": "success"}) + "\n" + json.dumps({"name": "pr-contract", "status": "completed", "conclusion": "success"})
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n")
            if argv[:2] == ["gh", "api"] and "/comments" in a:
                n = int(a.split("/issues/")[1].split("/")[0])
                return 0, _jl(w["comments"].get(n, []))
            if "--carry" in argv:
                i = argv.index("--carry")
                return 0, w["carry"].get((argv[i + 1], argv[i + 2]), "app_approve: REFUSE: unknown pair")
            if argv[:2] == ["git", "diff"]:  # the builder reads no files; admit_add reads the row
                n = next((p["number"] for p in w["prs"] if p["headRefOid"] == argv[-1]), 0)
                return 0, w["files"].get(n, "") + f"{ROW_DIR}/{n}.md\n"
            if "--corpus-filter" in a:  # admit_add's policy read: no fixture head is policy
                return 0, "\n".join(f for f in (stdin or "").split() if f == "CLAUDE.md")
            return 0, ""
        return run, calls

    def build(w):
        run, calls = fake(w)
        lines = []
        t = Train("o/r", Path(tempfile.mkdtemp(dir=tmp.name)), None, "", (), 1, run=run, sleep=lambda s: None, log=lines.append)
        try:
            return t.build_queue(), lines, calls, t
        except Stop as s:
            return s, lines, calls, t

    want = [{"pr": 11, "verdict": hx("f")[:-1] + "1", "verdict_comment": "1011"},
            {"pr": 12, "verdict": hx("2"), "verdict_comment": "1012"},
            {"pr": 15, "verdict": hx("b"), "verdict_comment": "1015"}]
    q, lines, calls, _ = build(world())
    left = {int(ln.split()[1].strip("#:")): ln for ln in lines if ln.startswith("LEFT #")}
    check("queue: the fixture builds exactly #11 (verdict at the head), #12 (carried) and #15 (a budget head), "
          "oldest first, each with its verdict comment's id", q == want)
    check("queue: a head the carry refuses is left, with the carry's own line (#13)",
          "does not carry" in left.get(13, "") and "branch's own diff differs" in left.get(13, ""))
    check("queue: a newest verdict that is blocked is left, though an older one was merge (#14)",
          "is blocked" in left.get(14, ""))
    check("queue: the record pull request is left to --bot-prs (#16)", "--bot-prs merges it" in left.get(16, ""))
    check("queue: no verdict/<pr> on the bus is left (#17)", "no confirmed verdict" in left.get(17, ""))
    check("queue: a newest posted verdict that is not the bus tip waits (#18: confirmed, not posted)",
          "not verdict/18's tip" in left.get(18, ""))
    # Carry 4: bus.sh posts once per `<pr> <tree>`, so a same-tree commit appended after the
    # posting stands for the posted one; a different tree, or a non-descendant, still waits.
    def posted_for(tip, **over):
        wd = world(comments={18: [posted(18, f"Fix review: merge {hx('e')}", tip=hx("7"))]}, **over)
        tt = Train("o/r", Path(tempfile.mkdtemp(dir=tmp.name)), None, "", (), 1, run=fake(wd)[0], log=lambda m: None)
        return tt.posted_verdict(18, tip, ({login}, vid))
    t_new = hx("9")
    same = posted_for(t_new, anc={(hx("7"), t_new)}, trees={hx("7"): "T1", t_new: "T1"})
    diff = posted_for(t_new, anc={(hx("7"), t_new)}, trees={hx("7"): "T1", t_new: "T2"})
    nonanc = posted_for(t_new, anc=set(), trees={hx("7"): "T1", t_new: "T1"})
    check("queue: a tip one same-tree descendant commit after the commented sha is queued with the same head and comment id",
          same == (hx("e"), "1018"))
    check("queue: null controls -- a tip whose tree differs (#18's case), and a same-tree commit that does not descend "
          "from the commented sha, still wait",
          isinstance(diff, str) and "not verdict/18's tip" in diff and isinstance(nonanc, str) and "not verdict/18's tip" in nonanc)
    unfetched = posted_for(t_new, anc={(hx("7"), t_new)}, trees={hx("7"): "T1", t_new: "T1"}, fetch_fail=True)
    check("queue: null control -- the same same-tree descendant waits when `git fetch origin verdict/<n>` fails "
          "(the commented sha's objects are not known to be here)",
          isinstance(unfetched, str) and "not verdict/18's tip" in unfetched)
    check("queue: a merge comment under another login is no verdict, though it carries the App's id (#19)",
          "not posted" in left.get(19, ""))
    check("queue: a merge comment under the App's login and another id is no verdict (#20)",
          "not posted" in left.get(20, ""))
    check("queue: the budget head is queued for the batch's serial route -- the builder reads no file",
          not any(c[:2] == ["git", "diff"] for c in calls))
    check("queue: the carry is asked only where the verdict is not the head (#12, #13)",
          sorted(c[c.index("--carry") + 1][:1] for c in calls if "--carry" in c) == ["2", "3"])
    # R10-FLOW-AUTOTRAIN-R2: the grammar is proof_watch's, read at the call. A
    # grammar swapped there must move the queue; a copy inlined here would not.
    keep_rx = proof_watch.VERDICT_MERGE
    proof_watch.VERDICT_MERGE = re.compile(keep_rx.pattern.replace(" merge ", " MERGE "))
    try:
        upper = build(world(comments={**world()["comments"],
                                      11: [posted(11, f"Fix review: MERGE {hx('f')[:-1]}1")]}))[0]
        lower = build(world())[0]
    finally:
        proof_watch.VERDICT_MERGE = keep_rx
    check("queue: the verdict grammar is proof_watch.parse_verdict's, not a copy -- a grammar swapped there "
          "admits #11 under it and leaves #11 under the old spelling",
          isinstance(upper, list) and upper[:1] == want[:1]
          and isinstance(lower, list) and not any(e["pr"] == 11 for e in lower))
    for name, over in (("pull request list", {"list": (1, "HTTP 502")}),
                       ("verdict bus listing", {"ls": (128, "fatal: unreachable")})):
        got = build(world(**over))[0]
        check(f"queue: an unreadable {name} stops the builder (no queue from a failed read)",
              isinstance(got, Stop) and got.step == "queue")

    def swept(w, state, rcs=None, events=None):
        """One sweep over the fixture with a stub `add` answering rc by pr."""
        run, calls = fake(w)
        lines, added = [], []

        def add(t, item, argv, ready=None):
            added.append((item["pr"], argv))
            w.setdefault("ready_seen", []).append([e["pr"] for e in ready or ()])
            return (rcs or {}).get(item["pr"], 0)
        t = Train("o/r", state, None, "", (), 1, run=run, sleep=lambda s: None, log=lines.append)
        led = state / "ledger"
        led.mkdir(exist_ok=True)
        if events is not None:
            (led / "events.tsv").write_text("".join("\t".join(r) + "\n" for r in events))
        return sweep(t, ["train.sh"], add=add, ledger_log=str(led / "cloud-relay.log")), lines, calls, added

    # Carry 14 (batch by default): an `add` that starts a train starts it over every
    # ready pull request -- one train, one batch -- and over the entry alone only
    # when it is the one ready. The sweep hands its own queue in (no second read).
    def started(ready, pr=12, read=None):
        with tempfile.TemporaryDirectory() as d:
            launched, sl = [], []

            def launch(argv, state):
                launched.append(json.loads(Path(argv[argv.index("--queue") + 1]).read_text()))
                return 4242, ""
            ts_ = Train("o/r", Path(d), None, "", (), 1, run=read or (lambda *a, **k: (0, "")), log=sl.append)
            ts_.admit_add = lambda item: None
            rc_ = train_add(ts_, {"pr": pr, "verdict": hx(str(pr % 10))}, ["train.sh"], launch=launch, settle=0,
                            ready=ready)
            return rc_, [[int(e["pr"]) for e in q] for q in launched], sl
    three = [{"pr": n, "verdict": hx(str(n % 10)), "verdict_comment": str(1000 + n)} for n in (11, 12, 15)]
    rc3, launched3, sl3 = started(three)
    check("carry 14: three ready pull requests and no live train -> `add` starts ONE train whose first batch is "
          "all three (STARTED over #11 #12 #15)",
          rc3 == 0 and len(launched3) == 1 and sorted(launched3[0]) == [11, 12, 15]
          and any(x.startswith("STARTED train.sh pid 4242 over") and all(f"#{n}" in x for n in (11, 12, 15))
                  for x in sl3))
    rc1, launched1, _ = started([three[1]])
    check("carry 14 null: exactly one ready (the add's own) -> a batch of one", rc1 == 0 and launched1 == [[12]])
    rcr, launchedr, slr = started(None, read=lambda *a, **k: (1, "HTTP 502"))
    check("carry 14: an unreadable queue at the start still starts the add's entry, logged BATCH-READ",
          rcr == 0 and launchedr == [[12]] and any(x.startswith("BATCH-READ queue:") for x in slr))
    rcq, launchedq, _ = started(None, read=fake(world())[0])
    check("carry 14: with no queue handed in, the add reads build_queue itself (the fixture's #11 #12 #15)",
          rcq == 0 and len(launchedq) == 1 and sorted(launchedq[0]) == [11, 12, 15])

    # Carry 15 (record PRs ride the stamp): a record pull request is HELD-FOR-STAMP
    # outside a stamp's queue and add; a production one is not; at the stamp every
    # held record joins one queue, so one batch.
    rec_files = [{"path": "dev/programme/delivery/12.md"}, {"path": "dev/programme/triage/s6-batch1.md"}]
    def recw():
        wr = world()
        for p_ in wr["prs"]:
            p_["files"] = rec_files if p_["number"] in (12, 15) else [{"path": "tools/x.py"}, rec_files[0]]
        return wr
    held_lines = build(recw())[1]
    q_plain = build(recw())[0]
    run_s, _ = fake(recw())
    ts_s = Train("o/r", Path(tempfile.mkdtemp(dir=tmp.name)), None, "", (), 1, run=run_s, log=lambda m: None,
                 stamp=True)
    q_stamp = ts_s.build_queue()
    check("carry 15: outside a stamp, the record pull requests (#12, #15: every path a record) are HELD-FOR-STAMP "
          "and queued for nobody; the production one (#11, a record row beside code) is queued (null control)",
          [e["pr"] for e in q_plain] == [11]
          and [x.split(":")[0] for x in held_lines if x.startswith("HELD-FOR-STAMP")]
          == ["HELD-FOR-STAMP #12", "HELD-FOR-STAMP #15"])
    check("carry 15: a stamp's queue (--stamp) holds nothing: every held record joins the one queue the stamp's "
          "train merges as one batch", [e["pr"] for e in q_stamp] == [11, 12, 15])

    def stamp_add(paths, stamp):
        with tempfile.TemporaryDirectory() as d:
            sl, launched = [], []
            tr = Train("o/r", Path(d), None, "", (), 1, log=sl.append, stamp=stamp,
                       run=lambda argv, cwd=ROOT, stdin=None: (0, "\n".join(paths)) if "files" in argv else (0, ""))
            tr.admit_add = lambda item: None
            rc_ = train_add(tr, {"pr": 31, "verdict": hx("3")}, ["train.sh"], settle=0, ready=[],
                            launch=lambda argv, st: (launched.append(argv), (77, ""))[1])
            return rc_, sl, len(launched)
    rec_paths = ["dev/programme/delivery/31.md", "dev/programme/HANDOVER.md"]
    check("carry 15 at add: a record pull request added between stamps is HELD-FOR-STAMP, rc 0, nothing started; "
          "a production one starts its train (null); under --stamp the record starts it",
          stamp_add(rec_paths, False)[::2] == (0, 0)
          and stamp_add(rec_paths, False)[1][0].startswith("HELD-FOR-STAMP #31:")
          and stamp_add(["custom_components/x.py", rec_paths[0]], False)[::2] == (0, 1)
          and stamp_add(rec_paths, True)[::2] == (0, 1))
    check("carry 15: record_pr is every path a record and at least one; an empty list is not a record",
          record_pr(rec_paths) and not record_pr([]) and not record_pr(rec_paths + ["tools/x.py"]))

    # Carry 15 at the stamp's launch: the stamp seat's one command (web-stamp.js's
    # stamp step: `merge_train.py sweep --stamp`) over SEVERAL held records starts
    # ONE train whose first batch is every one of them; the same sweep without
    # --stamp starts nothing (null control: the records stay HELD-FOR-STAMP).
    def stamp_launch(stamp):
        wr = world()
        for p_ in wr["prs"]:
            p_["files"] = rec_files
        run_l, _ = fake(wr)
        with tempfile.TemporaryDirectory() as d:
            launched, sl = [], []

            def launch(argv, state):
                launched.append(sorted(int(e["pr"]) for e in json.loads(
                    Path(argv[argv.index("--queue") + 1]).read_text())))
                (Path(d) / QUEUE_OPEN).write_text(f"{os.getpid()}\n")  # the started train is live
                return os.getpid(), ""
            tl = Train("o/r", Path(d), None, "", (), 1, run=run_l, sleep=lambda s: None, log=sl.append,
                       stamp=stamp)
            tl.admit_add = lambda item: None
            led = Path(d) / "ledger"
            led.mkdir()
            rc_ = sweep(tl, ["train.sh"], ledger_log=str(led / "cloud-relay.log"),
                        add=lambda t_, item, argv, ready=None: train_add(t_, item, argv, launch=launch, settle=0,
                                                                         ready=ready))
            return rc_, launched, sl
    rc_sl, launched_sl, sl_sl = stamp_launch(True)
    rc_nl, launched_nl, sl_nl = stamp_launch(False)
    check("carry 15 at the stamp: `sweep --stamp` over three held records (#11 #12 #15, every path a record) "
          "starts ONE train whose first batch is all three; without --stamp it starts none and each is "
          "HELD-FOR-STAMP (null control)",
          rc_sl == 0 and launched_sl == [[11, 12, 15]]
          and rc_nl == 0 and launched_nl == []
          and sorted(x.split(":")[0] for x in sl_nl if x.startswith("HELD-FOR-STAMP"))
          == ["HELD-FOR-STAMP #11", "HELD-FOR-STAMP #12", "HELD-FOR-STAMP #15"])
    if not (rc_sl == 0 and launched_sl == [[11, 12, 15]]):
        print("    DEBUG", rc_sl, launched_sl, sl_sl[-6:], rc_nl, launched_nl, sl_nl[-6:])

    st = Path(tempfile.mkdtemp(dir=tmp.name))
    wq = world()
    rc, lines, calls, added = swept(wq, st)
    check("carry 14: the sweep hands add its own queue, so a started train batches without a second read",
          wq.get("ready_seen") == [[11, 12, 15]] * 3)
    check("sweep: every admitted head is handed to add, oldest first, with the started train's argv",
          rc == 0 and [p for p, _ in added] == [11, 12, 15] and all(a == ["train.sh"] for _, a in added)
          and lines[-1] == "SWEEP DONE: 3 admitted, 3 handed to add, 0 swept before at that head, 0 refused by admit_add")
    rc, lines, calls, added = swept(world(), st)
    check("sweep: EXACTLY ONCE -- a second pass over the same heads hands nothing to add",
          rc == 0 and not added and sum(ln.startswith("SWEPT #") for ln in lines) == 3)
    moved = world(prs=[dict(p, headRefOid=hx("4")) if p["number"] == 11 else p for p in world()["prs"]],
                  comments={**world()["comments"], 11: [posted(11, f"Fix review: merge {hx('4')}")]})
    rc, lines, calls, added = swept(moved, st)
    check("sweep: null control -- a new verdict at a moved head is a new entry, added once",
          rc == 0 and [p for p, _ in added] == [11])
    st = Path(tempfile.mkdtemp(dir=tmp.name))
    rc, lines, calls, added = swept(world(), st, rcs={12: 1})
    again = swept(world(), st)[3]
    check("sweep: an add admit_add refused is counted, not recorded -- the next pass offers it again",
          rc == 0 and lines[-1].endswith("1 refused by admit_add") and [p for p, _ in again] == [12])
    st = Path(tempfile.mkdtemp(dir=tmp.name))
    rc, lines, calls, added = swept(world(), st, rcs={11: 2})
    check("sweep: an add that started no train refuses the sweep (rc 2) at that entry, the rest untried",
          rc == 2 and lines[-1].startswith("SWEEP REFUSED start: #11") and [p for p, _ in added] == [11]
          and not (st / SWEEP_SEEN).exists())
    sl = Path(tempfile.mkdtemp(dir=tmp.name))  # the ledger arms' own state dir
    stop = ["open", "2026-10-24T01:00:00Z", "train-stop", "12", hx("2"), "TRAIN STOPPED #12 ci: red"]
    rc, lines, calls, added = swept(world(), sl, events=[stop])
    check("sweep: an open train-stop in the ledger holds the sweep -- no read, nothing added",
          rc == 0 and lines[-1].startswith("SWEEP HELD: the ledger holds an open train-stop (12 ")
          and not calls and not added)
    rc, lines, calls, added = swept(world(), sl, events=[stop, ["close", "2026-10-24T02:00:00Z", "train-stop",
                                                              "12", hx("2"), "read"]])
    check("sweep: null control -- a closed train-stop holds nothing (the sweep reaches its queue)",
          lines[-1].startswith("SWEEP DONE") and len(added) == 3)
    rc, lines, calls, added = swept(world(), sl, events=[["open", "t", "train-stop", "12"]])
    check("sweep: an unreadable ledger refuses (rc 2), never reads as no obligation",
          rc == 2 and lines[-1].startswith("SWEEP REFUSED ledger") and not added)
    lg = Path(tempfile.mkdtemp(dir=tmp.name))
    (lg / "events.tsv").write_text("\t".join(stop) + "\n")
    got = open_train_stops(str(lg / "cloud-relay.log"))
    (lg / "events.tsv").write_text("\t".join(["open", "t", "train-stop", "12"]) + "\n")
    try:
        open_train_stops(str(lg / "cloud-relay.log"))
        raised = False
    except Exception as e:  # ledger.Unreadable
        raised = type(e).__name__ == "Unreadable"
    check("open_train_stops: the shared stop read returns the open train-stop and raises on a malformed row",
          [ob[1] for ob in got] == ["12"] and raised)
    rc, lines, _, added = swept(world(list=(1, "HTTP 502")), st)
    check("sweep: an unreadable pull request list refuses (rc 2), nothing added",
          rc == 2 and "SWEEP REFUSED queue" in lines[-1] and not added)

    # The sweep through the REAL train_add (THE LIVE QUEUE's lock, admission and
    # one-train rule), over #11 (at its head) and #12 (carried), each rowed.
    def live(w, state, launch):
        run, _ = fake(w)
        lines = []
        t = Train("o/r", state, None, "", (), 1, run=run, sleep=lambda s: None, log=lines.append)
        return sweep(t, ["train.sh"], add=lambda t, e, argv, ready=None: train_add(t, e, argv, launch=launch, settle=0.3,
                                                                   ready=ready),
                     ledger_log=str(state / "ledger" / "cloud-relay.log")), lines
    sleepers: list = []
    starts: list = []

    def launch(argv, state):
        starts.append(argv)
        p = subprocess.Popen(["sleep", "60"])
        sleepers.append(p)
        (state / "train.pid").write_text(f"{p.pid}\n")
        return p.pid, ""
    two = world(prs=[p for p in world()["prs"] if p["number"] in (11, 12)])
    try:
        st = Path(tempfile.mkdtemp(dir=tmp.name))
        rc, lines = live(two, st, launch)
        queued = json.loads(Path(starts[0][starts[0].index("--queue") + 1]).read_text()) if starts else []
        check("sweep, no train live: ONE train starts over BOTH missed heads in its first batch (carry 14: batch "
              "by default); the second add finds #12 pending in it, ALREADY -- never a second train",
              rc == 0 and len(starts) == 1 and [e["pr"] for e in queued] == [11, 12]
              and spool_read(st)[0] == []
              and any(ln.startswith("STARTED train.sh") for ln in lines)
              and any(ln.startswith("ALREADY #12:") for ln in lines))
        rc, lines = live(two, st, launch)
        check("sweep, a train live: the next pass adds nothing and starts nothing (exactly once)",
              rc == 0 and len(starts) == 1 and spool_read(st)[0] == [])
        st = Path(tempfile.mkdtemp(dir=tmp.name))
        busy = subprocess.Popen(["sleep", "60"])
        sleepers.append(busy)
        (st / QUEUE_OPEN).write_text(f"{busy.pid}\n")  # a train in proof holds the queue
        rc, lines = live(two, st, launch)
        check("sweep while a batch is in proof: both missed heads land in the spool -- the NEXT batch -- "
              "and no train starts beside it", rc == 0 and len(starts) == 1
              and [e["pr"] for e in spool_read(st)[0]] == [11, 12])
    finally:
        for p in sleepers:
            p.kill()
            p.wait()
    # The CLI: `sweep` and `add --auto` hand the bare-launch train (RECOMMENDED by default) to the same seam.
    g, seen_argv = globals(), []
    real_sweep, real_add = g["sweep"], g["train_add"]
    g["sweep"] = lambda t, argv, **kw: seen_argv.append(("sweep", t.mandate, argv)) or 0
    g["train_add"] = lambda t, item, argv, **kw: seen_argv.append(("add", item, argv)) or 0
    loop_env_keys = ("HPO_LOOP_LEASE", "HPO_LOOP_OWNER", "HPO_LOOP_END_TIME", "HPO_LOOP_EFFECT",
                     "HPO_LOOP_PINNED_HEAD", "HPO_LOOP_HEAD_REF", "HPO_LOOP_LIVE_HEAD", "HPO_STATE_DIR")
    saved_loop = {k: os.environ.pop(k, None) for k in loop_env_keys}
    try:
        rc1 = main(["sweep", "--state-dir", tmp.name, "--mandate", "M", "--repo", "o/r"])
        rc2 = main(["add", "7", hx("1"), "--state-dir", tmp.name, "--repo", "o/r", "--auto"])
        rc3 = main(["add", "7", hx("1"), "--state-dir", tmp.name, "--repo", "o/r", "--auto", "--", "--overlap"])
        want_argv = auto_train_argv("o/r", tmp.name, "M")
        bare_no_m = auto_train_argv("o/r", tmp.name, None)
        os.environ["HPO_LOOP_LEASE"] = str(Path(tmp.name) / "l.json")
        lease_argv = auto_train_argv("o/r", tmp.name, None)
        os.environ.pop("HPO_LOOP_LEASE", None)
    finally:
        g["sweep"], g["train_add"] = real_sweep, real_add
        for k, v in saved_loop.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    def _strip_end(a: "list[str]") -> "list[str]":
        if "--end-time" in a:
            j = a.index("--end-time")
            return [*a[:j + 1], "<END>", *a[j + 2:]]
        return a
    check("sweep's CLI: one sweep under the mandate, its started train a bare hand launch of train.sh "
          "carrying a loop lease (--repo --state-dir --mandate plus lease, no batch flag: RECOMMENDED is train.sh's default)",
          rc1 == 0 and seen_argv[0][0] == "sweep" and seen_argv[0][1] == "M"
          and _strip_end(seen_argv[0][2]) == _strip_end(want_argv)
          and want_argv[1].endswith("tools/audit/seat/train.sh")
          and want_argv[2:8] == ["--repo", "o/r", "--state-dir", tmp.name, "--mandate", "M"]
          and "--owner-session" in want_argv and "--end-time" in want_argv and "--sign-of-effect" in want_argv
          and bare_no_m[2:6] == ["--repo", "o/r", "--state-dir", tmp.name]
          and lease_argv[2:] == ["--repo", "o/r", "--state-dir", tmp.name, "--lease", str(Path(tmp.name) / "l.json")]
          and not any(f in want_argv for f in RECOMMENDED))
    # P312: the spool drains priority (HOTFIX) entries first, then critical-path, then arrival order.
    def drain312(entries, cp=("cp",)):
        heads = {1: "plain", 2: "plain", 3: "cp", 4: "plain"}
        def run(argv, cwd=ROOT, stdin=None):
            return 0, heads[int(argv[3])] + "\n"
        with tempfile.TemporaryDirectory() as dd:
            t = Train("o/r", Path(dd), None, "", (), 1, run=run, log=lambda m: None,
                      critical=lambda it: it["branch"] in cp)
            return [e["pr"] for e in t.drain_order(entries)]
    mk312 = lambda *prs, **kw: [{"pr": n, **({"priority": True} if n in kw.get("prio", ()) else {})} for n in prs]
    check("P312: a spool holding a non-priority entry (#1) ahead of a HOTFIX entry (#4) drains the HOTFIX first",
          drain312(mk312(1, 4, prio=(4,))) == [4, 1])
    check("P312: priority, then critical path, then arrival: #4 (priority), #3 (critical), #1, #2",
          drain312(mk312(1, 2, 3, 4, prio=(4,))) == [4, 3, 1, 2])
    # Owner rulings tvofi 2026-11-07 (triage P420) and 2026-11-08: priority or front,
    # then outside and critical as one rank in arrival order, then the rest.
    def drain420(entries, out=("out",), cp=("cp",), heads=None):
        heads = heads or {1: "plain", 2: "cp", 3: "out", 4: "plain", 5: "out"}
        def run(argv, cwd=ROOT, stdin=None):
            return 0, heads[int(argv[3])] + "\n"
        with tempfile.TemporaryDirectory() as dd:
            t = Train("o/r", Path(dd), None, "", (), 1, run=run, log=lambda m: None,
                      critical=lambda it: it["branch"] in cp, outside=lambda it: it["branch"] in out)
            return [e["pr"] for e in t.drain_order(entries)]
    check("P420: an outside entry (#3) drains with a critical-path one (#2), in arrival order, behind "
          "a priority one (#4) and ahead of a plain one (#1)",
          drain420(mk312(1, 2, 3, 4, prio=(4,))) == [4, 2, 3, 1]
          and drain420(mk312(1, 3, 2, 4, prio=(4,))) == [4, 3, 2, 1])
    check("P420: outside and critical entries keep arrival order among themselves, ahead of the rest",
          drain420(mk312(1, 2, 3, 5)) == [2, 3, 5, 1])
    check("P420 null: no outside entry orders byte-identically to P312's priority, critical, arrival",
          drain420(mk312(1, 2, 3, 4, prio=(4,)), out=()) == [4, 2, 1, 3])
    # The live read: a fork head (a branch no group claims) maps through resume.pr.
    ros420 = {"groups": [{"group": "R10-OUT", "source": "outside", "resume": {"pr": 31, "branch": "handoff/r10-out"}},
                         {"group": "R10-INT", "resume": {"pr": 32}}]}
    def live420(roster, *items):
        with tempfile.TemporaryDirectory() as dd:
            tl = Train("o/r", Path(dd), None, "", (), 1, run=lambda *a, **k: (0, ""), log=lambda m: None)
            tl.cp_read = (roster, set())
            return [tl._outside(it) for it in items]
    forks = ({"branch": "handoff/r10-out", "pr": 99}, {"branch": "someone:main", "pr": 31},
             {"branch": "someone:main", "pr": 32}, {"branch": "someone:main", "pr": 77}, {"branch": "someone:main"})
    check("P420 _outside: a branch maps to its group, a fork head through resume.pr; an internal group, "
          "an unrecorded pull request and no pull request are not outside",
          live420(ros420, *forks) == [True, True, False, False, False])
    check("P420 _outside: a roster that cannot be read is internal, never outside",
          live420(None, {"branch": "handoff/r10-out", "pr": 31}) == [False])
    check("P420 _outside null: a roster with no source field has no outside entry",
          live420({"groups": [{k: v for k, v in g.items() if k != "source"} for g in ros420["groups"]]}, *forks)
          == [False] * 5)
    # drain_order through the live reader: an entry with no branch of ours (a fork head)
    # keeps its outside rank through `resume.pr`, so the item must carry the pull request.
    def drain_live420(roster, entries, heads):
        def run(argv, cwd=ROOT, stdin=None):
            return 0, heads[int(argv[3])] + "\n"
        with tempfile.TemporaryDirectory() as dd:
            t = Train("o/r", Path(dd), None, "", (), 1, run=run, log=lambda m: None)
            t.cp_read = (roster, set())
            return [e["pr"] for e in t.drain_order(entries)]
    ros_fork = {"groups": [{"group": "R10-F", "source": "outside", "resume": {"pr": 31}}]}
    ent_fork = [{"pr": 7, "branch": "mine"}, {"pr": 31, "branch": "someone:main"}, {"pr": 8, "branch": "mine"}]
    check("P420 drain_order: a fork-head outside entry (#31, branch no group claims) drains first through resume.pr",
          drain_live420(ros_fork, ent_fork, {}) == [31, 7, 8])
    ros_hf = {"groups": [{"group": "R10-F", "source": "outside", "resume": {"pr": 31}},
                         {"group": "R10-HOTFIX-I", "kind": "instrument", "resume": {"pr": 8}}]}
    check("P420 drain_order: a roster hotfix with no --priority flag (#8) drains ahead of an outside entry (#31)",
          drain_live420(ros_hf, ent_fork, {}) == [8, 31, 7])
    check("P420 drain_order null: the same group without a HOTFIX name drains behind the outside entry",
          drain_live420({"groups": [ros_hf["groups"][0], {"group": "R10-I", "kind": "instrument", "resume": {"pr": 8}}]},
                        ent_fork, {}) == [31, 7, 8])
    check("P420 drain_order null: the same entries with no outside group keep arrival order",
          drain_live420({"groups": [{"group": "R10-F", "resume": {"pr": 31}}]}, ent_fork, {}) == [7, 31, 8])
    check("P312 null: no priority and nothing critical keeps arrival order; one entry is untouched",
          drain312(mk312(1, 2, 4), cp=()) == [1, 2, 4] and drain312(mk312(2)) == [2])
    check("RECOMMENDED is the owner's six, each a flag batch accepts",
          set(RECOMMENDED) == {"--overlap", "--approval-carry", "--skip-bad", "--free-holders",
                               "--bot-prs", "--pre-flight"} and len(RECOMMENDED) == 6
          and all(_parser().parse_args(["batch", "q.json", f]) for f in RECOMMENDED))
    check("add --auto (bus.sh's event add): the same started train, the comment left for admit_add to fill; "
          "--auto with `--` flags is refused",
          rc2 == 0 and seen_argv[1][:2] == ("add", {"pr": 7, "verdict": hx("1"), "verdict_comment": None})
          and _strip_end(seen_argv[1][2]) == _strip_end(bare_no_m)
          and rc3 == 2 and len(seen_argv) == 2)
    # B1: drive real launch_detached into real tools/audit/seat/train.sh (with auto_train_argv and with no lease).
    with tempfile.TemporaryDirectory(prefix="mt-b1-") as td:
        b1 = Path(td)
        o, c, st1, hpo = b1 / "o", b1 / "c", b1 / "state", b1 / "hpo"
        sys.path.insert(0, str(ROOT / "tests"))
        from throwaway_git import throwaway_git_init
        throwaway_git_init(o, "-q", "-b", "main")
        (o / "tools/audit/seat").mkdir(parents=True)
        ran = b1 / "child-ran"
        (o / "tools/audit/seat/merge_train.py").write_text(
            f'RECOMMENDED = {RECOMMENDED!r}\nimport pathlib, time\npathlib.Path({str(ran)!r}).touch()\ntime.sleep(20)\n'
        )
        for f in ("toolchain.py", "pr_args.sh"):  # checkout_fresh runs the checkout's own
            (o / "tools/audit/seat" / f).write_bytes((ROOT / "tools/audit/seat" / f).read_bytes())
        subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(o), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fx"], check=True)
        subprocess.run(["git", "-C", str(o), "branch", "toolchain/stable"], check=True)
        subprocess.run(["git", "clone", "-q", str(o), str(c)], check=True)
        (hpo / "venv-ci/bin").mkdir(parents=True)
        py_stub = hpo / "venv-ci/bin/python3"
        py_stub.write_text(f'#!/bin/bash\nexec {sys.executable} "$@"\n')
        py_stub.chmod(0o755)
        st1.mkdir()
        q1 = b1 / "q.json"
        q1.write_text("[]\n")
        saved_b1 = {k: os.environ.pop(k, None) for k in loop_env_keys}
        os.environ["HPO_STATE_DIR"] = str(hpo)
        try:
            argv_ok = auto_train_argv("o/r", st1, None) + ["--checkout", str(c), "--queue", str(q1)]
            pid_ok, err_ok = launch_detached(argv_ok, st1)
            reg_ok = pid_ok > 0 and (hpo / "leases" / f"train-{pid_ok}.json").is_file()
            # train.pid stands before checkout_fresh can still refuse, so only the child's own mark shows a train
            for _ in range(400):
                if ran.exists() or not (pid_ok and pid_alive(pid_ok)):
                    break
                time.sleep(0.05)
            if pid_ok:
                os.kill(pid_ok, signal.SIGTERM)
                for _ in range(400):  # the zombie keeps its number, so its files say when it is done
                    if not (st1 / "train.pid").exists():
                        break
                    time.sleep(0.05)
            cleaned_ok = pid_ok > 0 and not (st1 / "train.pid").exists() and not (hpo / "leases" / f"train-{pid_ok}.json").exists()
            argv_bad = ["bash", str(ROOT / "tools/audit/seat/train.sh"), "--repo", "o/r",
                        "--state-dir", str(st1), "--checkout", str(c), "--queue", str(q1)]
            pid_bad, err_bad = launch_detached(argv_bad, st1)
            if pid_bad:
                os.kill(pid_bad, signal.SIGTERM)
        finally:
            for k, v in saved_b1.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        check("B1 launch_detached -> real train.sh: auto_train_argv starts, its child runs, registers lease, cleans on TERM; no lease refuses",
              ran.exists() and pid_ok > 0 and err_ok == "" and reg_ok and cleaned_ok and pid_bad == 0 and "LEASE REFUSE" in err_bad)
    tmp.cleanup()


def _gate_race_self_test(check) -> None:
    """The train gate race (2026-11-06, #3248's scene): the edit run's gate
    failed at 14:55:47Z by design (gate.py `deferral`) while the code run
    42237558473 was unfinished, its gate check-run listed only at 15:25:55Z.
    `wait_ci` must wait while a sibling run at the head is unfinished and
    still return a red gate once none is."""
    H = "e" * 40
    edit_gate = {"name": "gate", "status": "completed", "conclusion": "failure", "started_at": "2026-11-06T14:55:00Z",
                 "id": 1, "check_suite": {"id": 11}}
    code_gate = {"name": "gate", "status": "completed", "conclusion": "success", "started_at": "2026-11-06T15:25:00Z",
                 "id": 2, "check_suite": {"id": 22}}

    def world(checks, sibs):
        calls: list = []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            if "check-runs" in a:
                cur = checks[min(len(calls_cr), len(checks) - 1)]
                calls_cr.append(1)
                return 0, "\n".join(json.dumps(c) for c in cur)
            if "actions/runs?head_sha=" in a:
                cur = sibs[min(len(calls_sb), len(sibs) - 1)]
                calls_sb.append(1)
                return (cur if isinstance(cur, tuple) else (0, cur))
            return 0, ""
        calls_cr: list = []
        calls_sb: list = []
        return run, calls, calls_sb

    NOW = 1_800_000_000.0

    def wait(checks, sibs, polls=4, wall=None):
        run, calls, calls_sb = world(checks, sibs)
        with tempfile.TemporaryDirectory() as d:
            t = Train("o/r", Path(d), None, "", (), 1, run=run, sleep=lambda s: None, log=lambda s: None, polls=polls,
                      wall=wall or (lambda: NOW))
            return t.wait_ci(H, only=[GATE]), calls_sb
    busy = _jl([{"id": 42237558473, "status": "in_progress"}, {"id": 42237558635, "status": "completed"}])
    done = _jl([{"id": 42237558473, "status": "completed"}, {"id": 42237558635, "status": "completed"}])
    rerun_green = dict(edit_gate, conclusion="success", started_at="2026-11-06T15:26:00Z")
    red, _ = wait([[edit_gate], [edit_gate], [rerun_green, code_gate]], [busy, done, done], polls=5)
    check("a failed gate beside an unfinished sibling run is waited on, then through the cascade re-run's lag, "
          "not returned red (the #3248 scene)", red == [])
    red, _ = wait([[edit_gate]], [busy], polls=3)
    check("a sibling run that never finishes ends as TIMEOUT, bounded by the polls", red == ["TIMEOUT"])
    def iso(ago):
        return datetime.datetime.fromtimestamp(NOW - ago, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    started = lambda st, ago: _jl([{"id": 42237558473, "status": st, "run_started_at": iso(ago)}])
    red, sb = wait([[edit_gate]] * 8 + [[rerun_green, code_gate]],
                   [started("in_progress", CODE_RUN_DEADLINE_SECONDS - 600)] * 7 + [done], polls=3)
    check("carry 4 (1): a STARTED sibling run inside its deadline is waited on past `polls` (#3398: 5863 s, "
          "polls=24 is ~5832 s), not TIMEOUT", red == [] and len(sb) > 3)
    red, _ = wait([[edit_gate]], [started("queued", CODE_RUN_DEADLINE_SECONDS - 600)], polls=3)
    check("carry 4 (1) null: a QUEUED sibling keeps the polls bound (TIMEOUT)", red == ["TIMEOUT"])
    red, sb = wait([[edit_gate]], [started("in_progress", CODE_RUN_DEADLINE_SECONDS + 60)], polls=3)
    check("carry 4 (1) null: a started sibling past its deadline keeps the polls bound (TIMEOUT)",
          red == ["TIMEOUT"] and len(sb) == 3)
    ceiling = max(int(m) for m in re.findall(r"timeout-minutes:\s*(\d+)", (ROOT / ".github/workflows/ci.yml").read_text()))
    check("carry 4 (1): CODE_RUN_DEADLINE_SECONDS is ci.yml's longest job ceiling (timeout-minutes) in seconds, "
          "read from the registered artifact", CODE_RUN_DEADLINE_SECONDS == ceiling * 60)
    with tempfile.TemporaryDirectory() as d:  # the deadline's edges, read directly: [0, CODE_RUN_DEADLINE_SECONDS] inclusive
        tb = Train("o/r", Path(d), None, "", (), 1, run=lambda *a, **k: (0, ""), sleep=lambda s: None,
                   log=lambda s: None, polls=3, wall=lambda: NOW)
        edge = lambda st, ago: tb._sibling_in_deadline([(1, st, iso(ago))])  # noqa: E731
        check("carry 4 (1) edges: a started run is inside its deadline at 0 s and at exactly the deadline, outside "
              "one second past it, and a queued or unreadable-start one is never inside",
              edge("in_progress", 0) is True and edge("in_progress", CODE_RUN_DEADLINE_SECONDS) is True
              and edge("in_progress", CODE_RUN_DEADLINE_SECONDS + 1) is False and edge("queued", 5) is False
              and tb._sibling_in_deadline([(1, "in_progress", "")]) is False)
    tick = iter(range(10 ** 6))
    red, sb = wait([[edit_gate]], [started("in_progress", 0)], polls=3, wall=lambda: NOW + 300 * next(tick))
    check("carry 4 (1): a started sibling that never finishes ends at its deadline as TIMEOUT, never unbounded "
          "(it starts at the first read and the wall advances 300 s a read)", red == ["TIMEOUT"] and 3 < len(sb) < 40)
    red, sb = wait([[edit_gate]], [done])
    check("null control: a red gate with no unfinished sibling run still returns red on the first poll",
          red == [GATE] and len(sb) == 1)
    red, sb = wait([[edit_gate]], [_jl([{"id": 42237558473, "status": "action_required"}, {"id": 42237558635, "status": "completed"}])])
    check("a held sibling run (action_required) is not unfinished: the red gate returns on the first poll",
          red == [GATE] and len(sb) == 1)
    red, sb = wait([[edit_gate]], [(1, "boom")])
    check("an unreadable runs listing leaves the red standing (today's skip)", red == [GATE] and len(sb) == 1)
    unit = {"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"}
    run, calls, sb = world([[unit]], [busy])
    with tempfile.TemporaryDirectory() as d:
        r = Train("o/r", Path(d), None, "", (), 1, run=run, sleep=lambda s: None, log=lambda s: None,
                  polls=3).wait_ci(H, only=["fast"])
    check("a failed unit beside an unfinished sibling is final: only the gate defers", r == ["fast"] and not sb)


#: One planted reader per spelling every review found passing a caller scan:
#: (name, source). Each defines `reader(latest, required)` reading the gate
#: conclusion with no deferral; `_F` is FINAL, the only spelling of that read.
PLANTED_READERS = [
    ("direct call", "def reader(latest, required):\n    return classify(latest, required, _F)\n"),
    ("import alias", "def reader(latest, required):\n    from merge_train import classify as judge\n    return judge(latest, required, _F)\n"),
    ("rebinding", "judge = classify\ndef reader(latest, required):\n    return judge(latest, required, _F)\n"),
    ("getattr", "import sys\ndef reader(latest, required):\n    return getattr(sys.modules['merge_train'], 'classify')(latest, required, _F)\n"),
    ("functools.partial", "import functools\ndef reader(latest, required):\n    return functools.partial(classify, latest, required)(_F)\n"),
    ("a function named *self_test*", "def reader_self_test(latest, required):\n    return classify(latest, required, _F)\nreader = reader_self_test\n"),
    ("busy omitted", "def reader(latest, required):\n    return classify(latest, required)\n"),
    ("busy a literal ()", "def reader(latest, required):\n    return classify(latest, required, ())\n"),
    ("busy rebound to an empty Busy", "def reader(latest, required):\n    b = Busy()\n    return classify(latest, required, b)\n"),
]


def plant(src: str, filename: str) -> dict:
    """<src> run as a module of its own whose code objects carry <filename>, with
    merge_train's names in scope: its functions' frames are <filename>'s."""
    ns = {k: v for k, v in globals().items() if not k.startswith("__")} | {"_F": FINAL, "__name__": "planted"}
    exec(compile(src, filename, "exec"), ns)
    return ns


def _gate_reader_barrier_self_test(check) -> None:
    sys.modules.setdefault("merge_train", sys.modules[__name__])
    red_gate = latest_runs([{"name": GATE, "status": "completed", "conclusion": "failure", "started_at": "1"}])
    here = str(Path(__file__).resolve())

    def blind(fn) -> bool:
        try:
            fn(red_gate, [GATE])
        except TypeError:  # BlindRead, or a missing busy: either refuses
            return True
        return False
    places = {"merge_train.py": here, "orchestrator_tick.py": str(ROOT / "tools/audit/seat/orchestrator_tick.py"),
              "a module outside the seat": str(ROOT / "custom_components/elsewhere.py"),
              "a module outside the tree": "/nonexistent/elsewhere.py"}
    passed = [(name, where) for name, src in PLANTED_READERS for where, f in places.items()
              if not blind(plant(src, f)["reader"])]
    check(f"P436 barrier: each of the {len(PLANTED_READERS)} planted deferral-blind readers, planted in each of "
          f"{len(places)} modules, refuses a red gate (BlindRead, or TypeError for no busy) -- passed: {passed[:4]}", not passed)
    def at(path: str, qual: str):
        """A FINAL reader whose frame is (path, qual)."""
        cls, _, fn = qual.rpartition(".")
        body = f"def {fn}(latest, required):\n    return classify(latest, required, _F)\n"
        if cls:
            body = f"class {cls}:\n    @staticmethod\n" + "".join(f"    {ln}\n" for ln in body.splitlines())
        ns = plant(body, str(ROOT / path))
        return getattr(ns[cls], fn) if cls else ns[fn]
    refused = [k for k in FINAL_READERS if blind(at(*k))]
    check(f"P436 barrier null: a FINAL read from each FINAL_READERS frame is read, not refused -- refused: {refused}",
          not refused)
    defs = {}
    for path, qual in FINAL_READERS:
        tree = ast.parse((ROOT / path).read_text())
        quals = {f"{c.name}.{f.name}" for c in tree.body if isinstance(c, ast.ClassDef)
                 for f in c.body if isinstance(f, ast.FunctionDef)}
        defs[(path, qual)] = qual in quals | {f.name for f in tree.body if isinstance(f, ast.FunctionDef)}
    check(f"P436 barrier: every FINAL_READERS key names a function in its file -- stale: {[k for k, v in defs.items() if not v]}",
          all(defs.values()))
    # Carry 2 (c): the direct spellings are refused at self-test time, not first at a train's run.
    tree_src = {f.relative_to(ROOT).as_posix(): f.read_text() for f in sorted(ROOT.glob("tools/**/*.py"))
                if "merge_train" in f.read_text()}
    found = blind_sites(tree_src)
    check(f"carry 2 (c): no module under tools/ naming merge_train holds a direct classify(.., FINAL) outside "
          f"FINAL_READERS or an empty Busy() outside BUSY_MINTERS ({len(tree_src)} modules scanned) -- {found[:3]}",
          not found and "tools/audit/seat/orchestrator_tick.py" in tree_src and len(tree_src) > 2)
    blind_src = ("import merge_train as mt\ndef reader(l, r):\n    return classify(l, r, FINAL)\n"
                 "class T:\n    def read(self, l, r):\n        return mt.classify(l, r, busy=mt.FINAL)\n"
                 "def mint():\n    return Busy()\n")
    got = blind_sites({"tools/audit/seat/proof_watch.py": blind_src})
    check(f"carry 2 (c): a planted direct FINAL read (bare and as mt.classify(busy=mt.FINAL), in a method) and an "
          f"empty Busy() in unregistered frames are each found by the scan -- {got}",
          [g.split()[1:] for g in got] == [["reader", "classify(..,", "FINAL)"], ["T.read", "classify(..,", "FINAL)"],
                                           ["mint", "Busy()"]])
    null_src = ("def approval_owed(l, r):\n    return classify(l, r, FINAL)\n"
                "def gate_busy():\n    return Busy()\ndef other():\n    return classify(l, r, Busy([1])), Busy([7])\n")
    check("carry 2 (c) null: the same spellings in registered frames, and a non-empty Busy anywhere, are not found",
          blind_sites({"tools/audit/seat/merge_train.py": null_src}) == [])
    with tempfile.TemporaryDirectory() as d:
        tu = Train("o/r", Path(d), None, "", (), 1, run=lambda argv, cwd=None, stdin=None: (1, "HTTP 502"),
                   sleep=lambda s: None, log=lambda s: None, polls=1)
        check("carry 2 (b): an unreadable ci.yml listing is no reading (None), never an empty Busy, and the red "
              "gate stays red in classify_at",
              tu._gate_busy("f" * 40, []) is None and tu.classify_at("f" * 40, [
                  {"name": GATE, "status": "completed", "conclusion": "failure", "started_at": "1"}], [GATE])[0] == "red")
    minted = plant("def gate_busy():\n    return Busy()\n", here)["gate_busy"]()
    check("P436 barrier: an empty Busy is minted by a BUSY_MINTERS frame and reads the red final; a non-empty "
          "Busy minted anywhere defers it; gate_busy over no runs is an empty Busy",
          classify(red_gate, [GATE], minted) == ("red", [], [GATE])
          and classify(red_gate, [GATE], Busy([7])) == ("wait", [GATE], [])
          and gate_busy([], []) == [] and isinstance(gate_busy([], []), Busy))
    check("P436 barrier null: an unregistered frame sharing a registered qualname, file basename or path is refused (the key is repo path and qualname)",
          blind(at("tools/audit/seat/proof_watch.py", "approval_owed"))
          and blind(at("tools/audit/seat/merge_train.py", "Tick._classify_reading"))
          and blind(at("dev/audit/harnesses/merge_train.py", "approval_owed")))
    try:
        at("tools/audit/seat/proof_watch.py", "approval_owed")(red_gate, [GATE])
        said = ""
    except BlindRead as e:
        said = str(e)
    check("P436 barrier: a refusal names the caller's frame and the busy it was given, FINAL by its type name -- "
          f"{said[:120]}", "'tools/audit/seat/proof_watch.py', 'approval_owed'" in said and "busy=FinalRead:" in said)
    stamped = lambda n, st, at: {"name": n, "conclusion": st, "completedAt": at}  # noqa: E731
    G1, G2 = "2026-11-12T09:00:00Z", "2026-11-12T10:00:00Z"
    check("P608 rollup_red_after_pass: a failure strictly newer than the pass is real, an equal stamp is a deferral "
          "(no order proves the red landed later), the other name's entries are never read, and an unstamped entry is no proof",
          rollup_red_after_pass([stamped("gate", "SUCCESS", G1), stamped("gate", "FAILURE", G2)], "gate") is True
          and rollup_red_after_pass([stamped("gate", "SUCCESS", G2), stamped("gate", "FAILURE", G2)], "gate") is False
          and rollup_red_after_pass([stamped("gate", "SUCCESS", G2), stamped("gate", "FAILURE", G1)], "gate") is False
          and rollup_red_after_pass([stamped("gate", "SUCCESS", G1), stamped("gate", "FAILURE", G2),
                                     stamped("other", "SUCCESS", "2026-11-12T12:00:00Z")], "gate") is True
          and rollup_red_after_pass([stamped("gate", "SUCCESS", G2), stamped("gate", "FAILURE", G1),
                                     stamped("other", "FAILURE", "2026-11-12T12:00:00Z")], "gate") is False
          and rollup_red_after_pass([stamped("gate", "SUCCESS", ""), stamped("gate", "FAILURE", G2)], "gate") is False)
    import inspect
    check("R11-INSTR-head-readiness part D: Train.admit and queue_pre_flight.py's entry fetch the head through "
          "the one checked Train.fetch_head, never an unchecked fetch of their own",
          "self.fetch_head(pr, h)" in inspect.getsource(Train.admit)
          and '"fetch", "-q", "origin", h])' not in inspect.getsource(Train.admit)
          and "self.t.fetch_head(pr, h)" in (ROOT / "tools/audit/seat/queue_pre_flight.py").read_text())
    sh = (ROOT / "tools/audit/seat/merge_pr.sh").read_text()
    check("P436 barrier (R11-INSTR-head-readiness part D): merge_pr.sh reads no check run of its own; its one "
          "decision is the merge stage's classify, whose WAIT-wait precedes NOT READY",
          "check-runs" not in sh.split("[ \"${1:-}\" = --self-test ]")[-1]
          and sh.index("merge_train.py classify \"$S\"") < sh.index('[ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED')
          < sh.index('echo "NOT READY: $cls"') and "--stage merge" in sh)


def _rollup_draft_self_test(check) -> None:
    """P608 (a rollup reads by newest entry, never list order) and P609 (a draft
    is a state: undraft once when admitted as a draft, else a hold)."""
    H = "b" * 40
    ent = lambda st, at, run="COMPLETED": {"name": "gate", "status": run, "conclusion": st, "completedAt": at}  # noqa: E731
    # #3445 7fb8680c: four FAILURE gates, the newest 09:29:14Z, then SUCCESS 09:23:45Z listed last
    fails = [ent("FAILURE", f"2026-11-11T09:{m}:00Z") for m in ("10", "15", "20")] + [ent("FAILURE", "2026-11-11T09:29:14Z")]
    frozen = fails + [ent("SUCCESS", "2026-11-11T09:23:45Z")]

    def refusal(entries, ms="BLOCKED", rd="REVIEW_REQUIRED"):
        def run(argv, cwd=ROOT, stdin=None):
            if "statusCheckRollup" in " ".join(argv):
                return 0, json.dumps({"mergeStateStatus": ms, "reviewDecision": rd, "statusCheckRollup": entries})
            return 0, ""
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=lambda s: None, log=lambda m: None)
        t.required = lambda pr_head=False: ["gate"]
        t.review_run_settling = lambda pr, h: False
        return t.policy_refusal(3445, H)
    for label, ents in (("in list order", frozen), ("reversed", frozen[::-1])):
        why, wait, appr = refusal(ents)
        check(f"P608 #3445's five gate entries {label}: red gate, not a missing review",
              "required context(s) red at bbbbbbbb: gate" in why and wait is False and appr is False)
    why, wait, _ = refusal([ent("SUCCESS", "2026-11-11T09:00:00Z"), ent("", "2026-11-11T10:29:00Z", "IN_PROGRESS")])
    check("P608 a SUCCESS then an IN_PROGRESS entry is pending: wait", wait is True and "not yet green" in why)
    ok = [ent("SUCCESS", f"2026-11-11T09:0{i}:00Z") for i in range(3)]
    # M7: the unfinished entry is the OLDER one, a newer SUCCESS beside it
    why, wait, _ = refusal([ent("", "2026-11-11T08:00:00Z", "IN_PROGRESS"), ent("SUCCESS", "2026-11-11T09:00:00Z")])
    check("P608 an unfinished entry older than a SUCCESS still makes the context pending",
          wait is True and "not yet green" in why)
    # M8: GitHub's zero time on completedAt is no stamp: startedAt orders the entry
    zero = {"name": "gate", "status": "COMPLETED", "conclusion": "SUCCESS",
            "completedAt": "0001-01-01T00:00:00Z", "startedAt": "2026-11-11T10:00:00Z"}
    check("P608 a zero-time completedAt falls back to startedAt: the newer entry stands, in either order",
          all(rollup_states(o) == {"gate": "SUCCESS"} for o in (
              [ent("FAILURE", "2026-11-11T09:00:00Z"), zero], [zero, ent("FAILURE", "2026-11-11T09:00:00Z")]))
          and rollup_states([zero, ent("FAILURE", "2026-11-11T11:00:00Z")]) == {"gate": "FAILURE"})
    # M9: an entry with only startedAt is ordered by it
    st = lambda c, at: {"name": "gate", "status": "COMPLETED", "conclusion": c, "startedAt": at}  # noqa: E731
    check("P608 an entry with only startedAt is ordered by it, in either list order",
          all(rollup_states(o) == {"gate": "SUCCESS"} for o in (
              [st("FAILURE", "2026-11-11T09:00:00Z"), st("SUCCESS", "2026-11-11T09:30:00Z")],
              [st("SUCCESS", "2026-11-11T09:30:00Z"), st("FAILURE", "2026-11-11T09:00:00Z")])))
    check("P608 null: all-SUCCESS in any order reaches the review branch",
          all("missing requirement is a review" in refusal(o)[0] for o in (ok, ok[::-1])))

    # P609: land() on a head that is a draft
    def world(draft_item, redraft=0):
        calls, state = [], {"draft": True, "redraft": redraft}
        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            if a.startswith("gh pr ready"):
                state["draft"] = False
                return 0, ""
            if "gh pr merge" in a:
                if state["redraft"] > 0:  # the author drafts it again under the train
                    state["redraft"] -= 1
                    state["draft"] = True
                state["merged"] = not state["draft"]
                return (1, "Pull Request is still a draft") if state["draft"] else (0, "")
            if "preflight" in a:
                return 0, "clean\n"
            return 0, ""
        def out(*argv):
            a = " ".join(argv)
            if "isDraft" in a:
                return "true" if state["draft"] else "false"
            if "state,mergeCommit" in a:
                return "MERGED abc" if state.get("merged") else "OPEN None"
            return ""
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=lambda s: None, log=lambda m: None, base="batch/x")
        t.out, t.head, t.review_settle, t.unstale = out, (lambda pr: H), (lambda pr, h: None), (lambda h: None)
        return t, calls
    def land(item, **kw):
        t, calls = world(item, **kw)
        try:
            t.land(7, H, item, [], lambda: None)
        except Stop as s:
            return s, calls
        return None, calls
    s, calls = land({"pr": 7, "draft": True})
    check("P609 an admitted draft is readied once, then the merge attempts again",
          s is None and sum(c.startswith("gh pr ready") for c in calls) == 1
          and sum("gh pr merge" in c for c in calls) == 1)
    s, calls = land({"pr": 7})
    check("P609 a draft the train never admitted as one: one attempt, then the hold, no recarry",
          s is not None and not isinstance(s, MainMoved) and "drafted after admission: left as a hold" in s.why
          and sum("gh pr merge" in c for c in calls) == 1 and not any(c.startswith("gh pr ready") for c in calls))
    s, calls = land({"pr": 7, "draft": True}, redraft=2)
    check("P609 a draft again after the one ready: that hold after two attempts, never eight",
          s is not None and "left as a hold" in s.why and sum("gh pr merge" in c for c in calls) == 2
          and sum(c.startswith("gh pr ready") for c in calls) == 2)
    t, calls = world({})
    t.real = True
    q = [{"pr": 7}, {"pr": 8, "draft": False}]
    t.record_drafts(q)
    check("P609 record_drafts reads once per entry lacking the key and keeps a recorded value",
          q[0]["draft"] is True and q[1]["draft"] is False)
    # M4: the batch itself records the key (the --queue / build_queue route)
    t, calls = world({})
    t.real = True
    class _Halt(Exception):
        pass
    seen: list = []
    def halt(q):
        seen.extend(dict(i) for i in q)
        raise _Halt
    t.sweep_bots, t.required, t.main_green, t.preflight = (lambda: None), (lambda pr_head=False: []), (lambda *a: None), halt
    t.git = lambda *a: H
    t.state = Path(tempfile.mkdtemp())
    try:
        t._batch([{"pr": 7}], "t")
    except _Halt:
        pass
    check("P609 a batch records the draft key on a key-less entry before admission",
          len(seen) == 1 and seen[0].get("draft") is True)
    t, calls = world({})
    t.real, t.out = True, (lambda *a: "false")
    q = [{"pr": 7}]
    t.record_drafts(q)
    check("P609 null: a non-draft entry is recorded False and makes no gh pr ready call",
          q[0]["draft"] is False and not any(c.startswith("gh pr ready") for c in calls))
    # Carry 1 (P447): a merge attempt waits while a stamp holds main.
    def stamped(age_s, clears_after=None, real=True, refreshes=None, date=None):
        t, calls = world({})
        t.real = real
        if refreshes is not None:
            t.hold_armed, real_refresh = True, t.hold_refresh
            t.hold_refresh = lambda: (refreshes.append(1), real_refresh())[1]
        base_out, polls, logs = t.out, [0], []
        def out(*argv):
            a = " ".join(argv)
            if "git/ref/heads/stamp-hold" in a:
                gone = clears_after is not None and polls[0] >= clears_after
                return "" if (age_s is None or gone) else "a" * 40
            if "git/commits/" in a:
                if date is not None:
                    return date
                when = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=age_s)
                return when.strftime("%Y-%m-%dT%H:%M:%SZ")
            return base_out(*argv)
        def sleep(s):
            polls[0] += 1
        t.out, t.sleep, t.log = out, sleep, logs.append
        t.policy_approve = t.policy_gate = t.approve = lambda *a, **k: None
        try:
            t.land(7, H, {"pr": 7}, [], lambda: None)
        except Stop as e:
            logs.append(f"STOP {e.why}")
        return logs, calls, polls[0]
    logs, calls, polls = stamped(60, clears_after=3)
    held_at = [i for i, c in enumerate(calls) if "gh pr merge" in c]
    check("stamp hold: a live hold logs STAMP-HOLD and waits, and the merge runs only after it clears",
          sum(l.startswith("STAMP-HOLD:") for l in logs) == 3 and polls == 3 and len(held_at) == 1)
    refreshed: list = []
    logs, calls, polls = stamped(60, clears_after=3, refreshes=refreshed)
    check("stamp hold: every poll of a held wait refreshes train-hold (the record beat reads it stale at 3600 s)",
          polls == 3 and len(refreshed) == 3)
    logs, calls, polls = stamped(-300, clears_after=3)
    check("stamp hold: a future-dated hold (this clock behind the stamp's) is live, not absent",
          polls == 3 and sum(l.startswith("STAMP-HOLD:") for l in logs) == 3)
    logs, calls, polls = stamped(-300)
    check("stamp hold: a future-dated hold that never clears is taken over by the wait's own poll count",
          polls == STAMP_HOLD_MAX_AGE_S // STAMP_HOLD_POLL_S
          and any(l.startswith("STAMP-HOLD taken over") for l in logs) and any("gh pr merge" in c for c in calls))
    logs, calls, polls = stamped(60, date="not-a-date")
    check("stamp hold: an unreadable commit date is no wait (the age is unknowable), and the merge runs",
          polls == 0 and any("gh pr merge" in c for c in calls))
    logs, calls, polls = stamped(None)
    check("stamp hold: null control, no hold runs the merge as today with no wait",
          not any("STAMP-HOLD" in l for l in logs) and polls == 0 and any("gh pr merge" in c for c in calls))
    logs, calls, polls = stamped(STAMP_HOLD_MAX_AGE_S + 5)
    check("stamp hold: a hold past the age bound is a dead holder's, taken over, and the merge runs",
          any(l.startswith("STAMP-HOLD taken over") for l in logs) and polls == 0
          and any("gh pr merge" in c for c in calls))
    logs, calls, polls = stamped(60, real=False)
    check("stamp hold: a rehearsal batch (merges nothing into main) does not wait",
          polls == 0 and not any("STAMP-HOLD" in l for l in logs))
    # rollup_states and record_drafts pins (the P608/P609 survivors X10, X14, X16, X17)
    ok_, bad_ = {"name": "g", "conclusion": "SUCCESS", "completedAt": "2026-01-02T00:00:00Z"}, {"name": "g", "conclusion": "FAILURE", "completedAt": "2026-01-02T00:00:00Z"}
    check("P608 an equal stamp keeps the later listed entry, in both list orders",
          rollup_states([ok_, bad_])["g"] == "FAILURE" and rollup_states([bad_, ok_])["g"] == "SUCCESS")
    two = rollup_states([{"name": "g", "conclusion": "FAILURE", "startedAt": "2026-01-01T00:00:00Z", "completedAt": "2026-01-05T00:00:00Z"},
                         {"name": "g", "conclusion": "SUCCESS", "startedAt": "2026-01-03T00:00:00Z", "completedAt": "2026-01-04T00:00:00Z"}])
    check("P608 an entry with two valid stamps is dated by completedAt, not startedAt", two["g"] == "FAILURE")
    check("P608 a status-context entry (context key, no name) is keyed by its context",
          rollup_states([{"context": "ci/x", "state": "SUCCESS"}]) == {"ci/x": "SUCCESS"})
    t, calls = world({})
    t.real = False
    t.out = lambda *a: calls.append("READ " + " ".join(a)) or "true"
    q = [{"pr": 7}]
    t.record_drafts(q)
    check("P609 record_drafts on a rehearsal (real false) reads nothing and records nothing",
          "draft" not in q[0] and not any(c.startswith("READ") for c in calls))
    check("stamp hold: the ref names agree between the train and the stamp",
          STAMP_HOLD_REF == "refs/heads/stamp-hold"
          and 'STAMP_HOLD_REF = "refs/heads/stamp-hold"' in (ROOT / "tools/release/stamp.py").read_text())


def _pending_wait_self_test(check) -> None:
    """Carry 5 (d) (PC-1113's train_guard.sh workaround, 2026-11-14): a merge
    refused by base-branch policy that `policy_refusal` reads as `wait` (a
    required context pending or unreported) spends no merge attempt; those
    waits are bounded by `polls`, wait_ci's own cap, then the entry stops with
    the last reading. A refusal that is not `wait` spends an attempt as before."""
    H = "b" * 40

    def land(refusals: int, wait: bool = True, polls: int = 6):
        calls, lines, n, steps = [], [], [0], []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            if "gh pr merge" in a:
                steps.append("merge")
                n[0] += 1
                return (0, "") if n[0] > refusals else (1, "the base branch policy prohibits the merge")
            if "preflight" in a:
                return 0, "clean\n"
            return 0, ""

        def out(*argv):
            return ("MERGED abc" if n[0] > refusals else "OPEN None") if "state,mergeCommit" in " ".join(argv) else ""
        slept = [0]

        def sleep(sec):  # a bound that never ends fails here, never hangs the self-test
            steps.append(f"sleep({sec})")
            slept[0] += 1
            if slept[0] > 50:
                raise Stop("probe", "the wait did not end within 50 sleeps")
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=sleep, log=lines.append,
                  polls=polls, merge_tries=2, base="batch/x")
        t.out, t.head, t.unstale = out, (lambda pr: H), (lambda h: None)
        t.review_settle = lambda pr, h: steps.append("settle")
        t.policy_refusal = lambda pr, h: (("required context(s) not yet green at bbbbbbbb: gate (x)", True, False)
                                          if wait else ("required context(s) red at bbbbbbbb: gate (x)", False, False))
        stop = None
        try:
            t.land(7, H, {"pr": 7}, [], lambda: None)
        except Stop as s:
            stop = s
        land.steps = steps
        return stop, sum("gh pr merge" in c for c in calls), lines
    s, merges, _ = land(1)
    check("carry 5 (d): after a wait at attempt 1 the next step is sleep(30), never a second review_settle",
          s is None and merges == 2 and land.steps == ["settle", "merge", "sleep(30)", "merge"])
    s, merges, _ = land(3)
    check("carry 5 (d): three policy refusals read `wait` (a required context pending) spend no attempt of "
          "merge_tries 2: the fourth merge lands",
          s is None and merges == 4)
    s, merges, _ = land(3, wait=False)
    check("carry 5 (d) null: a refusal that is not `wait` (a red required context) parks after one attempt",
          s is not None and merges == 1 and "parked" in s.why)
    s, merges, lines = land(100, polls=3)
    check("carry 5 (d) bound: a context pending forever stops after `polls` (wait_ci's cap) waits plus the "
          "refusal past it, naming the last reading, under the not-merged prefix the serial recarry reads",
          s is not None and merges == 4 and s.why.startswith("not merged after")
          and "not yet green at bbbbbbbb: gate" in s.why and getattr(s, "cls", None) == BRANCH_POLICY)


def _stuck_attempt_self_test(check) -> None:
    """Carry 5 (e), #3492's deadlock (2026-11-13, ci.yml run 43167378212): a
    failed gate of attempt 3 beside attempt 4's green in ONE check suite.
    `latest_runs` keeps the newest-started gate per suite, so the suite reads
    green; the attempts reversed read red, so the fixture is not vacuous.
    (`classify` reads `latest_runs`' entry through the same `run_state`.)"""
    def gate(conclusion, started, rid):
        return {"id": rid, "name": GATE, "status": "completed", "conclusion": conclusion,
                "started_at": started, "check_suite": {"id": 43167378212}}
    a3, a4 = gate("failure", "2026-11-13T06:00:00Z", 3), gate("success", "2026-11-13T06:40:00Z", 4)
    for label, runs in (("in listing order", [a3, a4]), ("reversed", [a4, a3])):
        check(f"carry 5 (e) #3492: a failed attempt 3 beside attempt 4's green in one suite reads green ({label})",
              run_state(latest_runs(runs)[GATE]) == "green")
    b3, b4 = dict(a3, conclusion="success"), dict(a4, conclusion="failure")
    check("carry 5 (e) null: the attempts' order reversed (the failure newest) reads red",
          run_state(latest_runs([b3, b4])[GATE]) == "red")


def _repo_train_self_test(check) -> None:
    """Carry 5 (b), PC-1113-16: one train on main per repository, whatever its
    state dir; `add --auto` and `sweep` with no --state-dir join the live one.
    (main() points HPO_STATE_DIR at a temp dir for the self-test.)"""
    d1, d2 = tempfile.mkdtemp(), tempfile.mkdtemp()
    with repo_train("o/r", d1) as first:
        with repo_train("o/r", d2) as second:
            check("carry 5 (b): a second train for the repository under another state dir is refused, naming "
                  "the live one's pid and state dir",
                  first is None and second is not None and f"{os.getpid()} {d1}" in second)
        with repo_train("o/other", d2) as other:
            check("carry 5 (b) null: a train for another repository is not refused", other is None)
        ns = lambda *a: _parser().parse_args(list(a))  # noqa: E731
        check("carry 5 (b): `sweep` and `add --auto` given no --state-dir read the live train's dir",
              [resolve_state_dir(ns("sweep", "--repo", "o/r")),
               resolve_state_dir(ns("add", "7", "v", "--repo", "o/r", "--auto"))] == [d1, d1])
        default = str(state_root() / "merge_train")
        q = Path(tempfile.mkdtemp()) / "q.json"
        q.write_text("[]\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rcs = [main([cmd, str(q), "--repo", "o/r", "--state-dir", d2]) for cmd in ("run", "batch")]
        check("carry 5 (b): `run` and `batch` on main beside the live train refuse (rc 2) before any train runs",
              rcs == [2, 2] and out.getvalue().count("REFUSE one train per repository") == 2)
        spool = lambda d: Path(d) / QUEUE_SPOOL  # noqa: E731
        lines = "".join(json.dumps({"pr": p, "verdict": "v"}, sort_keys=True) + "\n" for p in (7, 8))
        for d in (d1, default):
            Path(d).mkdir(parents=True, exist_ok=True)
            spool(d).write_text(lines)
        with contextlib.redirect_stdout(io.StringIO()):
            rc = main(["add", "7", "--repo", "o/r", "--auto", "--remove"])
        check("carry 5 (b): main()'s `add --auto` given no --state-dir acts on the live train's dir, not the default",
              rc == 0 and [spool_line_pr(x) for x in spool(d1).read_text().splitlines()] == [8]
              and spool(default).read_text() == lines)
        check("carry 5 (b) null: an explicit --state-dir stands, and a hand `add` (no --auto) keeps the default",
              [resolve_state_dir(ns("sweep", "--repo", "o/r", "--state-dir", "x")),
               resolve_state_dir(ns("add", "7", "v", "--repo", "o/r"))] == ["x", default])
    with repo_train("o/r", d2) as again:
        check("carry 5 (b) null: once the live train ends its lock is free: a train after it starts, and an "
              "auto add reads the default dir",
              again is None and resolve_state_dir(_parser().parse_args(["sweep", "--repo", "o/s"]))
              == str(state_root() / "merge_train"))
    check("carry 5 (b): no train holding the lock reads no live dir", live_train_dir("o/r") is None)
    with contextlib.redirect_stdout(io.StringIO()):
        rc = main(["add", "7", "--repo", "o/r", "--auto", "--remove"])
    check("carry 5 (b) null: with no live train, main()'s `add --auto` acts on the default dir",
          rc == 0 and [spool_line_pr(x) for x in spool(default).read_text().splitlines()] == [8])


def _green_at_self_test(check) -> None:
    """Carry 9: `green_instant` over a merged head's check-run history, and the
    `green-at` file merge_throughput.py's --bench-green reads."""
    def cr(name, start, done=None, conclusion="success", suite=1):
        return {"name": name, "started_at": start, "check_suite": {"id": suite},
                **({"status": "completed", "completed_at": done, "conclusion": conclusion} if done else
                   {"status": "in_progress", "conclusion": None})}
    T = lambda hm: f"2026-11-20T{hm}:00Z"  # noqa: E731
    req = [GATE, "fast"]
    hist = [cr("fast", T("10:00"), T("10:20")), cr(GATE, T("10:00"), T("10:05"), "failure"),
            cr(GATE, T("10:30"), T("10:50")), cr("slow-extra", T("10:00"), T("11:00"))]
    check("carry 9: the instant classify first reads GREEN is the re-run gate's completion, not the failed "
          "attempt's and not a later non-required completion", green_instant(hist, req) == T("10:50"))
    check("carry 9 null: the re-run gate still in progress never reads GREEN",
          green_instant(hist[:2] + [cr(GATE, T("10:30"))] + hist[3:], req) is None)
    check("carry 9 null: a required context with no run never reads GREEN",
          green_instant([c for c in hist if c["name"] != "fast"], req) is None)
    check("carry 9 null: a red required context concluded after the gate keeps it RED",
          green_instant(hist[1:] + [cr("fast", T("10:00"), T("10:55"), "failure")], req) is None)
    # #3656: the early-return watcher's rule, the same replay answering the first red instead.
    red_at = lambda concl, name="fast": first_owed_red(  # noqa: E731
        [cr("types", T("10:00"), T("10:10")), cr(name, T("10:00"), T("10:20"), concl)], ["types", "fast"])
    check("#3656 first_owed_red: an owed check red at the second completion answers that stamp, failed or cancelled alike",
          (red_at("failure"), red_at("cancelled")) == (T("10:20"), T("10:20")))
    check("#3656 null: an all-green history, a red outside the required set and an owed check still running answer None",
          (red_at("success"), red_at("failure", "slow-extra"),
           first_owed_red([cr("fast", T("10:00"))], ["fast"])) == (None, None, None))
    check("#3656: a red its own re-run later turned green still answers the red's instant",
          first_owed_red([cr("fast", T("10:00"), T("10:05"), "failure"), cr("fast", T("10:10"), T("10:15"))], ["fast"])
          == T("10:05"))
    run = {"name": "x", "started_at": "2026-01-01T00:00:00Z", "completed_at": "2026-01-01T00:05:00Z",
           "status": "completed", "conclusion": "success"}
    check("replay: a run stands from the second it starts, in progress until the second it completes",
          [[c["status"] for c in seen] for _, seen in replay([run])] == [["in_progress"], ["completed"]])
    d = Path(tempfile.mkdtemp())
    f = d / "green.json"
    f.write_text('{"5": "2026-11-01T00:00:00Z"}\n')
    t = Train("o/r", d, None, "", (), 1, run=lambda *a, **k: (0, ""), sleep=lambda s: None, log=lambda m: None)
    t.required = lambda pr_head=False: req
    heads = {7: "MERGED " + "a" * 40, 8: "MERGED " + "b" * 40, 9: "OPEN " + "c" * 40}
    t.out = lambda *a: heads[int(a[2].rsplit("/", 1)[1])] if a[:2] == ("gh", "api") else ""
    seen: list = []
    t.pages = lambda path, key="": (seen.append(path), (0, hist if "a" * 40 in path else hist[:2], ""))[1]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = green_at_cmd(t, [7, 8, 9], f)
    check("carry 9 green-at: a merged head's instant is folded into the file beside the entries already there; "
          "a head never GREEN and an unmerged one are left out (rc 1), read over every attempt (filter=all)",
          rc == 1 and json.loads(f.read_text()) == {"5": "2026-11-01T00:00:00Z", "7": T("10:50")}
          and out.getvalue().count("NO-GREEN") == 2 and all("filter=all" in p for p in seen) and len(seen) == 2)


def _pre_approve_self_test(check) -> None:
    """P628 / carry 1's acceptance (i)-(v), at `pre_approve` with every step 1-5
    read stubbed; (vi)'s ordering runs through the whole batch in `_self_test`."""
    def world(heads, red=(), carry_no=(), no_main=()):
        calls, lines = [], []

        def run(argv, cwd=ROOT, stdin=None):
            calls.append(argv)
            if "--carry" in argv:
                return 0, "CARRY: no" if argv[-1] in carry_no else "CARRY: yes"
            return 0, ""
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=lambda s: None, log=lines.append, polls=1)
        t.head = lambda pr: heads[pr]
        t.contains_main = lambda h: calls.append(["contains", h]) or h not in no_main
        t.strict_update = lambda: True
        t._check_runs = lambda h: calls.append(["check-runs", h]) or []
        t.classify_at = lambda h, runs, req: ("red" if h in red else "green", [], [])
        t.policy_paths = lambda files: [f for f in files if f.startswith("dev/governance/")]  # policy_lint's, read elsewhere
        t.raise_hold = lambda pr, h, files: (["m: 3 -> 4"] if "tests/structure_budgets.json" in files else [], True, "")
        t._reviews = lambda pr, why: []
        t._approve = lambda pr, h, item, files: calls.append(["POST", pr, h]) or "APPROVED"
        return t, calls, lines
    ent = lambda pr, files=("tools/x.py",), v="c" * 40, route=("workflow",): {  # noqa: E731
        "pr": pr, "head": f"{pr:040x}", "verdict": v, "files": list(files), "route": list(route)}
    heads = {n: f"{n:040x}" for n in range(1, 10)}
    t, calls, lines = world(heads)
    t.pre_approve([ent(1), ent(2), ent(3)], True, ["gate"])
    posts = [c for c in calls if c[0] == "POST"]
    again = [t.approve(n, heads[n], ent(n), []) for n in (1, 2, 3)]
    check("P628 (i): N eligible serial entries are each approved once at batch start, and approve() at the merge "
          "returns `already, at this head` posting nothing",
          [c[1] for c in posts] == [1, 2, 3] and all(a.startswith("already, at this head") for a in again)
          and len([c for c in calls if c[0] == "POST"]) == 3
          and sum("pre-approved at batch start (APPROVED)" in ln for ln in lines) == 3)
    heads2 = {**heads, 2: "e" * 40}
    t.head = lambda pr: heads2[pr]
    got = t.approve(2, heads2[2], ent(2), [])
    check("P628 (ii): a head that moved after the batch-start approval is approved afresh at its turn",
          got == "APPROVED" and [c for c in calls if c[0] == "POST"][-1] == ["POST", 2, "e" * 40])
    t, calls, lines = world(heads, red={heads[5]}, carry_no={heads[4]}, no_main={heads[9]})
    t.pre_approve([ent(4), ent(5), ent(6, v="not-a-sha"), ent(7, files=("dev/governance/roles/fixer.md",)),
                   ent(8, files=("tests/structure_budgets.json",)), ent(9)], True, ["gate"])
    why = {int(m.group(1)): ln for ln in lines if (m := re.match(r"#(\d+) not pre-approved", ln))}
    check("P628 (iii): a CARRY-no, red, unverdicted, policy (no mandate posted at batch start), budget-raise or "
          "main-outside entry is not pre-approved, each naming why",
          not [c for c in calls if c[0] == "POST"] and sorted(why) == [4, 5, 6, 7, 8, 9]
          and "CARRY no" in why[4] and "not GREEN (red)" in why[5] and "unverdicted" in why[6]
          and "a policy head" in why[7] and "a budget raise" in why[8] and "main is not inside" in why[9])
    t, calls, lines = world(heads)
    t.pre_approve([ent(1)], False, ["gate"])
    t.pre_approve([ent(1), ent(2)], False, ["gate"])
    check("P628 (iv) null: a one-entry batch reads and posts nothing at batch start (the call order is main's), "
          "and with no batch entry first, the first serial entry is left to its turn",
          [c for c in calls if c[0] == "POST"] == [["POST", 2, heads[2]]] and not any(
              len(c) > 1 and c[1] == heads[1] for c in calls if c[0] in ("contains", "check-runs")))


def _review_settle_self_test(check) -> None:
    """P331: the `CI review` wait is bounded by time, and a BLOCKED/APPROVED
    refusal beside a settling review run is a wait, not a park.

    Fields: #3031 (run 41211188623 open 14:40:04-14:46:10Z, six refusals, SKIP,
    merged later unchanged) and #3039 (run 41196240353 ended just before the
    refusal, SKIP after one attempt)."""
    H, NOW = "b" * 40, 1_000_000.0
    iso = lambda ago: datetime.datetime.fromtimestamp(NOW - ago, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731

    def world(runs, reviews=(), rollup="SUCCESS", ms="BLOCKED", rd="APPROVED", open_reads=0, ci=(), every=(),
              req=("gate",), unread=(), marks=None):
        sleeps, lines, reads, mk = [], [], [0], [0]
        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "actions/runs?per_page=30" in a:  # `actions_mark`: by default a run completes between polls
                mk[0] += 1
                return (0, f"2026-11-11T20:{mk[0]:02d}:00Z") if marks is None else marks(mk[0])
            if "actions/runs?event=pull_request_review" in a and reads[0] + 1 in unread:
                reads[0] += 1
                return 1, "HTTP 502"
            if "workflows/ci.yml/runs?head_sha=" in a:  # the ci.yml runs `_gate_busy` reads
                return 0, _jl(list(ci))
            if "actions/runs?head_sha=" in a:  # EVERY workflow's runs: not the deferral's reading
                return 0, _jl(list(every))
            if "actions/runs?event=pull_request_review" in a:
                reads[0] += 1
                if open_reads:  # #3031's shape: unfinished for the first <open_reads> reads
                    return 0, "77 completed" if reads[0] > open_reads else "77 in_progress"
                return 0, "\n".join(f"{i} {st} {iso(ago)}" for i, st, ago in runs)
            if "statusCheckRollup" in a:
                return 0, json.dumps({"mergeStateStatus": ms, "reviewDecision": rd,
                                      "statusCheckRollup": [r if isinstance(r, dict) else {"name": "gate", "conclusion": r}
                                                            for r in ([rollup] if isinstance(rollup, str) else rollup)]})
            if "/reviews" in a:
                return 0, _jl(list(reviews))
            return 0, ""
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=sleeps.append, log=lines.append,
                  polls=3, wall=lambda: NOW)
        t.required = lambda pr_head=False: list(req)
        t.mk = mk
        return t, sleeps, lines, reads
    appr = {"state": "APPROVED", "commit_id": H, "user": {"login": APPROVER_LOGIN}}
    # TRAIN-WAIT-CAP-OUTAGE (2026-11-11 20:12-21:09Z, #3455): an unread or stalled poll counts nothing
    t, sleeps, lines, reads = world([], open_reads=8, unread=range(1, 6))
    t.review_settle(3455, H)
    counted = [ln for ln in lines if "still running" in ln]
    check("TRAIN-WAIT-CAP-OUTAGE (1): five polls that cannot read the listing leave `waited` at its start "
          "value -- the wait neither ends nor counts them (the first counted line reads one grain), and no "
          "`actions_mark` read rides an unread poll",
          reads[0] == 9 and sum("the listing is unreadable; not counted (0 s of" in ln for ln in lines) == 5
          and bool(counted) and f"({POLL_SECONDS} s of" in counted[0] and t.mk[0] == 3)
    t, sleeps, lines, reads = world([("77", "queued", 5)], marks=lambda n: (0, "2026-11-11T20:12:00Z"))
    stop = [0]

    def outage(sec, _s=sleeps):
        _s.append(sec)
        if len(_s) >= 40:
            stop[0] = 1
            raise Stop("probe", "the stalled wait did not end on its own")
    t.sleep = outage
    try:
        t.review_settle(3455, H)
    except Stop:
        pass
    check("TRAIN-WAIT-CAP-OUTAGE (2): while no run in the repository completes between polls, a queued "
          "review run's wait counts only its first poll and never reaches the cap (39 polls before the "
          "probe stops it, one GitHub listing added per poll)",
          stop[0] == 1 and sum("Actions stalled" in ln for ln in lines) == 38
          and t.mk[0] == reads[0] == 39)
    t, sleeps, lines, reads = world([("77", "queued", 5)])
    t.review_settle(3455, H)
    check("TRAIN-WAIT-CAP-OUTAGE null: reads succeeding and Actions moving, a run still queued: the cap still "
          "expires as before (polls fast + polls slow reads, no line not counted)",
          sleeps == [REVIEW_POLL_SECONDS] * 3 + [POLL_SECONDS] * 3 and reads[0] == 6
          and not any("not counted" in ln for ln in lines))
    # (1) the wait is time-bounded: 3 fast polls, then POLL_SECONDS ones, then the merge proceeds
    t, sleeps, lines, reads = world([], open_reads=5)
    t.review_settle(3039, H)
    check("P331 (1) #3031's shape: a review run open past the fast polls keeps the merge waiting at "
          "POLL_SECONDS, then lands (no SKIP)", sleeps == [REVIEW_POLL_SECONDS] * 3 + [POLL_SECONDS] * 3
          and reads[0] == 6 and lines and all("still running" in ln for ln in lines))
    t, sleeps, lines, reads = world([("77", "in_progress", 5)])
    t.review_settle(1, H)
    check("P331 (1) a run that never ends: the wait ends at its budget (polls fast + polls slow reads) and "
          "the merge proceeds; the still-running line is logged at most once per POLL_SECONDS",
          reads[0] == 6 and sleeps == [REVIEW_POLL_SECONDS] * 3 + [POLL_SECONDS] * 3
          and len(lines) == 4)  # at 5 s, then 310 s, 610 s, 910 s: never twice inside one POLL_SECONDS
    t, sleeps, lines, reads = world([("77", "completed", 500)])
    t.review_settle(1, H)
    check("P331 (1) null: a concluded run is not waited for (one fast read)", sleeps == [REVIEW_POLL_SECONDS] and not lines)
    # (2) policy_refusal
    why = lambda **kw: (lambda t: t.policy_refusal(3039, H))(world(**kw)[0])  # noqa: E731
    got = why(runs=[("77", "completed", 60)], reviews=[appr])
    check("P331 (2) #3039's shape: BLOCKED/APPROVED, a review run that ended 60 s ago, the approval at exactly "
          "that head: wait, not a park", got[1] is True and got[2] is False and "has not caught up" in got[0])
    check("P331 (2) an unfinished run counts as settling", why(runs=[("77", "in_progress", 10)], reviews=[appr])[1] is True)
    got = why(runs=[("77", "completed", 600)], reviews=[appr])
    check("P331 (2) null: the run ended long ago (#2968's missing owner review): parked as a review owed, "
          "as an approval owed at the moved head (reviewDecision APPROVED: a last-push rule, never 'a review')",
          got[1] is False and got[2] is True and "last push" in got[0] and "is a review" not in got[0])
    got = why(runs=[("77", "completed", 600)], reviews=[appr], rd="REVIEW_REQUIRED")
    check("P590 null: REVIEW_REQUIRED keeps the review wording", got[1] is False and "missing requirement is a review" in got[0])
    check("P331 (2) null: no review run at the head parks", why(runs=[], reviews=[appr])[1] is False)
    check("P331 (2) null: a settling run but no approver approval at that head parks",
          why(runs=[("77", "completed", 60)], reviews=[dict(appr, commit_id="c" * 40)])[1] is False
          and why(runs=[("77", "completed", 60)], reviews=[])[1] is False)
    got = why(runs=[("77", "completed", 60)], reviews=[appr], rollup="FAILURE")
    check("P331 (2) null: a required context red parks, never waits", got[1] is False and "red" in got[0])
    # P590: a CI review run's passing gate beside the edit run's deferral failure gate
    for order in (["SUCCESS", "FAILURE"], ["FAILURE", "SUCCESS"]):
        got = why(runs=[("77", "completed", 600)], reviews=[appr], rollup=order)
        check(f"P590 a rollup holding a success gate and a deferral failure gate ({order[0]} first) waits, "
              "with no review wording", got[1] is True and got[2] is False and "deferral" in got[0]
              and "review" not in got[0].split("(")[0])
    # P436: a deferral gate is the gate's own, read as classify_at reads it (gate.py's `busy` over the
    # ci.yml runs); every other required context is still read, and an unrelated unfinished workflow is
    # no deferral. Each case drives policy_refusal; its null is the reading it must not give.
    FAIL = lambda n, at: {"name": n, "conclusion": "FAILURE", "completedAt": at}  # noqa: E731
    code_q, other = [{"id": 5, "status": "queued"}], [{"id": 9, "name": "codeql", "status": "in_progress"}]
    both = ("gate", "tests / fast (3.14)")
    got = why(runs=[], reviews=[appr], rollup=[FAIL("gate", "2026-11-12T09:55:00Z")], ci=code_q)
    check("P436 A: a gate FAILURE while a ci.yml run is unfinished is a deferral wait (reason names it)",
          got[1] is True and "deferral" in got[0])
    got = why(runs=[], reviews=[appr], rollup=[FAIL("gate", "2026-11-12T09:55:00Z")])
    check("P436 A null: the same gate FAILURE with no unfinished ci.yml run is red, never a wait",
          got[1] is False and "red" in got[0] and "deferral" not in got[0])
    got = why(runs=[], reviews=[appr], rollup=[FAIL("gate", "2026-11-12T09:55:00Z"), FAIL("gate", "2026-11-12T11:00:00Z")],
              every=other)
    check("P436 B: a real gate red beside an unrelated unfinished workflow (not a ci.yml run) is red",
          got[1] is False and "red" in got[0] and "deferral" not in got[0])
    got = why(runs=[], reviews=[appr], rollup=[FAIL("gate", "2026-11-12T11:00:00Z")], every=other)
    check("P436 B': a lone real gate red beside an unrelated unfinished workflow is red",
          got[1] is False and "red" in got[0] and "deferral" not in got[0])
    got = why(runs=[], reviews=[appr], rollup=[FAIL("gate", "2026-11-12T09:55:00Z"), FAIL(both[1], "2026-11-12T10:10:00Z")],
              ci=code_q, req=both)
    check("P436 C: another required context red beside a deferral gate is named, and the refusal does not wait",
          got[1] is False and "red at" in got[0] and both[1] in got[0] and "gate," not in got[0] and "deferral" not in got[0])
    got = why(runs=[], reviews=[appr], rollup=[{"name": "gate", "conclusion": "SUCCESS"}, FAIL(both[1], "2026-11-12T10:10:00Z")],
              req=both)
    check("P436 C null: the same other-context red with a green gate is named red", got[1] is False and both[1] in got[0])


def _git_retry_self_test(check) -> None:
    """R10 carry 7: git fetch/push ride out git's own transient stderr, and nothing else."""
    for s in ("fatal: unable to access 'u': The requested URL returned error: 503", "error: RPC failed; HTTP 502 curl 22",
              "error: RPC failed; HTTP 500", "fatal: the remote end hung up unexpectedly", "error: RPC failed; HTTP 504",
              "fatal: unexpected disconnect while reading sideband packet", "fatal: early EOF",
              "Connection reset by peer", "Could not resolve host: github.com", "Failed to connect to github.com",
              "Operation timed out", "GnuTLS recv error (-54)", "OpenSSL SSL_ERROR_SYSCALL", "returned error: 502",
              "fatal: unable to access 'u': Connection timed out"):
        check(f"git transient: {s[:50]}", gh_read.git_transient(s))
    for s in (" ! [rejected] main -> main (non-fast-forward)", "Permission denied (publickey)", "Authentication failed",
              "returned error: 403", "returned error: 404", "fatal: couldn't find remote ref x",
              "remote: error: protected branch hook declined", "! [rejected] (stale info)", "! [remote rejected] x",
              "RPC failed; HTTP 502 but remote rejected"):
        check(f"git not transient: {s[:50]}", not gh_read.git_transient(s))

    def go(outs):
        calls, sleeps = [], []

        def run(argv, **kw):
            calls.append(argv)
            return outs.pop(0) if len(outs) > 1 else outs[0]
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=sleeps.append, log=lambda s: None)
        return t.run(["git", "fetch", "-q", "origin", "main"]), len(calls), sleeps
    bad = (1, "error: RPC failed; HTTP 502")
    r, n, sl = go([bad, (0, "")])
    check("git retry: a 502 then success -> success after 2 calls, settling 5 s", r[0] == 0 and n == 2 and sl == [5])
    r, n, sl = go([(1, "! [rejected] main -> main (non-fast-forward)")])
    check("git retry null: a rejection is 1 call, no settle", r[0] == 1 and n == 1 and sl == [])
    r, n, sl = go([bad])
    check("git retry: permanent failure returns the failure after 3 calls", r == bad and n == 3 and sl == [5, 15])
    r, n, sl = go([(0, "")])
    check("git retry null: a success is 1 call", r[0] == 0 and n == 1)


def _read_retry_self_test(check) -> None:
    """R10-FLY-GH-READ-RETRY: the train's GitHub reads retry on gh_read's rule.

    Train 8 stopped on `the head commit at <sha> could not be read: Get
    "https://api.github.com/...": net/http...` -- one read, no retry. Every
    `gh` call goes through `self.run`; a read failing in a way a later read can
    ride out settles 5/15/45 s and reads again, and nothing else does."""
    H = "a" * 40
    T = f'Get "https://api.github.com/repos/o/r/commits/{H}": net/http: TLS handshake timeout'

    def train(queue: dict):
        calls: list[str] = []
        sleeps: list[float] = []
        logged: list[str] = []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            for key, fails in queue.items():
                if key in a and fails:
                    return 1, fails.pop(0)
            if "/commits/" in a:
                return 0, "someone\tfix: a subject"
            return 0, H
        t = Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run,
                  sleep=sleeps.append, log=logged.append, polls=1)
        return t, calls, sleeps, logged

    def stop(fn) -> str:
        try:
            fn()
        except Stop as e:
            return str(e)
        return ""

    def n(calls, key):
        return sum(key in c for c in calls)
    t, calls, sleeps, logged = train({"/commits/": [T]})
    check("read retry: train 8's shape, a transport error on the head commit's read then an answer, "
          "clears the head after exactly 2 calls, settling 5 s",
          stop(lambda: t.bot_tip(H)) == "" and n(calls, "/commits/") == 2 and sleeps == [5])
    check("read retry: and the settle is logged, never implied",
          any("read 1/4" in line and "TLS handshake timeout" in line and "sleeping 5s" in line
              for line in logged))
    t, calls, sleeps, _ = train({"/commits/": ["gh: Not Found (HTTP 404)"]})
    check("read retry: a 404 on that read stops the train after exactly 1 call, with no settle",
          "could not be read: gh: Not Found (HTTP 404)" in stop(lambda: t.bot_tip(H))
          and n(calls, "/commits/") == 1 and sleeps == [])
    spent = ["gh: Server Error (HTTP 500)", T, "gh: HTTP 502", "gh: Service Unavailable (HTTP 503)",
             "gh: Gateway Timeout (HTTP 504)"]
    t, calls, sleeps, _ = train({"/commits/": list(spent)})
    said = stop(lambda: t.bot_tip(H))
    check("read retry: five transient failures queued, one past the budget, stop the train after "
          "exactly 4 calls, settling 5/15/45 s",
          n(calls, "/commits/") == 4 and sleeps == [5, 15, 45])
    check("read retry: naming the last error and the attempt count",
          said.endswith("gh: Service Unavailable (HTTP 503) (after 4 attempts)"))
    t, calls, sleeps, _ = train({"headRefOid": ['Post "https://api.github.com/graphql": EOF']})
    check("read retry: `gh pr view` is a read: a transport error on the head read, then the head",
          t.head(7) == H and n(calls, "headRefOid") == 2 and sleeps == [5])
    t, calls, sleeps, _ = train({"--method POST": ["gh: Bad Gateway (HTTP 502)"]})
    code, _ = t.run(["gh", "api", "--method", "POST", "repos/o/r/git/commits", "--input", "-"])
    check("read retry: a write is never retried: a 502 on a POST is answered after exactly 1 call",
          code == 1 and n(calls, "--method POST") == 1 and sleeps == [])
    t, calls, sleeps, _ = train({"pr merge": ["gh: Bad Gateway (HTTP 502)"]})
    code, _ = t.run(["gh", "pr", "merge", "7", "--repo", "o/r", "--merge"])
    check("read retry: and neither is a merge", code == 1 and n(calls, "pr merge") == 1 and sleeps == [])


def _unwind_self_test(check) -> None:
    """The closing lines of a train or batch are not cut short by a stop and do not
    swallow one. A train TERMed twice mid-unwind still deletes the hold ref (the
    second TERM is dropped: the stop is already unwinding). A FIRST TERM landing in
    the release that closes batch 1 is deferred, not discarded: batch 2 never runs
    and the train exits 143 once the hold DELETE has gone out. The driver stubs `gh`
    and makes the worktree release take 2 s. Null controls send no signal (both
    batches merge) or one TERM (the DELETE goes out). The mutants are
    the source with one marked line replaced, run for real: the old SIG_IGN
    (a first signal is discarded) and a defer that never re-raises (it is lost as well)."""
    mark = "# mut" + ":"
    prelude = (
        "import sys, time, tempfile, types\nfrom pathlib import Path\n"
        f"SRC = {str(Path(__file__).resolve())!r}\nMARK = {mark!r}\n"
        "def load(mut):\n"
        "    src = Path(SRC).read_text().split('\\n')\n"
        "    for name, repl in mut.items():\n"
        "        hit = [i for i, l in enumerate(src) if l.rstrip().endswith(MARK + name)]\n"
        "        assert len(hit) == 1, (name, hit)\n"
        "        l = src[hit[0]]; src[hit[0]] = l[:len(l) - len(l.lstrip())] + repl\n"
        "    mod = types.ModuleType('merge_train'); mod.__file__ = SRC\n"
        "    sys.modules['merge_train'] = mod\n"
        "    exec(compile('\\n'.join(src), SRC, 'exec'), mod.__dict__)\n"
        "    return mod\n"
        "MUTANTS = {'real': {}, 'sigign': {'stopign': 'handler = signal.SIG_IGN'},\n"
        "           'noraise': {'deferdeliver': 'pass'}}\n"
        "m = load(MUTANTS[sys.argv[2]])\n"
        "rec = open(sys.argv[1], 'a')\n"
        "def run(argv, cwd=None, stdin=None):\n"
        "    rec.write(' '.join(argv) + '\\n'); rec.flush()\n"
        "    if argv[:3] == ['git', 'worktree', 'list']:\n"  # /x is registered, as in life, so it is removed
        "        return 0, 'worktree /x\\n\\n'\n"
        "    if argv[:3] == ['git', 'worktree', 'remove']:\n"
        "        rec.write('UNWINDING\\n'); rec.flush(); time.sleep(2)\n"
        "    return 0, ''\n")
    train_driver = prelude + (
        "m.Train._train = lambda self, q: time.sleep(60)\n"
        "t = m.Train('o/r', Path(tempfile.mkdtemp()), None, 'r', (), 1, run=run, log=lambda s: None)\n"
        "t.held = True; t.made_wts = [Path('/x')]\n"
        "m.stop_on_signal()\n"
        "rec.write('READY\\n'); rec.flush()\n"
        "try: t.train([])\n"
        "except SystemExit: pass\n")
    batch_driver = prelude + (
        "import signal\n"
        "m.queue_batches = lambda q: [[{'pr': 1}], [{'pr': 2}]]\n"
        "m.Train.queue_open = lambda self, b: None\n"
        "m.Train.queue_close = lambda self: None\n"
        "m.Train.queue_take = lambda self, b, k: k < len(b)\n"
        "m.Train.seen_mark = lambda self, *a, **k: None\n"
        "def _batch(self, b, name, total):\n"
        "    rec.write(f'BATCH {name}\\n'); rec.flush()\n"
        "    self.held = True; self.made_wts = [Path('/x')]\n"
        "    return False\n"
        "m.Train._batch = _batch\n"
        "t = m.Train('o/r', Path(tempfile.mkdtemp()), None, 'r', (), 1, run=run, log=lambda s: None)\n"
        "t._seen = {}\n"
        "m.stop_on_signal()\n"
        "rec.write('READY\\n'); rec.flush()\n"
        "try:\n"
        "    rc = t.batch([], 'T'); rec.write(f'RETURNED rc={rc}\\n')\n"
        "except SystemExit as e:\n"
        "    rec.write(f'SYSTEMEXIT {e.code}\\n')\n")

    def drive(driver: str, mode: str, terms: int, at: str) -> str:
        """Run the driver, send `terms` TERMs (the first once `at` is recorded,
        the others 0.5 s apart), return what it recorded."""
        with tempfile.TemporaryDirectory() as d:
            rec = Path(d) / "rec"
            p = subprocess.Popen([sys.executable, "-I", "-c", driver, str(rec), mode])
            for _ in range(300):
                if rec.exists() and at in rec.read_text():
                    break
                time.sleep(0.1)
            for k in range(terms):
                time.sleep(0.3 if k == 0 else 0.5)
                os.kill(p.pid, signal.SIGTERM)
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
            return rec.read_text()

    def deleted(terms: int, mode: str) -> bool:
        return "--method DELETE" in drive(train_driver, mode, terms, "READY")
    check("a train TERMed again during its unwind still deletes the hold ref",
          deleted(2, "real"))
    check("  null control: one TERM deletes the hold ref",
          deleted(1, "real"))
    # the batch seam: batch 1 completes normally and its release is where the TERM lands
    got = drive(batch_driver, "real", 1, "UNWINDING")
    check("a first TERM in batch 1's closing release stops the train: no second batch, exit 143",
          "BATCH T-b2" not in got and "SYSTEMEXIT 143" in got and "RETURNED" not in got)
    check("  and the hold DELETE is issued before the stop is delivered",
          "--method DELETE" in got)
    got = drive(batch_driver, "real", 0, "UNWINDING")
    check("  null control: with no signal both batches merge and the train returns 0",
          "BATCH T\n" in got and "BATCH T-b2" in got and "RETURNED rc=0" in got)
    got = drive(batch_driver, "sigign", 1, "UNWINDING")
    check("  mutant (old SIG_IGN): the first TERM is discarded and batch 2 runs",
          "BATCH T-b2" in got and "RETURNED rc=0" in got)
    got = drive(batch_driver, "noraise", 1, "UNWINDING")
    check("  mutant (defer never re-raises): the stop is lost as well and batch 2 runs",
          "BATCH T-b2" in got and "RETURNED rc=0" in got)


def _stop_self_test(check) -> None:
    """R10-PUSHER-REAP: a TERMed train ends the tool Train._run is running, and
    the tool's tree with it. The tool sources the real pr_args.sh and starts a
    two-level sleep tree recorded by pid; the driver is a python3 process
    running Train._run on it, TERMed once all three pids are recorded. The null
    control is the same driver without stop_on_signal: the tree survives, so
    the arm can see the defect it pins."""
    with tempfile.TemporaryDirectory() as d:
        tool, pids = Path(d) / "tool.sh", Path(d) / "pids"
        tool.write_text(f'. "{ROOT}/tools/audit/seat/pr_args.sh"; pr_exit_trap\n'
                        f'echo $$ >> "{pids}"\n'
                        f"bash -c 'sleep 30 & echo $! >> \"$0\"; wait' \"{pids}\" & echo $! >> \"{pids}\"\n"
                        "wait\n")

        def alive() -> list[int]:
            got = [int(x) for x in pids.read_text().split()] if pids.exists() else []
            live = []
            for k in got:
                try:
                    os.kill(k, 0)
                    live.append(k)
                except OSError:
                    pass
            return live

        def stopped(install: bool) -> tuple[int | None, int]:
            pids.write_text("")
            drv = ("import sys; sys.path.insert(0, sys.argv[1]); import merge_train as m; "
                   + ("m.stop_on_signal(); " if install else "") + "m.Train._run(['bash', sys.argv[2]])")
            p = subprocess.Popen([sys.executable, "-c", drv, str(Path(__file__).resolve().parent), str(tool)])
            for _ in range(200):
                if len(pids.read_text().split()) >= 3:
                    break
                time.sleep(0.05)
            p.terminate()
            try:
                rc = p.wait(15)
            except subprocess.TimeoutExpired:
                p.kill()
                rc = None
            for _ in range(30):  # a killed child can be a zombie for a moment
                if not alive():
                    break
                time.sleep(0.1)
            left = alive()
            for k in left:  # by pid, never a pattern
                os.kill(k, signal.SIGKILL)
            return rc, len(left)

        rc, left = stopped(True)
        check("a TERMed train exits 143 and leaves none of its tool's tree alive (R10-PUSHER-REAP)",
              rc == 143 and left == 0)
        rc, left = stopped(False)
        check("  null control: without stop_on_signal the train dies and its tool's tree survives",
              left == 3)


def _defer_wait_self_test(check, go, merged, cr, gt, gate_req, rollup_green: str) -> None:
    """R10-HOTFIX-TRAIN-DEFER-WAIT: a red GATE while gate.py's `busy` names a
    ci.yml run at the head is a wait, never a SKIP; the scenes are #3248's and
    the 13:01Z cycle's (2026-11-07, five recarries onto 28d46c49)."""
    E, C = 42237558635, 42237558473       # #3248: edit run (gate failed 14:55:47Z), code run (gate green 15:25:55Z)

    def wr(rid, status, suite, title="CI code pr=3248 base=main sha=a"):
        return {"id": rid, "status": status, "check_suite_id": suite, "display_title": title}

    def unit(name, suite, status="completed", conclusion="success", started="14:40"):
        return dict(cr(name, status, conclusion if status == "completed" else None, started), check_suite={"id": suite})

    edit_red = gt("failure", 1, "14:55:47", title="run(s) [42237558473] at this head are still being judged; their gate decides")
    running = [edit_red, unit("tests / closures", 2, "in_progress")]
    # The table both readings are pinned against: gate_busy over the train's two
    # reads, and gate.py's own busy over the per-run jobs gate.py reads itself.
    gp = _gate_py()
    judging_edit = wr(E, "in_progress", 1, "CI edit pr=3248 base=main sha=a")
    judging_jobs = [unit("prelude", 1), unit("arch-score / arch-score", 1), unit("budget-raise-gate / budget-raise-gate", 1),
                    unit("pr-contract", 1, conclusion="skipped"), unit(GATE, 1, "in_progress")]
    table = (
        ("a code run with a unit in progress is busy", [wr(E, "completed", 1), wr(C, "in_progress", 2)], running, [C]),
        ("a held run (action_required) is not busy", [wr(C, "action_required", 2)], [edit_red], []),
        ("a completed run is not busy", [wr(E, "completed", 1), wr(C, "completed", 2)], [edit_red], []),
        ("a run at its gate with every unit done is judging, not busy", [judging_edit], judging_jobs, []),
        ("the same run with pr-contract unfinished is busy (judging's null)", [judging_edit],
         judging_jobs[:3] + [unit("pr-contract", 1, "in_progress"), judging_jobs[4]], [E]))
    for what, ci_runs, crs, want in table:
        jobs = {}
        for c in sorted(crs, key=lambda c: c.get("started_at") or ""):
            jobs.setdefault(c["check_suite"]["id"], {})[c["name"]] = (c["status"], c["conclusion"])
        own = gp.busy({"run_id": float("inf")}, [{"id": r["id"], "title": r["display_title"], "status": r["status"],
                                                  "jobs": {} if r["status"] == "action_required" else jobs.get(r["check_suite_id"], {})}
                                                 for r in ci_runs])
        check(f"defer-wait table: {what} (gate_busy == gate.py busy == {want})", gate_busy(ci_runs, crs) == own == want)
    check("defer-wait: classify reads a red gate as pending while busy, red without (null: a red non-gate context "
          "stays red whatever is busy)",
          classify(latest_runs([edit_red]), [GATE], Busy([C])) == ("wait", [GATE], [])
          and classify(latest_runs([edit_red]), [GATE], gate_busy([], [])) == ("red", [], [GATE])
          and classify(latest_runs([cr("fast", conclusion="failure")]), ["fast"], Busy([C]))[0] == "red")
    code_gate_live = unit(GATE, 2, "in_progress", started="15:20")
    code_gate_green = unit(GATE, 2, started="15:20")
    scene = [  # one frame per check-runs read, i.e. per poll
        {"runs": running, "ci_runs": [wr(E, "completed", 1), wr(C, "in_progress", 2)]},
        {"runs": running, "ci_runs": [wr(E, "completed", 1), wr(C, "in_progress", 2)]},
        {"runs": [edit_red, code_gate_live], "ci_runs": [wr(E, "completed", 1), wr(C, "in_progress", 2)]},
        # the code run done, gate-sweep not yet started: one settle poll
        {"runs": [edit_red, code_gate_green], "ci_runs": [wr(E, "completed", 1), wr(C, "completed", 2)]},
        {"runs": [edit_red, unit(GATE, 1, "in_progress", started="15:27"), code_gate_green],
         "ci_runs": [wr(E, "in_progress", 1), wr(C, "completed", 2)]},
        {"runs": [edit_red, unit(GATE, 1, started="15:27"), code_gate_green],
         "ci_runs": [wr(E, "completed", 1), wr(C, "completed", 2)]}]
    w = dict(gate_req, frames=scene, rollup=(0, rollup_green))
    rc, lines, calls = go(w, polls=8)
    check("defer-wait #3248: the edit gate's red while code run 42237558473 runs is waited on, then it MERGES "
          "(the failing-test-first scene)",
          rc == 0 and merged(calls) and any("deferral while ci.yml run(s) [42237558473]" in ln for ln in lines)
          and any("waiting 1 poll(s) for gate-sweep" in ln for ln in lines))
    for k in range(5):  # 13:01Z: five recarries, each edit gate failing deferral 1210 s in, each code run running
        w = dict(gate_req, frames=scene, rollup=(0, rollup_green))
        rc, lines, calls = go(w, polls=8)
        if not (rc == 0 and merged(calls)):
            break
    check("defer-wait 13:01Z cycle: five of five deferring heads wait and merge, none SKIPs (the mutant's named case)",
          rc == 0 and merged(calls) and k == 4)
    rc, lines, calls = go(dict(gate_req, frames=[{"runs": [edit_red], "ci_runs": [wr(E, "completed", 1)]}],
                               rollup=(0, rollup_green)), polls=8)
    check("defer-wait null: a red gate with no unfinished ci.yml run at the head still SKIPs, on its first poll",
          rc == 1 and not merged(calls) and "red at the head: gate" in lines[-1] and "beat:" not in " ".join(lines))
    code_red = unit(GATE, 2, conclusion="failure", started="15:20")
    rc, lines, calls = go(dict(gate_req, frames=scene[:3] + [
        {"runs": [edit_red, code_red], "ci_runs": [wr(E, "completed", 1), wr(C, "completed", 2)]}],
        rollup=(0, rollup_green)), polls=8)
    check("defer-wait null: a genuine code-run failure still SKIPs once that run finishes (no green suite: no settle)",
          rc == 1 and not merged(calls) and "red at the head: gate" in lines[-1]
          and not any("gate-sweep" in ln for ln in lines))
    w = dict(gate_req, frames=[scene[3]], rollup=(0, rollup_green))
    rc, lines, calls = go(w, polls=8)
    check("defer-wait bound: a sweep that never re-runs the red leaves it standing one poll later, a SKIP "
          "(two red polls, two ci.yml listing reads)",
          rc == 1 and not merged(calls) and "red at the head: gate" in lines[-1] and w.get("ci_list_reads") == 2)
    rc, lines, calls = go(dict(gate_req, frames=scene[:1], rollup=(0, rollup_green)), polls=3)
    check("defer-wait bound: a code run that never finishes ends in TIMEOUT within `polls`, never merges",
          rc == 1 and not merged(calls) and "TIMEOUT" in lines[-1])
    rc, lines, calls = go(dict(gate_req, frames=[{"runs": [edit_red]}], ci_runs_out=(1, "HTTP 502"),
                               rollup=(0, rollup_green)), polls=3)
    check("defer-wait: an unreadable runs listing reads no run busy -- the red stands, logged, never a merge",
          rc == 1 and not merged(calls) and "red at the head: gate" in lines[-1]
          and any("runs listing is unreadable" in ln for ln in lines))
    # The `classify` subcommand (dispatch's and every reviewer's CI wait, "exits
    # 1 RED") reads the same deferral through the same predicate (round 2).
    def cli(frame, ci_out=None, wall=time.time, cr_out=None):
        logged: list = []

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "repos/o/r/rulesets" in argv or "repos/o/r/rulesets/7" in argv:
                return gh_read.fake_ruleset(argv, "7", GATE)
            if "actions/workflows/ci.yml/runs" in a:
                return ci_out or (0, "\n".join(json.dumps(r) for r in frame.get("ci_runs", [])))
            if "check-runs" in a:
                return cr_out or (0, "\n".join(json.dumps(c) for c in frame["runs"]))
            return 9, "unstubbed: " + a
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=lambda s: None, log=logged.append, wall=wall)
        return classify_cmd(t, "a" * 40, None, False), logged
    (rc, line), _ = cli(scene[0])
    check("defer-wait CLI #3248: `classify` reads the deferring edit gate as WAIT (exit 3) while code run "
          "42237558473 runs, never RED", rc == 3 and line.startswith("WAIT ") and line.endswith("red: none"))
    (rc, line), _ = cli({"runs": [edit_red], "ci_runs": [wr(E, "completed", 1)]})
    check("defer-wait CLI null: a red gate with no unfinished ci.yml run still reads RED (exit 1)",
          rc == 1 and line.startswith("RED ") and line.endswith("red: " + GATE))
    (rc, line), logged = cli({"runs": [edit_red]}, ci_out=(1, "HTTP 502"))
    check("defer-wait CLI: an unreadable runs listing leaves the red standing (exit 1), logged",
          rc == 1 and line.startswith("RED ") and any("runs listing is unreadable" in ln for ln in logged))
    (rc, line), _ = cli({"runs": [edit_red, code_gate_green],
                         "ci_runs": [wr(E, "completed", 1), wr(C, "completed", 2)]})
    check("defer-wait CLI null: a red beside a green suite whose completion is unstamped takes no settle -- RED",
          rc == 1 and line.startswith("RED "))
    (rc, line), logged = cli({"runs": [code_gate_green]}, ci_out=(1, "HTTP 502"))
    check("defer-wait CLI: a green gate is read with no ci.yml listing read (no unreadable-listing log) -- GREEN",
          rc == 0 and line.startswith("GREEN ") and not logged)
    try:
        cli({"runs": []}, cr_out=(1, "HTTP 502"))
        refused = False
    except Stop:
        refused = True
    check("defer-wait CLI: unreadable check runs are a Stop (the caller's REFUSE), never a verdict", refused)
    # The `wait-ci` subcommand (wait_ci with no `only`) returns once every check
    # run concluded: the code run's units are done then, but gate-sweep's re-run
    # of the deferred red may not have started -- the same settle as the train's.
    def wait_all(frames):
        logged, reads = [], [0]

        def run(argv, cwd=ROOT, stdin=None):
            if "check-runs" in " ".join(argv):
                reads[0] += 1
                return 0, "\n".join(json.dumps(c) for c in frames[min(reads[0], len(frames)) - 1])
            return 9, "unstubbed"
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=lambda s: None, log=logged.append, polls=4)
        return t.wait_ci("a" * 40), logged, reads[0]
    swept = dict(edit_red, conclusion="success", started_at="15:27", output={"title": ""})
    red, logged, reads = wait_all([[edit_red, code_gate_green], [edit_red, swept, code_gate_green]])
    check("defer-wait wait-ci: a red gate beside a green suite, every run concluded, waits one poll for "
          "gate-sweep's re-run and reads its green", red == [] and reads == 2
          and any("waiting 1 poll(s) for gate-sweep" in ln for ln in logged))
    red, logged, reads = wait_all([[edit_red, code_gate_green]])
    check("defer-wait wait-ci bound: a sweep that never re-runs the red leaves it standing one poll later",
          red == [GATE] and reads == 2)
    red, logged, reads = wait_all([[edit_red]])
    check("defer-wait wait-ci null: a red gate with no green suite beside it is read on the first poll, no settle",
          red == [GATE] and reads == 1 and not logged)

    _settle_gap_self_test(check, cli, wr)
    _sweep_queue_self_test(check)


def _settle_gap_self_test(check, cli, wr) -> None:
    """The one-read readers' settle (R10-HOTFIX-TRAIN-DEFER-WAIT round 3): the
    gate-sweep gap at a38bd141 (code run 42404526059's gate 128512781341 green
    at 20:02:31Z, gate-sweep's attempt 2 of edit runs 42404527136/42406706258
    from 20:03:33Z, their gates re-listed 20:05:39Z), and #3293's train race at
    fefaa492 (edit run 42414123334's gate failed 21:07:57Z, code run
    42414123291 in progress)."""
    def ts(hms):
        return datetime.datetime.fromisoformat(f"2026-11-07T{hms}+00:00").timestamp()

    def g(cid, suite, conclusion, started, done=None, status="completed"):
        return {"name": GATE, "id": cid, "status": status, "conclusion": conclusion if status == "completed" else None,
                "started_at": f"2026-11-07T{started}Z", "check_suite": {"id": suite},
                **({"completed_at": f"2026-11-07T{done}Z"} if done else {})}
    CODE, E1, E2 = 42404526059, 42404527136, 42406706258
    def units(suite, started, done):  # each edit run's attempt-1 jobs, completed (ev/check-runs-head.jsonl)
        return [{"name": n, "status": "completed", "conclusion": c, "started_at": f"2026-11-07T{started}Z",
                 "completed_at": f"2026-11-07T{done}Z", "check_suite": {"id": suite}}
                for n, c in (("prelude", "success"), ("cancel-superseded", "success"), ("refresh", "success"),
                             ("budget-raise-gate / budget-raise-gate", "success"), ("arch-score / arch-score", "success"),
                             ("tests", "skipped"), ("hassfest", "skipped"), ("kernel-points", "skipped"),
                             ("governance", "skipped"), ("validate", "skipped"), ("codeql", "skipped"),
                             ("pr-contract", "skipped"))]
    reds = (units(114882436719, "19:05:54", "19:07:11") + [g(128499580417, 114882436719, "failure", "19:07:14", "19:19:15")]
            + units(114887946321, "19:33:13", "19:39:40") + [g(128507622651, 114887946321, "failure", "19:41:28", "19:53:38")])
    code_green = g(128512781341, 114882433887, "success", "20:01:55", "20:02:31")
    done = [wr(CODE, "completed", 114882433887), wr(E1, "completed", 114882436719, "CI edit pr=3290 base=main sha=a"),
            wr(E2, "completed", 114887946321, "CI edit pr=3290 base=main sha=a")]
    rerun = done[:1] + [dict(r, status="in_progress") for r in done[1:]]
    gap = {"runs": reds + [code_green], "ci_runs": done}
    bound = SWEEP_SETTLE_SECONDS
    (rc, line), _ = cli(gap, wall=lambda: ts("20:03:00"))
    check("settle gap a38bd141 20:03:00Z: the code gate green 29 s ago, no sweep yet -- `classify` reads WAIT (exit 3)",
          rc == 3 and line.startswith("WAIT ") and line.endswith("red: none"))
    (rc, line), _ = cli(dict(gap, ci_runs=rerun), wall=lambda: ts("20:04:00"))
    check("settle gap a38bd141 20:04:00Z: gate-sweep's attempt 2 running, its gates not re-listed -- WAIT (exit 3)",
          rc == 3 and line.startswith("WAIT "))
    (rc, line), _ = cli(dict(gap, ci_runs=rerun), wall=lambda: ts("20:02:31") + bound + 600)
    check("settle gap: a re-run attempt whose gate is not re-listed is a wait past the bound too (the re-run read)",
          rc == 3 and line.startswith("WAIT "))
    swept = [dict(r, conclusion="success", started_at="2026-11-07T20:05:39Z", completed_at="2026-11-07T20:06:15Z",
                  id=r["id"] + 1) for r in reds if r["name"] == GATE]
    (rc, line), _ = cli({"runs": reds + swept + [code_green], "ci_runs": done}, wall=lambda: ts("20:06:20"))
    check("settle gap a38bd141 20:06:20Z: swept -- GREEN (exit 0)", rc == 0 and line.startswith("GREEN "))
    (rc, line), _ = cli(gap, wall=lambda: ts("20:02:31") + bound + 1)
    check(f"settle gap null: past the bound ({bound} s) with no re-run, the red stands -- RED (exit 1), "
          "a sweep that never comes still ends RED", rc == 1 and line.startswith("RED ") and line.endswith("red: " + GATE))
    (rc, line), _ = cli(gap, wall=lambda: ts("20:02:31") + bound)
    check("settle gap: at exactly the bound the settle still holds -- WAIT", rc == 3)
    (rc, line), _ = cli(gap, wall=lambda: ts("20:02:31"))
    check("settle gap: a read in the code gate's completion second (age 0) is inside the settle -- WAIT", rc == 3)
    (rc, line), _ = cli(gap, wall=lambda: ts("20:02:00"))
    check("settle gap: a completion stamped ahead of the reading clock is unknowable, no settle -- RED",
          rc == 1 and line.startswith("RED "))
    (rc, line), _ = cli({"runs": reds + [dict(code_green, conclusion="failure")], "ci_runs": done},
                        wall=lambda: ts("20:03:00"))
    check("settle gap null: a content FAIL of the code gate leaves no green suite, no settle -- RED at once",
          rc == 1 and line.startswith("RED "))
    # #3293 at fefaa492: both runs created 21:04:55Z; the edit gate failed
    # deferring while code run 42414123291's units still ran.
    CODE2, EDIT2 = 42414123291, 42414123334
    edit_red = g(128528991330, 114906715876, "failure", "21:07:26", "21:07:57")
    closures = {"name": "tests / closures", "id": 128528714784, "status": "in_progress", "conclusion": None,
                "started_at": "2026-11-07T21:07:17Z", "check_suite": {"id": 114906715780}}
    race = {"runs": [edit_red, closures],
            "ci_runs": [wr(CODE2, "in_progress", 114906715780, "CI code pr=3293 base=main sha=a"),
                        wr(EDIT2, "completed", 114906715876, "CI edit pr=3293 base=main sha=a")]}
    (rc, line), _ = cli(race, wall=lambda: ts("21:08:30"))
    check("#3293 race: the edit gate failed while code run 42414123291 runs -- `classify` reads WAIT (exit 3), "
          "never RED", rc == 3 and line.startswith("WAIT ") and line.endswith("red: none"))
    (rc, line), _ = cli(dict(race, ci_runs=race["ci_runs"][1:]), wall=lambda: ts("21:08:30"))
    check("#3293 null: the same edit gate failure with no code run in progress stays RED (exit 1)",
          rc == 1 and line.startswith("RED "))
    code_red = g(128530000001, 114906715780, "failure", "21:20:00", "21:20:30")
    (rc, line), _ = cli({"runs": [edit_red, dict(closures, status="completed", conclusion="failure"), code_red],
                         "ci_runs": [dict(r, status="completed") for r in race["ci_runs"]]}, wall=lambda: ts("21:20:40"))
    check("#3293 null: once the code run ends in a content FAIL, no run in progress and no settle -- RED (exit 1)",
          rc == 1 and line.startswith("RED "))


def _sweep_queue_self_test(check) -> None:
    """GATE-SWEEP-QUEUE-WAIT (#3446 at 4cc5d8b962): gate-sweep's run was created
    3 s after the green gate and its job started ten minutes later, past the
    one-poll settle. A red GATE beside a green suite is a wait while a
    gate-sweep.yml run created at or after that green is queued or in progress."""
    H = "a" * 40
    END = "2026-11-12T08:31:14Z"

    def g(cid, suite, conclusion, done):
        return {"name": GATE, "id": cid, "status": "completed", "conclusion": conclusion, "started_at": done,
                "completed_at": done, "check_suite": {"id": suite}}
    red, green = g(1, 11, "failure", "2026-11-12T08:30:50Z"), g(2, 12, "success", END)
    swept = g(3, 11, "success", "2026-11-12T08:42:30Z")

    def sw(status):
        return [{"id": 42987689816, "status": status, "created_at": "2026-11-12T08:31:17Z"}]

    def drive(frames, polls=6, only=True):
        """frames: per poll (check runs, sweep listing); the last repeats."""
        logged, urls, n = [], [], [0]

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "gate-sweep.yml/runs" in a:
                urls.append(a)
                return 0, "\n".join(json.dumps(r) for r in frames[min(n[0], len(frames)) - 1][1])
            if "ci.yml/runs" in a:
                return 0, ""
            if "check-runs" in a:
                n[0] += 1
                return 0, "\n".join(json.dumps(c) for c in frames[min(n[0], len(frames)) - 1][0])
            return 9, "unstubbed: " + a
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=lambda s: None, log=logged.append, polls=polls,
                  wall=lambda: datetime.datetime.fromisoformat(END.replace("Z", "+00:00")).timestamp() + 3600)
        return (t.wait_ci(H, only=[GATE]) if only else t.wait_ci(H)), logged, urls, t
    base = [red, green]
    r, lg, urls, _ = drive([(base, sw("queued"))] * 3 + [(base, sw("in_progress")), ([red, green, swept], sw("completed"))])
    check("sweep queue: a sweep created after the green gate, queued then in progress for four polls, is waited on "
          "past the one-poll settle and its green is read", r == [] and any("queued or in progress" in x for x in lg))
    check("sweep queue: the listing read is bounded below by the green gate's completed_at",
          urls and all(f"created=%3E%3D{END}" in u for u in urls))
    r, lg, _, _ = drive([(base, sw("completed"))])
    check("sweep queue null: a completed sweep with the red unchanged is RED after the settle poll",
          r == [GATE] and not any("queued or in progress" in x for x in lg))
    r, lg, _, _ = drive([(base, [])])
    check("sweep queue null: no sweep run at all is RED after the settle poll", r == [GATE])
    r, _, _, _ = drive([(base, sw("queued"))], polls=3)
    check("sweep queue bound: a sweep that stays queued ends in TIMEOUT within polls", r == ["TIMEOUT"])
    r, _, _, _ = drive([([red], sw("queued"))])
    check("sweep queue null: with no green gate suite beside the red, a queued sweep is not waited on (no listing read)",
          r == [GATE])
    r, lg, _, _ = drive([(base, sw("queued"))] * 2 + [([red, green, swept], sw("completed"))], only=False)
    check("sweep queue wait-ci: every run concluded, a queued sweep is waited on too", r == [])
    r, lg, _, t = drive([(base, sw("queued"))])
    last = latest_runs(base)
    check("sweep queue classify_at: a queued sweep reads WAIT, a completed one RED (the one-read readers)",
          t.classify_at(H, base, [GATE])[0] == "wait")
    r, lg, _, t = drive([(base, sw("completed"))])
    check("sweep queue classify_at null: a completed sweep, past the settle, reads RED",
          t.classify_at(H, base, [GATE])[0] == "red")


def _state_self_test(check, go, merged, throwaway_git_init) -> None:
    """THE STATE CLASSIFIER (R10-FLOW-MAIN-GATE, Lean flow study K15)."""
    import contextlib
    import io

    def cr(name, status="completed", conclusion="success", started="1", cid=1, url=""):
        return {"name": name, "status": status, "started_at": started, "id": cid, "details_url": url,
                "conclusion": conclusion if status == "completed" else None}

    req = ["fast", "mutation", "typing", "record"]
    e7 = latest_runs([cr("fast"), cr("mutation", "in_progress"), cr("typing", "queued"),
                      cr("record", conclusion="failure"), cr("record-autofix", conclusion="failure")])
    check("K15 (a): main e7c66485's shape -- required contexts in flight, record and record-autofix red -- "
          "reads wait, never red, even with record listed as required",
          classify(e7, req, gate_busy([], [])) == ("wait", ["mutation", "typing"], []))
    check("K15 (a): every required context green reads green; a non-required red is not counted",
          classify(latest_runs([cr("fast"), cr("mutation"), cr("typing"), cr("codeql", conclusion="failure")]),
                   req, gate_busy([], [])) == ("green", [], []))
    check("K15 (a): a failed required context reads red while another is still in flight",
          classify(latest_runs([cr("fast", conclusion="failure"), cr("mutation", "in_progress"), cr("typing")]),
                   req, gate_busy([], [])) == ("red", ["mutation"], ["fast"]))
    check("K15 (a): judged on the latest run of each context -- a re-run that went green clears the red",
          classify(latest_runs([cr("fast", conclusion="failure"), cr("fast", started="2"), cr("mutation"),
                                cr("typing")]), req, gate_busy([], []))[0] == "green")
    check("K15 (a): a required context with no run yet is wait, never green",
          classify(latest_runs([cr("fast"), cr("mutation")]), req, gate_busy([], [])) == ("wait", ["typing"], []))
    try:
        classify(e7, None, gate_busy([], []))
        refused = False
    except ValueError:
        refused = True
    check("K15 (a): an unreadable ruleset is a refusal, never green", refused)
    # The --overlap main gate on the e7c66485 shape: logged as a wait, with
    # no "not green" and no revert; a failed required context is still RED.
    for runs, want in (([cr("fast", "in_progress"), cr("record", conclusion="failure")], "wait"),
                       ([cr("fast", conclusion="failure")], "red")):
        lines: list[str] = []
        body = "\n".join(json.dumps(c) for c in runs)
        with tempfile.TemporaryDirectory() as d:
            Train("o/r", Path(d), None, "", (), 1, run=lambda argv, cwd=ROOT, stdin=None: (0, body),
                  sleep=lambda s: None, log=lines.append, polls=1, overlap=True,
                  base="batch/x").main_green("a" * 40, ["fast", "record"], "after #7's unproved merge: revert it first")
        said = " ".join(lines)
        check(f"K15 (a): the --overlap gate logs main {want.upper()} for "
              f"{'pending plus a record red' if want == 'wait' else 'a failed required context'}",
              said.startswith("OVERLAP: ") and ("revert" in said) == (want == "red")
              and ("still running" in said) == (want == "wait") and ("is RED" in said) == (want == "red"))
    lines = []
    with tempfile.TemporaryDirectory() as d:
        Train("o/r", Path(d), None, "", (), 1, run=lambda argv, cwd=ROOT, stdin=None: (1, "HTTP 502"),
              sleep=lambda s: None, log=lines.append, polls=1, overlap=True,
              base="batch/x").main_green("a" * 40, ["fast", "record"], "revert it first")
    check("K15 (a): unreadable check runs log the --overlap gate as unreadable, never as a wait on every "
          "context (null control: the readable arms above)",
          len(lines) == 1 and "check runs unreadable" in lines[0] and "still running" not in lines[0])
    # A5 (R10-CI-LAYOUT P2b): the umbrella's `gate`, one per CI run (check
    # suite) at a head. Head (i): an older red beside a newer green; head (ii):
    # an older green beside a newer red. Both RED, as GitHub's every-suite
    # rule reads them (#2009); a re-run inside one suite is not a second suite.
    def gt(conclusion="success", suite=1, started="1", status="completed", title=""):
        c = cr(GATE, status, conclusion, started)
        return dict(c, check_suite={"id": suite}, output={"title": title})
    for what, runs in (("(i) an older red gate suite beside a newer green one",
                        [gt("failure", 1, "1"), gt("success", 2, "2")]),
                       ("(ii) an older green gate suite beside a newer red one",
                        [gt("success", 1, "1"), gt("failure", 2, "2")])):
        check(f"A5 {what} reads RED, never green (the worst suite stands)",
              classify(latest_runs(runs), [GATE], gate_busy([], [])) == ("red", [], [GATE]))
    check("A5 null: two green gate suites read green, and a red attempt re-run green inside ONE suite is green",
          classify(latest_runs([gt("success", 1, "1"), gt("success", 2, "2")]), [GATE], gate_busy([], []))[0] == "green"
          and classify(latest_runs([gt("failure", 1, "1"), gt("success", 1, "2")]), [GATE], gate_busy([], []))[0] == "green")
    check("A5: a gate suite still running beside a red one is a wait, not yet a verdict",
          classify(latest_runs([gt("failure", 1, "1"), gt(None, 2, "2", "in_progress")]), [GATE], gate_busy([], []))[0] == "wait")
    check("A5/A1 item 4: a RATE-LIMITED gate (gate.py exit 3, a failed job) is red; so is a skipped or neutral "
          "gate, which judged nothing (null: a skipped non-gate context still reads green)",
          all(classify(latest_runs([gt(c, title=tt)]), [GATE], gate_busy([], []))[0] == "red"
              for c, tt in (("failure", "RATE-LIMITED reset_epoch=1"), ("skipped", ""), ("neutral", "")))
          and classify(latest_runs([cr("fast", conclusion="skipped")]), ["fast"], gate_busy([], []))[0] == "green")
    owed = judged(gating_names([GATE, "nightly-status"]))
    check("owed-reds: the required set is the ruleset's plus gate_required less NOT_GATING -- a unit is owed, "
          "a NOT_GATING reporter the ruleset lists is not (null: tests / nightly-status is in neither)",
          GATE in owed and "tests / fast (3.14)" in owed and "nightly-status" not in owed
          and "tests / nightly-status" not in owed)
    class _Req:  # owed-reds over a stub train: the PR-head ruleset, and a Stop
        def __init__(self, got=None):
            self.got, self.asked = got, []

        def required(self, pr_head=False):
            self.asked.append(pr_head)
            if self.got is None:
                raise Stop("ruleset", "unreadable")
            return self.got
    ok_t, bad_t = _Req([GATE, "nightly-status"]), _Req()
    rc_ok, out_ok = owed_reds(ok_t)
    check("owed-reds: rc 0 prints judged(gating_names) of the PR-head ruleset, one per line "
          "(null: an unreadable ruleset is rc 2 and a REFUSE line, never an empty set)",
          (rc_ok, out_ok.split("\n"), ok_t.asked) == (0, owed, [True])
          and owed_reds(bad_t) == (2, "REFUSE ruleset: unreadable") and bad_t.asked == [True])
    names = gating_names([GATE])
    check("item 11: once the ruleset is [gate], a unit's red is classed REQUIRED by the fixture's gate_required "
          "(null: an old-layout ruleset passes through unchanged)",
          GATE in names and "tests / closures" in names and "tests / coverage-ratchet" in names
          and gating_names(["fast", "closures"]) == ["fast", "closures"] and gating_names(None) is None)

    H0 = "a" * 40  # go()'s head

    def rollup(*gates, oid=H0, more=False, extra=()):
        nodes = [{"__typename": "CheckRun", "name": GATE, "status": s, "conclusion": c, "isRequired": True}
                 for s, c in gates] + list(extra)
        return {"data": {"repository": {"pullRequest": {"commits": {"nodes": [{"commit": {
            "oid": oid, "statusCheckRollup": {"contexts": {"pageInfo": {"hasNextPage": more}, "nodes": nodes}}}}]}}}}}
    ok_g = ("COMPLETED", "SUCCESS")
    check("A5 platform: required gate runs all passing are green; an older failing suite is red; one in "
          "flight is a wait",
          platform_gate(rollup(ok_g, ok_g), H0)[0] == "green"
          and platform_gate(rollup(("COMPLETED", "FAILURE"), ok_g), H0)[0] == "red"
          and platform_gate(rollup(ok_g, ("IN_PROGRESS", None)), H0)[0] == "wait")
    nonreq = {"__typename": "CheckRun", "name": "tests / fast (3.14)", "status": "COMPLETED",
              "conclusion": "FAILURE", "isRequired": False}
    check("A5 platform: no required gate run (another app's gate, or none) is red; GitHub requiring "
          "anything besides gate is red; a non-required red is not counted (null)",
          platform_gate(rollup(), H0)[0] == "red"
          and platform_gate(rollup(ok_g, extra=[dict(nonreq, isRequired=True)]), H0)[0] == "red"
          and platform_gate(rollup(ok_g, extra=[nonreq]), H0)[0] == "green")
    check("A5 platform: a rollup of another head, or one not read whole, is unread, never agreement",
          platform_gate(rollup(ok_g, oid="f" * 40), H0)[0] == "unread"
          and platform_gate(rollup(ok_g, more=True), H0)[0] == "unread"
          and platform_gate({"data": None}, H0)[0] == "unread")
    # R10-HOTFIX-TRAIN-CONTEXT-PAGES: a required context on page 2 is judged, never skipped.
    def pager(*pages, oid=H0, oid_late=None):
        """A faked listing: page k answers pages[k]; reads records the cursors asked."""
        reads = []

        def fetch(cursor):
            reads.append(cursor)
            k = 0 if cursor is None else int(cursor)
            pl = rollup(oid=oid_late if k and oid_late else oid, more=k + 1 < len(pages), extra=pages[k])
            pl["data"]["repository"]["pullRequest"]["commits"]["nodes"][0]["commit"]["statusCheckRollup"][
                "contexts"]["pageInfo"]["endCursor"] = str(k + 1)
            return pl
        return fetch, reads
    filler = [dict(nonreq, name=f"x{i}") for i in range(3)]
    gate_p1 = {"__typename": "CheckRun", "name": GATE, "status": "COMPLETED", "conclusion": "SUCCESS", "isRequired": True}
    late = lambda c: {"__typename": "CheckRun", "name": GATE, "status": "COMPLETED", "conclusion": c, "isRequired": True}
    f_red, r_red = pager(filler, [late("FAILURE")])
    f_grn, r_grn = pager(filler, [late("SUCCESS")])
    f_one, r_one = pager([gate_p1] + filler)
    f_old, r_old = pager([gate_p1], [late("SUCCESS")], oid="f" * 40)
    f_inf, _ = pager(*([[gate_p1]] * (gh_read.MAX_PAGES + 2)))
    f_mid, r_mid = pager([gate_p1], [late("FAILURE")], oid_late="f" * 40)
    got_red = platform_gate(rollup_walk(f_red, H0), H0)[0]
    got_grn = platform_gate(rollup_walk(f_grn, H0), H0)[0]
    check("A5 platform: a required context on page 2 that is red reads RED, green reads GREEN "
          "(null: the one-page head makes the same single read, [None]; a walk past the page cap "
          "and a later page at another head are unread)",
          (got_red, got_grn) == ("red", "green") and r_red == r_grn == [None, "1"]
          and platform_gate(rollup_walk(f_one, H0), H0)[0] == "green" and r_one == [None]
          and platform_gate(rollup_walk(f_inf, H0), H0)[0] == "unread"
          and platform_gate(rollup_walk(f_old, H0), H0)[0] == "unread")
    check("A5 platform: a later page whose oid differs from the first page's is unread, never merged in "
          "(null: the same listing at one oid reads red from its page 2)",
          platform_gate(rollup_walk(f_mid, H0), H0)[0] == "unread" and r_mid == [None, "1"]
          and platform_gate(rollup_walk(pager([gate_p1], [late("FAILURE")])[0], H0), H0)[0] == "red")
    f_p1red, _ = pager([late("FAILURE")], [late("SUCCESS")])
    f_p1oth, _ = pager([dict(nonreq, isRequired=True)], [late("SUCCESS")])
    f_p2red, _ = pager([gate_p1], [dict(nonreq, isRequired=True)])
    check("A5 platform: the merge keeps page 1's nodes: a red required gate, or another required context, on page 1 "
          "reads RED though page 2's rerun is green (null: a red other-required context on page 2 reads red too)",
          platform_gate(rollup_walk(f_p1red, H0), H0)[0] == "red"
          and platform_gate(rollup_walk(f_p1oth, H0), H0)[0] == "red"
          and platform_gate(rollup_walk(f_p2red, H0), H0)[0] == "red")
    gate_req = {"required": f"{GATE}\n"}
    for what, w, merges in (
            ("train green, GitHub green: it merges", dict(gate_req, runs=[gt()], rollup=(0, json.dumps(rollup(ok_g)))), True),
            ("train green, GitHub red (a suite the train never saw): a disagreement stops it",
             dict(gate_req, runs=[gt()], rollup=(0, json.dumps(rollup(ok_g, ("COMPLETED", "FAILURE"))))), False),
            ("train green, the rollup unreadable: stopped, never agreement",
             dict(gate_req, runs=[gt()]), False),
            ("head (i) at the train: an older red suite stops it before any cross-check",
             dict(gate_req, runs=[gt("failure", 1, "1"), gt("success", 2, "2")],
                  rollup=(0, json.dumps(rollup(ok_g)))), False)):
        rc, lines, calls = go(w)
        check(f"A5 serial: {what}", (rc == 0 and merged(calls)) == merges
              and (merges or not merged(calls)) and ("A5" in lines[-1] or merges or "red at the head" in lines[-1]))
    def train_pages(cursor):  # page 2 (cursor "1") carries a red required gate; page 1 alone is green
        k = 0 if cursor is None else int(cursor)
        pl = rollup(ok_g if k == 0 else ("COMPLETED", "FAILURE"), more=k == 0)
        pl["data"]["repository"]["pullRequest"]["commits"]["nodes"][0]["commit"]["statusCheckRollup"][
            "contexts"]["pageInfo"]["endCursor"] = "1"
        return 0, json.dumps(pl)
    w = dict(gate_req, runs=[gt()], rollup_pages=train_pages)
    rc, lines, calls = go(w)
    check("A5 serial: the train passes each page's endCursor on the next read, so a red required gate on "
          "page 2 stops the merge (null: a one-page rollup is read once, with no cursor, and merges)",
          not merged(calls) and w["rollup_cursors"][:2] == [None, "1"] and "red" in " ".join(lines))
    w = dict(gate_req, runs=[gt()], rollup_pages=lambda c: (0, json.dumps(rollup(ok_g))))
    rc, lines, calls = go(w)
    check("A5 serial: the query the train sends asks for the page cursor and takes the `after` argument "
          "(a real GitHub would otherwise serve page 1 forever, or refuse the unused variable)",
          bool(w["rollup_queries"]) and all("endCursor" in q and "contexts(first:100,after:$after)" in q
                                            for q in w["rollup_queries"]))
    check("A5 serial null: a one-page rollup is read once, with no cursor, and merges",
          merged(calls) and w["rollup_cursors"] == [None])
    _defer_wait_self_test(check, go, merged, cr, gt, gate_req, json.dumps(rollup(ok_g, ok_g)))
    rc, lines, calls = go({})  # go()'s default: the ruleset ["fast"], green runs
    check("A5 null: an old-layout ruleset (no gate) makes no platform read", rc == 0 and merged(calls)
          and not any("statusCheckRollup" in " ".join(c) for c in calls))
    # (b) a stale check-run: in progress over a completed workflow run.
    url = "https://github.com/o/r/actions/runs/119308796140/job/5"
    stale_cr = cr("budget-raise-gate", "in_progress", cid=7, url=url)
    check("K15 (b): stale only while its run has completed (null control: a run still in progress)",
          stale(stale_cr, "completed") and not stale(stale_cr, "in_progress")
          and not stale(cr("budget-raise-gate"), "completed"))

    def stale_world(run_status: str, clears: bool) -> dict:
        w = {"runs": [cr("fast"), stale_cr], "wf_runs": {"119308796140": run_status}}
        if clears:
            w["on_rerun"] = lambda: w.update(runs=[cr("fast"), stale_cr, cr("budget-raise-gate", started="2")])
        return w

    rc, lines, calls = go(stale_world("completed", True))
    reruns = [i for i, c in enumerate(calls) if c[-1].endswith("/actions/runs/119308796140/rerun-failed-jobs")]
    first_merge = next((i for i, c in enumerate(calls) if c[:3] == ["gh", "pr", "merge"]), -1)
    check("K15 (b): a stale check-run at the head is re-run once, before the merge attempt, and logged "
          "with its run id",
          rc == 0 and merged(calls) and len(reruns) == 1 and reruns[0] < first_merge
          and any(ln.startswith("STALE ") and "119308796140" in ln for ln in lines))
    check("K15 (b) L7: the stale re-run is failed-only, never the whole run while GitHub accepts that",
          [c[-1].rsplit("/", 1)[-1] for c in calls if "/actions/runs/119308796140/rerun" in c[-1]]
          == ["rerun-failed-jobs"])
    w = stale_world("completed", True)
    w["failed_only_refused"] = True
    rc, lines, calls = go(w)
    posts = [c[-1].rsplit("/", 1)[-1] for c in calls if c[-1].endswith(("/rerun", "/rerun-failed-jobs"))]
    check("K15 (b) L7: a refused failed-only re-run falls back to the whole run, once, and merges "
          "(null: the accepted case above posts no whole-run re-run)",
          rc == 0 and merged(calls) and posts == ["rerun-failed-jobs", "rerun"])
    stale2 = cr("closures", "in_progress", cid=8, url=url)
    w = {"runs": [cr("fast"), stale_cr, stale2], "wf_runs": {"119308796140": "completed"}}
    w["on_rerun"] = lambda: w.update(runs=[cr("fast"), stale_cr, stale2, cr("budget-raise-gate", started="2"),
                                           cr("closures", started="2")])
    rc, lines, calls = go(w)
    check("K15 (b): two stale check-runs over one workflow run re-run that run once, not once per check-run",
          rc == 0 and merged(calls) and sum(c[-1].endswith(("/rerun", "/rerun-failed-jobs")) for c in calls) == 1
          and sum(ln.startswith("STALE ") for ln in lines) == 1)
    # P671 (TRAIN-WAIT-UNSTALE): a REQUIRED check-run queued over a completed run
    # holds the head wait itself, which never reaches `land`'s `unstale`.
    def wait_stale(run_status: str, clears: bool) -> dict:
        w = {"runs": [cr("fast", "queued", None, cid=9, url=url)], "wf_runs": {"119308796140": run_status}}
        if clears:
            w["on_rerun"] = lambda: w.update(runs=[cr("fast", started="2")])
        return w
    posts = lambda calls: [c for c in calls if c[-1].endswith(("/rerun", "/rerun-failed-jobs"))]
    rc, lines, calls = go(wait_stale("completed", True), polls=4)
    check("P671: a required check-run queued over a completed run is re-run by the head wait at poll "
          f"{STALE_POLL_FIRST}, once, and the wait concludes and merges (the #3455 shape)",
          rc == 0 and merged(calls) and len(posts(calls)) == 1
          and any(ln.startswith("STALE fast ") and "119308796140" in ln for ln in lines))
    rc, lines, calls = go(wait_stale("in_progress", True), polls=4)
    check("P671 null: a check-run pending over a run still in progress is not re-run, and the wait runs to its cap",
          not merged(calls) and posts(calls) == [])
    rc, lines, calls = go(wait_stale("completed", False), polls=3 + STALE_POLL_EVERY)
    check("P671: a second stale pass at the same head re-runs nothing (one post across "
          f"polls {STALE_POLL_FIRST} and {STALE_POLL_FIRST + STALE_POLL_EVERY})",
          not merged(calls) and len(posts(calls)) == 1)
    check("P671: the stale polls are 3, 9, 15 and no other in the first 15",
          [k for k in range(1, 16) if stale_poll(k)] == [3, 9, 15])
    asked: list = []

    class _Hold:  # carry 6 (ii): a priority run queued for two polls, then none
        def hold(self, h):
            asked.append(h)
            return "priority #10 run 901 is queued" if len(asked) <= 2 else None
    _cp_attr = Train.ci_pause
    Train.ci_pause = lambda self: _Hold()
    try:
        rc, lines, calls = go(stale_world("completed", True))
    finally:
        Train.ci_pause = _cp_attr
    held_at = [i for i, ln in enumerate(lines) if ln.startswith("HOLD stale re-run at ")]
    check("carry 6 (ii): the stale re-run of a non-priority head waits while a priority run is queued "
          "(HOLD, then HOLD-END after 2 polls), then re-runs once and merges",
          rc == 0 and merged(calls) and len(held_at) == 1 and "priority #10 run 901" in lines[held_at[0]]
          and any(ln.startswith("HOLD-END stale re-run") and "after 2 poll(s)" in ln for ln in lines)
          and len(asked) == 3 and sum(c[-1].endswith(("/rerun", "/rerun-failed-jobs")) for c in calls) == 1)
    asked.clear()
    Train.ci_pause = lambda self: type("_Never", (), {"hold": lambda s, h: asked.append(h)})()
    try:
        rc, lines, calls = go(stale_world("completed", True))
    finally:
        Train.ci_pause = _cp_attr
    check("carry 6 (ii) null: no priority run queued, the stale re-run is asked once and never waits",
          rc == 0 and merged(calls) and len(asked) == 1 and not any(ln.startswith("HOLD") for ln in lines))
    Train.ci_pause = lambda self: type("_Always", (), {"hold": lambda s, h: "priority #10 run 901 is queued"})()
    try:
        rc, lines, calls = go(stale_world("completed", True))
    finally:
        Train.ci_pause = _cp_attr
    check("carry 6 (ii): a priority queue that never drains holds HOLD_POLLS polls, then re-runs (HOLD-EXPIRED)",
          rc == 0 and merged(calls) and any(ln.startswith("HOLD-EXPIRED stale re-run") for ln in lines)
          and sum(c[-1].endswith(("/rerun", "/rerun-failed-jobs")) for c in calls) == 1)
    rc, lines, calls = go(stale_world("in_progress", False))
    check("K15 (b): a check-run whose run is still in progress is pending: no re-run (null control)",
          rc == 0 and not any(c[-1].endswith(("/rerun", "/rerun-failed-jobs")) for c in calls))
    rc, lines, calls = go(stale_world("completed", False))
    check("K15 (b): a re-run that leaves it unconcluded stops the merge, and never re-runs twice",
          rc == 1 and not merged(calls) and sum(c[-1].endswith(("/rerun", "/rerun-failed-jobs")) for c in calls) == 1)
    # (d) the `classify` CLI a reviewer dispatch asks: a pull request's head
    # is judged on every required context, PR_ONLY included; --main drops them.
    def cli(runs, ruleset="fast\npr-contract\n", *flags) -> "tuple[int, str]":
        def fake_run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "check-runs" in a:
                return 0, "\n".join(json.dumps(c) for c in runs)
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", ruleset)
            return 1, "unexpected"
        saved, buf = Train._run, io.StringIO()
        Train._run = staticmethod(fake_run)
        try:
            with contextlib.redirect_stdout(buf):
                rc = main(["classify", "a" * 40, *flags])
        finally:
            Train._run = saved
        return rc, buf.getvalue()

    def owed_cli(ruleset) -> "tuple[int, str]":  # `owed-reds` through main, the ruleset faked as `cli` fakes it
        def fake_run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", ruleset)
            return 1, "unexpected"
        saved, buf = Train._run, io.StringIO()
        Train._run = staticmethod(fake_run)
        try:
            with contextlib.redirect_stdout(buf):
                rc = main(["owed-reds"])
        finally:
            Train._run = saved
        return rc, buf.getvalue()
    rc_o, out_o = owed_cli(f"{GATE}\nnightly-status\n")
    rc_u, out_u = owed_cli("")
    check("owed-reds CLI: rc 0 prints the owed set, one name per line (null: an unreadable ruleset is rc 2, "
          "a REFUSE line and no name)",
          rc_o == 0 and out_o.split() and out_o.splitlines() == judged(gating_names([GATE, "nightly-status"]))
          and rc_u == 2 and out_u.startswith("REFUSE ") and GATE not in out_u.splitlines())

    red_pc = [cr("fast"), cr("pr-contract", conclusion="failure")]
    check("K15 (d): a pull request's head with a required context concluded failure is RED, not reviewable "
          "(rc 1); PR_ONLY is empty under the umbrella, so main's tip reads the same runs RED too",
          PR_ONLY == () and cli(red_pc)[0] == 1 and cli(red_pc)[1].startswith("RED ")
          and cli(red_pc, "fast\npr-contract\n", "--main")[0] == 1)
    check("K15 (d): a head still in flight is WAIT (rc 3) and reviewable; an unreadable ruleset refuses (rc 2)",
          cli([cr("fast", "in_progress"), cr("pr-contract")])[0] == 3 and cli(red_pc, "")[0] == 2)
    # R11-INSTR-head-readiness part A: `classify --stage` asks head_ready's table
    # through `Train.readiness`; main's tip runs are read only when the head is red.
    def stage_cli(head_runs, main_runs, stage, ms="CLEAN", live="a" * 40, steps=None, body="") -> "tuple[int, str, list]":
        calls = []

        def fake_run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            calls.append(a)
            if steps is not None and "/actions/jobs/" in a:  # the head's SELFTESTS job steps
                return 0, json.dumps(steps)
            if a.endswith("commits/main --jq .sha"):
                return 0, "c" * 40 + "\n"
            if "check-runs" in a:
                runs = main_runs if "c" * 40 in a else head_runs
                return (0, "\n".join(json.dumps(c) for c in runs)) if runs is not None else (1, "HTTP 502")
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n")
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, body if "body" in argv else json.dumps({"headRefOid": live, "mergeStateStatus": ms})
            return 1, "unexpected"
        saved, buf = Train._run, io.StringIO()
        Train._run = staticmethod(fake_run)
        try:
            with contextlib.redirect_stdout(buf):
                rc = main(["classify", "a" * 40, "--pr", "7", "--stage", stage])
        finally:
            Train._run = saved
        return rc, buf.getvalue(), calls
    red_fast = [cr("fast", conclusion="failure"), cr("pr-contract")]
    rc_i, out_i, _ = stage_cli(red_fast, [cr("fast", conclusion="failure")], "verdict")
    rc_n, out_n, _ = stage_cli(red_fast, [cr("fast")], "verdict")
    rc_u, out_u, _ = stage_cli(red_fast, None, "verdict")
    check("A classify --stage: a required red also red at main's tip is classed inherited, RED rc 1 cause "
          "red-inherited (row R today); null: green at main's tip is introduced; main unreadable is unread",
          rc_i == 1 and "cause: red-inherited reds: fast=inherited" in out_i
          and rc_n == 1 and "cause: red-introduced reds: fast=introduced" in out_n
          and rc_u == 1 and "cause: unread reds: fast=unread" in out_u)
    flight = [cr("fast", "in_progress"), cr("pr-contract")]
    rc_r, out_r, calls_r = stage_cli(flight, [cr("fast", conclusion="failure")], "review")
    rc_v, out_v, _ = stage_cli(flight, [], "verdict")
    check("A classify --stage: a pending required context is WAIT rc 3 at review and GREEN rc 0 at verdict; "
          "a head with no red reads main's tip not at all",
          rc_r == 3 and out_r.startswith("WAIT ") and "pending: fast " in out_r and "stage: review pending" in out_r
          and rc_v == 0 and "stage: verdict ready" in out_v and not any("commits/main" in c for c in calls_r))
    rc_m, out_m, _ = stage_cli([cr("fast"), cr("pr-contract")], [], "merge", live="9" * 40)
    rc_d, out_d, _ = stage_cli([cr("fast"), cr("pr-contract")], [], "train", ms="DIRTY")
    rc_g, out_g, _ = stage_cli([cr("fast"), cr("pr-contract"), cr("composed", conclusion="failure")],
                               [cr("composed", conclusion="failure")], "merge", ms="UNSTABLE")
    check("A classify --stage: a moved head is RED cause moved, DIRTY is cause conflict; a non-required red "
          "at UNSTABLE is GREEN at merge, named with its class",
          rc_m == 1 and "cause: moved" in out_m and rc_d == 1 and "cause: conflict" in out_d
          and rc_g == 0 and "reds: composed=inherited" in out_g)
    import head_ready as hr  # part E + ruling 2026-12-22: inherited-named waived at review/verdict in-tree; refusing copy as null
    named = [stage_cli(red_fast, [cr("fast", conclusion="failure")], "verdict", body=b)[0]
             for b in ("## Red checks\n\nfast: main's own\n", "## Red checks\n\nnone\n")]
    named_train = stage_cli(red_fast, [cr("fast", conclusion="failure")], "train", body="## Red checks\n\nfast: main's own\n")[0]
    _dec, refr = hr.decide, tuple((c, hr._NR("red-inherited")) if c == "inherited-named" else (c, v) for c, v in hr.TABLE)
    hr.decide = lambda f, s, table=refr: _dec(f, s, table)
    try:
        refused_named = stage_cli(red_fast, [cr("fast", conclusion="failure")], "verdict", body="## Red checks\n\nfast: main's own\n")[0]
    finally:
        hr.decide = _dec
    check("part E classify --stage (ruling 2026-12-22): inherited red named in ## Red checks is waived at verdict "
          "(GREEN rc 0), refused at train (RED rc 1); unnamed stays RED rc 1; refusing table refuses (null)",
          named == [0, 1] and named_train == 1 and refused_named == 1)
    # R12-DESIGN-REVIEW-READINESS: JSON output, claimnotes_only_dirty reads origin/main:.gitattributes (dr-12),
    # RAISE_GATE preserves SELFTESTS (revise point 4), ciproxy signature & ancestor stop-on-FAIL (revise point 2).
    rc_j, out_j, _ = stage_cli([cr("fast"), cr("pr-contract")], [], "review")
    def stage_cli_json(head_runs, main_runs, stage, ms="CLEAN", live="a" * 40, steps=None, body="", lane=False):
        saved, buf = Train._run, io.StringIO()
        def fr(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if steps is not None and "/actions/jobs/" in a:
                return 0, json.dumps(steps)
            if a.endswith("commits/main --jq .sha"):
                return 0, "c" * 40 + "\n"
            if "check-runs" in a:
                runs = main_runs if "c" * 40 in a else head_runs
                return (0, "\n".join(json.dumps(c) for c in runs)) if runs is not None else (1, "HTTP 502")
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n")
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, body if "body" in argv else json.dumps({"headRefOid": live, "mergeStateStatus": ms})
            return 1, "unexpected"
        Train._run = staticmethod(fr)
        try:
            with contextlib.redirect_stdout(buf):
                args = ["classify", "a" * 40, "--pr", "7", "--stage", stage, "--json"] + (["--ciproxy-lane"] if lane else [])
                rc = main(args)
        finally:
            Train._run = saved
        return rc, json.loads(buf.getvalue())
    rc_js, js = stage_cli_json([cr("fast"), cr("pr-contract")], [], "review")
    check("R12 classify --json emits schema-1 verdict with ci_source=github",
          rc_js == 0 and js["schema"] == 1 and js["ci_source"] == "github" and js["exit_code"] == 0 and js["gating_set"] == "units")
    # tests / mutation held at train/merge, waived at review/verdict (#3869)
    mut_red = [cr("fast"), cr("pr-contract"), cr(MUTATION_CONTEXT, conclusion="failure")]
    def mut_cli(stage):
        saved, buf = Train._run, io.StringIO()
        def fr(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if a.endswith("commits/main --jq .sha"):
                return 0, "c" * 40 + "\n"
            if "check-runs" in a:
                rs = [cr(MUTATION_CONTEXT)] if "c" * 40 in a else mut_red
                return 0, "\n".join(json.dumps(c) for c in rs)
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", f"fast\npr-contract\n{MUTATION_CONTEXT}\n")
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, json.dumps({"headRefOid": "a" * 40, "mergeStateStatus": "CLEAN"})
            return 1, "unexpected"
        Train._run = staticmethod(fr)
        try:
            with contextlib.redirect_stdout(buf):
                rc = main(["classify", "a" * 40, "--pr", "7", "--stage", stage, "--json"])
        finally:
            Train._run = saved
        return rc, json.loads(buf.getvalue())
    r_rev, j_rev = mut_cli("review")
    r_trn, j_trn = mut_cli("train")
    check("R12 #3869: tests / mutation red is ready at review (units) and refused at train (ruleset)",
          r_rev == 0 and j_rev["gating_set"] == "units" and r_trn == 1 and j_trn["gating_set"] == "ruleset"
          and MUTATION_CONTEXT in j_trn["reds"])
    # Real git fixture for dr-12 origin/main:.gitattributes, ciproxy signature, and ancestor stop-on-FAIL
    with tempfile.TemporaryDirectory(prefix="mt_r12.") as rtd:
        rp = Path(rtd)
        orig, work, idir = rp / "origin.git", rp / "work", rp / "id"
        idir.mkdir()
        key = idir / "identity-ciproxy.pem"
        subprocess.run(["openssl", "genrsa", "-out", str(key), "2048"], check=True, capture_output=True)
        other_key = rp / "other.pem"
        subprocess.run(["openssl", "genrsa", "-out", str(other_key), "2048"], check=True, capture_output=True)
        sys.path.insert(0, str(ROOT / "tests"))
        from throwaway_git import throwaway_git_init
        throwaway_git_init(str(orig), "-q", "--bare")
        genv = throwaway_git_init(str(work), "-q")
        def gw(*args):
            return subprocess.run(["git", "-C", str(work), *args], env=genv, check=True, capture_output=True, text=True).stdout.strip()
        def w_run(argv, cwd=ROOT, stdin=None):
            p = subprocess.run([argv[0], "-C", str(work), *argv[1:]] if argv[:1] == ["git"] else argv,
                               capture_output=True, text=True, env=genv)
            return p.returncode, p.stdout
        gw("remote", "add", "origin", str(orig))
        gw("checkout", "-q", "-b", "main")
        (work / ".gitattributes").write_text("claims.txt merge=claimnotes\n")
        (work / "claims.txt").write_text("base\n")
        (work / "code.txt").write_text("base\n")
        (work / "VERSION").write_text("1.0.0\n")
        gw("add", ".")
        gw("commit", "-qm", "base")
        gw("push", "-q", "origin", "HEAD:refs/heads/main")
        base_sha = gw("rev-parse", "HEAD")
        gw("fetch", "-q", "origin")
        # Plant a conflicting claim file + a working-tree-only .gitattributes claiming code.txt is claimnotes
        gw("checkout", "-q", "-b", "pr/cn", base_sha)
        (work / "claims.txt").write_text("branch\n")
        gw("add", "claims.txt"); gw("commit", "-qm", "pr claim")
        pr_cn = gw("rev-parse", "HEAD")
        gw("checkout", "-q", "-b", "pr/code", base_sha)
        (work / "code.txt").write_text("branch\n")
        gw("add", "code.txt"); gw("commit", "-qm", "pr code")
        pr_code = gw("rev-parse", "HEAD")
        gw("checkout", "-q", "main")
        (work / "claims.txt").write_text("main\n")
        (work / "code.txt").write_text("main\n")
        gw("add", "claims.txt", "code.txt"); gw("commit", "-qm", "main conflict")
        gw("push", "-q", "origin", "HEAD:refs/heads/main")
        main_sha = gw("rev-parse", "HEAD")
        gw("fetch", "-q", "origin")
        # Poison working-tree .gitattributes to test dr-12 ignores it
        (work / ".gitattributes").write_text("claims.txt merge=claimnotes\ncode.txt merge=claimnotes\n")
        check("dr-12 claimnotes_only_dirty reads origin/main:.gitattributes (ignores planted working-tree .gitattributes)",
              _claimnotes_only_dirty(w_run, "origin/main", pr_cn) is True
              and _claimnotes_only_dirty(w_run, "origin/main", pr_code) is False)
        # R2 claimnotes-override: trailing -merge overrides earlier merge=claimnotes.
        gw("checkout", "-q", "main")
        (work / ".gitattributes").write_text("claims.txt merge=claimnotes\nclaims.txt -merge\n")
        gw("add", ".gitattributes"); gw("commit", "-qm", "override -merge")
        gw("push", "-qf", "origin", "HEAD:refs/heads/main")
        gw("fetch", "-q", "origin")
        override_ok = _claimnotes_only_dirty(w_run, "origin/main", pr_cn) is False
        (work / ".gitattributes").write_text("claims.txt merge=claimnotes\n")
        gw("add", ".gitattributes"); gw("commit", "-qm", "restore claimnotes")
        gw("push", "-qf", "origin", "HEAD:refs/heads/main")
        gw("fetch", "-q", "origin")
        main_sha = gw("rev-parse", "HEAD")
        check("R2 claimnotes_only_dirty honors trailing -merge override", override_ok)
        # ciproxy signature helper & ancestor lookup A(PASS, d=2) -> B(FAIL, d=1) -> C(ci: drop inherited claims, live)
        def mk_rcpt(pr_n, head_sha, gate_status, sign_key=None, failed=""):
            gw("checkout", "-q", "--orphan", f"tmp-rcpt-{head_sha[:8]}-{gate_status}")
            gw("rm", "-rfq", ".")
            txt = f"PR: #{pr_n}\nHead: {head_sha}\nMain: {main_sha}\nGate-Status: {gate_status}\nGate-Checks: tests / fast\n"
            if failed:
                txt += f"Failed-Checks: {failed}\n"
            (work / "CI-RECEIPT.md").write_text(txt)
            gw("add", "CI-RECEIPT.md")
            tree = gw("write-tree")
            msg = f"ciproxy receipt {pr_n} {head_sha[:8]}\n"
            if sign_key is not None:
                p_sig = subprocess.run(["openssl", "dgst", "-sha256", "-sign", str(sign_key)],
                                       input=f"hpo-bus ciproxy {pr_n} {tree}\n".encode(), check=True, capture_output=True)
                msg += f"\nbus-signature: {base64.b64encode(p_sig.stdout).decode('ascii')}\n"
            csha = gw("commit-tree", tree, "-m", msg)
            gw("push", "-qf", "origin", f"{csha}:refs/heads/probe/ci-{pr_n}-{head_sha[:8]}")
            gw("checkout", "-q", "main")
            return csha
        # Build A -> B -> C on PR #50
        gw("checkout", "-q", "-b", "pr/50", main_sha)
        (work / "tests" / "golden").mkdir(parents=True, exist_ok=True)
        (work / "tests" / "golden" / "claimed_drift.txt").write_text("x\ny\n")
        gw("add", "."); gw("commit", "-qm", "fix: A")
        sha_a = gw("rev-parse", "HEAD")
        (work / "tests" / "golden" / "claimed_drift.txt").write_text("x\n")
        gw("add", ".")
        bot_env = {**genv, "GIT_AUTHOR_NAME": "github-actions[bot]", "GIT_AUTHOR_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com",
                   "GIT_COMMITTER_NAME": "github-actions[bot]", "GIT_COMMITTER_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com"}
        subprocess.run(["git", "-C", str(work), "commit", "-qm", "ci: drop inherited claims"], env=bot_env, check=True)
        sha_b = gw("rev-parse", "HEAD")
        (work / "tests" / "golden" / "claimed_drift.txt").write_text("")
        gw("add", ".")
        subprocess.run(["git", "-C", str(work), "commit", "-qm", "ci: drop inherited claims"], env=bot_env, check=True)
        sha_c = gw("rev-parse", "HEAD")
        gw("push", "-qf", "origin", f"{sha_c}:refs/heads/pr50")
        gw("checkout", "-q", "main")
        saved_id = os.environ.get("HPO_IDENTITY_DIR")
        os.environ["HPO_IDENTITY_DIR"] = str(idir)
        try:
            mk_rcpt(50, sha_a, "PASS", sign_key=key)
            mk_rcpt(50, sha_b, "FAIL", sign_key=key, failed="tests / fast")
            stop_res = _probe_ciproxy(w_run, "origin/main", 50, sha_c)
            # Test exact FAIL never falls back to A's PASS, and unsigned/wrong-key/missing-key fail closed
            mk_rcpt(50, sha_c, "PASS", sign_key=other_key)
            bad_sig = _probe_ciproxy(w_run, "origin/main", 50, sha_c)
            os.environ["HPO_IDENTITY_DIR"] = str(rp / "empty-id")
            (rp / "empty-id").mkdir()
            no_key = _probe_ciproxy(w_run, "origin/main", 50, sha_c)
            os.environ["HPO_IDENTITY_DIR"] = str(idir)
            mk_rcpt(50, sha_c, "PASS", sign_key=key)
            good_exact = _probe_ciproxy(w_run, "origin/main", 50, sha_c)
            # R2: touched is None, missing Main SHA, non-origin Golden-Ref with claims, duplicate bus-signature
            c_tip = gw("ls-remote", "origin", f"refs/heads/probe/ci-50-{sha_c[:8]}").split()[0]
            touched_none_res, _ = _eval_ciproxy_commit(w_run, "origin/main", 50, sha_c, c_tip, sha_c, None)
            gw("checkout", "-q", "--orphan", "tmp-gref-off"); gw("rm", "-rfq", ".")
            (work / "VERSION").write_text("9.9.9\n"); gw("add", "VERSION"); gw("commit", "-qm", "off")
            off_gref = gw("rev-parse", "HEAD"); gw("checkout", "-q", "main")
            gw("checkout", "-q", "--orphan", "tmp-rcpt-gref"); gw("rm", "-rfq", ".")
            (work / "CI-RECEIPT.md").write_text(
                f"PR: #50\nHead: {sha_c}\nMain: {main_sha}\nGolden-Ref: {off_gref}\n"
                "Gate-Status: PASS\nGate-Checks: tests / fast\n"
            )
            gw("add", "CI-RECEIPT.md"); gtree = gw("write-tree")
            ps_g = subprocess.run(["openssl", "dgst", "-sha256", "-sign", str(key)],
                                  input=f"hpo-bus ciproxy 50 {gtree}\n".encode(), check=True, capture_output=True)
            b64_g = base64.b64encode(ps_g.stdout).decode("ascii")
            c_gref = gw("commit-tree", gtree, "-m", f"g\n\nbus-signature: {b64_g}\n")
            c_dup = gw("commit-tree", gtree, "-m", f"d\n\nbus-signature: {b64_g}\nbus-signature: bogus\n")
            gw("checkout", "-q", "main")
            gref_res, _ = _eval_ciproxy_commit(w_run, "origin/main", 50, sha_c, c_gref, sha_c, ["tests/golden/claimed_drift.txt"])
            dup_res, _ = _eval_ciproxy_commit(w_run, "origin/main", 50, sha_c, c_dup, sha_c, [])
            gw("checkout", "-q", "--orphan", "tmp-rcpt-missmain"); gw("rm", "-rfq", ".")
            (work / "CI-RECEIPT.md").write_text(
                f"PR: #50\nHead: {sha_c}\nMain: {'0' * 40}\nGate-Status: PASS\nGate-Checks: tests / fast\n"
            )
            gw("add", "CI-RECEIPT.md"); mtree = gw("write-tree")
            ps_m = subprocess.run(["openssl", "dgst", "-sha256", "-sign", str(key)],
                                  input=f"hpo-bus ciproxy 50 {mtree}\n".encode(), check=True, capture_output=True)
            c_missm = gw("commit-tree", mtree, "-m", f"m\n\nbus-signature: {base64.b64encode(ps_m.stdout).decode('ascii')}\n")
            gw("checkout", "-q", "main")
            missm_res, _ = _eval_ciproxy_commit(w_run, "origin/main", 50, sha_c, c_missm, sha_c, [])
            check("R2 ciproxy fail-closed: touched=None, non-origin Golden-Ref with claims, missing Main SHA, duplicate bus-signature",
                  touched_none_res.state == "invalid"
                  and gref_res.state == "invalid"
                  and dup_res.state == "invalid"
                  and missm_res.state == "invalid")
            fork_res = _probe_ciproxy(w_run, "origin/main", 50, sha_b)  # sha_b not an origin branch tip
            # Equal-distance tie-break: FAIL must beat PASS even when PASS sha < FAIL sha lexically
            gw("checkout", "-q", "-b", "tie-a", main_sha)
            (work / "ta").write_text("1\n"); gw("add", "ta"); gw("commit", "-qm", "ta")
            tp1 = gw("rev-parse", "HEAD")
            gw("checkout", "-q", "-b", "tie-b", main_sha)
            (work / "tb").write_text("1\n"); gw("add", "tb"); gw("commit", "-qm", "tb")
            tp2 = gw("rev-parse", "HEAD")
            pass_sha, fail_sha = (tp1, tp2) if tp1 < tp2 else (tp2, tp1)
            gw("checkout", "-q", "-b", "tie-m", pass_sha)
            gw("merge", "-q", "--no-ff", "-m", "merge tie", fail_sha)
            tie_live = gw("rev-parse", "HEAD")
            gw("push", "-qf", "origin", f"{tie_live}:refs/heads/pr51")
            gw("checkout", "-q", "main")
            mk_rcpt(51, pass_sha, "PASS", sign_key=key)
            mk_rcpt(51, fail_sha, "FAIL", sign_key=key, failed="tests / fast")
            # At tie_live, both parents are distance 2 -> tie-break picks FAIL first, stops with "none" (never resurrects PASS)
            tie_res = _probe_ciproxy(w_run, "origin/main", 51, tie_live)
            # HPO_IGNORE_CIPROXY=1 ignores both PASS and FAIL in _build_readiness_facts
            os.environ["HPO_IGNORE_CIPROXY"] = "1"
            try:
                t_ign = Train("o/r", Path("."), None, "", (), 1, run=w_run)
                f_ign, *_ = t_ign.readiness_facts(sha_c, 50, runs=[cr("fast")], req=["fast"],
                                                  row={"headRefOid": sha_c, "mergeStateStatus": "CLEAN"},
                                                  main=lambda: {"fast": "green"}, body=lambda n: "")
            finally:
                os.environ.pop("HPO_IGNORE_CIPROXY", None)
            # admit aborts early on verified ciproxy FAIL without burning wait_ci polls
            mk_rcpt(50, sha_c, "FAIL", sign_key=key, failed="tests / fast")
            t_adm = Train("o/r", Path("."), None, "", (), 1, run=w_run)
            wait_called = [False]
            t_adm.head = lambda pr: sha_c
            t_adm.out = lambda *a, **k: "main"
            t_adm.bot_tip = lambda h: False
            t_adm.fetch_head = lambda pr, h: None
            t_adm.git = lambda *a: "a.py" if "diff" in a else main_sha
            t_adm.structure_measured = lambda *a: frozenset()
            t_adm.wait_ci = lambda *a, **k: wait_called.__setitem__(0, True) or []
            adm_aborted = False
            try:
                t_adm.admit({"pr": 50, "verdict": sha_c}, main_sha, [], type("MF", (), {"file_class": staticmethod(lambda *a: None)})(), ["fast"])
            except HeadRed:
                adm_aborted = not wait_called[0]
            check("R12 ciproxy: closer non-carried ancestor FAIL stops lookup (never resurrects older PASS); "
                  "equal-distance FAIL beats PASS; wrong key & missing identity-ciproxy.pem fail closed; "
                  "fork head refused; signed exact PASS accepted; HPO_IGNORE_CIPROXY=1 skips; admit aborts early",
                  stop_res["state"] == "none"
                  and tie_res["state"] == "none"
                  and bad_sig["state"] == "invalid"
                  and no_key["state"] == "invalid"
                  and good_exact["state"] == "pass"
                  and fork_res["state"] == "none"
                  and f_ign.ciproxy_ignored is True and f_ign.ciproxy_state == "none"
                  and adm_aborted)
            # P-R12-CIPROXY-SELFTEST-CANCELLED: positive exact-head PASS + all 6 adversarial fail-closed probes (2a-2e).
            mk_rcpt(50, sha_c, "PASS", sign_key=key)
            t_cp = Train("o/r", Path("."), None, "", (), 1, run=w_run)
            t_cp.base = "main"
            t_cp.required = lambda pr_head=True: [GATE, "tests / fast"]
            t_cp.main_reading = lambda: {"tests / fast": "green", GATE: "green"}
            t_cp.pr_body = lambda pr_n: ""
            row_c = {"headRefOid": sha_c, "mergeStateStatus": "CLEAN"}
            main_g = lambda: {"tests / fast": "green", GATE: "green", "pr-contract / pr-contract": "green",
                              RAISE_GATE: "green"}
            runs_cancelled = [
                cr(GATE, conclusion="failure", cid=11),
                cr("tests / fast", conclusion="cancelled", cid=12),
                cr(SELFTESTS, conclusion="cancelled", cid=13),
            ]
            # Positive: exact-head ciproxy PASS + cancelled tests/* & SELFTESTS -> ready on ciproxy_lane=True
            f_pos, _, _, _ = _build_readiness_facts(t_cp, sha_c, 50, runs_cancelled, [GATE, "tests / fast"], row_c,
                                                    main_g, lambda _: "", True)
            ans_rev = stage_answer(f_pos, "review")
            ans_mrg = stage_answer(f_pos, "merge")
            check("P-R12-CIPROXY-SELFTEST-CANCELLED positive: exact signed ciproxy PASS waives cancelled selftests & tests/* reds",
                  "selftests-waived-by-ciproxy" in f_pos.notes
                  and "cancelled-only-waived-by-ciproxy" in f_pos.notes
                  and SELFTESTS in f_pos.pending and not f_pos.required_reds and not f_pos.unit_reds
                  and ans_rev.answer == "ready" and ans_mrg.answer == "ready")
            # 2d (A4/A9): ciproxy_lane=False keeps cancelled SELFTESTS in pending even when gate+fast are green
            runs_a4 = [cr(GATE, conclusion="success", cid=14), cr("tests / fast", conclusion="success", cid=15),
                       cr(SELFTESTS, conclusion="cancelled", cid=16)]
            f_a4, _, _, _ = _build_readiness_facts(t_cp, sha_c, 50, runs_a4, [GATE, "tests / fast"], row_c,
                                                   main_g, lambda _: "", False)
            ans_a4_mrg = stage_answer(f_a4, "merge")
            check("P-R12-CIPROXY-SELFTEST-CANCELLED 2d (A4): ciproxy_lane=False keeps cancelled SELFTESTS pending (never merge=ready)",
                  SELFTESTS in f_a4.pending and ans_a4_mrg.answer == "pending" and SELFTESTS in ans_a4_mrg.waits)
            # 2c (A2 & A3): cancelled pr-contract / budget-raise-gate MUST NOT be waived to merge=ready even on ciproxy_lane=True
            runs_a2 = [cr(GATE, conclusion="failure", cid=17), cr("tests / fast", conclusion="cancelled", cid=18),
                       cr("pr-contract / pr-contract", conclusion="cancelled", cid=19),
                       cr(SELFTESTS, conclusion="cancelled", cid=20)]
            f_a2, _, _, _ = _build_readiness_facts(t_cp, sha_c, 50, runs_a2,
                                                   [GATE, "tests / fast", "pr-contract / pr-contract"], row_c,
                                                   main_g, lambda _: "", True)
            runs_a3 = [cr(GATE, conclusion="failure", cid=31), cr("tests / fast", conclusion="cancelled", cid=32),
                       cr(RAISE_GATE, conclusion="cancelled", cid=33),
                       cr(SELFTESTS, conclusion="cancelled", cid=34)]
            f_a3, _, _, _ = _build_readiness_facts(t_cp, sha_c, 50, runs_a3,
                                                   [GATE, "tests / fast", RAISE_GATE], row_c,
                                                   main_g, lambda _: "", True)
            check("P-R12-CIPROXY-SELFTEST-CANCELLED 2c (A2/A3): cancelled pr-contract & budget-raise-gate block merge even on ciproxy_lane=True",
                  "pr-contract / pr-contract" in f_a2.required_reds and stage_answer(f_a2, "merge").answer == "not-ready"
                  and RAISE_GATE in f_a3.required_reds and stage_answer(f_a3, "merge").answer == "not-ready")
            # 2b (A1 startup_failure, A6 action_required, plus real failure & timed_out) MUST refuse waiver
            def _stopped_selftests(pr_num, rlist):
                try:
                    _build_readiness_facts(t_cp, sha_c, pr_num, rlist, [GATE, "tests / fast"], row_c,
                                           main_g, lambda _: "", True)
                    return False
                except Stop as exc:
                    return str(exc).startswith("selftests:")

            runs_a1 = [cr(GATE, conclusion="failure", cid=21), cr("tests / fast", conclusion="startup_failure", cid=22),
                       cr(SELFTESTS, conclusion="cancelled", cid=23)]
            runs_a6 = [cr(GATE, conclusion="failure", cid=24), cr("tests / fast", conclusion="success", cid=25),
                       cr("other-check", conclusion="action_required", cid=26),
                       cr(SELFTESTS, conclusion="cancelled", cid=27)]
            runs_real_fail = [cr(GATE, conclusion="failure", cid=28), cr("tests / fast", conclusion="failure", cid=29),
                              cr(SELFTESTS, conclusion="cancelled", cid=30)]
            runs_to = [cr(GATE, conclusion="failure", cid=35), cr("tests / fast", conclusion="timed_out", cid=36),
                       cr(SELFTESTS, conclusion="cancelled", cid=37)]
            check("P-R12-CIPROXY-SELFTEST-CANCELLED 2b (A1/A6/failure/timed_out) + no-receipt fail closed",
                  _stopped_selftests(50, runs_a1) and _stopped_selftests(50, runs_a6)
                  and _stopped_selftests(50, runs_real_fail) and _stopped_selftests(50, runs_to)
                  and _stopped_selftests(52, runs_cancelled))
            # 2a: Selftest-Status: FAIL with Gate-Status: PASS & Status: FAIL MUST NOT waive cancelled SELFTESTS
            gw("checkout", "-q", "--orphan", "tmp-rcpt-sf"); gw("rm", "-rfq", ".")
            (work / "CI-RECEIPT.md").write_text(
                f"PR: #50\nHead: {sha_c}\nMain: {main_sha}\nStatus: FAIL\nGate-Status: PASS\n"
                "Selftest-Status: FAIL\nGate-Checks: tests / fast\n"
            )
            gw("add", "CI-RECEIPT.md"); sftree = gw("write-tree")
            ps_sf = subprocess.run(["openssl", "dgst", "-sha256", "-sign", str(key)],
                                   input=f"hpo-bus ciproxy 50 {sftree}\n".encode(), check=True, capture_output=True)
            c_sf = gw("commit-tree", sftree, "-m", f"sf\n\nbus-signature: {base64.b64encode(ps_sf.stdout).decode('ascii')}\n")
            gw("push", "-qf", "origin", f"{c_sf}:refs/heads/probe/ci-50-{sha_c[:8]}")
            gw("checkout", "-q", "main")
            check("P-R12-CIPROXY-SELFTEST-CANCELLED 2a: Selftest-Status: FAIL receipt refuses waiving cancelled SELFTESTS",
                  _stopped_selftests(50, runs_cancelled))
            # 2e (A5): carried ancestor receipt (carried_from != None) MUST NOT waive cancelled SELFTESTS
            real_probe = globals()["_probe_ciproxy"]
            globals()["_probe_ciproxy"] = lambda *a, **k: {
                "state": "pass", "ref": f"refs/heads/probe/ci-50-{sha_a[:8]}",
                "head": sha_a, "carried_from": sha_a, "reds": {}, "notes": [], "selftest_status": "pass",
            }
            try:
                stopped_carried = _stopped_selftests(50, runs_cancelled)
            finally:
                globals()["_probe_ciproxy"] = real_probe
            check("P-R12-CIPROXY-SELFTEST-CANCELLED 2e (A5): carried ancestor PASS receipt refuses waiving cancelled SELFTESTS",
                  stopped_carried)
        finally:
            if saved_id is None:
                os.environ.pop("HPO_IDENTITY_DIR", None)
            else:
                os.environ["HPO_IDENTITY_DIR"] = saved_id
    check("A classify without --stage prints exactly today's line (no stage suffix)",
          "stage:" not in cli(red_pc)[1] and cli(red_pc)[1].startswith("RED "))
    # The Train.readiness paths fix review 4027 named, each by a mutant the checks above miss.
    green2 = [cr("fast"), cr("pr-contract")]
    rc_si, out_si, _ = stage_cli([*green2, cr(SELFTESTS, conclusion="failure", cid=5)], [], "verdict",
                                 steps=[{"name": "census", "conclusion": "failure"}])
    rc_sn, out_sn, _ = stage_cli([*green2, cr(SELFTESTS, cid=5)], [], "verdict")
    check(f"A classify --stage: a {SELFTESTS} step the head made red is a required red classed introduced, "
          "RED rc 1 cause red-introduced, though the job is not a required context; null: the job green is "
          "GREEN rc 0",
          rc_si == 1 and "cause: red-introduced" in out_si and f"{SELFTESTS}=introduced" in out_si
          and rc_sn == 0 and "stage: verdict ready" in out_sn)
    rc_sp, out_sp, _ = stage_cli([*green2, cr(SELFTESTS, "in_progress", cid=5)], [], "review")
    check(f"A classify --stage: a head whose {SELFTESTS} job still runs waits on it, WAIT rc 3 naming it, "
          "though every required context is green (null: the job green is GREEN rc 0, above)",
          rc_sp == 3 and out_sp.startswith("WAIT ") and SELFTESTS in out_sp.split(" red:")[0]
          and "stage: review pending" in out_sp)
    main_late = [cr("fast", conclusion="failure", started="1", cid=1), cr("fast", "in_progress", started="2", cid=2)]
    rc_ml, out_ml, _ = stage_cli(red_fast, main_late, "verdict")
    check("A classify --stage: main's tip is read from its completed runs alone, so a re-run still in flight "
          "after a red does not hide it: the head's red is inherited, cause red-inherited",
          rc_ml == 1 and "cause: red-inherited reds: fast=inherited" in out_ml)
    # P345 (K15 (d)'s raise exception): every raise is red at budget-raise-gate
    # until the owner's approval names its head, and that approval follows the
    # review. With --pr, a RED whose gating red set is gate + RAISE_GATE alone,
    # over a diff whose raise raise_hold reads as not held, is APPROVAL-OWED (rc 4).
    _g, owner_rv, mandate_c, _rv = policy_fixture_builders()
    OLD, BASE = "d" * 40, "e" * 40
    now = datetime.datetime.now(datetime.timezone.utc)

    def glog(*reasons, step=True) -> str:
        """A gate job's log as the Actions logs API serves it: timestamped lines, gate.py's
        step opened by its `##[group]Run` line, its stdout (`FAIL <reason>`, then one
        reason a line) closed by the runner's `##[error]`."""
        ts = "2026-10-31T21:39:58.5470993Z "
        out = [ts + "##[group]Run set -euo pipefail", ts + "##[endgroup]"]
        if step:
            out += [ts + '##[group]Run python3 -I tools/ci/gate.py --pr "$PR" --base "$BASE" --kind "$KIND"',
                    ts + "env:", ts + "##[endgroup]"]
        out += [ts + ("FAIL " if i == 0 else "") + r for i, r in enumerate(reasons)]
        return "\n".join(out + [ts + "##[error]Process completed with exit code 1.", ts + "Post job cleanup."]) + "\n"
    RAISE_LOG = glog(f"{RAISE_GATE}: failure (this run)")

    def owed_cli(runs, files, budgets=RAISE_FIXTURE, reviews=None, ls_fail=False, body="## Summary\n",
                 *flags, logs=None, diff_fail=False) -> "tuple[int, str]":
        def fake_run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "/actions/jobs/" in a and a.endswith("/logs"):
                text = (logs or {}).get(int(a.rsplit("/", 2)[-2]), RAISE_LOG)
                return (0, text) if text is not None else (1, "HTTP 410: logs expired")
            if "/actions/jobs/99" in a:
                return 0, json.dumps([{"name": "census", "conclusion": "failure"}])
            if "actions/workflows/ci.yml/runs" in a:  # no ci.yml run at the head: nothing busy
                return 0, ""
            if "check-runs" in a:
                return 0, "\n".join(json.dumps(c) for c in runs)
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", "gate")
            if argv[:2] == ["git", "merge-base"]:
                return 0, BASE + "\n"
            if argv[:4] == ["git", "diff", "--no-renames", "--name-only"]:
                if diff_fail:
                    return 128, "fatal: bad object tests/structure_budgets.json\n"
                return 0, "".join(f + "\n" for f in files)
            if ls_fail and argv[:2] == ["git", "ls-tree"]:
                return 128, "fatal: not a tree object"
            got = budget_fixture(budgets, argv, BASE)
            if got is not None:
                return got
            if "/reviews" in a:
                return 0, _jl(reviews if reviews is not None else [owner_rv(OLD, now)])
            if argv[:3] == ["gh", "pr", "view"] and "headRefOid,mergeStateStatus" in a:  # Train.readiness
                return 0, json.dumps({"headRefOid": "a" * 40, "mergeStateStatus": "BLOCKED"})
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, body
            if "issues/comments/" in a:
                return 0, json.dumps(mandate_c(now))
            if "/comments" in a:
                return 0, _jl([])
            return 1, "unexpected " + a
        saved, buf = (Train._run, Train.git_read), io.StringIO()
        Train._run = staticmethod(fake_run)
        Train.git_read = lambda self, *a: fake_run(["git", *a])
        try:
            with contextlib.redirect_stdout(buf):
                rc = main(["classify", "a" * 40, *flags])
        finally:
            Train._run, Train.git_read = saved
        return rc, buf.getvalue()

    BUDGET_F = ["tests/structure_budgets.json", "tools/x.py"]
    shape3045 = [cr(GATE, conclusion="failure"), cr(RAISE_GATE, conclusion="failure"), cr("tests / fast (3.14)"),
                 cr("pr-contract / pr-contract")]
    rc, out = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045")
    check("P345 row 1: #3045's shape (gate + budget-raise-gate red, one raise in the diff, the owner's "
          "approval on an older head) is APPROVAL-OWED, rc 4, naming the raise and the gate's why",
          rc == 4 and out.startswith(f"APPROVAL-OWED {'a' * 40} 1 budget raise(s), first ")
          and "a raise is the owner's" in out)
    _gr_rest = [cr(x, cid=20 + i) for i, x in enumerate(json.loads(REQUIRED_CONTEXTS.read_text())["gate_required"])
                if x not in (RAISE_GATE, "tests / fast (3.14)", "pr-contract / pr-contract")]
    rc_sa, out_sa = owed_cli([*shape3045, *_gr_rest], BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                             "--stage", "verdict")
    check("A classify --stage: #3045's shape (P345 row 1) answers APPROVAL-OWED rc 4 cause approval at a "
          "stage too, never RED",
          rc_sa == 4 and out_sa.startswith(f"APPROVAL-OWED {'a' * 40} ") and "cause: approval" in out_sa)
    rc_si_rg, out_si_rg = owed_cli([*shape3045, *_gr_rest, cr(SELFTESTS, conclusion="failure", cid=99)],
                                   BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                                   "--stage", "review", "--json")
    j_si_rg = json.loads(out_si_rg) if out_si_rg.strip().startswith("{") else {}
    check("R12 revise point 4: RAISE_GATE + intro preserves SELFTESTS in both required_reds and unit_reds (RED rc 1)",
          rc_si_rg == 1 and j_si_rg.get("cause") == "red-introduced" and SELFTESTS in (j_si_rg.get("reds") or {}))
    rc, out = owed_cli([*shape3045[:2], cr("tests / fast (3.14)", conclusion="failure")], BUDGET_F,
                       RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045")
    check("P345 row 2 (null): the same plus `tests / fast (3.14)` red stays RED, rc 1",
          rc == 1 and out.startswith("RED "))
    rc, out = owed_cli(shape3045, ["tools/x.py"], None, None, False, "## Summary\n", "--pr", "3045")
    rc2, out2 = owed_cli(shape3045, ["tests/ci_budgets.json"], NEW_ROWS_FIXTURE, None, False,
                         "## Summary\n", "--pr", "3045")
    check("P345 row 3 (null): budget-raise-gate red with no raise in the diff -- no budget file, or one "
          "that only gains rows (#2401) -- stays RED, rc 1", rc == 1 and rc2 == 1 and out.startswith("RED "))
    rc, out = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, None, True, "## Summary\n", "--pr", "3045")
    check("P345 row 4 (null): a raise_hold Stop (an unlistable tree) is not approval owed: RED, rc 1",
          rc == 1 and out.startswith("RED "))
    rc, out = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n")
    check("P345 row 5: without --pr the same head is RED, rc 1, exactly as old callers read it",
          rc == 1 and out.startswith("RED "))
    rc, out = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, [owner_rv("a" * 40, now)], False, JUSTIFIED_BODY,
                       "--pr", "3045")
    check("P345 (null): a raise the owner's mandated approval already holds at the head owes nothing: RED, rc 1",
          rc == 1 and out.startswith("RED "))
    rc, out = owed_cli([cr(GATE, conclusion="failure"), cr("tests / fast (3.14)", conclusion="failure")],
                       BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045")
    check("P345 (null): a red gate whose units do not include budget-raise-gate stays RED, rc 1",
          rc == 1 and out.startswith("RED "))
    # #3073 round 1 (class-open): the red SET never says why `gate` is red. gate.py fails a
    # SKIPPED, ABSENT or PENDING unit, and for reasons naming no unit at all, none of which
    # puts a unit into that set. Owed only when every reason in each red gate suite's own
    # log names RAISE_GATE; every other answer, an unread log included, stays RED.
    raise_r = f"{RAISE_GATE}: failure (this run)"
    for label, extra, reasons in (
            ("a SKIPPED unit", [cr("tests / browser", conclusion="skipped")],
             (raise_r, "tests / browser: SKIPPED (this run)")),
            ("an ABSENT unit (no check run)", [], (raise_r, "tests / arch-instrument: ABSENT (this run)")),
            ("a PENDING unit under a concluded gate", [cr("tests / browser", "in_progress")],
             (raise_r, "tests / browser: PENDING (run 9)")),
            ("a reason naming no unit (the deferral bound)", [],
             ("run(s) [99] at this head are still being judged past the bound",)),
            ("a reason naming no unit (the prelude cross-check)", [],
             ("prelude says kind=code pr='', the event says kind=code pr='3045'",)),
            ("the raise unit itself SKIPPED or PENDING, not failed (no approval judged)", [],
             (f"{RAISE_GATE}: SKIPPED (this run)", f"{RAISE_GATE}: PENDING (run 9)"))):
        rc, out = owed_cli([*shape3045, *extra], BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n",
                           "--pr", "3045", logs={1: glog(*reasons)})
        check(f"#3073: a raise whose gate is also red for {label} stays RED, rc 1",
              rc == 1 and out.startswith("RED "))
    rc, out = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                       logs={1: None})
    rc2, out2 = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                         logs={1: glog("base ref malformed", step=False)})
    check("#3073: a gate log that cannot be read, or whose gate.py step never ran, stays RED, rc 1",
          rc == 1 and out.startswith("RED ") and rc2 == 1 and out2.startswith("RED "))
    suites = [{**cr(GATE, conclusion="failure", started="2", cid=11), "check_suite": {"id": 1}},
              {**cr(GATE, conclusion="failure", started="3", cid=12), "check_suite": {"id": 2}}, *shape3045[1:]]
    rc, out = owed_cli(suites, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                       logs={11: RAISE_LOG, 12: RAISE_LOG})
    rc2, out2 = owed_cli(suites, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                         logs={11: RAISE_LOG, 12: glog("tests / fast (3.14): failure (run 5)")})
    check("#3073: every red gate suite is read -- two raise-only suites (#3045 carried four) are owed, rc 4; "
          "one suite red for another unit is RED, rc 1",
          rc == 4 and out.startswith("APPROVAL-OWED ") and rc2 == 1 and out2.startswith("RED "))
    running = [suites[0], {**cr(GATE, "in_progress", started="3", cid=12), "check_suite": {"id": 2}}, *shape3045[1:]]
    # The CLI asks only once `classify` reads RED, so these two shapes (WAIT, GREEN there) are a
    # direct caller's: gate_raise_only itself, over a train answering every log raise-only.
    class lt:  # the two attributes gate_raise_only reads of a Train
        repo, run = "o/r", staticmethod(lambda argv, **_k: (0, RAISE_LOG))
    check("#3073: gate_raise_only is False for a gate suite still running beside a raise-only red one, and "
          "for a green gate; True for the raise-only suites (the control)",
          gate_raise_only(lt, running) is False and gate_raise_only(lt, [cr(GATE), *shape3045[1:]]) is False
          and gate_raise_only(lt, suites) is True)
    def lt_gh(behaviour):  # carry 2: gate_raise_only reads through job_log, under either gh
        def run(argv, **_k):
            if behaviour == "needs" and ESCAPES_FLAG not in argv:
                return 1, "the response contains terminal escape sequences"
            if behaviour == "lacks" and ESCAPES_FLAG in argv:
                return 1, f"unknown flag: {ESCAPES_FLAG}"
            return 0, RAISE_LOG
        return type("lt_gh", (), {"repo": "o/r", "run": staticmethod(run)})
    check("carry 2: gate_raise_only reads the raise-only suites under a gh that needs the escape flag and under "
          "one that lacks it (job_log), so both are owed",
          gate_raise_only(lt_gh("needs"), suites) is True and gate_raise_only(lt_gh("lacks"), suites) is True)
    rc, out = owed_cli(shape3045, BUDGET_F, RAISE_FIXTURE, None, False, "## Summary\n", "--pr", "3045",
                       diff_fail=True)
    check("#3073 O2: a failed three-dot diff read is not approval owed: RED, rc 1",
          rc == 1 and out.startswith("RED "))
    # (c) a DIRTY head, from git merge-tree against a throwaway repository:
    # once bare, once with the claimnotes driver installed as claim-files.md
    # tells every clone to, which resolves a notes-only claim conflict and
    # says so on stderr. The claim notes are comment lines, which it unions.
    claim = "tests/golden/claimed_drift.txt"
    got, raw = {}, {}
    for driver in (False, True):
        with tempfile.TemporaryDirectory() as d:
            env = throwaway_git_init(d, "-q", "-b", "main")

            def rg(argv, cwd=d):
                r = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True)
                return r.returncode, r.stdout + r.stderr  # the tick's Tick.git shape

            def commit(files: dict, msg: str) -> None:
                for f, text in files.items():
                    (Path(d) / f).parent.mkdir(parents=True, exist_ok=True)
                    (Path(d) / f).write_text(text)
                rg(["git", "add", "-A"])
                rg(["git", "commit", "-qm", msg])

            if driver:
                rg(["git", "config", "merge.claimnotes.driver",
                    f"{sys.executable} {ROOT / 'tests/env_drift.py'} --merge-claim-file %O %A %B %L %P"])
            commit({claim: "# claims-for: 1\n", "roster_edit.py": "0\n", ".gitattributes": f"{claim} merge=claimnotes\n"},
                   "base")
            for br, files in (("claims", {claim: "# claims-for: 1\n# c\n"}),
                              ("content", {claim: "# claims-for: 1\n# c\n", "roster_edit.py": "c\n"})):
                rg(["git", "checkout", "-qb", br, "main"])
                commit(files, br)
            rg(["git", "checkout", "-q", "main"])
            commit({claim: "# claims-for: 1\n# m\n", "roster_edit.py": "m\n"}, "main")
            got[driver] = {br: conflicts(rg, "main", br) for br in ("claims", "content", "main", "nope")}
            raw[driver] = rg(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", "main", "claims"])
    def shaped(code: int, out: str):
        return lambda argv: (1, "") if argv[1] == "config" else (code, out)

    check("K15 (c): an exit code that disagrees with the lines is no answer: a clean exit with a second "
          "line (a driver's stderr) and a conflict exit with none are None (null control: each agreeing shape)",
          conflicts(shaped(0, f"{'a' * 40}\nMERGE-CLAIM: resolved {claim}\n"), "main", "x") is None
          and conflicts(shaped(1, f"{'a' * 40}\n"), "main", "x") is None
          and conflicts(shaped(0, f"{'a' * 40}\n"), "main", "x") == []
          and conflicts(shaped(1, f"{'a' * 40}\n{claim}\n"), "main", "x") == [claim])
    unread = lambda argv, cwd=ROOT, stdin=None: (128, "fatal: bad config") if "config" in argv else (0, "a" * 40)
    try:
        with tempfile.TemporaryDirectory() as d:
            Train("o/r", Path(d), None, "", (), 1, run=unread, sleep=lambda s: None, log=lambda s: None,
                  polls=1).build("a" * 40, [{"pr": 1, "head": "b" * 40}])
        built = True
    except Stop as e:
        built = e.step != "build"
    except Exception:  # a crash is not the stop
        built = True
    check("K15 (c): an unreadable git config is no answer and no proof: conflicts() None, build stops "
          "(null control: rc 1, git's no-such-key, is a clean read above)",
          conflicts(unread, "main", "x") is None and not built)
    check("K15 (c): merge-tree names the conflicted files; a clean merge is [] and an unknown head None",
          got[False] == {"claims": [claim], "content": ["roster_edit.py", claim], "main": [], "nope": None})
    check("K15 (c): with the claimnotes driver installed the answer is GitHub's, which runs none: a claim-only "
          "head lists its claim file and a content conflict lists no stderr line (null control: the bare "
          "merge-tree in that clone resolves the claim and prints MERGE-CLAIM, and without the driver it does not)",
          got[True] == got[False] and raw[True][0] == 0 and "MERGE-CLAIM: resolved" in raw[True][1]
          and raw[False][0] == 1 and "MERGE-CLAIM" not in raw[False][1])
    got = got[False]  # dirty_repair's own arm reads the driverless answer
    check("K15 (c): the claimnotes repair only when every conflicted file is a claim file; a content "
          "conflict goes back to its fixer and its verdict does not carry",
          "claimnotes" in dirty_repair(got["claims"], (claim,))
          and "claimnotes" not in dirty_repair(got["content"], (claim,))
          and "does not carry" in dirty_repair(got["content"], (claim,)))


def _infra_self_test(check) -> None:
    """THE INFRA RE-RUN (V142): the v7.0.5 stamp's run 40596083060, its
    controls and its null controls, as the decision and as main_green acts."""
    def ts(hm: str) -> float:
        return datetime.datetime.fromisoformat(f"2026-10-26T{hm}:00+00:00").timestamp()

    rid, gid = "40596083060", 122526090837
    hacs = {"name": "validate / validate-hacs", "id": 11, "conclusion": "failure", "completed_at": "2026-10-26T22:37:00Z"}
    envm = {"name": "governance / env-matrix", "id": 12, "conclusion": "failure", "completed_at": "2026-10-26T22:43:00Z"}
    gate = {"name": GATE, "id": gid, "conclusion": "failure", "completed_at": "2026-10-26T23:10:00Z"}
    fast = {"name": "tests / fast", "id": 13, "conclusion": "failure", "completed_at": "2026-10-26T22:40:00Z"}
    ok = {"name": "tests / closures", "id": 14, "conclusion": "success", "completed_at": "2026-10-26T22:30:00Z"}

    def gate_log(*reasons: str) -> str:
        st = "2026-10-26T23:10:01.1234567Z "
        return "".join(f"{st}{x}\n" for x in ("##[group]Run python3 tools/ci/gate.py --pr '' --kind push",
                                               f"FAIL {reasons[0]}", *reasons[1:],
                                               "##[error]Process completed with exit code 1."))
    pair = ("governance / env-matrix: failure (this run)", "validate / validate-hacs: failure (this run)")
    logs = {11: "2026-10-26T22:36:59Z GitHubRatelimitException: API rate limit exceeded for installation ID 4\n",
            12: "2026-10-26T22:42:58Z the GitHub API is unreachable (HTTP 403)\n",
            13: "2026-10-26T22:39:59Z AssertionError: 3 != 4\n",
            gid: gate_log(*pair)}
    stamp = [hacs, envm, gate]
    got = infra_due(1, stamp, logs)
    check("V142: the stamp's shape (validate-hacs and env-matrix on the rate-limit strings, gate FAIL env-matrix "
          "then validate-hacs unprefixed) is due 3600 s after the last matching job, 23:43Z",
          got == (ts("23:43"), ["API rate limit exceeded for installation", "the GitHub API is unreachable"]))
    check("V142: the same fixture with the two reasons in the other order is due alike (the reasons are a set)",
          infra_due(1, stamp, {**logs, gid: gate_log(*pair[::-1])}) == got)
    check("V142 null: one failed job on any other failure is not re-run",
          infra_due(1, [hacs, dict(envm, id=13), gate], logs) is None)
    check("V142 null: a gate whose first reason names a job that failed on a non-infra cause is not re-run",
          infra_due(1, [hacs, fast, gate],
                    {**logs, gid: gate_log("tests / fast: failure (this run)", pair[1])}) is None)
    for second in ("tests / browser: SKIPPED (this run)", "tests / browser: failure (run 40596000001)",
                   "tests / browser: failure (this run)"):
        check(f"V142 null: a gate whose second, unprefixed reason is `{second}` is not re-run",
              infra_due(1, stamp, {**logs, gid: gate_log(pair[0], second)}) is None)
    check("V142 null: the same run at attempt 2 is not re-run", infra_due(2, stamp, logs) is None)
    check("V142 null: an unreadable log, of a unit or of gate, leaves today's red",
          infra_due(1, stamp, {**logs, 12: None}) is None
          and infra_due(1, stamp, {**logs, gid: None}) is None)
    check("V142 null: a gate with no reason (no FAIL outcome line) does not qualify",
          infra_due(1, stamp, {**logs, gid: "##[error]Process completed with exit code 1.\n"}) is None)
    epoch = int(ts("23:20"))
    limited = f"RATE-LIMITED reset_epoch={epoch} repos/o/r/actions/runs\n##[error]reset_epoch={epoch}\n"
    check("V142: a gate whose outcome is RATE-LIMITED is a matching job and its reset_epoch is the due time",
          infra_due(1, [hacs, gate], {**logs, gid: limited}) == (float(epoch), [
              "API rate limit exceeded for installation", "RATE-LIMITED reset_epoch="]))
    check("V142 null: no failed job, nothing to re-run", infra_due(1, [ok], logs) is None)

    # main_green, in both arms, over a world of that run.
    url = f"https://github.com/o/r/actions/runs/{rid}/job/{gid}"

    def world(attempt="1", glog=logs[gid], clears=False, gh=""):
        """`gh` is the job-log flag behaviour: "needs" refuses a log without
        --allow-escape-sequences, "lacks" (gh 2.89, measured) refuses the flag
        as unknown, "" accepts either."""
        w = {"runs": [{"name": GATE, "status": "completed", "conclusion": "failure", "started_at": "1",
                       "id": 5, "details_url": url, "check_suite": {"id": 1}}], "posts": []}

        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            if "/logs" in a and gh == "needs" and "--allow-escape-sequences" not in argv:
                return 1, "the response contains terminal escape sequences; pass --allow-escape-sequences"
            if gh == "lacks" and "--allow-escape-sequences" in argv:
                return 1, "unknown flag: --allow-escape-sequences\n\nUsage:  gh api <endpoint> [flags]"
            if "check-runs" in a:
                return 0, "\n".join(json.dumps(c) for c in w["runs"])
            if "-X" in argv:
                w["posts"].append(argv[-1])
                if clears:
                    w["runs"] = [dict(w["runs"][0], conclusion="success", started_at="2")]
                return 0, ""
            if a.endswith(".run_attempt"):
                return 0, attempt
            if "/jobs?filter=latest" in a:
                return 0, "\n".join(json.dumps(j) for j in (hacs, envm, gate, ok))
            m = re.search(r"/actions/jobs/(\d+)/logs$", a)
            if m:
                return 0, {**logs, gid: glog}[int(m.group(1))]
            return 1, "unexpected"
        return w, run

    def act(w, run, wall: float, overlap: bool = True) -> "tuple[list[str], str]":
        lines: list[str] = []
        with tempfile.TemporaryDirectory() as d:
            try:
                Train("o/r", Path(d), None, "", (), 1, run=run, sleep=lambda s: None, log=lines.append, polls=1,
                      overlap=overlap, base="batch/x", wall=lambda: wall).main_green("a" * 40, [GATE], "revert it")
                stop = ""
            except Stop as e:
                stop = e.why
        return lines, stop

    rerun = f"repos/o/r/actions/runs/{rid}/rerun-failed-jobs"
    w, run = world()
    lines, _ = act(w, run, ts("23:43"))
    check("V142 --overlap: past the reset the stamp's run is re-run once, failed jobs only, and logged INFRA-RERUN "
          "with its run id and attempt",
          w["posts"] == [rerun] and any(x.startswith(f"INFRA-RERUN gate run {rid} attempt 1 (") for x in lines))
    w, run = world()
    lines, _ = act(w, run, ts("23:43") - 1)
    check("V142 --overlap: before the reset nothing is re-run and INFRA-RED names the due time",
          w["posts"] == [] and f"INFRA-RED gate run {rid}: rate-limited, re-run due at 2026-10-26T23:43:00Z" in lines)
    w, run = world(attempt="2")
    lines, _ = act(w, run, ts("23:43"))
    check("V142 --overlap null: at attempt 2 nothing is re-run and nothing INFRA is logged",
          w["posts"] == [] and not any(x.startswith("INFRA") for x in lines))
    w, run = world(clears=True)
    lines, stop = act(w, run, ts("23:43"), overlap=False)
    check("V142 blocking: the re-run that clears main lets the wait pass (no stop), one re-run",
          w["posts"] == [rerun] and stop == "")
    for flag in ("needs", "lacks"):
        w, run = world(gh=flag)
        lines, _ = act(w, run, ts("23:43"))
        check(f"carry 2: infra_rerun reads its job logs through job_log, so a gh that {flag} "
              "--allow-escape-sequences still re-runs the stamp's run once, logged INFRA-RERUN",
              w["posts"] == [rerun] and any(x.startswith(f"INFRA-RERUN gate run {rid} attempt 1 (") for x in lines))
    def gh_logs(behaviour: str, calls: list):
        def run(argv, cwd=ROOT, stdin=None):
            calls.append(argv)
            flagged = ESCAPES_FLAG in argv
            if behaviour == "lacks" and flagged:
                return 1, f"unknown flag: {ESCAPES_FLAG}"
            if behaviour == "needs" and not flagged:
                return 1, "the response contains terminal escape sequences"
            if behaviour == "gone":
                return 1, "HTTP 410: logs expired"
            return 0, "LOG"
        return run
    got = {}
    for b in ("needs", "lacks", "gone"):
        calls: list = []
        got[b] = (job_log(gh_logs(b, calls), "o/r", 7), [ESCAPES_FLAG in c for c in calls])
    check("carry 2: job_log passes the flag first, reads without it only where gh does not know the flag, and "
          "returns None for a read that fails otherwise (one call, no retry)",
          got == {"needs": ("LOG", [True]), "lacks": ("LOG", [True, False]), "gone": (None, [True])})
    w, run = world(gh="needs", glog=gate_log("tests / fast: failure (this run)", pair[1]))
    lines, _ = act(w, run, ts("23:43"))
    check("carry 2 null: through the same reader, a gate red on a non-infra job is never re-run",
          w["posts"] == [] and not any(x.startswith("INFRA") for x in lines))
    w, run = world(glog=gate_log(pair[0], "tests / browser: SKIPPED (this run)"))
    lines, stop = act(w, run, ts("23:43"), overlap=False)
    check("V142 blocking null: a gate that does not qualify is not re-run and main stops red as today",
          w["posts"] == [] and "is not green" in stop)


def _batch_self_test(check) -> None:
    """`batch` against REAL git: a remote that plays GitHub (its merges are
    `git merge --no-ff` with no driver configured) and the train's clone. The
    fake CI grades a tree by a ratchet: the files under units/ may not outnumber
    cap.txt. Every other GitHub call is a stub keyed on argv."""
    from throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_init  # on sys.path: _self_test
    R0 = "fast (3.14)"

    def g(cwd: Path, *a: str) -> tuple[int, str]:
        r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, env=throwaway_git_env())
        return r.returncode, (r.stdout + r.stderr).strip()

    def world(d: Path, base: str, prs: dict[int, dict[str, str]], cap: int = 2) -> dict:
        R, L = d / "remote", d / "local"
        R.mkdir()
        throwaway_git_init(R, "-q", "-b", base)
        for k, v in (("user.email", "f@example.test"), ("user.name", "f"), ("uploadpack.allowAnySHA1InWant", "true")):
            g(R, "config", k, v)
        tree = {"cap.txt": f"{cap}\n", "units/u0": "0\n", "a.txt": "a\n", "b.txt": "b\n",
                "led.json": "1\n2\n3\n4\n5\n6\n", ".gitattributes": "led.json merge=led\n",
                ".github/workflows/t.yml": "      run: |\n        git checkout \"$PINNED\" -- \\\n          'tools/grader.sh'\n",
                "tools/grader.sh": "g\n",
                # The structure ratchet's budget: the stub's cap is its `units`
                # leaf where lower than cap.txt (carry 3's batch arms).
                STRUCTURE_BUDGETS: '{"units": %d}\n' % cap,
                # tests/structure.py's entry: the overlap-grade arms drive the
                # closure rule the gate itself selects the ratchet by.
                "tests/closures.json": json.dumps({"closures": {
                    "tests/ratchet.py": ["tests/ratchet.py", "units/b"],
                    "tests/structure.py": ["tests/structure.py", STRUCTURE_BUDGETS]}})}
        for f, t in tree.items():
            (R / f).parent.mkdir(parents=True, exist_ok=True)
            (R / f).write_text(t)
        g(R, "add", "-A")
        g(R, "commit", "-qm", "base")
        heads = {}
        for n, edits in prs.items():
            g(R, "checkout", "-q", "-b", f"pr{n}", base)
            for f, t in {**edits, f"{ROW_DIR}/{n}.md": f"- [#{n}]\n"}.items():
                (R / f).parent.mkdir(parents=True, exist_ok=True)
                (R / f).write_text(t)
            g(R, "add", "-A")
            g(R, "commit", "-qm", f"pr {n}")
            heads[n] = g(R, "rev-parse", "HEAD")[1]
            g(R, "checkout", "-q", base)
        throwaway_git_clone(R, L, "-q")
        for k, v in (("user.email", "f@example.test"), ("user.name", "f"),
                     ("merge.led.driver", "printf LOCAL > %A")):  # a driver GitHub never runs
            g(L, "config", k, v)
        return {"R": R, "L": L, "base": base, "red": set(), "base_sha": g(R, "rev-parse", base)[1], "heads": heads, "merged": {}, "pushed": [], "dispatched": [],
                "approved": [], "gc": 0, "ci_red": "policy-docs", "after_merge": {}, "target": base,
                # Nothing is PR-only under the umbrella (PR_ONLY empty), so the
                # world's ruleset names no context only a pull-request event writes.
                "required": f"{R0}\npolicy-docs\n"}

    def ci(w: dict, sha: str) -> list[dict]:
        L = w["L"]
        units = g(L, "ls-tree", "-r", "--name-only", sha, "units/")[1].split()
        cap = min(int(g(L, "show", f"{sha}:cap.txt")[1] or 0),
                  json.loads(g(L, "show", f"{sha}:{STRUCTURE_BUDGETS}")[1] or "{}").get("units", 1 << 30))
        over = len(units) > cap or sha in w["red"]
        # The --overlap no-jump arm's clock: an entry the world holds PENDING
        # reports its runs in_progress until its head has been polled twice
        # (wait_ci's first poll sees it incomplete, its second green).
        pend = (w.get("cr_reads", {}).get(sha, 0) < 2
                and any(sha == w["heads"].get(p) for p in w.get("pending_prs", ())))
        runs = [{"name": n, "id": i, "status": "in_progress" if pend else "completed", "started_at": "1",
                 "conclusion": "failure" if over and n == w["ci_red"] else "success"}
                for i, n in ((11, R0), (12, "policy-docs"))]
        if w.get("gate_seq") is not None:  # the rejoin arms: GATE is required, its state per read
            seq = w["gate_seq"].get(sha) or ["green"]
            st = seq[min(w.get("cr_reads", {}).get(sha, 1), len(seq)) - 1]
            runs.append({"name": GATE, "id": 17, "started_at": "1", "check_suite": {"id": 17},
                         "status": "in_progress" if st == "wait" else "completed",
                         "conclusion": None if st == "wait" else "failure" if st == "red" else "success"})
        if sha == w["base_sha"]:  # main's own push run writes every required context
            runs += [{"name": n, "id": 15, "status": "completed", "started_at": "1", "conclusion": "success"}
                     for n in w["required"].split() if n == "never-dispatched"]
            if w.get("pending_main"):  # a fresh push run: a required context still running
                for r in runs:
                    if r["name"] == R0:
                        r["status"], r["conclusion"] = "in_progress", None
        if sha in w["heads"].values():  # a pull-request event writes these; no dispatch does
            runs += [{"name": "pr-contract", "id": 13, "status": "completed", "started_at": "1",
                      "conclusion": w.get("pr_contract", "failure")},
                     {"name": "nightly-status", "id": 14, "status": "completed", "started_at": "1", "conclusion": "failure"}]
        if w.get("stuck_nonreq") and sha in w["heads"].values():
            # a non-required lane that never concludes (the composed-proof class)
            runs += [{"name": "composed-proof", "id": 16, "status": "in_progress", "started_at": "1",
                      "conclusion": None}]
        return runs

    def stub(w: dict):
        def run(argv, cwd=ROOT, stdin=None):
            w.setdefault("calls", []).append(argv)  # the hold's order on the primary path
            a = " ".join(argv)
            # THE RECORD-BEAT HOLD on the batch arm: `batch` defaults to
            # `--base main`, so this world can prove the ref is published
            # before anything merges. `hold_sha` empty (the default) is the API
            # refusing, which the batch must survive like the serial train.
            if argv[:2] == ["gh", "api"] and "/git/commits" in a and "/commits/" not in a:
                return 0, w.get("hold_sha", "")
            if argv[:2] == ["gh", "api"] and "/git/refs" in a:
                return 0, "{}"
            if "record_row.py" in a:  # --bot-prs: an open record PR #9 whose guard passes
                w.setdefault("bot_calls", []).append(argv)
                return (0, "9") if "--find-open" in argv else (0, "AUTOMERGE OK #9")
            if argv[:3] == ["gh", "auth", "token"]:
                return 0, "tok"
            if argv[:3] in (["gh", "pr", "view"], ["gh", "pr", "merge"]) and argv[3] == "9":
                if argv[2] == "merge":  # the record PR lands on the base as GitHub would
                    (w["R"] / "rec.txt").write_text("row\n")
                    g(w["R"], "add", "-A")
                    g(w["R"], "commit", "-qm", "record")
                    w["bot_merged"] = g(w["R"], "rev-parse", "HEAD")[1]
                    return 0, ""
                return 0, ("e" * 40 if "headRefOid" in a else
                           f"MERGED {w['bot_merged']}" if w.get("bot_merged") else "OPEN None")
            # THE OVERLAP GRADE's two checks. Each reads the tree it is GIVEN:
            # a worktree carrying `red.txt` is red, so an arm that grades
            # main's tree instead of the merge tree reads GREEN and fails.
            # Exact argv: the train's own `policy_lint --corpus-filter` read is
            # NOT the grade and must keep answering with the corpus filter.
            if (len(argv) == 2 and argv[0] == "node" and argv[1].endswith("policy_lint.mjs")):
                red = (Path(cwd) / "red.txt").exists()
                w.setdefault("grades", []).append(("policy_lint", red))
                return ((1, "TOTAL: 1 error(s) in the merged policy corpus") if red
                        else (0, "TOTAL: 0 error(s) across 50 policy file(s)"))
            if (len(argv) == 2 and argv[0].endswith("python3") and argv[1] == "tests/structure.py"):
                red = (Path(cwd) / "red.txt").exists()
                w.setdefault("grades", []).append(("structure.py", red))
                return ((1, "STRUCTURE RATCHET FAILED: methods_over_200 10 <= 9") if red
                        else (0, "STRUCTURE RATCHET PASSED"))
            if argv[0] == "git" and "--delete" in argv:  # the proof branches live only in w["pushed"]
                w["deleted"] = argv[argv.index("--delete") + 1:]
                return w.get("delete_rc", (0, ""))
            if argv[0] == "git":
                if argv[1:3] == ["fetch", "-q"]:
                    return g(w["L"], "fetch", "-q", "origin", *argv[4:])
                return g(w["L"], *argv[1:])
            if argv[:3] == ["gh", "pr", "view"]:
                n = int(argv[3])
                if "mergeStateStatus" in a:
                    return 0, json.dumps({"headRefOid": w["heads"][n], "mergeStateStatus": w.get("merge_state", "CLEAN")})
                if "headRefOid" in a:
                    return 0, w["heads"][n]
                if "headRefName" in a:
                    return 0, f"pr{n}"  # the branch the world cut for this pull request
                if "baseRefName" in a:
                    return 0, w["target"]
                if "state,mergeCommit" in a:
                    return 0, f"MERGED {w['merged'][n]}" if n in w["merged"] else "OPEN None"
                return 0, "fix: x"
            if "actions/runs?per_page=30" in a:  # `actions_mark`: a run completes between polls unless stalled
                k = w["mark_reads"] = w.get("mark_reads", 0) + 1
                return 0, "2026-11-11T20:12:00Z" if k in w.get("stalled", ()) else f"2026-11-11T{k // 60:02d}:{k % 60:02d}:00Z"
            if "actions/runs?event=pull_request_review" in a:  # P86: the approval's review run,
                w["review_reads"] = w.get("review_reads", 0) + 1  # running for its first `review_pending` reads
                return 0, "77 completed" if w["review_reads"] > w.get("review_pending", 0) else "77 in_progress"
            if argv[:3] == ["gh", "pr", "merge"]:
                n, h = int(argv[3]), argv[-1]
                if n in w.get("policy_refuse", ()):  # P291: GitHub's base-branch policy refuses this PR
                    return 1, "the base branch policy prohibits the merge"
                if w.get("review_reads", 0) <= w.get("review_pending", 0):  # base-branch policy: the run is not over
                    w["refused"] = w.get("refused", 0) + 1
                    return 1, "the base branch policy prohibits the merge"
                if w["heads"][n] != h:
                    return 1, "head moved"
                code, o = g(w["R"], "merge", "--no-ff", "--no-edit", "-q", h)
                if code:
                    g(w["R"], "merge", "--abort")
                    return 1, o
                w["after_merge"].get(n, lambda: None)()
                w["merged"][n] = g(w["R"], "rev-parse", "HEAD")[1]
                return 0, ""
            if "check-runs" in a:
                sha = a.split("/commits/")[1].split("/")[0]
                w["cr_reads"] = w.get("cr_reads", {})
                w["cr_reads"][sha] = w["cr_reads"].get(sha, 0) + 1
                return 0, "\n".join(json.dumps(c) for c in ci(w, sha))
            if argv[:2] == ["gh", "api"] and "/commits/" in a:  # bot_tip's read, post-jq
                sha = a.split("/commits/")[1].split()[0].split("?")[0].split("/")[0]
                subj = w.get("bot_heads", {}).get(sha)
                return 0, f"{'github-actions[bot]' if subj else 'tvofi'}\t{subj or 'fix: x'}"
            if "/actions/jobs/" in a and "--allow-escape-sequences" not in argv:
                return 1, "the response contains terminal escape sequences; pass --allow-escape-sequences"
            if "/actions/jobs/11/logs" in a:
                return 0, '2026-10-07T00:00:00Z >>> FAILED: "$PYTHON" tests/ratchet.py'
            if "/actions/jobs/" in a:
                return 0, "no script here"
            if "/rulesets" in a:
                return gh_read.fake_ruleset(argv, "7", w["required"], w.get("strict", "true"))
            if argv[:3] == ["gh", "api", "graphql"] and "statusCheckRollup" in a:  # A5's rollup: GitHub agrees
                n = int(next(x for x in argv if x.startswith("pr="))[3:])
                return 0, json.dumps({"data": {"repository": {"pullRequest": {"commits": {"nodes": [{"commit": {
                    "oid": w["heads"][n], "statusCheckRollup": {"contexts": {"pageInfo": {"hasNextPage": False},
                        "nodes": [{"__typename": "CheckRun", "name": GATE, "status": "COMPLETED",
                                   "conclusion": "SUCCESS", "isRequired": True}]}}}}]}}}}})
            if argv[:3] == ["gh", "workflow", "run"]:
                w["dispatched"].append((argv[3], argv[argv.index("--ref") + 1]))
                return 0, ""
            if "--branch-only" in a:
                w["pushed"].append((argv[-1], g(Path(argv[-2]), "rev-parse", "HEAD")[1]))
                return 0, "app_push: PUSHED"
            if "--carry" in a:
                return 0, "CARRY: yes"
            if "app_approve.sh" in a:
                w["approved"].append(int(argv[-2]))
                return 0, "APPROVED"
            if "--corpus-filter" in a:
                return 0, "\n".join(f for f in (stdin or "").split() if f == "CLAUDE.md")
            if argv[:2] == ["gh", "api"] and "/pulls/" in a and "/reviews" in a:
                n = a.split("/pulls/")[1].split("/")[0]
                w.setdefault("reviews_reads", []).append(n)
                rf = w.get("reviews_for")
                return 0, _jl((rf(w["heads"][int(n)]) if rf else [])
                           + [r for r in w.get("posted", []) if r["pr"] == int(n)])
            if argv[:3] == ["gh", "api", "user"]:  # the acting account: the owner's
                return 0, _mandate_gate().OWNER_LOGIN
            if argv[:3] == ["gh", "pr", "review"]:  # posted as the owner's account, as `gh` is
                gm = _mandate_gate()
                w.setdefault("posted", []).append(
                    {"pr": int(argv[3]), "state": "APPROVED", "commit_id": w["heads"][int(argv[3])],
                     "user": {"login": gm.OWNER_LOGIN, "id": gm.OWNER_ID, "type": gm.OWNER_TYPE},
                     "body": Path(argv[argv.index("--body-file") + 1]).read_text()})
                return 0, "reviewed"
            if argv[:2] == ["gh", "api"] and "/issues/comments/" in a:
                return (0, json.dumps(w["mandate"])) if w.get("mandate") else (1, "gh: Not Found (HTTP 404)")
            if argv[:2] == ["gh", "api"] and any(f"/issues/{n}/comments" in a for n in _mandate_gate().RECORD_ISSUES):
                return 0, _jl(w.get("thread", []) if "/issues/201/" in a else [])
            if "preflight.sh" in a:
                return 0, "  clean    no refusal"
            if "worktree_gc.sh" in a:
                w["gc"] += 1
            if "remerge_main.sh" in a:
                if not w.get("remerge"):
                    return 0, "MERGE CONFLICT"
                # A real recarry, as remerge_main.sh's app_push --recarry would:
                # merge origin/main in the worktree (the branch is checked out
                # there) and push it, moving the head the stub reports.
                wt, br = Path(argv[3]), argv[4]
                code, o = g(wt, "merge", "--no-edit", "-q", "origin/main")
                if code:
                    return 0, "MERGE CONFLICT"
                sha = g(wt, "rev-parse", "HEAD")[1]
                code, o = g(wt, "push", "-q", "origin", f"HEAD:refs/heads/{br}")
                if code:
                    return 0, "push refused: " + o
                w["heads"][int(argv[2])] = sha
                w.setdefault("recarries", []).append(int(argv[2]))
                return 0, "app_push: PUSHED\nRECARRY: stub (the test world's)"
            return 0, ""
        return run

    def go(prs, base="batch/base", cap=2, setup=None, ignore=("nightly-status", "pr-contract"),
           skip_bad=False, overlap=False, main_moved_tries=0, mandate=None, batches=None, **opts):
        with tempfile.TemporaryDirectory() as d:
            w = world(Path(d), base, prs, cap)
            w["state"], w["d"] = Path(d) / "state", d
            (setup or (lambda w: None))(w)
            w["base_sha"] = g(w["R"], "rev-parse", base)[1]
            lines: list[str] = []
            opts.setdefault("critical", lambda it: False)  # never the live roster in a fixture
            opts.setdefault("outside", lambda it: False)
            t = Train("o/r", Path(d) / "state", mandate, "the orchestrator", ignore, 1, run=stub(w),
                      sleep=lambda s: (w.setdefault("slept", []).append(s), w.get("on_sleep", lambda: None)()),
                      log=lambda ln: (lines.append(ln), w.get("on_log", lambda _ln: None)(ln)),
                      polls=2, merge_tries=2, base=base, skip_bad=skip_bad, overlap=overlap, main_moved_tries=main_moved_tries, **opts)
            q = ([{"pr": n, "verdict": w["heads"][n]} for n in prs] if batches is None
                 else [[{"pr": n, "verdict": w["heads"][n]} for n in b] for b in batches])
            rc = t.batch(q, "t")
            w["calls_flat"] = [" ".join(c).replace(d, "<d>") for c in w.get("calls", [])]
            w["rc"], w["lines"] = rc, lines
            w["skip_json"] = (json.loads((Path(d) / "state" / "skipped.json").read_text())
                              if (Path(d) / "state" / "skipped.json").is_file() else None)
            w["tree_ok"] = [ln for ln in lines if "tree == proof" in ln]
            w["wt_left"] = [ln for ln in g(w["L"], "worktree", "list", "--porcelain")[1].splitlines()
                            if ln.startswith("worktree ") and "/state/wt/" in ln]
            w["main_tree"] = g(w["R"], "rev-parse", f"{base}^{{tree}}")[1]
            w["led"] = g(w["R"], "show", f"{base}:led.json")[1]
            w["proof_trees"] = [g(w["L"], "rev-parse", f"{sha}^{{tree}}")[1] for _, sha in w["pushed"]]
            w["proof_names"] = [g(w["L"], "ls-tree", "--name-only", sha)[1].split() for _, sha in w["pushed"]]
            w["proof_a"] = [g(w["L"], "show", f"{sha}:a.txt")[1] for _, sha in w["pushed"]]
            return w

    unit = {"units/a": "a\n"}
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}})
    check("batch null control: two clean pull requests are proved once and both merge, the base's tree "
          "equal to P_i after each", w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and len(w["pushed"]) == 1
          and len(w["tree_ok"]) == 2 and w["main_tree"] == (w["proof_trees"] or [""])[-1] and w["lines"][-1] == "TRAIN DONE")
    check("the proof is pushed to batch/<tag>-1 and every DISPATCH workflow runs on that branch",
          w["pushed"][0][0] == "batch/t-1" and sorted(w["dispatched"]) == sorted((f, "batch/t-1") for f, _ in DISPATCH))
    check("batch announces itself in its FIRST line -- tag, pid, base, the queue's PRs -- before any "
          "blocking call, so a daemonized launch is attributable from the log's first line",
          w["lines"][0].startswith("BATCH t pid=") and "base=batch/base" in w["lines"][0]
          and "#1" in w["lines"][0] and "#2" in w["lines"][0])
    check("a rehearsal base approves nothing and collects no worktree", w["approved"] == [] and w["gc"] == 0)
    w = go({1: {"led.json": "X\n2\n3\n4\n5\n6\n"}, 2: {"led.json": "1\n2\n3\n4\n5\nY\n"}})
    check("a merge driver configured in the clone does not reach the proof: GitHub runs none, and the tree "
          "still equals after each merge", w["rc"] == 0 and len(w["tree_ok"]) == 2
          and w["led"] == "X\n2\n3\n4\n5\nY")
    w = go({1: unit, 2: {"units/b": "b\n"}})
    check("PERTURBATION: two pull requests each green alone, together past the ratchet: the proof is red, "
          "neither pair merges as one; the later goes serial and the first merges unproved (D)",
          w["rc"] == 0 and len(w["pushed"]) == 1 and list(w["merged"]) == [1]
          and any("#2 dropped to serial" in ln for ln in w["lines"])
          and any("rehearsal: serial #2 not run" in ln for ln in w["lines"]))
    w = go({1: unit, 2: {"units/b": "b\n"}, 3: {"a.txt": "A\n"}}, setup=lambda w: w.update(ci_red=R0))
    check("a red fast job naming a script owned by one entry's files drops that entry, and the rest are re-proved",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 3] and len(w["pushed"]) == 2
          and any("owned by [2]" in ln for ln in w["lines"]) and len(w["tree_ok"]) == 2)
    w = go({1: unit, 2: {"units/b": "b\n"}, 3: {"a.txt": "A\n"}})
    check("a red with no script: every all-but-one set is proved, and the green one dropping the latest entry merges",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 3] and len(w["pushed"]) == 4
          and any("#2 dropped to serial: the set without it is green" in ln for ln in w["lines"]))
    w = go({1: unit, 2: {"units/b": "b\n"}, 3: {"units/c": "c\n"}})
    check("every all-but-one set red stops the batch with nothing merged",
          w["rc"] == 1 and not w["merged"] and "proof:" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "x\n"}, 3: {"tests/golden/claimed_drift.txt": "x\n"},
            4: {"tests/x_budgets.json": "{}\n"}, 5: {"tools/grader.sh": "h\n"}, 6: {"b.txt": "B\n"}})
    check("workflow, claim, budget and grader changes go serial, by merge_fastpath's classes",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 6]
          and all(any(f"#{n} serial: {c}" in ln for ln in w["lines"])
                  for n, c in ((2, "workflow"), (3, "claim"), (4, "budget"), (5, "grader"))))
    sb = STRUCTURE_BUDGETS
    w = go({1: {sb: '{"units": 1}\n'}, 2: {"b.txt": "B\n"}}, base="main")
    check("structure-budget batching: a head whose only budget change lowers a structure cap joins the batch (no raise, the "
          "proof's selection runs structure.py) and both merge proved",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and len(w["pushed"]) == 1
          and not any(ln.startswith("#1 serial") for ln in w["lines"]))
    w = go({1: {sb: '{"units": 3}\n'}, 2: {"b.txt": "B\n"}}, base="main")
    check("structure-budget batching null: the same file with a cap up stays serial: budget (raise_hold reads the raise)",
          any(ln == "#1 serial: budget" for ln in w["lines"]))
    w = go({1: {sb: '{"units": 1}\n', "tests/x_budgets.json": "{}\n"}, 2: {"b.txt": "B\n"}}, base="main")
    check("structure-budget batching null: a second budget file beside a lowered structure cap stays serial: budget",
          any(ln == "#1 serial: budget" for ln in w["lines"]))
    def unreached(w):  # main's closure table stops selecting structure.py for the budget file
        (w["R"] / GRADE_CLOSURES).write_text(json.dumps({"closures": {GRADE_STRUCTURE: [GRADE_STRUCTURE]}}))
        g(w["R"], "commit", "-qam", "structure.py no longer reads its budgets")
    w = go({1: {sb: '{"units": 1}\n'}, 2: {"b.txt": "B\n"}}, base="main", setup=unreached)
    check("structure-budget batching null: where the gate's selection would not run structure.py over the "
          "merge, a lowered structure cap stays serial: budget", any(ln == "#1 serial: budget" for ln in w["lines"]))
    w = go({1: {sb: '{"units": 1}\n'}, 2: {"units/b": "b\n"}}, base="main")
    check("structure-budget batching planted pair: a lowered cap beside another entry's growth past it reddens the combined "
          "proof (both admitted to it) and drops the later entry to serial; only the first merges",
          len(w["pushed"]) >= 1 and list(w["merged"]) == [1]
          and any(ln.startswith("#2 dropped to serial: the proof is red") for ln in w["lines"])
          and not any(ln.startswith("#1 serial") for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {"a.txt": "B\n"}, 3: {"b.txt": "B\n"}})
    check("an entry that conflicts with one before it goes serial; the rest are proved and merge",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 3] and any("#2 serial: conflict" in ln for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}})
    check("D: a batch of one merges at its head with no proof and no dispatch",
          w["rc"] == 0 and list(w["merged"]) == [1] and not w["pushed"] and not w["dispatched"]
          and any(" D: " in ln for ln in w["lines"]) and len(w["tree_ok"]) == 1)
    # P34's sibling seam through `batch` (#2992 forward-carry): admission waits
    # an entry's head on the set a pull request's head carries. A non-empty
    # PR_ONLY is the seam; the world's heads write pr-contract, the proof none.
    keep = PR_ONLY
    globals()["PR_ONLY"] = ("pr-contract",)
    try:
        for pc in ("failure", "success"):
            w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, ignore=("nightly-status",),
                   setup=lambda w, pc=pc: w.update(pr_contract=pc, required=f"{R0}\npolicy-docs\npr-contract\n"))
            if pc == "failure":
                check("P34 batch: a PR-only context red at the head refuses admission, naming it; nothing merges",
                      w["rc"] == 1 and not w["merged"] and "ci:" in w["lines"][-1]
                      and "#1 red at its head: pr-contract" in w["lines"][-1])
            else:
                check("P34 batch null: the same world with pr-contract green at the heads admits both and merges "
                      "them (the proof is judged on main's set, PR_ONLY dropped)",
                      w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and len(w["pushed"]) == 1)
    finally:
        globals()["PR_ONLY"] = keep
    # THE HOLD ON THE PRIMARY PATH (re-review M8/M10). `batch` defaults to
    # `--base main`, its start publish is the only hold write before a D merge
    # (no wait sleeps, no proof), and nothing else in this suite asked whether
    # the batch armed the ref: deleting the arming and/or the start publish
    # left the suite green. These read the stub's own call order.
    w = go({1: {"a.txt": "A\n"}}, base="main",
           setup=lambda w: w.__setitem__("hold_sha", "f" * 40))
    _calls = w["calls"]
    _commits = [i for i, c in enumerate(_calls)
                if c[:2] == ["gh", "api"] and "/git/commits" in " ".join(c)]
    _refs = [i for i, c in enumerate(_calls)
             if c[:2] == ["gh", "api"] and "git/refs" in " ".join(c)]
    _merges = [i for i, c in enumerate(_calls) if c[:3] == ["gh", "pr", "merge"]]
    check("a real-base batch publishes the record-beat hold before it merges anything "
          "(the primary path is armed, not only the serial one)",
          w["rc"] == 0 and list(w["merged"]) == [1]
          and bool(_commits) and bool(_refs) and bool(_merges)
          and _commits[0] < _refs[0] < _merges[0])
    _bg, brev, bman, _brev_revoke = policy_fixture_builders()
    bnow = datetime.datetime.now(datetime.timezone.utc)
    w = go({1: {"CLAUDE.md": "policy text\n", "a.txt": "A\n"}}, base="main")
    check("batch fallback: a policy head with no owner approval at its head stops admission before any "
          "proof is spent (the no-mandate fallback, on the batch side)",
          w["rc"] == 1 and "policy:" in w["lines"][-1] and "no decisive review" in w["lines"][-1]
          and not w["pushed"] and not w["merged"])
    w = go({1: {"CLAUDE.md": "policy text\n", "a.txt": "A\n"}}, base="main",
           setup=lambda w: w.update(reviews_for=lambda h: [brev(h, bnow)], mandate=bman(bnow)))
    check("batch mandate: the same head is admitted and merges, its approval and mandate RE-READ at the "
          "merge itself (admission reads, land reads again)",
          # the reads: admission's policy gate, admission's step-6 approval (P86), land's policy gate
          w["rc"] == 0 and list(w["merged"]) == [1] and w.get("reviews_reads") == ["1", "1", "1"]
          and w["approved"] == [1])

    w = go({1: {"CLAUDE.md": "policy text\n"}, 2: {"a.txt": "A\n"}}, base="main", mandate=str(MID),
           setup=lambda w: w.update(mandate=bman(bnow)))
    check("batch policy post: under --mandate <id> in force, a policy head is approved at admission (one "
          "post, citing the mandate) and lands IN the proved batch beside a code head",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and len(w["pushed"]) == 1
          and [r["pr"] for r in w.get("posted", [])] == [1]
          and f"mandate comment {MID}" in w["posted"][0]["body"])
    w = go({1: {"CLAUDE.md": "policy text\n"}, 2: {"a.txt": "A\n"}}, base="main",
           setup=lambda w: w.update(mandate=bman(bnow)))
    check("batch policy post null: the same queue without --mandate posts nothing and stops at admission, "
          "as before", w["rc"] == 1 and not w.get("posted") and not w["merged"] and "policy:" in w["lines"][-1])


    # P86 (carried into R10-TRAIN-UPGRADE): approve at admission, once per head,
    # and wait the approval's review-event run out before the first attempt.
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, base="main")
    ix = lambda pred: [i for i, c in enumerate(w["calls"]) if pred(" ".join(c))]  # noqa: E731
    appr = ix(lambda a: "app_approve.sh" in a and "--carry" not in a)
    push = ix(lambda a: "--branch-only" in a)
    merges = ix(lambda a: a.startswith("gh pr merge 1 ") or a.startswith("gh pr merge 2 "))
    check("P86: in a batch of two, each entry is approved ONCE, at admission -- before the proof is "
          "pushed -- and merges on its first attempt, with no refused attempt",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and sorted(w["approved"]) == [1, 2]
          and len(appr) == 2 and push and max(appr) < min(push) and len(merges) == 2
          and not any("merge attempt" in ln for ln in w["lines"])
          and sum(ln.startswith(("#1 approved at admission", "#2 approved at admission")) for ln in w["lines"]) == 2)
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, base="main", setup=lambda w: w.update(review_pending=1))
    check("P86: the first merge attempt waits for the head's review run to conclude (polled at the "
          f"{REVIEW_POLL_SECONDS}-s grain), so base-branch policy refuses nothing",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and not w.get("refused")
          and any("review run(s) 77" in ln and "still running" in ln for ln in w["lines"])
          and not any("merge attempt" in ln for ln in w["lines"]))
    # --bot-prs in the batch: the record PR merges BEFORE the base is read, so
    # it is under every proof (R16) -- and never from a rehearsal, whose
    # merges reach no main (R14).
    had_token = os.environ.get("GH_TOKEN")
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, base="main", bot_prs=True)
    bot = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("BOT #9 MERGED")), None)
    proof = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("proof ")), None)
    check("batch --bot-prs: the record PR merges before the base is read -- before the proof, "
          "which carries its commit -- and both entries land on that proof",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and bot is not None and proof is not None
          and bot < proof and "rec.txt" in (w["proof_names"] or [[]])[0])
    # P289: a batch holding a critical-path entry reads its base WITHOUT the
    # sweep and sweeps after its merges; the arm above is the null.
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, base="main", bot_prs=True,
           critical=lambda it: int(it["pr"]) == 1)
    bot = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("BOT #9 MERGED")), None)
    last = max((i for i, ln in enumerate(w["lines"]) if re.match(r"#[12] MERGED", ln)), default=None)
    check("P289 batch: with a critical-path entry the proof is built without the record PR, both "
          "entries land, then the record PR merges",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and bot is not None and last is not None
          and last < bot and "rec.txt" not in (w["proof_names"] or [[]])[0]
          and any(ln.startswith("critical path in the batch") for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, bot_prs=True)
    check("batch --bot-prs on a batch/ rehearsal looks nothing up and merges no record PR -- a "
          "rehearsal writes nothing to main -- while the rehearsal itself still lands",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and not w.get("bot_calls")
          and not w.get("bot_merged") and not any(ln.startswith("BOT") for ln in w["lines"]))
    if had_token is None:
        os.environ.pop("GH_TOKEN", None)

    def moved(w):
        def push():  # after #1's merge and its tree check, before #2's attempt
            if 1 in w["merged"] and not (w["R"] / "c.txt").exists():
                (w["R"] / "c.txt").write_text("c\n")
                g(w["R"], "add", "-A")
                g(w["R"], "commit", "-qm", "someone else")
        w["on_sleep"] = push
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=moved)
    check("the base moving between two merges stops the batch before the second",
          w["rc"] == 1 and list(w["merged"]) == [1] and "merge:" in w["lines"][-1] and "moved" in w["lines"][-1])
    # MAIN MOVED in the batch: a FOREIGN merge between two of the batch's
    # merges -- the proof was built on a main that is gone -- re-proves what
    # is left on the new main; the batch's own merges are not foreign (the
    # tree-equals-proof check above them is unchanged).
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {"units/b": "b\n"}}, setup=moved, main_moved_tries=1)
    check("--main-moved-tries: a foreign merge before the second merge re-proves the rest on the new "
          "main (a fresh proof branch), and they merge on THAT proof's trees",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2, 3]
          and any(ln.startswith("[MAIN-MOVED] before #2's merge: re-proving #2, #3") for ln in w["lines"])
          and [b for b, _ in w["pushed"]] == ["batch/t-1", "batch/t-m1-1"]
          and w["main_tree"] == w["proof_trees"][-1] and len(w["tree_ok"]) == 3)

    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {"units/b": "b\n"}}, base="main",
           setup=lambda w: (moved(w), w.update(remerge=True)), main_moved_tries=1)
    check("P86: a [MAIN-MOVED] re-prove at unchanged heads approves nothing again (#2741 was approved "
          "twice around one): one approval per entry",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2, 3] and sorted(w["approved"]) == [1, 2, 3]
          and any(ln.startswith("[MAIN-MOVED] before #2's merge") for ln in w["lines"]))

    def moved_red(w):
        moved(w)
        push = w["on_sleep"]

        def push_red():  # the foreign commit is RED: only a main_green re-read sees it
            push()
            if (w["R"] / "c.txt").exists():
                w["red"].add(g(w["R"], "rev-parse", w["base"])[1])
        w["on_sleep"] = push_red
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {"units/b": "b\n"}}, setup=moved_red, main_moved_tries=1)
    check("--main-moved-tries: the FIRST merge on the re-proof re-reads the moved main green -- a "
          "red foreign tip stops it right before #2, nothing landing on a red main",
          w["rc"] == 1 and list(w["merged"]) == [1]
          and any(ln.startswith("[MAIN-MOVED] before #2's merge") for ln in w["lines"])
          and w["lines"][-1].startswith("TRAIN STOPPED main:") and "right before #2" in w["lines"][-1])

    def moving(w):
        def push():  # a foreign commit on EVERY wait once #1 merged: main never settles
            if 1 in w["merged"]:
                n = len(list((w["R"]).glob("f*.txt")))
                (w["R"] / f"f{n}.txt").write_text("f\n")
                g(w["R"], "add", "-A")
                g(w["R"], "commit", "-qm", "someone else again")
        w["on_sleep"] = push
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {"units/b": "b\n"}}, setup=moving, main_moved_tries=1)
    check("the batch recovery is bounded: a main still moving after the re-proof stops, naming the spent bound",
          w["rc"] == 1 and list(w["merged"]) == [1] and "re-proof(s) on a moved main spent" in w["lines"][-1])

    def mangled(w):
        def amend():
            (w["R"] / "c.txt").write_text("c\n")
            g(w["R"], "add", "-A")
            g(w["R"], "commit", "-q", "--amend", "--no-edit")
        w["after_merge"][1] = amend
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=mangled)
    check("a merge whose tree is not the proof's stops the batch",
          w["rc"] == 1 and list(w["merged"]) == [1] and "tree:" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=lambda w: w.update(target="main"))
    check("a pull request aimed at another base stops the batch", w["rc"] == 1 and "base:" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=lambda w: w.update(required=""))
    check("required contexts that cannot be read stop the batch before any proof",
          w["rc"] == 1 and not w["pushed"] and "proof:" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}},
           setup=lambda w: w.update(required=f"{R0}\npolicy-docs\nnever-dispatched\n"))
    check("a required context the head never receives is a TIMEOUT, which stops it rather than "
          "dropping an entry -- now at admission itself, before any proof is spent (R9-ADMIT-REQ)",
          w["rc"] == 1 and not w["merged"] and not w["pushed"] and "ci:" in w["lines"][-1]
          and "TIMEOUT" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, ignore=("nightly-status",))
    check("a red NON-required context (pr-contract, not in the world's ruleset) does not hold admission: "
          "admission waits only the ruleset's required set, as settle/proof already does (R9-ADMIT-REQ)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=lambda w: w.update(stuck_nonreq=True))
    check("admission concludes while a non-required lane is still pending: a batch whose required "
          "contexts are green is never held by a lane the ruleset does not require (R9-ADMIT-REQ)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}},
           setup=lambda w: w.update(ci_red="policy-docs", red={w["heads"][1], w["heads"][2]}))
    check("a red REQUIRED context still stops admission (the fixed wait judges the required set, "
          "and the ignore list still applies)",
          w["rc"] == 1 and "ci:" in w["lines"][-1] and not w["pushed"] and not w["merged"])
    # A GITHUB_TOKEN tip (R9-RC-AUTOFIX-GOVERNANCE) never joins a proof; it
    # goes SERIAL, where its recarry -- once the batch's own merges moved main
    # -- is the App push that cures it (R10-TICK-TRAIN).
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, base="main",
           setup=lambda w: w.update(remerge=True, bot_heads={w["heads"][2]: "ci: pin killed mutants"}))
    check("a batch entry whose head is a GITHUB_TOKEN bot push goes serial, not into a proof, and "
          "its recarry after #1's merge is the App push: it lands",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and not w["pushed"] and w.get("recarries") == [2]
          and any(ln == "#2 serial: bot-head" for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}}, base="main",
           setup=lambda w: w.update(remerge=True, bot_heads={w["heads"][1]: "ci: pin killed mutants"}))
    check("... and with nothing merged before it, main never moved: no recarry is possible and it "
          "is refused as before, [BOT-HEAD] (null control)",
          w["rc"] == 1 and not w["merged"] and "[BOT-HEAD]" in w["lines"][-1] and "GITHUB_TOKEN" in w["lines"][-1])
    w = go({1: unit, 2: {"units/b": "b\n"}, 3: {"b.txt": "B\n"}}, base="main",
           setup=lambda w: w.update(ci_red=R0))
    check("on main: entries are approved ONCE, at admission (P86: the dropped #2 too, at the head it was "
          "admitted at), and the dropped one goes through the serial run (here its recarry stops)",
          w["rc"] == 1 and sorted(w["merged"]) == [1, 3] and sorted(w["approved"]) == [1, 2, 3]
          and "recarry: #2 " in w["lines"][-1])
    def redmain(w):  # main reddens after both heads were cut green (review-2044's probe)
        (w["R"] / "units/u9").write_text("9\n")
        g(w["R"], "add", "-A")
        g(w["R"], "commit", "-qm", "main reddens")
    w = go({1: {"a.txt": "A\n"}}, cap=1, setup=redmain)
    check("a lone entry is not merged while main's tip is red (D's bound needs a green main)",
          w["rc"] == 1 and not w["merged"] and "main:" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, cap=1, setup=redmain)
    check("a pair on a red main merges nothing and is not bisected: no proof, no drop",
          w["rc"] == 1 and not w["merged"] and not w["pushed"] and not any("dropped" in ln for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, cap=1)
    check("... the same pair on a green main is proved and merges (null control)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and "deleted batch/t-1" in w["lines"][-2]
          and w.get("deleted") == ["batch/t-1"])
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, cap=1,
           setup=lambda w: w.update(delete_rc=(1, "error: unable to delete 'batch/t-1'")))
    check("a proof branch the remote would not delete is reported left, never deleted (R9-RO-9a)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2]
          and w["lines"][-2].startswith("NOT deleted batch/t-1")
          and not any(ln.startswith("deleted ") for ln in w["lines"]))

    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}},
           setup=lambda w: w.update(on_sleep=lambda: w["red"].add(w["base_sha"])))
    check("main's tip going red after the proof and before the first merge stops it: the gate is re-read right before",
          w["rc"] == 1 and not w["merged"] and "right before #1" in w["lines"][-1])

    def red_after(w):
        w["after_merge"][1] = lambda: w["red"].add(g(w["R"], "rev-parse", "HEAD")[1])
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "x\n"}}, base="main", setup=red_after)
    check("after an unproved merge the train waits for main's run on it, and a red there stops it before anything else lands",
          w["rc"] == 1 and list(w["merged"]) == [1] and "revert it first" in w["lines"][-1])
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "x\n"}}, base="main")
    check("... and a green run there lets the serial entry go on (null control: its recarry stops here)",
          w["rc"] == 1 and list(w["merged"]) == [1] and "recarry: #2 " in w["lines"][-1])
    try:
        Train("o/r", Path("."), None, "", (), 1, base="fix/x")
        refused = False
    except ValueError:
        refused = True
    check("a base that is neither main nor batch/ is refused", refused)
    for wf, _ in DISPATCH:
        text = (ROOT / ".github/workflows" / wf).read_text() if (ROOT / ".github/workflows" / wf).is_file() else ""
        check(f"{wf} is in this tree and takes workflow_dispatch", "\n  workflow_dispatch:" in text)

    # --overlap (batch only): the owner's P7 decision. Main advancing after the
    # branches were cut forces every serial entry through a recarry; the test
    # world's remerge does a real one (merge, push, move the head).
    def main_moved(w):
        (w["R"] / "m.txt").write_text("m\n")
        g(w["R"], "add", "-A")
        g(w["R"], "commit", "-qm", "main moved")
    ovl = {1: {".github/workflows/t.yml": "x\n"}, 2: {".github/workflows/u.yml": "y\n"}, 3: {"a.txt": "A\n"}}
    real_remerge = lambda w: (main_moved(w), w.update(remerge=True))
    w = go(ovl, base="main", setup=real_remerge, overlap=True)
    merges = [i for i, ln in enumerate(w["lines"]) if " MERGED " in ln]
    recarries = [i for i, ln in enumerate(w["lines"]) if "recarry: main merged" in ln]
    check("--overlap: every serial entry is re-carried UP FRONT -- both recarries happen "
          "before the first merge, and the entries still land in queue order",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2] and len(recarries) == 2
          and merges and max(recarries) < min(merges))
    check("the recarry worktrees the batch made in the real clone are gone when it ends "
          "(the next run's pre-flight finds no train worktree holding a branch)",
          w["rc"] == 0 and w["wt_left"] == [] and sum(ln.startswith("released ") for ln in w["lines"]) == 2)
    check("--overlap: each up-front recarry announces itself before it runs, so the "
          "5-15 min of app_push prepr per entry is visible mid-flight",
          all(any(ln == f"#{p} overlap: recarry start" for ln in w["lines"]) for p in (1, 2)))
    w = go(ovl, base="main", setup=real_remerge)
    merges = [i for i, ln in enumerate(w["lines"]) if " MERGED " in ln]
    recarries = [i for i, ln in enumerate(w["lines"]) if "recarry: main merged" in ln]
    check("without --overlap the serial path is byte-for-byte today's: the first recarry "
          "happens only after the earlier entries merged (recarry one, wait, merge, next)",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2]
          and merges and recarries and min(merges) < min(recarries))
    # CARD 5, NO RECARRY (R10-TRAIN-REJOIN-NO-RECARRY; tvofi 2026-11-07): under a ruleset requiring
    # no up-to-date branch, a head whose merge with origin/main is clean merges as it stands -- the
    # proven head, graded at the merge -- and only a merge-tree conflict (or a strict or unreadable
    # policy) recarries.
    for ov in (True, False):
        v = dict(ovl)
        w = go(v, base="main", setup=lambda w: (main_moved(w), w.update(remerge=True, strict="false",
                                                                         verdicts=dict(w["heads"]))),
               overlap=ov)
        check(f"NO RECARRY (c){' --overlap' if ov else ''}: a clean merge tree against origin/main and an "
              "unchanged proven head merge with no recarry, at the verdicted heads, each graded at its merge",
              w["rc"] == 0 and list(w["merged"]) == [3, 1, 2] and not w.get("recarries")
              and not any("recarry: main merged" in ln for ln in w["lines"])
              and w["heads"] == w["verdicts"]
              and all(any(ln.startswith(f"#{p} no recarry:") for ln in w["lines"]) for p in (1, 2))
              and all(any(ln.startswith(f"#{p} grade: merge tree") and ln.endswith("green") for ln in w["lines"])
                      for p in (1, 2)))
    w = go({1: {".github/workflows/t.yml": "x\n"}}, base="main", overlap=True,
           setup=lambda w: (main_moved(w), w.update(strict="false")))
    check("NO RECARRY grades the un-recarried car against its merge base even when the batch moved nothing: "
          "the merge tree with the foreign main is read before it lands",
          w["rc"] == 0 and list(w["merged"]) == [1] and not w.get("recarries")
          and any(ln.startswith("#1 grade: merge tree") and ln.endswith("green") for ln in w["lines"]))
    for strict, why in (("true", "a strict policy"), ("", "an unreadable policy")):
        w = go(ovl, base="main", setup=lambda w, s=strict: (main_moved(w), w.update(remerge=True, strict=s)),
               overlap=True)
        check(f"NO RECARRY null control: under {why} every serial head that lacks main is recarried, as today",
              w["rc"] == 0 and list(w["merged"]) == [3, 1, 2] and sorted(w.get("recarries", [])) == [1, 2]
              and not any(" no recarry:" in ln for ln in w["lines"]))

    def main_conflicts(w):
        (w["R"] / ".github/workflows/t.yml").write_text("main\n")
        g(w["R"], "commit", "-qam", "main moved t.yml")
    w = go({1: {".github/workflows/t.yml": "x\n"}, 2: {".github/workflows/u.yml": "y\n"}}, base="main",
           setup=lambda w: (main_conflicts(w), w.update(remerge=True, strict="false")), overlap=True, skip_bad=True)
    check("NO RECARRY null control (d): a merge-tree conflict against origin/main still recarries (the "
          "recarry names the conflict), while the clean head beside it does not",
          any("remerge_main.sh 1 " in c for c in w["calls_flat"])
          and any(ln.startswith("SKIP #1 recarry:") and "main does not merge" in ln for ln in w["lines"])
          and any(ln.startswith("#2 no recarry:") for ln in w["lines"]) and 2 in w["merged"]
          and w.get("recarries", []) == [])
    w = go(ovl, base="main", setup=lambda w: (main_moved(w), w.update(remerge=True, pending_prs={1})),
           overlap=True)
    m1 = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("#1 MERGED")), None)
    m2 = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("#2 MERGED")), None)
    check("--overlap never jumps the queue: #2's contexts were green from the start, yet "
          "still-pending #1 merged first, after waiting a poll for its own",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2] and m1 is not None and m1 < m2
          and w["cr_reads"].get(w["heads"][1], 0) >= 2)
    w = go(ovl, base="main", setup=lambda w: (main_moved(w), w.update(remerge=True),
                                              w["red"].add(g(w["R"], "rev-parse", "main")[1])),
           overlap=True)
    check("--overlap does not wait on main's CI: a red base at step 0 is logged, not fatal",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2]
          and any(ln.startswith("OVERLAP: main at") and "logs it and does not wait" in ln
                  for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}},
           setup=lambda w: w.update(pending_main=True), overlap=True)
    check("--overlap starts the batch while main's fresh push run is still in progress: the "
          "pre-admission read is ONE pass, logged, never a completion wait (R9-ADMIT-REQ)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2]
          and any(ln.startswith("OVERLAP: ") and "is still running" in ln and "a wait, not red" in ln
                  for ln in w["lines"]))

    w = go({1: {".github/workflows/t.yml": "x\n"}, 2: {"b.txt": "B\n"}, 3: {"a.txt": "A\n"}}, base="main",
           setup=lambda w: w.update(remerge=True, bot_heads={w["heads"][2]: "ci: pin killed mutants"}),
           overlap=True)
    check("--overlap leaves a bot-routed head out of the up-front recarry (main has not moved, so "
          "none is possible); it recarries at its turn, after the earlier merges, and lands",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2] and w.get("recarries") == [2]
          and any(ln.startswith("OVERLAP: recarrying #1 up front") for ln in w["lines"]))
    w = go({1: {".github/workflows/t.yml": "x\n"}, 2: {"b.txt": "B\n"}, 3: {"a.txt": "A\n"}}, base="main",
           setup=lambda w: w.update(remerge=True, strict="false", bot_heads={w["heads"][2]: "ci: pin killed mutants"}),
           overlap=True)
    check("NO RECARRY keeps a bot head's cure: under a non-strict ruleset a GITHUB_TOKEN tip with a clean "
          "merge tree is still recarried (the App push), and lands",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2] and w.get("recarries") == [2]
          and not any(ln.startswith("#2 no recarry:") for ln in w["lines"]))

    # THE OVERLAP GRADE (R10-TRAIN-OVERLAP-GRADE): the third-instance barrier
    # (6077bf70e, 143e2d0ac, a2576fcb2 -- #2586 landed on a tree no CI had
    # read). A serial car is re-carried onto `rb` at batch start and merges
    # later; the batch's OWN merges move the base in between, and the ruleset
    # is non-strict, so `at_head`'s guard lets the car land on a tree its CI
    # never saw. The train now grades that tree before it lands. Both arms are
    # the required control: the red car is held AND recarried, the unmodified
    # green one merges.
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "w\n"},
            3: {"tests/golden/claimed_drift.txt": "c\n", "red.txt": "x\n"}},
           base="main", setup=lambda w: w.update(remerge=True), overlap=True, main_moved_tries=1)
    check("THE OVERLAP GRADE, arm 1: a serial car whose base the batch's own merges moved is graded "
          "before it lands, and a red one is HELD -- never merged -- and re-carried",
          list(w["merged"]) == [1, 2] and w["rc"] == 1 and w.get("recarries") == [3]
          and any(ln.startswith("TRAIN STOPPED grade") for ln in w["lines"])
          and any("the recarry produced the same tree, so the car is held" in ln for ln in w["lines"]))
    w2 = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "w\n"},
             3: {"tests/golden/claimed_drift.txt": "c\n", "red.txt": "x\n"}},
            base="main", setup=lambda w: w.update(remerge=True, strict="false"), overlap=True, main_moved_tries=1)
    check("NO RECARRY never skips the recarry a graded red holds: under a non-strict ruleset the held car is "
          "still recarried for CI, then stopped on the same tree",
          list(w2["merged"]) == [1, 2] and w2["rc"] == 1 and w2.get("recarries") == [3]
          and any("the recarry produced the same tree, so the car is held" in ln for ln in w2["lines"]))
    check("THE OVERLAP GRADE: the red arm read the MERGE tree -- #3's own file was in the graded "
          "worktree, and the grade ran once per moved base (the recarry's identical tree is cached, "
          "not re-run)",
          [("policy_lint", True)] == [g for g in w.get("grades", []) if g[1]]
          and sum(1 for g in w.get("grades", []) if g[0] == "policy_lint") == 2)
    check("THE OVERLAP GRADE leaves no worktree behind: the graded tree is a throwaway, so the next "
          "run's pre-flight finds nothing holding a branch",
          not (w["state"] / "grade-wt").exists())
    w = go({1: {"led.json": "1\n2\nX\n4\n5\n6\n"},
            2: {".github/workflows/t.yml": "w\n", "led.json": "1\n2\nY\n4\n5\n6\n"}},
           base="main", setup=lambda w: w.update(remerge=True), overlap=True, main_moved_tries=1)
    check("THE OVERLAP GRADE builds GitHub's merge with git's TEXT merge, never the clone's ledger "
          "driver: a car the batch's own merges put in conflict on a driven file is reported as a "
          "conflict and re-carried, not silently resolved into a tree the grade calls green",
          any("no longer merges cleanly" in ln for ln in w["lines"])
          and any(ln.startswith("#2 [MAIN-MOVED] grade") for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "w\n"}},
           base="main", setup=lambda w: w.update(remerge=True), overlap=True)
    check("THE OVERLAP GRADE, arm 2 (the unmodified green car): a green merge tree still merges, and "
          "the car the batch moved the base FOR is graded exactly once",
          w["rc"] == 0 and list(w["merged"]) == [1, 2] and w.get("grades") == [("policy_lint", False)])
    w = go({1: {"a.txt": "A\n"}}, base="main", overlap=True)
    check("THE OVERLAP GRADE's null control: the first car's base never moved, so nothing is graded",
          w["rc"] == 0 and list(w["merged"]) == [1] and not w.get("grades"))
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "w\n", "tests/structure.py": "#\n"}},
           base="main", setup=lambda w: w.update(remerge=True), overlap=True)
    check("THE OVERLAP GRADE runs structure.py where the gate's own closure selects it for what the "
          "merge changes, and only then (the workflow-only car above got policy_lint alone)",
          w["rc"] == 0 and list(w["merged"]) == [1, 2]
          and [g[0] for g in w.get("grades", [])] == ["policy_lint", "structure.py"])
    w = go({1: {".github/workflows/t.yml": "w\n"}}, base="main", overlap=True,
           setup=lambda w: (w["red"].add(g(w["R"], "rev-parse", "main")[1]), w.update(remerge=True)))
    check("THE REPAIR CAR still lands: --overlap admitting ONE car onto a red main merges it, as #2595's "
          "repair car did -- a one-car batch cannot move a base, so the grade never fires on it",
          w["rc"] == 0 and list(w["merged"]) == [1] and not w.get("grades")
          and any(ln.startswith("OVERLAP: main at") and "does not wait" in ln for ln in w["lines"]))

    # THE WIRE, not the stubbed runs: wait_ci itself is counted. The arms above
    # exercise the real wait_ci against stubbed gh output, so a main_green that
    # still CALLS the looping wait first (the 2026-10-14 wedge: required
    # contexts with no runs at all never complete) passes every stubbed arm.
    # This one reddens that code: under --overlap the looping wait must not be
    # invoked at main's tip at all; without the flag, exactly once.
    real_wait_ci = Train.wait_ci

    def counted_wait_ci(self, h, only=None, beat=None):
        tip_reads.append(h)
        return real_wait_ci(self, h, only, beat)

    Train.wait_ci = counted_wait_ci
    try:
        tip_reads = []
        w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}},
               setup=lambda w: w.update(pending_main=True), overlap=True)
        overlap_tip_reads = sum(h == w["base_sha"] for h in tip_reads)
        tip_reads = []
        w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=lambda w: w.update(pending_main=True))
        nonoverlap_tip_reads = sum(h == w["base_sha"] for h in tip_reads)
    finally:
        Train.wait_ci = real_wait_ci
    check("THE WIRE: under --overlap main_green never invokes the looping wait_ci at main's tip "
          "(zero reads; the pre-fix code invoked it once and wedged there); without the flag the "
          "blocking wait is called exactly once (R9-ADMIT-REQ)",
          overlap_tip_reads == 0 and nonoverlap_tip_reads == 1)
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=lambda w: w.update(pending_main=True))
    check("... and without --overlap the same pending main is still waited to completion, which stops it",
          w["rc"] == 1 and "main:" in w["lines"][-1] and "TIMEOUT" in w["lines"][-1]
          and not w["merged"] and w["cr_reads"].get(w["base_sha"], 0) >= 2)
    w = go(ovl, base="main", setup=lambda w: (main_moved(w), w.update(remerge=True, stuck_nonreq=True)),
           overlap=True)
    check("--overlap's at_head wait concludes while a non-required lane stays in_progress at the "
          "head (the composed-proof class): the serial landing waits the required set only (R9-ADMIT-REQ)",
          w["rc"] == 0 and list(w["merged"]) == [3, 1, 2])

    # --skip-bad (batch only): a bad entry is skipped, logged and reported, the
    # train carries on, and the exit code says an entry was left behind.
    plain = _parser().parse_args(["batch", "q.json"])
    new_flags = ("--approval-carry", "--bot-prs", "--pre-flight", "--free-holders")
    flagged = _parser().parse_args(["batch", "q.json", "--skip-bad", "--overlap", *new_flags,
                                    "--main-moved-tries", "0"])
    check("the CLI defaults keep today's train but for the main-moved recovery: none of --skip-bad, "
          "--overlap, --approval-carry, --bot-prs, --pre-flight or --free-holders is on until the flag "
          f"says so; --main-moved-tries is {MAIN_MOVED_TRIES} unless given (0 is today's stop)",
          not any((plain.skip_bad, plain.overlap, plain.approval_carry, plain.bot_prs, plain.pre_flight,
                   plain.free_holders)) and plain.main_moved_tries == MAIN_MOVED_TRIES
          and all((flagged.skip_bad, flagged.overlap, flagged.approval_carry, flagged.bot_prs,
                   flagged.pre_flight, flagged.free_holders)) and flagged.main_moved_tries == 0)
    # THE GUARD THE STUB CANNOT SEE: --bot-prs runs record_row.py's own CLI,
    # the one the record beat runs; these read the real tree.
    rr = (ROOT / "tools/audit/seat/record_row.py").read_text()
    beat = (ROOT / ".github/workflows/nightly.yml").read_text()
    check("record_row.py takes every option the bot sweep passes, and the record beat merges behind "
          "the same --automerge-check ... --head ... --require-green guard",
          all(f'"{o}"' in rr for o in ("--find-open", "--owner", "--automerge-check", "--require-green",
                                       "--head", "--pr", "--repo"))
          and "--automerge-check --repo \"$REPO\" --pr \"$NUM\" --head \"$HEAD\"" in beat
          and "guard --require-green" in beat)
    rplain = _parser().parse_args(["run", "q.json"])
    rflag = _parser().parse_args(["run", "q.json", "--approval-carry"])
    check("--approval-carry is a run flag too, and off by default",
          not rplain.approval_carry and rflag.approval_carry)
    badmid = {1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {"c.txt": "C\n"}}
    redmid = lambda w: w.update(red={w["heads"][2]})
    w = go(badmid, setup=redmid, skip_bad=True)
    check("--skip-bad: a queue of [good, bad, good] merges the two goods, reports the bad, "
          "and rc is non-zero -- the queue ran to its end with an entry left behind",
          w["rc"] == 1 and sorted(w["merged"]) == [1, 3] and len(w["pushed"]) == 1
          and any(ln.startswith("SKIP #2 ci:") and "red at its head" in ln for ln in w["lines"])
          and any(ln == "SKIP REPORT: 1 skipped of 3" for ln in w["lines"])
          and [s["pr"] for s in (w["skip_json"] or [])] == [2]
          and w["lines"][-1] == "TRAIN DONE")
    w = go({1: {"a.txt": "A\n"}}, base="main", skip_bad=True,
           setup=lambda w: w.update(bot_heads={w["heads"][1]: "ci: pin killed mutants"}))
    check("a skip carries its block class in the line and in skipped.json",
          any(ln.startswith("SKIP #1 ci: [BOT-HEAD]") for ln in w["lines"])
          and (w["skip_json"] or [{}])[0].get("class") == "BOT-HEAD")
    w = go(badmid, setup=redmid)
    check("without --skip-bad the same bad entry still stops the train before anything "
          "merges (the default did not change)",
          w["rc"] == 1 and not w["merged"] and not w["pushed"]
          and any(ln.startswith("TRAIN STOPPED ci:") and "#2" in ln for ln in w["lines"]))
    # CARD 1, THE REJOIN (R10-TRAIN-REJOIN-NO-RECARRY; tvofi 2026-11-07): an entry SKIPped on a red
    # GATE rejoins this train once its head classifies GREEN, within `wait_cap_s` of the skip, with
    # no add; a head reading RED, or still WAIT at the cap, stays skipped and holds no merge.
    def gated(seq):
        def setup(w):
            w.update(required=f"{R0}\npolicy-docs\n{GATE}\n", gate_seq={w["heads"][2]: seq},
                     remerge=True, h2=w["heads"][2])
        return setup

    def ticking():
        t = [0.0]

        def clock() -> float:
            t[0] += 60.0
            return t[0]
        return clock
    two = {1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}
    w = go(two, base="main", skip_bad=True, setup=gated(["red", "wait", "green"]), clock=ticking())
    rj = [ln for ln in w["lines"] if ln.startswith("REJOIN #2")]
    check("REJOIN (a): an entry SKIPped on a red gate whose head turns GREEN within the cap rejoins the "
          "train and merges, with no add; the skip is CURED and the train exits 0",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and any("GREEN" in ln for ln in rj)
          and any(ln.startswith("SKIP #2 ci:") and "red at its head: gate" in ln for ln in w["lines"])
          and any(ln.startswith("CURED #2") for ln in w["lines"]) and w["skip_json"] == []
          and w["cr_reads"].get(w["h2"], 0) >= 3 and w["lines"][-1] == "TRAIN DONE")
    w = go(two, base="main", skip_bad=True, setup=gated(["red"]), clock=ticking())
    rj = [ln for ln in w["lines"] if ln.startswith("REJOIN #2")]
    check("REJOIN null control (b): a head whose classify reads RED stays SKIPped -- never re-run, "
          "never recarried, reported, rc 1",
          w["rc"] == 1 and sorted(w["merged"]) == [1] and len(rj) == 1 and "RED" in rj[0]
          and "stays skipped" in rj[0] and sum(ln.startswith("SKIP #2 ") for ln in w["lines"]) == 1
          and not any(ln.startswith("#2 recarry") for ln in w["lines"])
          and [s["pr"] for s in (w["skip_json"] or [])] == [2])
    w = go(two, base="main", skip_bad=True, setup=gated(["red", "wait"]), clock=ticking())
    rj = [i for i, ln in enumerate(w["lines"]) if ln.startswith("REJOIN #2")]
    m1 = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("#1 MERGED")), None)
    check("REJOIN null control (b): a head that never leaves WAIT stops at the cap and does not hold the "
          "batch -- #1 merged before the rejoin's first read, #2 stays skipped, the train ends",
          w["rc"] == 1 and sorted(w["merged"]) == [1] and bool(rj) and m1 is not None and m1 < rj[0]
          and "cap" in w["lines"][rj[-1]] and "stays skipped" in w["lines"][rj[-1]]
          and w["cr_reads"].get(w["h2"], 0) <= 3 + 2 * (2 * (REVIEW_POLL_SECONDS + POLL_SECONDS)) // 60
          and w["slept"].count(min(POLL_SECONDS, HEARTBEAT_SECONDS)) == w["cr_reads"].get(w["h2"], 0) - 2
          and w["lines"][-1] == "TRAIN DONE" and [s["pr"] for s in (w["skip_json"] or [])] == [2])
    cr0 = w["cr_reads"].get(w["h2"], 0)
    w = go(two, base="main", skip_bad=True, setup=lambda w: (gated(["red", "wait"])(w), w.update(stalled=range(2, 30))),
           clock=ticking())
    rj = [ln for ln in w["lines"] if ln.startswith("REJOIN #2")]
    check("TRAIN-WAIT-CAP-OUTAGE, the rejoin: rounds read while Actions is stalled (no run completed since the "
          "previous read) add nothing toward the cap -- the 27 stalled rounds are 27 more reads than the null "
          "control above before the same cap line",
          w["rc"] == 1 and sorted(w["merged"]) == [1] and bool(rj) and "cap" in rj[-1]
          and w["cr_reads"].get(w["h2"], 0) - cr0 == 27)
    w = go(two, base="main", skip_bad=True, setup=lambda w: (gated(["red", "green", "red"])(w), w.update(strict="false")),
           clock=ticking())
    check("REJOIN: a rejoin refused again (red at its own CI wait) is skipped again, its row replaced, "
          "one row and one skip for #2",
          w["rc"] == 1 and sorted(w["merged"]) == [1] and any(ln.startswith("REJOIN #2: GREEN") for ln in w["lines"])
          and [s["pr"] for s in (w["skip_json"] or [])] == [2]
          and "red at the head: gate" in (w["skip_json"] or [{}])[0].get("reason", "")
          and any(ln == "SKIP REPORT: 1 skipped of 2" for ln in w["lines"]) and w["lines"][-1] == "TRAIN DONE")
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "x\n"}}, base="main", skip_bad=True,
           setup=lambda w: (gated(["red", "red", "green"])(w), w.update(strict="false")), clock=ticking())
    check("REJOIN (a), serial: a serial entry SKIPped on a red gate at its turn rejoins once GREEN and merges "
          "(its first read is P628's batch-start pre-approval read, red: not pre-approved)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2]
          and any(ln.startswith("#2 not pre-approved at ") and "not GREEN (red)" in ln for ln in w["lines"])
          and any(ln.startswith("SKIP #2 ci: #2 red at the head: gate") for ln in w["lines"])
          and any(ln.startswith("REJOIN #2: GREEN") for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {".github/workflows/t.yml": "x\n"}}, base="main",
           setup=lambda w: w.update(strict="false"))
    ln = w["lines"]
    pre = next((i for i, x in enumerate(ln) if x.startswith("#2 pre-approved at batch start")), None)
    m1 = next((i for i, x in enumerate(ln) if x.startswith("#1 MERGED")), None)
    check("P628 (vi), the #3453/#3447 order: a serial entry behind a batch merge is approved at batch start, "
          "before the batch entry's merge, and its turn posts nothing (`already, at this head`)",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and pre is not None and m1 is not None and pre < m1
          and any(x.startswith("#2 approved (already, at this head") for x in ln))
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {".github/workflows/t.yml": "x\n"}}, base="main",
           setup=lambda w: w.update(strict="false", on_log=lambda ln: ln.startswith("#3 pre-approved at batch start")
                                    and w.setdefault("pushed_at_pre", len(w["pushed"]))))
    pre = [x for x in w["lines"] if x.startswith("#3 pre-approved at batch start")]
    check("3a: the batch's serial pre-approval runs after the proof push (beside the proof's jobs), once, "
          "and the batch still lands",
          w["rc"] == 0 and sorted(w["merged"]) == [1, 2, 3] and w.get("pushed_at_pre") == 1 and len(pre) == 1)
    w = go(two, base="main", skip_bad=True, clock=ticking(),
           setup=lambda w: (gated(["red", "green"])(w), w.update(on_log=lambda ln: ln.startswith("SKIP #2")
                                                                  and w["heads"].update({2: "f" * 40}))))
    check("REJOIN: a skipped head the branch moved off does not rejoin -- a new head owes a new verdict",
          w["rc"] == 1 and sorted(w["merged"]) == [1]
          and any(ln.startswith("REJOIN #2: the head moved off") for ln in w["lines"])
          and not any("GREEN" in ln for ln in w["lines"] if ln.startswith("REJOIN")))
    w = go(two, base="main", skip_bad=True, setup=lambda w: (gated(["green"])(w), w["red"].add(w["h2"])),
           clock=ticking())
    check("REJOIN null control: a skip on a red that is not GATE is no rejoin candidate at all",
          w["rc"] == 1 and sorted(w["merged"]) == [1] and not any(ln.startswith("REJOIN") for ln in w["lines"]))
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, cap=1, setup=redmain, skip_bad=True)
    w2 = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}},
            setup=lambda w: w.update(on_sleep=lambda: w["red"].add(w["base_sha"])), skip_bad=True)
    check("--skip-bad: a red main still stops everything -- at step 0 and through the "
          "merge guard's re-read, both outside the per-entry skip",
          w["rc"] == 1 and not w["merged"] and not w["pushed"]
          and any(ln.startswith("TRAIN STOPPED main:") for ln in w["lines"])
          and w2["rc"] == 1 and not w2["merged"]
          and any(ln.startswith("TRAIN STOPPED main:") and "right before #1" in ln for ln in w2["lines"]))
    # The CLI's default bound too (R4): the next entry's guard sees the tree
    # change and raises MainMoved, which must not re-prove onto that tree.
    for tries in (0, MAIN_MOVED_TRIES):
        w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, setup=mangled, skip_bad=True, main_moved_tries=tries)
        check(f"--skip-bad (--main-moved-tries {tries}): a Stop after the merge API call is fatal for that "
              "entry only -- logged post-merge, never retried, and the next entry is neither merged nor "
              "re-proved onto the unread tree",
              w["rc"] == 1 and list(w["merged"]) == [1] and len(w["pushed"]) == 1
              and not any(ln.startswith("[MAIN-MOVED] before") for ln in w["lines"])
              and any(ln.startswith("SKIP #1 post-merge:") and "tree is not proof" in ln for ln in w["lines"])
              and any(ln.startswith("SKIP #2 merge:") and "moved" in ln for ln in w["lines"])
              and [s["phase"] for s in (w["skip_json"] or [])] == ["post-merge", "merge"])

    # SEVERAL BATCHES ON ONE TRAIN, AND THE LIVE QUEUE (R10-TRAIN-UPGRADE).
    four = {1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {"c.txt": "C\n"}, 4: {"d.txt": "D\n"}}
    w = go(four, batches=[[1, 2], [3, 4]])
    done = [i for i, ln in enumerate(w["lines"]) if ln.startswith("BATCH DONE t:")]
    check("several batches: a queue of two batches runs them in order on ONE train, each with its own "
          "banner, proof and merges, the second proved on the base the first left",
          w["rc"] == 0 and list(w["merged"]) == [1, 2, 3, 4]
          and [b for b, _ in w["pushed"]] == ["batch/t-1", "batch/t-b2-1"]
          and sum(ln.startswith("BATCH t pid=") for ln in w["lines"]) == 1
          and sum(ln.startswith("BATCH t-b2 ") for ln in w["lines"]) == 1
          and len(done) == 1 and w["proof_a"] == ["A", "A"] and len(w["tree_ok"]) == 4
          and w["main_tree"] == w["proof_trees"][-1] and w["lines"][-1] == "TRAIN DONE"
          and sum(ln == "TRAIN DONE" for ln in w["lines"]) == 1)
    w = go(four, batches=[[1, 2], [3], [4]], setup=lambda w: w.update(red={w["heads"][2]}))
    check("several batches: a batch that stops ends the train -- the later batches are named NOT RUN, "
          "nothing of theirs merges, and TRAIN STOPPED stays the last line",
          w["rc"] == 1 and not w["merged"] and "#3: the train stopped" in " ".join(w["lines"])
          and any(ln.startswith("NOT RUN #4:") for ln in w["lines"])
          and w["lines"][-1].startswith("TRAIN STOPPED ci:"))

    def adds(*entries):
        def setup(w):
            def push():  # during batch 1's merges: the proof is already built and pushed
                if 1 in w["merged"] and not w.get("added"):
                    w["added"] = True
                    with queue_lock(w["state"]):
                        for n in entries:
                            spool_append(w["state"], {"pr": n, "verdict": w["heads"][n]})
            w["on_sleep"] = push
        return setup
    w = go({**four, 5: {"e.txt": "E\n"}}, batches=[[1, 2]], setup=adds(3, 1, 4))
    check("live queue: entries added while a batch is in proof never join it -- they run as the NEXT "
          "batch, proved on their own; one the train already holds is ALREADY, not run twice",
          w["rc"] == 0 and list(w["merged"]) == [1, 2, 3, 4]
          and "c.txt" not in w["proof_names"][0] and "d.txt" not in w["proof_names"][0]
          and [b for b, _ in w["pushed"]] == ["batch/t-1", "batch/t-b2-1"]
          and any(ln == "ALREADY #1: merged by this train; not queued twice" for ln in w["lines"])
          and any(ln == "ADDED #3 #4: batch 2 of this train" for ln in w["lines"])
          and not (w["state"] / QUEUE_OPEN).exists() and not (w["state"] / QUEUE_SPOOL).exists()
          and w["lines"][-1] == "TRAIN DONE")
    # ONE ADMISSION RULE for `add` and the drain (P129 as amended by P189, P291):
    # the field instance, batch 20261029-193537-b4 of train pid 34197. After
    # `SKIP REPORT: 5 skipped of 10` the drain logged ALREADY for #2917, #2872
    # and #2961, skipped earlier and re-added at new verdict heads, and #2970,
    # skipped at its merge by GitHub's base-branch policy, was refused twice
    # by `add` from the pending layer at its reviewed head. Replayed: batch 1
    # skips #2 and #3 (red CI at their verdicts), batch 2 merges #4, skips #5
    # at the merge (the branch policy) and #6 (red CI). Each re-add goes
    # through the REAL train_add against the live train's state dir; its
    # admit_add (the verdict/carry/row reads, tested in _add_self_test) is
    # passed, so only the ALREADY layer is under test.
    def readd(w, state):
        def rehead(n):  # a new verdict head: one commit on the branch, its tree unchanged
            h = w["heads"][n]
            new = g(w["R"], "commit-tree", f"{h}^{{tree}}", "-p", h, "-m", f"fix {n}")[1]
            g(w["R"], "update-ref", f"refs/heads/pr{n}", new)
            w["heads"][n] = new

        def add(n):
            al: list[str] = []
            ta = Train("o/r", state, None, "", (), 1, run=stub(w), log=al.append)
            ta.admit_add = lambda item: None
            rc = train_add(ta, {"pr": n, "verdict": w["heads"][n]}, ["true"], launch=lambda *a: (0, "no"))
            w.setdefault("add_lines", []).extend(al)
            return rc

        def on_log(ln):
            if ln.startswith("BATCH t-b2 "):  # #5 and #6 are in the live batch: refused, null control
                w["live_rc"] = [add(5), add(6)]
                w["live_lines"] = list(w.get("add_lines", []))
            if ln.startswith("SKIP REPORT") and not w.get("readded"):
                w["reports"] = w.get("reports", 0) + 1
                if w["reports"] < 2:
                    return
                w["readded"] = True
                w["skip_json_b2"] = json.loads((state / "skipped.json").read_text())  # before the cure
                rehead(2)
                rehead(3)  # ... a GITHUB_TOKEN tip: batch 3 routes it serial, past the skipped filter
                w["bot_heads"] = {w["heads"][3]: "ci: pin killed mutants"}
                w["policy_refuse"].discard(5)  # the owner's approval landed; the head is unchanged
                w["add_lines"] = []
                w["re_rc"] = [add(n) for n in (2, 3, 5, 6, 4)]
                with queue_lock(state):  # the drain's own null controls: past add, straight to the spool
                    for n in (6, 4):
                        spool_append(state, {"pr": n, "verdict": w["heads"][n]})
        return on_log

    six = {n: {f"f{n}.txt": f"{n}\n"} for n in range(1, 7)}

    def b4_shape(w):
        w["red"].update({w["heads"][2], w["heads"][3], w["heads"][6]})
        w["policy_refuse"] = {5}
        w["remerge"] = True
        w["on_log"] = readd(w, w["state"])
    w = go(six, base="main", batches=[[1, 2, 3], [4, 5, 6]], skip_bad=True, setup=b4_shape)
    adds = w.get("add_lines", [])
    said = lambda pfx: any(ln.startswith(pfx) for ln in w["lines"])  # noqa: E731
    check("P291 batch-4 replay: entries this train skipped and re-added at new verdict heads (#2, #3), and a "
          "merge skip by GitHub's branch policy re-added at its reviewed head (#5), are ADDED by `add` and "
          "by the drain alike, and land in the next batch",
          w.get("re_rc", [])[:3] == [0, 0, 0]
          and [any(ln.startswith(f"ADDED #{n} to the live train") for ln in adds) for n in (2, 3, 5)] == [True] * 3
          and said("ADDED #2 #3 #5: batch 3 of this train")
          and not any(said(f"ALREADY #{n}:") for n in (2, 3, 5))
          and sorted(w["merged"]) == [1, 2, 3, 4, 5] and said("BATCH t-b3 ")
          and said("#3 serial: bot-head") and w.get("recarries") == [3])
    check("P291 the merge skip carries its environment class: SKIP #5 merge: [BRANCH-POLICY], and "
          "skipped.json's row names the class and the verdict it was skipped at",
          said("SKIP #5 merge: [BRANCH-POLICY] not merged after")
          and any(r["pr"] == 5 and r.get("class") == "BRANCH-POLICY" and r.get("verdict") for r in w.get("skip_json_b2", [])))
    check("P189 null control: a ci-skipped entry re-added at the SAME verdict (#6), and an entry this train "
          "merged (#4), are ALREADY on both sides -- `add` spools nothing, the drain runs neither",
          [any(ln.startswith(f"ALREADY #{n}:") for ln in adds) for n in (6, 4)] == [True, True]
          and said("ALREADY #6:") and said("ALREADY #4:") and 6 not in w["merged"])
    check("null control: an entry still in the live batch (#5, #6 re-added as batch 2 starts) is ALREADY "
          "from the pending layer, rc 0, nothing spooled",
          w.get("live_rc") == [0, 0]
          and [any(ln.startswith(f"ALREADY #{n}:") for ln in w.get("live_lines", [])) for n in (5, 6)] == [True, True]
          and not any(ln.startswith("ADDED") for ln in w.get("live_lines", [])))
    # P189's HOLDER arm, through BOTH callers of the one rule: the live train's
    # record says #7 was skipped [HOLDER] (the train's own worktree holder) and
    # #8 skipped by its CI, each at verdict V7. `add` at V7: #7 ADDED, #8
    # ALREADY; the drain over both spooled: #7 joins batch 2, #8 ALREADY.
    with tempfile.TemporaryDirectory() as d:
        st, V7, hl = Path(d), "7" * 40, []
        tt = Train("o/r", st, None, "", (), 1, run=lambda *a, **k: (0, ""), log=hl.append)
        tt.admit_add = lambda item: None
        (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
        tt._seen = {"7": {"verdict": V7, "state": "skipped", "class": HOLDER},
                    "8": {"verdict": V7, "state": "skipped"}}
        queue_seen_write(st, tt._seen)
        add_rc = [train_add(tt, {"pr": n, "verdict": V7}, ["true"], launch=lambda *a: (0, "no")) for n in (7, 8)]
        add_said = list(hl)
        with queue_lock(st):
            spool_append(st, {"pr": 8, "verdict": V7})
        bs = [[{"pr": 1, "verdict": V7}]]
        tt._queue = {"batches": bs, "next": 1, "closed": False}
        more = tt.queue_take(bs, 1)
        drain_said = hl[len(add_said):]
    # ... and a pre-flight PARK at `recarry` (PreFlight's worktree holder) is
    # that HOLDER skip, recorded with its class; a `carry` PARK has none.
    class _PF:
        def __init__(self, *a, **k):
            pass

        def entry(self, item):
            return ("PARK", "recarry", "held by /other/wt") if item["pr"] == 7 else ("PARK", "carry", "CARRY: no")
    with tempfile.TemporaryDirectory() as d:
        pl: list[str] = []
        tp = Train("o/r", Path(d), None, "", (), 1, run=lambda *a, **k: (0, ""), log=pl.append, pre_flight=True)
        (Path(d) / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
        tp._queue = {"batches": [], "next": 0, "closed": False}
        tp._seen = {"7": {"verdict": V7, "state": "pending"}, "8": {"verdict": V7, "state": "pending"}}
        real_pf, sys.modules["queue_pre_flight"] = sys.modules.get("queue_pre_flight"), type(sys)("queue_pre_flight")
        sys.modules["queue_pre_flight"].PreFlight = _PF
        try:
            kept = tp.preflight([{"pr": 7, "verdict": V7}, {"pr": 8, "verdict": V7}])
        finally:
            if real_pf is None:
                sys.modules.pop("queue_pre_flight", None)
            else:
                sys.modules["queue_pre_flight"] = real_pf
        rec = queue_seen_read(Path(d))
    check("P189 HOLDER arm, pre-flight: a PARK at `recarry` (the worktree holder) is recorded skipped [HOLDER] "
          "with its verdict, so a same-verdict re-add is admitted; a `carry` PARK is skipped [PRE-FLIGHT]",
          kept == [] and rec["7"] == {"verdict": V7, "state": "skipped", "class": HOLDER}
          and rec["8"] == {"verdict": V7, "state": "skipped", "class": PREFLIGHT_PARK}
          and already_held(7, V7, rec, set()) is None and already_held(8, V7, rec, set()) is None)
    check("P189 HOLDER arm: an entry skipped [HOLDER] and re-added at the SAME verdict is ADDED by `add` and "
          "by the drain (batch 2), and a ci-skipped one at the same verdict is ALREADY on both sides",
          add_rc == [0, 0] and add_said[0].startswith("ADDED #7") and add_said[1].startswith("ALREADY #8:")
          and more and [int(e["pr"]) for e in bs[-1]] == [7] and "ADDED #7: batch 2 of this train" in drain_said
          and any(ln.startswith("ALREADY #8:") for ln in drain_said))

    # Carries 3/18: a pre-flight park at the SAME verdict rejoins once its cause is
    # cured (the add re-runs the pre-flight) and is refused, spooling nothing, while it holds.
    def pf_add(pr, cls, status, step="findings", why="1 unrouted", at=V7, drain=False):
        """`add` of <pr> at verdict <at> against a live train whose record says it
        was skipped [<cls>] at V7; the re-run pre-flight answers <status> at
        <step>. <drain>: the live train then drains its spool (queue_take)."""
        with tempfile.TemporaryDirectory() as d:
            st, pl2, pf_calls = Path(d), [], []
            tq = Train("o/r", st, None, "", (), 1, run=lambda *a, **k: (0, ""), log=pl2.append)
            tq.admit_add = lambda item: None
            tq.preflight_entry = lambda item: (pf_calls.append(item["pr"]),
                                               (status, step, why) if status != "PASS" else ("PASS", "", ""))[1]
            (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
            tq._seen = {str(pr): {"verdict": V7, "state": "skipped", **({"class": cls} if cls else {})}}
            queue_seen_write(st, tq._seen)
            rc = train_add(tq, {"pr": pr, "verdict": at}, ["true"], launch=lambda *a: (0, "no"))
            spool = spool_read(st)[0]
            if not drain:
                return rc, pl2, spool
            bs = [[{"pr": 1, "verdict": V7}]]
            tq._queue = {"batches": bs, "next": 1, "closed": False}
            return rc, pl2, spool, tq.queue_take(bs, 1), bs, pf_calls
    rc_ok, say_ok, sp_ok = pf_add(7, PREFLIGHT_PARK, "PASS")
    rc_bad, say_bad, sp_bad = pf_add(7, PREFLIGHT_PARK, "PARK")
    rc_ci, say_ci, sp_ci = pf_add(8, None, "PASS")
    check("carries 3/18: a cured pre-flight park rejoins at the same verdict (ADDED, spooled); the uncured one is "
          "ADD REFUSED rc 1 with no spool line; a ci skip at the same verdict stays ALREADY (null)",
          rc_ok == 0 and say_ok[0].startswith("ADDED #7") and [e["pr"] for e in sp_ok] == [7]
          and rc_bad == 1 and say_bad[0].startswith("ADD REFUSED #7 findings: 1 unrouted") and sp_bad == []
          and rc_ci == 0 and say_ci[0].startswith("ALREADY #8:") and sp_ci == [])
    # Carry 19's other arms: a `policy` park, the drain, and a park at a new verdict.
    rc_pol, say_pol, sp_pol = pf_add(9, PREFLIGHT_PARK, "PASS", step="policy")
    rc_polx, say_polx, sp_polx = pf_add(9, PREFLIGHT_PARK, "PARK", step="policy", why="owner approval missing")
    check("carry 19: a cured `policy` park rejoins at the same verdict (ADDED, spooled); uncured it is "
          "ADD REFUSED rc 1 naming the step and why, with no spool line (control)",
          rc_pol == 0 and say_pol[0].startswith("ADDED #9") and [e["pr"] for e in sp_pol] == [9]
          and rc_polx == 1 and say_polx[0].startswith("ADD REFUSED #9 policy: owner approval missing")
          and sp_polx == [])
    drained_to = {}
    for step in ("policy", "findings"):
        rc_d, say_d, _sp, more_d, bs_d, _c = pf_add(9, PREFLIGHT_PARK, "PASS", step=step, drain=True)
        drained_to[step] = (rc_d, more_d, [int(e["pr"]) for e in bs_d[-1]],
                            "ADDED #9: batch 2 of this train" in say_d, any(x.startswith("ALREADY #9") for x in say_d))
    check("carry 19: a cured `policy` park and a cured `findings` park, once added, reach the next batch through "
          "the drain (queue_take: batch 2, never ALREADY), the add and the drain on the one predicate",
          drained_to == {k: (0, True, [9], True, False) for k in ("policy", "findings")})
    V9 = "9" * 40
    rc_new, say_new, sp_new, more_new, bs_new, calls_new = pf_add(9, PREFLIGHT_PARK, "PARK", at=V9, drain=True)
    check("carry 19 null: a park re-added at a NEW verdict behaves as today -- admitted with no pre-flight re-read "
          "at the add, spooled at the new verdict, drained into the next batch",
          rc_new == 0 and say_new[0].startswith("ADDED #9") and calls_new == []
          and [(e["pr"], e["verdict"]) for e in sp_new] == [(9, V9)] and more_new
          and [int(e["pr"]) for e in bs_new[-1]] == [9])

    def live_add(w, n):  # the REAL train_add against the live train's state dir, admit_add passed
        al: list[str] = []
        ta = Train("o/r", w["state"], None, "", (), 1, run=stub(w), log=al.append)
        ta.admit_add = lambda item: None
        return train_add(ta, {"pr": n, "verdict": w["heads"][n]}, ["true"], launch=lambda *a: (0, "no")), al

    # A DRAINED entry's record: #2 is added while batch 1 runs, so it enters by
    # the drain alone (queue_take writes its record), never by the first
    # batches. Re-added while its batch runs, and again after it merges, it is
    # ALREADY from `add` and from the drain.
    def drained(w):
        def on_log(ln):
            if ln.startswith("BATCH t pid="):
                w["first"] = live_add(w, 2)
            elif ln.startswith("BATCH t-b2 "):
                w["running"] = live_add(w, 2)
            elif ln.startswith("#2 MERGED"):
                w["at_merge"] = True
            elif w.get("at_merge") and "after" not in w:  # the next line: the merge is recorded
                w["after"] = live_add(w, 2)
                with queue_lock(w["state"]):  # the drain's side: past add, straight to the spool
                    spool_append(w["state"], {"pr": 2, "verdict": w["heads"][2]})
        w["on_log"] = on_log
    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, batches=[[1]], setup=drained)
    check("a drained entry (#2, added while batch 1 ran) re-added while its batch runs and after it merges is "
          "ALREADY from `add` both times and from the drain; it merges once",
          w["first"][0] == 0 and w["first"][1][0].startswith("ADDED #2")
          and w.get("running", (1, [""]))[1][0].startswith("ALREADY #2: still to run in this train")
          and w.get("after", (1, [""]))[1][0].startswith("ALREADY #2: merged by this train")
          and "ALREADY #2: merged by this train; not queued twice" in w["lines"]
          and sorted(w["merged"]) == [1, 2] and w["rc"] == 0)
    # An old-code train (started before QUEUE_SEEN existed) wrote QUEUE_PENDING
    # only: an `add` against it reads those as pending, as before.
    with tempfile.TemporaryDirectory() as d:
        st, ol = Path(d), []
        to = Train("o/r", st, None, "", (), 1, run=lambda *a, **k: (0, ""), log=ol.append)
        to.admit_add = lambda item: None
        (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
        (st / QUEUE_PENDING).write_text("[9]\n")
        old_rc = [train_add(to, {"pr": n, "verdict": V7}, ["true"], launch=lambda *a: (0, "no")) for n in (9, 10)]
    check("an add against an old-code train (QUEUE_PENDING only, live pid) reads its pending as held: #9 ALREADY; "
          "null control: #10, not in it, is ADDED",
          old_rc == [0, 0] and ol[0].startswith("ALREADY #9: still to run in this train")
          and ol[1].startswith("ADDED #10"))
    # --overlap with an EARLIER batch's skip: #2 (a workflow, serial) is
    # skipped at its merge by the branch policy in batch 1 and re-added once
    # the approval lands; batch 2 recarries it up front, it merges, and the
    # train's report no longer counts it (cured).
    def overlap_readd(w):
        main_moved(w)
        w["remerge"] = True
        w["policy_refuse"] = {2}

        def on_log(ln):
            if ln.startswith("SKIP REPORT") and "readded" not in w:
                w["readded"] = True
                w["policy_refuse"].discard(2)
                with queue_lock(w["state"]):
                    spool_append(w["state"], {"pr": 2, "verdict": w["heads"][2]})
        w["on_log"] = on_log
    w = go({1: {".github/workflows/t.yml": "x\n"}, 2: {".github/workflows/u.yml": "y\n"}}, base="main",
           setup=overlap_readd, overlap=True, skip_bad=True)
    b2 = next((i for i, ln in enumerate(w["lines"]) if ln.startswith("BATCH t-b2 ")), len(w["lines"]))
    check("--overlap: an entry an EARLIER batch skipped, re-added, is recarried up front in its new batch "
          "(only this batch's skips filter the list) and merges",
          "OVERLAP: recarrying #2 up front, their pull_request runs fire together" in w["lines"][b2:]
          and sorted(w["merged"]) == [1, 2] and any(ln.startswith("SKIP #2 ") for ln in w["lines"][:b2]))
    check("skipped-then-merged is cured: CURED #2, skipped.json and SKIP REPORT drop it, rc 0; "
          "null control: batch 1's own report still counted it",
          "CURED #2: skipped earlier, merged by this train" in w["lines"] and w["skip_json"] == []
          and w["rc"] == 0 and "SKIP REPORT: 1 skipped of 2" in w["lines"][:b2]
          and "SKIP REPORT: 0 skipped of 3" in w["lines"])
    # A rehearsal's serial entry (#2, past the ratchet with #1) is neither
    # merged nor skipped: `ran`. QUEUE_PENDING (review_packet.train_boarded's
    # read) lists pending only, so it is not boarded once its batch ended.
    def ran_probe(w):
        def on_log(ln):
            if ln.startswith("BATCH t-b2 "):
                import importlib.util
                spec = importlib.util.spec_from_file_location("_rp_probe", ROOT / "tools/audit/seat/review_packet.py")
                rp = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(rp)
                was = os.environ.get("HPO_BUS_TRAIN_STATE")
                os.environ["HPO_BUS_TRAIN_STATE"] = str(w["state"])
                try:
                    w["boarded"] = rp.train_boarded()
                finally:
                    if was is None:
                        os.environ.pop("HPO_BUS_TRAIN_STATE", None)
                    else:
                        os.environ["HPO_BUS_TRAIN_STATE"] = was
                w["pending_view"] = json.loads((w["state"] / QUEUE_PENDING).read_text())
                w["seen_view"] = json.loads((w["state"] / QUEUE_SEEN).read_text())
                w["ran_add"] = live_add(w, 2)
        w["on_log"] = on_log
    w = go({1: unit, 2: {"units/b": "b\n"}, 3: {"c.txt": "C\n"}}, batches=[[1, 2], [3]], setup=ran_probe)
    sv = w.get("seen_view", {})
    check("a rehearsal's serial entry not run is recorded `ran`: QUEUE_PENDING lists pending only ([3], not "
          "merged #1 or ran #2), train_boarded reports it not boarded, and a re-add is ALREADY; "
          "null control: #3, still to run, is boarded",
          any("rehearsal: serial #2 not run" in ln for ln in w["lines"])
          and sv.get("2", {}).get("state") == "ran" and sv.get("1", {}).get("state") == "merged"
          and w.get("pending_view") == [3] and w.get("boarded") == {3}
          and w.get("ran_add", (1, [""]))[1][0].startswith("ALREADY #2: run by this train"))
    flat = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}})
    nested = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}}, batches=[[1, 2]])
    shas = lambda xs: [re.sub(r"\b[0-9a-f]{8,40}\b", "<sha>", x) for x in xs]  # noqa: E731
    strip = lambda w: shas(ln.replace(w["d"], "<d>") for ln in w["lines"])  # noqa: E731
    check("live queue NULL CONTROL: a one-batch queue, flat or nested, with nothing added runs the train "
          "as before -- the same lines and the same calls (shas aside: each world commits afresh), "
          "and no queue line among them",
          strip(flat) == strip(nested) and shas(flat["calls_flat"]) == shas(nested["calls_flat"])
          and flat["rc"] == nested["rc"] == 0 and sorted(flat["merged"]) == [1, 2]
          and not any(ln.startswith(("BATCH DONE", "ADDED", "ALREADY", "NOT RUN", "ADD ")) for ln in flat["lines"]))
    other = subprocess.Popen(["sleep", "30"])
    try:
        w = go({1: {"a.txt": "A\n"}},
               setup=lambda w: (w["state"].mkdir(parents=True, exist_ok=True),
                                (w["state"] / QUEUE_OPEN).write_text(f"{other.pid}\n")))
    finally:
        other.kill()
        other.wait()
    check("one train per state dir: a queue another live train holds refuses this one before anything "
          "is read or merged", w["rc"] == 1 and not w["merged"] and not w.get("calls")
          and w["lines"] == [f"TRAIN STOPPED queue: a live train (pid {other.pid}) holds "
                             f"{w['state'] / QUEUE_OPEN}; one train per state dir"])
    for name, raw in (("a mix of entries and batches", [[{"pr": 1}], {"pr": 2}]),
                      ("an empty batch", [[{"pr": 1}], []]),
                      ("a pull request in two batches", [[{"pr": 1}], [{"pr": 1}]])):
        try:
            queue_batches(raw)
            got = ""
        except ValueError as e:
            got = str(e)
        check(f"queue_batches refuses {name}, naming the rule", got.startswith("queue: "))


def _add_self_test(check) -> None:
    """`add` (R10-TRAIN-UPGRADE): the admission seam's rules, and the live queue's
    lock, idempotence, start and race, against a stubbed GitHub and a stub
    launch whose "train" is a sleeping process."""
    import threading
    g = _mandate_gate()
    owner = {"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE}
    H, V, B, T = "1" * 40, "2" * 40, "e" * 40, "7" * 40
    sys.modules.setdefault("merge_train", sys.modules[__name__])
    import proof_watch
    login, vid = (lambda a: (sorted(a[0])[0], a[1]))(proof_watch.verdict_allowlist(ROOT / "tools/pr/app_approve.sh"))

    def stub(w: dict):
        def run(argv, cwd=ROOT, stdin=None):
            a = " ".join(argv)
            got = carry_fixture(w, argv) or budget_fixture(w.get("budgets"), argv, B)
            if got is not None:
                return got
            if argv[:2] == ["git", "merge-tree"]:  # an approval at a commit not `carried` carries nothing
                return 1, ""
            if "isDraft" in argv:
                return 0, "true" if w.get("is_draft") else "false"
            if argv[:2] == ["git", "ls-remote"]:  # verdict/<pr>'s confirmed tip
                return w.get("ls", (0, f"{T}\t{argv[-1]}\n"))
            if argv[:2] == ["gh", "api"] and "/comments" in a and "comments" in w:
                return w["comments"]
            if argv[:2] == ["gh", "api"] and "/comments" in a:  # its posting: merge at the added verdict
                first = w.get("first", f"Fix review: merge {w.get('verdict', H)}")
                return 0, _jl([{"id": 42, "created_at": "2026-10-25T00:00:00Z",
                                        "user": {"login": login, "id": vid},
                                        "body": f"{first}\n\nbus: verdict/{w.get('pr', 7)} at {T}, confirmed\n"}])
            if argv[:3] == ["gh", "pr", "view"]:
                return w.get("view", (0, json.dumps({"state": "OPEN", "baseRefName": "main", "headRefOid": H, "mergeStateStatus": "CLEAN"})))
            if "check-runs" in a:
                if "c" * 40 in a:
                    return w.get("main_runs", (0, ""))
                return w.get("check_runs", (0, json.dumps({"name": "fast", "status": "completed", "conclusion": "success"}) + "\n"
                                             + json.dumps({"name": "pr-contract", "status": "completed", "conclusion": "success"})))
            if a.endswith("commits/main --jq .sha"):
                return 0, "c" * 40 + "\n"
            if "/rulesets" in a:
                return w.get("ruleset", gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n"))
            if "--carry" in argv:
                return 0, w.get("carry", "CARRY: yes")
            if argv[:2] == ["git", "merge-base"]:
                return 0, B
            if argv[:2] == ["git", "diff"]:
                return 0, "\n".join(w.get("files", ["a.py", f"{ROW_DIR}/{w.get('pr', 7)}.md"]))
            if "--corpus-filter" in a:
                return 0, "\n".join(f for f in (stdin or "").split() if f == "CLAUDE.md")
            if argv[:2] == ["gh", "api"] and "/reviews" in a:
                return 0, _jl(w.get("reviews", []))
            if argv[:2] == ["gh", "api"] and "/pulls/" in a:  # the body raise_hold justifies
                return 0, ""
            if argv[:3] == ["gh", "pr", "view"]:
                return 0, ""
            return 0, ""
        return run

    def admit(mandate=None, comment="42", **w) -> "str | None":
        run = stub(w)
        return Train("o/r", Path("."), mandate, "", (), 1, run=run, git_read=lambda *a: run(["git", *a])).admit_add(
            {"pr": w.get("pr", 7), "verdict": w.get("verdict", H), "verdict_comment": comment})

    check("admit_add: a green, rowed, carried head is admitted (null control)", admit() is None)
    check("admit_add: refuses not-ready (red-introduced) and admits pending checks (ciproxy-only PASS shape)",
          (admit(check_runs=(0, json.dumps({"name": "fast", "status": "completed", "conclusion": "failure"}) + "\n"
                                + json.dumps({"name": "pr-contract", "status": "completed", "conclusion": "success"})),
                 main_runs=(0, json.dumps({"name": "fast", "status": "completed", "conclusion": "success"}))) or "")
          .startswith("readiness: red-introduced")
          and admit(check_runs=(0, json.dumps({"name": "fast", "status": "in_progress"}) + "\n"
                                + json.dumps({"name": "pr-contract", "status": "completed", "conclusion": "success"}))) is None)
    check("admit_add: a verdict that carries to the head is admitted; one that does not is refused as `carry`",
          admit(verdict=V) is None and (admit(verdict=V, carry="app_approve: REFUSE: own diff") or "")
          .startswith("carry: the verdict 222222222222 does not carry to head 111111111111: app_approve: REFUSE"))
    for rule, w, want in (
            ("shape", {"verdict": "abc"}, "shape: verdict 'abc'"),
            ("shape", {"pr": "x"}, "shape: pr 'x'"),
            ("open", {"view": (0, json.dumps({"state": "MERGED", "baseRefName": "main", "headRefOid": H}))},
             "open: #7 is MERGED"),
            ("open", {"view": (1, "HTTP 502")}, "open: #7 could not be read"),
            ("base", {"view": (0, json.dumps({"state": "OPEN", "baseRefName": "dev", "headRefOid": H}))},
             "base: #7 targets dev"),
            ("verdict", {"ls": (0, "")}, "verdict: no confirmed verdict on the bus (verdict/7)"),
            ("verdict", {"ls": (128, "fatal: unreachable")}, "verdict: the verdict bus could not be read"),
            ("verdict", {"comments": (1, "gh: Not Found (HTTP 404)")},
             "verdict: its comments could not be read: gh: Not Found (HTTP 404)"),
            ("verdict", {"first": f"Fix review: blocked {H} tests: red"}, "verdict: the newest verdict is blocked"),
            ("verdict", {"first": f"Fix review: merge {V}"},
             "verdict: the newest posted merge verdict names 222222222222, not the added 111111111111"),
            ("verdict", {"comment": "41"}, "verdict: comment 41 is not the newest posted verdict, comment 42"),
            ("row", {"files": ["a.py"]}, f"row: #7 has no {ROW_DIR}/7.md"),
            ("budget-raise", {"budgets": RAISE_FIXTURE, "files": ["tests/structure_budgets.json", f"{ROW_DIR}/7.md"]},
             "budget-raise: 1 budget raise(s)"),
            ("policy", {"files": ["CLAUDE.md", f"{ROW_DIR}/7.md"]}, "policy: CLAUDE.md changed, with no owner approval")):
        got = admit(**w) or ""
        check(f"admit_add refuses by its `{rule}` rule, naming it: {want[:60]}", got.startswith(want))
    filled = {"pr": 7, "verdict": H}
    ok = Train("o/r", Path("."), None, "", (), 1, run=stub({})).admit_add(filled) is None
    check("admit_add: an add naming no comment is admitted with the newest posted verdict's id (the event add's)",
          ok and filled.get("verdict_comment") == "42")
    check("admit_add: a budget file that only gains rows raises nothing and is admitted (the batch routes it serial)",
          admit(budgets=NEW_ROWS_FIXTURE, files=["tests/ci_budgets.json", f"{ROW_DIR}/7.md"]) is None)
    check("admit_add: a policy head is admitted with the owner's approval at its head, or a --mandate id "
          "policy_approve can post under",
          admit(files=["CLAUDE.md", f"{ROW_DIR}/7.md"],
                reviews=[{"user": owner, "state": "APPROVED", "commit_id": H, "body": "ok"}]) is None
          and admit(mandate=str(MID), files=["CLAUDE.md", f"{ROW_DIR}/7.md"]) is None)
    moved = dict(files=["CLAUDE.md", f"{ROW_DIR}/7.md"],
                 reviews=[{"user": owner, "state": "APPROVED", "commit_id": V, "body": "ok"}])
    check("admit_add: a policy head whose owner approval carries from another commit is admitted; "
          "one that does not is refused as `policy`",
          admit(carried=V, **moved) is None and (admit(**moved) or "").startswith("policy: CLAUDE.md changed"))

    tmp = tempfile.TemporaryDirectory()
    sleepers: list = []

    def launcher(delay: float = 0.0, fail: bool = False):
        got: list = []

        def launch(argv, state):
            got.append(argv)
            time.sleep(delay)
            if fail:
                return 0, "rc 2: train.sh: REFUSE: no seat venv"
            p = subprocess.Popen(["sleep", "60"])
            sleepers.append(p)
            (state / "train.pid").write_text(f"{p.pid}\n")
            return p.pid, ""
        return launch, got

    def add(state, pr, launch, verdict=H, **w):
        lines: list = []
        t = Train("o/r", state, None, "", (), 1, run=stub({"pr": pr, "verdict": verdict, **w}), log=lines.append)
        rc = train_add(t, {"pr": pr, "verdict": verdict, "verdict_comment": "42"},
                       ["bash", "train.sh", "--repo", "o/r"], launch=launch, settle=0.3)
        return rc, lines

    try:
        st = Path(tempfile.mkdtemp(dir=tmp.name))
        launch, got = launcher()
        rc, lines = add(st, 7, launch)
        qf = got[0][got[0].index("--queue") + 1] if got else ""
        check("add, no train live: ONE train.sh starts over the entry, its pid in queue.open (STARTED)",
              rc == 0 and len(got) == 1 and json.loads(Path(qf).read_text())[0]["pr"] == 7
              and read_pid(st / QUEUE_OPEN) == read_pid(st / "train.pid") and lines[-1].startswith("STARTED train.sh pid"))
        rc, lines = add(st, 8, launch)
        check("add, a train live: the entry is spooled for its NEXT batch, nothing started (ADDED)",
              rc == 0 and len(got) == 1 and [e["pr"] for e in spool_read(st)[0]] == [8]
              and lines[-1].startswith("ADDED #8 to the live train"))
        rc9, _ = add(st, 31, launch, is_draft=True)
        rc10, _ = add(st, 32, launch)
        sp = {e["pr"]: e for e in spool_read(st)[0]}
        check("add records draft:true for a draft head at admission, and nothing for a non-draft",
              sp[31].get("draft") is True and "draft" not in sp[32])
        (st / QUEUE_SPOOL).unlink(missing_ok=True)
        spool_append(st, {"pr": 8, "verdict": H, "verdict_comment": "42"})
        rc8, l8 = add(st, 8, launch)
        rc7, l7 = add(st, 7, launch)
        check("add is idempotent: a pull request spooled, or in the live train's batches, is ALREADY -- rc 0, "
              "nothing spooled twice, nothing started",
              (rc8, rc7) == (0, 0) and l8[-1].startswith("ALREADY #8") and l7[-1].startswith("ALREADY #7")
              and len(spool_read(st)[0]) == 1 and len(got) == 1)
        rc, lines = add(st, 9, launch, verdict=V, carry="app_approve: REFUSE: own diff")
        check("add refused: the admission's rule is printed (ADD REFUSED #9 carry: ...), rc 1, nothing spooled",
              rc == 1 and lines[-1].startswith("ADD REFUSED #9 carry: the verdict") and len(spool_read(st)[0]) == 1)

        # P96(b): a CARRIED single -- its verdict an ancestor of its head, the gap
        # main's own automatic merge -- joins the live train for its NEXT batch,
        # the carry read by the real app_approve.sh --carry while the add holds
        # the queue lock. Null control: a head carrying a commit of the branch's
        # own past the verdict is refused by the `carry` rule.
        from throwaway_git import throwaway_git_init
        gd = Path(tempfile.mkdtemp(dir=tmp.name))
        genv = throwaway_git_init(gd, "-q", "-b", "main")

        def git(*a):
            return subprocess.run(["git", *a], cwd=gd, env=genv, capture_output=True, text=True,
                                  check=True).stdout.strip()
        # app_approve.sh --carry lists origin's branch heads (decision 0017): the
        # fixture is its own origin, so a head on a branch here is a head of ours.
        git("remote", "add", "origin", ".")
        (gd / "m.txt").write_text("0\n")
        git("add", "-A"); git("commit", "-qm", "base"); git("checkout", "-qb", "pr")
        (gd / "a.py").write_text("x\n")
        git("add", "-A"); git("commit", "-qm", "fix: the reviewed change")
        cv = git("rev-parse", "HEAD")
        git("checkout", "-q", "main"); (gd / "m.txt").write_text("1\n"); git("commit", "-qam", "main moves")
        git("update-ref", "refs/remotes/origin/main", "main")
        git("checkout", "-q", "pr"); git("merge", "-q", "--no-edit", "main")
        ch = git("rev-parse", "HEAD")
        (gd / "a.py").write_text("y\n"); git("commit", "-qam", "fix: an unreviewed delta")
        cn = git("rev-parse", "HEAD")
        git("branch", "carried", ch)
        cf = git("commit-tree", "-p", ch, "-m", "ci: re-record closures", ch + "^{tree}")
        held: list = []

        def carried(pr, head):
            base = stub({"pr": pr, "verdict": cv,
                         "view": (0, json.dumps({"state": "OPEN", "baseRefName": "main", "headRefOid": head}))})

            def run(argv, cwd=ROOT, stdin=None):
                if "--carry" not in argv:
                    return base(argv, cwd, stdin)
                with open(st / QUEUE_LOCK, "a") as fh:
                    try:
                        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
                        held.append(False)
                    except BlockingIOError:
                        held.append(True)
                p = subprocess.run(["bash", str(ROOT / tool("app_approve")), *argv[2:]], cwd=gd, env=genv,
                                   capture_output=True, text=True)
                return p.returncode, p.stdout + p.stderr
            lines: list = []
            t = Train("o/r", st, None, "", (), 1, run=run, log=lines.append)
            return train_add(t, {"pr": pr, "verdict": cv, "verdict_comment": "42"},
                             ["bash", "train.sh", "--repo", "o/r"], launch=launch, settle=0.3), lines

        rc, lines = carried(10, ch)
        check("add, a train live: a CARRIED single (verdict an ancestor of its head, main's merge the gap) passes "
              "app_approve.sh --carry under the queue lock and is spooled for the NEXT batch (ADDED)",
              rc == 0 and held == [True] and lines[-1].startswith("ADDED #10 to the live train") and len(got) == 1
              and [(e["pr"], e["verdict"]) for e in spool_read(st)[0]][-1:] == [(10, cv)])
        rc, lines = carried(11, cn)
        check("null control: a head carrying a non-main delta past its verdict is refused by the `carry` rule "
              "(app_approve.sh's own CARRY: no), nothing spooled",
              rc == 1 and lines[-1].startswith(f"ADD REFUSED #11 carry: the verdict {cv[:12]} does not carry to "
                                               f"head {cn[:12]}: CARRY: no")
              and f"own commits {cn[:9]} change its content" in lines[-1]
              and [e["pr"] for e in spool_read(st)[0]] == [8, 10])
        rc, lines = carried(12, cf)
        check("a head on no branch of origin (a fork's) carrying an empty ci: commit past its verdict is refused "
              "by the `carry` rule as not ours, nothing spooled",
              rc == 1 and lines[-1].startswith("ADD REFUSED #12 carry:")
              and f"{cf} is a commit after the" in lines[-1]  # the not-ours arm's words, cut by the train's line bound
              and [e["pr"] for e in spool_read(st)[0]] == [8, 10])

        st = Path(tempfile.mkdtemp(dir=tmp.name))
        with queue_lock(st):
            spool_append(st, {"pr": 5, "verdict": H})  # a stopped train's leftover
        launch, got = launcher(fail=True)
        rc, lines = add(st, 7, launch)
        check("add, the start refused: rc 2 naming it, and a stopped train's leftover stays spooled",
              rc == 2 and "start: train.sh did not start" in lines[-1]
              and [e["pr"] for e in spool_read(st)[0]] == [5] and not (st / QUEUE_OPEN).exists())
        launch, got = launcher()
        rc, lines = add(st, 7, launch)
        qf = got[0][got[0].index("--queue") + 1] if got else ""
        check("add, no train live with a leftover spooled: the new train's queue holds both, the spool is empty",
              rc == 0 and [e["pr"] for e in json.loads(Path(qf).read_text())] == [5, 7]
              and not spool_read(st)[0])

        st = Path(tempfile.mkdtemp(dir=tmp.name))
        closing = subprocess.Popen(["sleep", "60"])
        sleepers.append(closing)
        (st / "train.pid").write_text(f"{closing.pid}\n")
        launch, got = launcher()
        rc, lines = add(st, 7, launch)
        check("add beside a train.sh still holding train.pid with no queue open waits it out, then starts "
              "nothing beside it (one-train, rc 2)", rc == 2 and not got and "one-train:" in lines[-1])

        # THE RACE (the coordinator's control): two adds at once with no train live.
        st = Path(tempfile.mkdtemp(dir=tmp.name))
        launch, got = launcher(delay=0.3)
        gate = threading.Barrier(2)
        out: dict = {}

        def racer(pr):
            gate.wait()
            out[pr] = add(st, pr, launch)
        th = [threading.Thread(target=racer, args=(n,)) for n in (7, 8)]
        for x in th:
            x.start()
        for x in th:
            x.join()
        check("RACE: two concurrent adds with no train live start exactly ONE train (one launch, one "
              "train.pid) and spool exactly the other entry",
              len(got) == 1 and sorted(rc for rc, _ in out.values()) == [0, 0]
              and read_pid(st / "train.pid") == read_pid(st / QUEUE_OPEN)
              and len(spool_read(st)[0]) == 1
              and {spool_read(st)[0][0]["pr"], json.loads(Path(got[0][-1]).read_text())[0]["pr"]} == {7, 8})
    finally:
        for p in sleepers:
            p.kill()
            p.wait()
        tmp.cleanup()
    _spool_edit_self_test(check, stub, H)
    _post_approval_self_test(check)


def _skip_readmit_self_test(check) -> None:
    """R11-HOTFIX-TRAIN-SKIP-READMIT (train 2, 11-28: #3897 #3845 #3870 #3872 #3883
    stayed ALREADY until the train exited): a skip the train's own CI wait timed
    out, or a read at a head that moved (MAIN-MOVED, HEAD-MOVED), is the
    environment's at the same verdict once the live head classifies GREEN and the
    verdict carries to it (review_carry.py). And `add --only`."""
    import io
    V7, H8 = "7" * 40, "8" * 40

    def ra_add(cls, green=0, carry=0, head=H8, at=V7, drain=False):
        """`add` of #9 at <at> against a live train whose record says #9 was skipped
        [<cls>] at V7; the live head is <head>, `classify` there answers <green>
        (0 GREEN, 1 RED, 3 WAIT, 4 APPROVAL-OWED; a Stop instance: the read raises it), review_carry.py
        V7 -> head exits <carry>. An exception out of `add` is returned as its rc."""
        with tempfile.TemporaryDirectory() as d:
            st, rl, argvs = Path(d), [], []

            def rrun(argv, **k):
                argvs.append(list(argv))
                if argv[:3] == ["gh", "pr", "view"]:
                    return 0, head
                if any(str(x).endswith("review_carry.py") for x in argv):
                    return carry, "review_carry: " + ("CARRY" if carry == 0 else "FRESH-REVIEW")
                return 0, ""
            tr = Train("o/r", st, None, "", (), 1, run=rrun, log=rl.append)
            tr.admit_add = lambda item: None
            def lclass(h, pr):
                if isinstance(green, Stop):
                    raise green
                return green, f"{['GREEN', 'RED', '', 'WAIT', 'APPROVAL-OWED'][green]} {h} pending: none red: x"
            tr.live_classify = lclass
            (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
            tr._seen = {"9": {"verdict": V7, "state": "skipped", **({"class": cls} if cls else {})}}
            queue_seen_write(st, tr._seen)
            try:
                rc = train_add(tr, {"pr": 9, "verdict": at}, ["true"], launch=lambda *a: (0, "no"))
            except Exception as e:  # noqa: BLE001 -- a raise out of `add` is the defect the null reads
                rc = e
            spool = [e["pr"] for e in spool_read(st)[0]]
            more = None
            if drain:
                bs = [[{"pr": 1, "verdict": V7}]]
                tr._queue = {"batches": bs, "next": 1, "closed": False}
                more = (tr.queue_take(bs, 1), [int(e["pr"]) for e in bs[-1]])
            carried = [a for a in argvs if any(str(x).endswith("review_carry.py") for x in a)]
            at = next((i for i, a in enumerate(argvs) if a in carried), len(argvs))
            fetched = ["git", "fetch", "-q", "origin", "main", V7, head] in argvs[:at]
            return rc, rl, spool, more, carried + ([] if fetched or not carried else [["unfetched"]])
    readd = {c: ra_add(c, drain=True) for c in (CI_TIMEOUT, MAIN_MOVED, HEAD_MOVED)}
    check("skip readmit: a same-verdict re-add of an entry skipped [TIMEOUT], [MAIN-MOVED] or [HEAD-MOVED] is "
          "ADDED once its live head classifies GREEN and the verdict carries to it (review_carry.py <verdict> "
          "<live head>), and the drain takes it into batch 2",
          all(r[0] == 0 and r[1][0].startswith("ADDED #9") and r[2] == [9] and r[3] == (True, [9])
              and [a[-5:] for a in r[4]] == [[V7, H8, "--main", "origin/main", "--verdict-only"]]
              for r in readd.values()))
    nulls = {"red": ra_add(CI_TIMEOUT, green=1), "wait": ra_add(MAIN_MOVED, green=3),
             "owed": ra_add(HEAD_MOVED, green=4),
             "fresh": ra_add(HEAD_MOVED, carry=1), "nocarry": ra_add(CI_TIMEOUT, carry=2)}
    check("skip readmit null: the live head RED, WAIT or APPROVAL-OWED, or a verdict that does not carry "
          "(FRESH-REVIEW, cannot decide), is ADD REFUSED rc 1 `readmit:` naming the head, with no spool line; "
          "a head that is not GREEN never asks review_carry.py",
          all(r[0] == 1 and r[1][0].startswith("ADD REFUSED #9 readmit:") and H8[:12] in r[1][0] and r[2] == []
              for r in nulls.values())
          and all(nulls[k][4] == [] for k in ("red", "wait", "owed"))
          and "not GREEN: APPROVAL-OWED" in nulls["owed"][1][0]
          and "not GREEN" in nulls["red"][1][0] and "does not carry" in nulls["fresh"][1][0])
    rc_st, say_st, sp_st, _m, car_st = ra_add(CI_TIMEOUT, green=Stop("classify", "check-runs unreadable: 502"))
    check("skip readmit null: a `classify` read that fails closed (raises Stop) is ADD REFUSED rc 1 `readmit:` "
          "naming the head and the Stop's why, never an exception out of `add`; nothing spooled and "
          "review_carry.py never asked",
          rc_st == 1 and say_st and say_st[0].startswith("ADD REFUSED #9 readmit:") and H8[:12] in say_st[0]
          and "check-runs unreadable: 502" in say_st[0] and sp_st == [] and car_st == [])
    rc_red, say_red, sp_red, _m, car_red = ra_add(None)
    rc_v9, say_v9, sp_v9, _m, car_v9 = ra_add(CI_TIMEOUT, green=1, carry=1, at="9" * 40)
    rc_nh, say_nh, sp_nh, _m, car_nh = ra_add(MAIN_MOVED, head="")
    check("skip readmit null: an unreadable live head is ADD REFUSED `readmit:` (could not read), nothing spooled "
          "and review_carry.py never asked",
          rc_nh == 1 and say_nh[0].startswith("ADD REFUSED #9 readmit:") and "could not read" in say_nh[0]
          and sp_nh == [] and car_nh == [])
    with tempfile.TemporaryDirectory() as d:
        tl = Train("o/r", Path(d), None, "", (), 1, run=lambda *a, **k: (0, ""), log=lambda m: None)
        tl._check_runs = lambda sha: []
        tl.required = lambda pr_head=False: []
        tl.classify_at = lambda h, runs, req: ("green", [], [])
        tl.introduced = lambda sha, runs: (["a step the PR made red"], "")
        lc = tl.live_classify(H8, 9)
    check("skip readmit: `live_classify` is `classify`'s pull-request reading (on_main False): a step red the "
          "head introduced reads RED even where the required set reads green",
          lc[0] == 1 and lc[1].startswith("RED ") and "INTRODUCED a step the PR made red" in lc[1])
    check("skip readmit null: a skip for a real red (no class) at the same verdict stays ALREADY, nothing read; "
          "a TIMEOUT skip re-added at a NEW verdict is admitted as today, with no live re-read",
          rc_red == 0 and say_red[0].startswith("ALREADY #9:") and sp_red == [] and car_red == []
          and rc_v9 == 0 and say_v9[0].startswith("ADDED #9") and sp_v9 == [9] and car_v9 == [])
    check("skip classes: a head wait that never completes is HeadRed [TIMEOUT]; a real red, or a red beside "
          "TIMEOUT, carries no class",
          HeadRed("t", H8, ["TIMEOUT"]).cls == CI_TIMEOUT and HeadRed("t", H8, [GATE]).cls is None
          and HeadRed("t", H8, [GATE, "TIMEOUT"]).cls is None)
    with tempfile.TemporaryDirectory() as d:
        th = Train("o/r", Path(d), None, "", (), 1,
                   run=lambda argv, **k: (0, V7 if argv[:3] == ["gh", "pr", "view"] else ""), log=lambda m: None)
        try:
            th.land(9, H8, {"pr": 9}, [], lambda: None)
            moved = None
        except Stop as s:
            moved = s
    check("skip classes: `land` at a head the branch moved off stops [HEAD-MOVED]",
          moved is not None and moved.step == "approve" and moved.cls == HEAD_MOVED)

    def post_at(live, post):
        with tempfile.TemporaryDirectory() as d:
            reviews = []

            def prun(argv, **k):
                if argv[:3] == ["gh", "pr", "review"]:
                    reviews.append(Path(argv[argv.index("--body-file") + 1]).read_text())
                return 0, live if argv[:3] == ["gh", "pr", "view"] else ""
            tp = Train("o/r", Path(d), None, "", (), 1, run=prun, log=lambda m: None)
            tp.fork_head = lambda pr: None
            tp.pages = lambda url: (0, [{"state": "APPROVED", "commit_id": H8, "body": b} for b in reviews], None)
            try:
                post(tp)
                return None, len(reviews)
            except Stop as s:
                return s, len(reviews)
    posts = {"carried": lambda tp: tp._post_carry(9, H8, "carried body\n"),
             "mandate": lambda tp: tp._post_agent_approval(9, H8, {"pr": 9, "verdict": V7}, "code-owned",
                                                           ["a.py"], "mandate comment 1234567", "approve")}
    movedp = {k: post_at(V7, p) for k, p in posts.items()}
    stillp = {k: post_at(H8, p) for k, p in posts.items()}
    for k in posts:
        (s, n), (s0, n0) = movedp[k], stillp[k]
        check(f"skip classes: the {k}-approval post at a head the branch moved off stops [HEAD-MOVED] with "
              "nothing posted; null control: at the unmoved head it posts once and does not stop",
              s is not None and s.step == "approve" and s.cls == HEAD_MOVED and n == 0 and s0 is None and n0 == 1)

    # `add --only` (11-28: an add on an empty state dir started an 8-PR train when
    # one was meant): the started train is the entry alone, ready_batch unread.
    def only_add(only):
        with tempfile.TemporaryDirectory() as d:
            st, launched, reads = Path(d), [], []
            to = Train("o/r", st, None, "", (), 1, run=lambda *a, **k: (0, ""), log=lambda m: None)
            to.admit_add = lambda item: None
            to.ready_batch = lambda ready, have: (reads.append(1), [{"pr": 4, "verdict": V7}])[1]

            def launch(argv, state):
                launched.append([int(e["pr"]) for e in json.loads(Path(argv[-1]).read_text())])
                return 0, "stub"
            train_add(to, {"pr": 9, "verdict": V7}, ["true"], launch=launch, settle=0, only=only)
            return launched, reads
    check("add --only: a started train's queue is the entry alone and the ready set is never read; "
          "null control: without it the ready set joins the first batch (carry 14)",
          only_add(True) == ([[9]], []) and only_add(False) == ([[9, 4]], [1]))

    def only_cli(*flag):
        """`main(["add", "9", V7, ..., *flag])` on an empty state dir: the CLI's own
        parse reaches `train_add`, whose Train is stubbed off the network and whose
        launch is recorded; the started queue is returned."""
        with tempfile.TemporaryDirectory() as d:
            launched, real = [], globals()["train_add"]

            def rec_launch(argv, state):
                launched.append([int(e["pr"]) for e in json.loads(Path(argv[-1]).read_text())])
                return 0, "stub"

            def via(t, item, argv, launch=None, settle=None, **kw):
                t.run, t.log = (lambda *a, **k: (0, "")), (lambda m: None)
                t.admit_add, t.held_for_stamp = (lambda item: None), (lambda n: None)
                t.ready_batch = lambda ready, have: [{"pr": 4, "verdict": V7}]
                return real(t, item, argv, launch=rec_launch, settle=0, **kw)
            globals()["train_add"] = via
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    main(["add", "9", V7, "--state-dir", d, "--repo", "o/r", *flag, "--", "--x"])
            finally:
                globals()["train_add"] = real
            return launched
    check("add --only through the CLI: `main([\"add\", ..., \"--only\"])` starts a train over the entry alone; "
          "null control: the same CLI add without --only takes the ready set into the first batch",
          only_cli("--only") == [[9]] and only_cli() == [[9, 4]])


def _spool_edit_self_test(check, stub, H: str) -> None:
    """P112: `add --front` and `add --remove`, through the CLI and train_add,
    on a real spool file under the real QUEUE_LOCK."""
    import io
    import threading
    tmp = tempfile.TemporaryDirectory()
    try:
        def spool3(extra: str = "") -> Path:
            st = Path(tempfile.mkdtemp(dir=tmp.name))
            (st / QUEUE_SPOOL).write_text("".join(json.dumps({"pr": n, "verdict": str(n) * 40}, sort_keys=True)
                                                  + "\n" + (extra if n == 11 else "") for n in (11, 12, 13)))
            return st

        def cli(st: Path, *a: str) -> "tuple[int, list[str]]":
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                rc = main(["add", *a, "--state-dir", str(st), "--repo", "o/r"])
            return rc, out.getvalue().splitlines()

        def lines_of(st: Path) -> "list[str]":
            return (st / QUEUE_SPOOL).read_text().splitlines()
        st = spool3()
        before = lines_of(st)
        rc, out = cli(st, "--front", "13")
        check("P112 --front: on a spool of three the named PR goes first (its line marked `front`), the "
              "others keep their order and bytes, and the order read back is printed",
              rc == 0 and lines_of(st)[1:] == before[:2]
              and json.loads(lines_of(st)[0]) == {**json.loads(before[2]), "front": True}
              and out and out[-1] == "FRONT #13: spool read back: #13 #11 #12")
        live = Train("o/r", st, None, "", (), 1, run=stub({"pr": 14}), log=lambda m: None)
        (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
        rc = train_add(live, {"pr": 14, "verdict": H, "verdict_comment": "42"}, ["train.sh"])
        check("P112 null: a plain add appends last",
              rc == 0 and [e["pr"] for e in spool_read(st)[0]] == [13, 11, 12, 14])
        gd = Path(tempfile.mkdtemp(dir=st.parent))
        (gd / "roster.gen").write_text("2 1\n")
        st_g = spool3()
        (st_g / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
        spooled0 = lines_of(st_g)
        prev_state = os.environ.get("HPO_STATE_DIR")
        os.environ.update(HPO_STATE_DIR=str(gd), HPO_SEAT_GEN="roster=1")
        try:
            gsaid: list[str] = []
            live_g = Train("o/r", st_g, None, "", (), 1, run=stub({"pr": 17}), log=gsaid.append)
            rc = train_add(live_g, {"pr": 17, "verdict": H, "verdict_comment": "42"}, ["train.sh"])
            check("seat_gen: an add under a superseded HPO_SEAT_GEN is refused rc 1 and spools nothing",
                  rc == 1 and lines_of(st_g) == spooled0 and "SUPERSEDED roster gen=1 held=2" in gsaid[-1])
            os.environ["HPO_SEAT_GEN"] = "roster=2"
            rc = train_add(live_g, {"pr": 17, "verdict": H, "verdict_comment": "42"}, ["train.sh"])
            check("seat_gen null: an add under the current generation spools as before",
                  rc == 0 and len(lines_of(st_g)) == len(spooled0) + 1)
        finally:
            del os.environ["HPO_SEAT_GEN"]
            if prev_state is None:
                del os.environ["HPO_STATE_DIR"]
            else:
                os.environ["HPO_STATE_DIR"] = prev_state
        said: list[str] = []
        live = Train("o/r", st, None, "", (), 1, run=stub({"pr": 15}), log=said.append)
        rc = train_add(live, {"pr": 15, "verdict": H, "verdict_comment": "42"}, ["train.sh"], front=True)
        check("P112 --front on a new entry: admitted, spooled first, the order read back printed",
              rc == 0 and [e["pr"] for e in spool_read(st)[0]] == [15, 13, 11, 12, 14]
              and said[-1].endswith("spool read back: #15 #13 #11 #12 #14"))
        st = spool3()
        started: list = []

        def launch(argv, state):
            started.append(json.loads(Path(argv[argv.index("--queue") + 1]).read_text()))
            return os.getpid(), ""
        t = Train("o/r", st, None, "", (), 1, run=stub({"pr": 16}), log=lambda m: None)
        rc = train_add(t, {"pr": 16, "verdict": H, "verdict_comment": "42"}, ["train.sh"], launch=launch,
                       settle=0.1, front=True)
        check("P112 --front with no live train: the train it starts runs the entry FIRST, then what the "
              "stopped train left spooled, in order",
              rc == 0 and len(started) == 1 and [e["pr"] for e in started[0]] == [16, 11, 12, 13])
        st = spool3(extra="not json\n")
        before = lines_of(st)
        rc, out = cli(st, "--remove", "12")
        check("P112 --remove: drops only #12's line; every other line, an unreadable one included, "
              "byte-identical and in order; the order read back printed",
              rc == 0 and lines_of(st) == [before[0], before[1], before[3]]
              and out[-1] == "REMOVED #12: spool read back: #11 #13")
        raw = (st / QUEUE_SPOOL).read_bytes()
        rc, out = cli(st, "--remove", "99")
        check("P112 --remove null: an absent PR exits nonzero and the spool is byte-identical",
              rc == 1 and (st / QUEUE_SPOOL).read_bytes() == raw and out[-1].startswith("REMOVE REFUSED #99"))
        rc, out = cli(st, "--front", "--remove", "11")
        rc2, out2 = cli(st, "11")
        check("P112: --front with --remove, or a plain add with no verdict, is refused (rc 2), nothing written",
              rc == 2 and rc2 == 2 and (st / QUEUE_SPOOL).read_bytes() == raw)

        # P312 x P112: the drain honours what `add --front` / `add --priority` wrote. Every
        # step runs the CLI into train_add and the real spool, then drain_order reads it back.
        gl = globals()
        real_add = gl["train_add"]

        def drained(st: Path) -> "list[int]":
            def run(argv, cwd=ROOT, stdin=None):
                return 0, ("cp" if argv[3] == "13" or argv[3] == "23" else "plain") + "\n"
            dt = Train("o/r", st, None, "", (), 1, run=run, log=lambda m: None,
                       critical=lambda it: it["branch"] == "cp")
            return [e["pr"] for e in dt.drain_order(spool_read(st)[0])]

        def via_cli(st: Path, pr: int, *a: str) -> "tuple[int, list[str]]":
            (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
            gl["train_add"] = lambda t, item, argv, **kw: real_add(
                Train("o/r", st, None, "", (), 1, run=stub({"pr": pr}), log=print), item, argv, **kw)
            try:
                return cli(st, str(pr), H, "--verdict-comment", "42", *a)
            finally:
                gl["train_add"] = real_add
        st = spool3()
        check("P312 null: no --front, nothing critical but #13 -> arrival order after the critical #13",
              drained(st) == [13, 11, 12])
        cli(st, "--front", "12")
        check("P112 x P312: `--front 12` on a spool holding critical #13 -> the drain runs #12 first, "
              "as the read-back said, then #13, then #11",
              [e["pr"] for e in spool_read(st)[0]] == [12, 11, 13] and drained(st) == [12, 13, 11])
        st = spool3()
        via_cli(st, 23)
        rc1, _ = via_cli(st, 21, "--priority")
        rc2, out2 = via_cli(st, 22, "--front")
        entries = {e["pr"]: e for e in spool_read(st)[0]}
        check("add --priority / --front through the CLI, train_add and the spool: #21 is stored with "
              "priority and #22 with front (neither stored on a plain add), #22 lands first with the order "
              "read back, and the drain runs #22 and #21 (spool order), the critical #13 and #23, then arrival",
              rc1 == 0 and rc2 == 0 and entries[21].get("priority") is True and "front" not in entries[21]
              and entries[22].get("front") is True and "priority" not in entries[22]
              and not {"priority", "front"} & set(entries[23]) and not {"priority", "front"} & set(entries[11])
              and out2[-1].endswith("spool read back: #22 #11 #12 #13 #23 #21")
              and drained(st) == [22, 21, 13, 23, 11, 12])

        # P312 on train_add's START path: no live train, a stopped train left
        # [#13 critical, #11] spooled (#11 carrying `spooled`'s keys), and the add
        # starts the next train. Its first batch is drain_order's, as a live spool's is.
        def started(spooled: "list[dict]", item: dict, front: bool = False) -> "list[int]":
            st = Path(tempfile.mkdtemp(dir=tmp.name))
            spool_rewrite(st, [json.dumps(e) for e in spooled])
            def run(argv, cwd=ROOT, stdin=None):
                return 0, ("cp" if argv[3] == "13" else "plain") + "\n"
            t = Train("o/r", st, None, "", (), 1, run=run, log=lambda m: None,
                      critical=lambda it: it["branch"] == "cp")
            t.admit_add = lambda it: None
            got: list = []
            def launch(argv, state):
                got.append(json.loads(Path(argv[argv.index("--queue") + 1]).read_text()))
                return 4242, ""
            rc = train_add(t, item, ["train.sh"], launch=launch, settle=0, front=front)
            return [e["pr"] for e in got[0]] if rc == 0 and got else []
        left = [{"pr": 13, "verdict": "3" * 40}, {"pr": 11, "verdict": "1" * 40}]
        new = {"pr": 14, "verdict": "4" * 40}
        check("P312 start path: a stopped train's spool [#13 critical, #11] plus `add #14 --priority` "
              "starts the train with the HOTFIX first, then the critical #13, then #11",
              started(left, {**new, "priority": True}) == [14, 13, 11])
        check("P312 start path null: a plain add over the same spool starts in drain_order, "
              "the critical #13 first, the new #14 last by arrival",
              started(left, new) == [13, 11, 14])
        check("P112 start path: `add #14 --front` over a spool whose #11 is a HOTFIX keeps first place, "
              "then the HOTFIX #11 (the same tier), then the critical #13",
              started([left[0], {**left[1], "priority": True}], new, front=True) == [14, 11, 13])

        # The lock: a concurrent add arrives between the edit's read and its
        # rewrite. Under QUEUE_LOCK it waits and its line survives; the same
        # edit run WITHOUT the lock (the mutant) loses it.
        g = globals()
        real = g["spool_rewrite"]
        for op in ("front", "remove"):
            for locked in (True, False):
                st = spool3()
                th: list = []

                def racing(state, lines, st=st):
                    def add():
                        with queue_lock(st):
                            spool_append(st, {"pr": 77, "verdict": "7" * 40})
                    th.append(threading.Thread(target=add))
                    th[0].start()
                    th[0].join(0.3)
                    real(state, lines)
                g["spool_rewrite"] = racing
                try:
                    t = Train("o/r", st, None, "", (), 1, run=lambda *a, **k: (0, ""), log=lambda m: None)
                    rc = spool_edit(t, 12, op) if locked else spool_edit_locked(t, 12, op)
                finally:
                    g["spool_rewrite"] = real
                th[0].join()
                prs = [e["pr"] for e in spool_read(st)[0]]
                if locked:
                    check(f"P112 --{op} under the lock: a concurrent add waits and its line survives",
                          rc == 0 and prs == ([12, 11, 13, 77] if op == "front" else [11, 13, 77]))
                else:
                    check(f"P112 --{op} null (no lock, the mutant): the concurrent add's line is lost",
                          rc == 0 and 77 not in prs)
    finally:
        tmp.cleanup()


def _post_approval_self_test(check) -> None:
    """`add --wait-post-approval`: a fake gh, a fake clock; sleeping advances it."""
    H, OLD, AT, NEW = "a" * 40, "2026-01-01T10:00:00Z", "2026-01-01T11:00:00Z", "2026-01-01T11:05:00Z"

    def wait(runs_by_poll, ref=H, budget=10000.0, verdict="merge", comments=None):
        clk, slept = [0.0], []

        def run(argv, **kw):
            j = " ".join(argv)
            if "git/ref/pull" in j:
                return 0, ref
            if "/reviews" in j:
                return 0, _jl([{"user": {"login": APPROVER_BOT}, "state": "APPROVED", "commit_id": H,
                                       "submitted_at": AT}])
            if "/comments" in j:
                if comments is not None:
                    return 0, comments
                return 0, _jl([{"user": {"login": APPROVER_BOT}, "body": f"Fix review: {verdict} {H}\nn"}])
            if "check-runs" in j:
                rs = runs_by_poll[min(len(slept), len(runs_by_poll) - 1)]
                return 0, "\n".join(json.dumps(r) for r in rs)
            if "isDraft" in j:
                return 0, "false"
            return 0, ""

        def sleep(s):
            slept.append(s)
            clk[0] += s
        lines: list = []
        t = Train("o/r", Path("."), None, "", (), 1, run=run, sleep=sleep, log=lines.append, clock=lambda: clk[0])
        return post_approval_wait(t, 7, H, 240, budget), slept, lines

    def cr(at, status="completed", conclusion="success", name="gate"):
        return {"name": name, "started_at": at, "status": status, "conclusion": conclusion}
    old_green = cr(OLD)
    rc, slept, _ = wait([[old_green, cr(NEW, "in_progress", None)], [old_green, cr(NEW)]])
    check("post-approval wait: a gate run green BEFORE the approval plus one in progress after it waits "
          "(slept), then adds when the new run completes", rc == 0 and len(slept) == 1)
    rc, slept, lines = wait([[old_green, cr(NEW)]], verdict="blocked", budget=500)
    check("post-approval wait: an approval review with no `Fix review: merge <head>` comment beside it "
          "waits to the budget (rc 3), naming the missing verdict",
          rc == 3 and "WAIT BUDGET SPENT" in lines[-1] and "verdict comment" in lines[-1])
    rc, slept, lines = wait([[old_green, cr(NEW)]], comments="not json", budget=500)
    check("post-approval wait: an unparseable comment listing is no verdict: it waits to the budget (rc 3)",
          rc == 3 and "verdict comment" in lines[-1])
    rc, slept, _ = wait([[old_green, cr(AT)]])
    check("post-approval wait: a gate run started at the approval's own second counts as the re-run (adds, rc 0)",
          rc == 0 and not slept)
    rc, slept, _ = wait([[old_green]])
    check("post-approval wait: only a pre-approval run is no re-run: it waits to the budget (rc 3)",
          rc == 3 and bool(slept))
    rc, slept, lines = wait([[old_green]], ref="b" * 40)
    check("post-approval wait: a moved head exits 1 (HEAD MOVED), nothing slept",
          rc == 1 and not slept and "HEAD MOVED" in lines[-1])
    for conc in ("failure", "cancelled"):
        rc, _, lines = wait([[cr(NEW, conclusion=conc, name=RAISE_GATE)]])
        check(f"post-approval wait: a post-approval {conc} exits 2 (GATE RED AFTER APPROVAL)",
              rc == 2 and "GATE RED AFTER APPROVAL" in lines[-1])
    rc, slept, lines = wait([[cr(NEW, "in_progress", None)]], budget=500)
    check("post-approval wait: past the budget it stops, rc 3, WAIT BUDGET SPENT",
          rc == 3 and "WAIT BUDGET SPENT" in lines[-1] and len(slept) == 3)
    import io
    seen: list = []
    real = globals()["train_add"]
    globals()["train_add"] = lambda t_, item, argv, **kw: seen.append(item) or 0
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc = main(["add", "7", H, "--state-dir", ".", "--repo", "o/r", "--auto"])
    finally:
        globals()["train_add"] = real
    check("post-approval wait null: without the flag add never waits, it adds", rc == 0 and len(seen) == 1)
    # Quiet output: only the named chatter is held; every key line prints; a stop shows the tail.
    import io
    with tempfile.TemporaryDirectory() as qd:
        shown: list[str] = []
        ql = quiet_log(Path(qd) / "full.log", out=shown.append, tail=2)
        for m in ("#1 recarry START (branch a)", "wait: gate red at abc is a deferral", "#2 recarry START (branch b)",
                  "TRAIN STOPPED #2 gate: red", "TRAIN DONE"):
            ql(m)
        full = (Path(qd) / "full.log").read_text().splitlines()
        check("quiet log: every line reaches the full log", len(full) == 5)
        check("quiet log: chatter is not shown until a stop", "#1 recarry START" not in " ".join(shown))
        check("quiet log: a stop shows the failing step's tail, bounded, then itself",
              shown[1:4] == ["  | wait: gate red at abc is a deferral", "  | #2 recarry START (branch b)",
                             "TRAIN STOPPED #2 gate: red"] and shown[-1] == "TRAIN DONE")
        shown.clear()
        ql2 = quiet_log(Path(qd) / "f2.log", out=shown.append)
        for m in ("#3 recarry START (branch c)", "#3 merged", "#4 recarry START (branch d)"):
            ql2(m)
        check("quiet log: a key line that is not a stop does not flush the held chatter",
              shown[1:] == ["#3 merged"])
        # every chatter member hides its own real line (a dropped member shows it); the list is not vacuous
        for pat, sample in QUIET_CHATTER:
            shown.clear()
            quiet_log(Path(qd) / "f3.log", out=shown.append)(sample)
            check(f"quiet log: chatter {pat!r} is hidden", len(shown) == 1 and re.match(pat, sample) is not None)
        check("quiet log: the chatter list is the nine named members, none dropped", len(QUIET_CHATTER) == 9)
        # key lines, spelled as merge_train.py's own f-strings write them, all print
        keys = ("#12 MERGED abcd1234 at 5d6e7f80", "#12 post-merge steps OWED (rc=1); the merge stands",
                "#12 post-merge: record row OWED", "#12 abcd1234 ci red=tests / unit,tests / mutation",
                "#12 dropped to serial: the proof is red at tests / unit", "serial: #13 #14",
                "SKIP #12 admission: [gate] tests / unit red", "STALE tests / unit at abcd1234: stale",
                "OVERLAP: main at abcd1234 is RED (tests / unit)", "REJOIN #12: GREEN at abcd1234, 40 s",
                "INFRA-RED tests / unit run 9: rate-limited", "LEFT #12: not eligible", "QUEUE #12 verdict abc comment 5",
                "[MAIN-MOVED] before #12's merge: re-proving", "rehearsal: serial #13", "grade batch-1 abcd1234: RED (41s)",
                "TRAIN DONE", "TRAIN STOPPED #12 gate: red", "PRE-FLIGHT: 3 of 4 admitted", "BATCH DONE b: 1 more",
                "SKIP REPORT: 1 skipped of 3", "REFUSE add: x", "FRONT #12: spool", "NOT RUN #14")
        for k in keys:
            shown.clear()
            quiet_log(Path(qd) / "f4.log", out=shown.append)(k)
            check(f"quiet log: key line {k[:30]!r} prints", shown[1:] == [k])
        skips = [k for k in keys if k.startswith("SKIP #")]
        shown.clear()
        quiet_log(Path(qd) / "f5.log", out=shown.append)(skips[0])
        check("quiet log: a SKIP line reaches stdout in the shape merge_throughput's TRAIN_SKIP_RE parses",
              shown[1:] == [skips[0]] and skips[0].startswith("SKIP #12 admission: "))
        # the entry point wires it: a seeded stop exits the same in quiet and verbose, quiet keeps its key lines
        qf = Path(qd) / "q.json"
        qf.write_text("[]")

        class _SeededTrain:
            def __init__(self, *a, log=print, **kw):
                self.log = log

            def train(self, queue):
                for m in ("#1 recarry START (branch a)", "#1 MERGED abcd1234", "#2 post-merge steps OWED (rc=1); the merge stands",
                          "SKIP #3 admission: red", "#4 abcd1234 ci red=tests / unit", "TRAIN STOPPED #4 gate: tests / unit red"):
                    self.log(m)
                return 1

        real_train = globals()["Train"]
        globals()["Train"] = _SeededTrain
        try:
            res = {}
            for mode, extra, env in (("quiet", [], None), ("verbose-flag", ["--verbose"], None), ("verbose-env", [], "1")):
                buf = io.StringIO()
                old = os.environ.get("TRAIN_VERBOSE")
                if env:
                    os.environ["TRAIN_VERBOSE"] = env
                else:
                    os.environ.pop("TRAIN_VERBOSE", None)
                try:
                    sd = Path(qd) / mode
                    sd.mkdir()
                    with contextlib.redirect_stdout(buf):
                        rc = main(["run", str(qf), "--state-dir", str(sd), "--repo", "o/r", *extra])
                finally:
                    if old is None:
                        os.environ.pop("TRAIN_VERBOSE", None)
                    else:
                        os.environ["TRAIN_VERBOSE"] = old
                res[mode] = (rc, buf.getvalue(), (sd / "train-full.log").exists())
        finally:
            globals()["Train"] = real_train
        qrc, qout, qlog = res["quiet"]
        check("quiet run: the exit code on a seeded stop equals verbose's, flag and env",
              qrc == res["verbose-flag"][0] == res["verbose-env"][0] == 1)
        check("quiet run: main wires the quiet log (a full log is written, chatter held to the stop's tail)",
              qlog and "  | #1 recarry START" in qout and qout.index("  | #1 recarry START") > qout.index("#4 abcd1234 ci red"))
        check("quiet run: the merge, OWED, SKIP and failing-check lines all print",
              all(x in qout for x in ("#1 MERGED abcd1234", "#2 post-merge steps OWED", "SKIP #3 admission: red",
                                      "#4 abcd1234 ci red=tests / unit", "TRAIN STOPPED #4")))
        check("verbose run: the stream is unfiltered and writes no quiet log (flag and env)",
              all(not res[m][2] and res[m][1].splitlines()[0] == "#1 recarry START (branch a)"
                  for m in ("verbose-flag", "verbose-env")))
    check("quiet log: --verbose is a parser flag, off by default",
          _parser().parse_args(["batch", "q"]).verbose is False
          and _parser().parse_args(["batch", "q", "--verbose"]).verbose is True)


def _parser() -> argparse.ArgumentParser:
    """The CLI parser, built apart from `main` so the self-test can pin the
    defaults a caller actually gets: both new flags off without the flag."""
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", default="tvofi/heatpump_optimizer")
    common.add_argument("--min-runs", type=int, default=15, help="a head with fewer check runs is not yet fully queued")
    p = argparse.ArgumentParser(prog="merge_train.py")
    sub = p.add_subparsers(dest="cmd", required=True)
    train_opts = argparse.ArgumentParser(add_help=False)
    train_opts.add_argument("--mandate", help="the owner's mandate, as quoted in a code-owned approval; omit to never approve one")
    train_opts.add_argument("--approval-carry", action="store_true",
                            help="after THIS invocation's recarry moves a head h0 -> h with no branch-own file "
                                 "in the h0..h delta, and the owner's latest APPROVED review sits at h0 citing "
                                 "one mandate, re-post that approval at h under a mandate RE-READ in force at "
                                 "the merge; a re-post that fails its byte-identical read-back is a stop. "
                                 "Default: off -- a budget stop stops, however clean the recarry was.")
    train_opts.add_argument("--verbose", action="store_true",
                            help="print every progress line (default: key lines, the full log in the state dir)")
    train_opts.add_argument("--main-moved-tries", type=int, default=MAIN_MOVED_TRIES,
                            help="a foreign merge that moves main under a settled head is recovered this many "
                                 "times per entry (serial: recarry and wait CI again; batch: re-prove what is "
                                 f"left on the new main); 0 stops as before. Default {MAIN_MOVED_TRIES}.")
    train_opts.add_argument("--bot-prs", action="store_true",
                            help="merge the open record/autofix pull request in the train's own sequence (before "
                                 "the batch's base is read and before each recarry), behind record_row.py's own "
                                 "--automerge-check --require-green guard. Default: off.")
    train_opts.add_argument("--pre-flight", action="store_true",
                            help="run queue_pre_flight.py's admission reads first and PARK a failing entry "
                                 "(skipped.json, rc 1) instead of stopping at its turn. Default: off.")
    train_opts.add_argument("--free-holders", action="store_true",
                            help="when the recarry's branch is checked out in another worktree that is clean "
                                 "(no untracked file) with HEAD at origin/<branch>, detach it and go on. "
                                 "Default: off -- the HOLDER refusal.")
    train_opts.add_argument("--approver-role", default="the orchestrator")
    train_opts.add_argument("--ignore-red", action="append", help="a check whose red does not stop the train (default tests / nightly-status)")
    train_opts.add_argument("--state-dir", help="default: `resolve_state_dir`")
    r = sub.add_parser("run", parents=[common, train_opts])
    r.add_argument("queue")
    b = sub.add_parser("batch", parents=[common, train_opts])
    b.add_argument("queue")
    b.add_argument("--base", default="main", help="main, or a batch/ branch to rehearse on (no approval, row, policy or carry read)")
    b.add_argument("--tag", default=time.strftime("%Y%m%d-%H%M%S", time.gmtime()), help="proof branches are batch/<tag>-<n>")
    b.add_argument("--skip-bad", action="store_true",
                   help="an entry refused at its own admission, recarry, carry, CI wait or merge is logged "
                        "SKIP and the train continues; skipped.json and a SKIP REPORT line close the run, "
                        "and rc is 1 when anything was skipped. A red main still stops everything. "
                        "Default: stop at the first refusal.")
    b.add_argument("--overlap", action="store_true",
                   help="do not wait on main's CI before a merge (main_green is log-only) and re-carry "
                        "every serial entry up front so their pull_request runs fire concurrently; each "
                        "lands, in queue order, when its own required contexts conclude. "
                        "Default: recarry one, wait, merge, next.")
    q = sub.add_parser("queue", parents=[common],
                       help="write the queue: every open non-record pull request whose newest posted verdict, "
                            "verdict/<pr>'s tip, is merge at its head or carries to it, oldest first")
    q.add_argument("out", help="the queue file to write ('-': stdout)")
    q.add_argument("--stamp", action="store_true",
                   help="a stamp's queue: the record pull requests every other queue holds HELD-FOR-STAMP "
                        "join it, so they merge in one batch before the tag (carry 15)")
    ad = sub.add_parser("add", parents=[common, train_opts],
                        usage="merge_train.py add <pr> <verdict> [options] [-- train.sh flags]; <verdict> is owed "
                              "except by --remove, and by --front on a spooled entry",
                        help="load one verdicted pull request into the state dir's live train (its next "
                             "batch), or start that train; the train.sh flags follow `--`")
    ad.add_argument("pr", type=int)
    ad.add_argument("verdict", nargs="?", help="owed, except by --remove and by --front on a spooled entry")
    ad.add_argument("--front", action="store_true",
                    help="the entry goes FIRST in the next batch: a spooled one is moved there, a new one "
                         "added there; prints the spool order read back (P112)")
    ad.add_argument("--remove", action="store_true",
                    help="drop <pr>'s line from the live train's spool, under its lock; rc 1, nothing "
                         "written, when it is not spooled; prints the spool order read back (P112)")
    ad.add_argument("--verdict-comment", help="the verdict comment's id, quoted in a mandate approval")
    ad.add_argument("--priority", action="store_true",
                    help="HOTFIX: the spool's drain puts this entry before critical-path and arrival order (P312)")
    ad.add_argument("--only", action="store_true",
                    help="a train this add starts runs the entry alone: no other ready pull request joins its "
                         "first batch (carry 14's default); a live train spools only the entry anyway")
    ad.add_argument("--stamp", action="store_true",
                    help="a stamp's add: a record pull request is added, not HELD-FOR-STAMP (carry 15)")
    ad.add_argument("--wait-post-approval", action="store_true",
                    help="first wait for the approver's verdict and approval at <verdict> and the gate re-run "
                         "after it (rc 1 head moved, 2 red, 3 budget spent); then add")
    ad.add_argument("--poll", type=float, default=240, help="--wait-post-approval: seconds between reads")
    ad.add_argument("--budget-hours", type=float, default=3, help="--wait-post-approval: give up after this")
    ad.add_argument("--auto", action="store_true",
                    help="a started train is a bare train.sh launch (RECOMMENDED by default) with --mandate, "
                         "as the sweep's is: bus.sh's post calls this")
    sw = sub.add_parser("sweep", parents=[common],
                        help="the backstop: `add` every head `queue` admits that this sweep never added at that "
                             "head, unless the ledger holds an open train-stop; a started train is a bare "
                             "train.sh launch, which runs RECOMMENDED")
    sw.add_argument("--mandate", help="passed to the started train; omit to never approve a code-owned head")
    sw.add_argument("--stamp", action="store_true", help="a stamp's sweep: record pull requests are added too")
    sw.add_argument("--state-dir", help="default: the live train's (`resolve_state_dir`)")
    w = sub.add_parser("wait-ci", parents=[common])
    w.add_argument("sha")
    # K15: the classifier for a caller outside the train -- merge_pr.sh's
    # stale sweep, and a reviewer dispatch's reviewable-head check (d).
    u = sub.add_parser("unstale", parents=[common], help="re-run each stale check-run's workflow run once")
    u.add_argument("sha")
    c = sub.add_parser("classify", parents=[common],
                       help="GREEN (rc 0), RED (rc 1), WAIT (rc 3) over the required contexts; "
                            "unreadable rc 2; with --pr, APPROVAL-OWED (rc 4) for a RED that is only a "
                            "budget raise's owed approval (approval_owed); a head is reviewable unless RED")
    c.add_argument("sha")
    c.add_argument("--main", action="store_true", help="<sha> is main's tip: PR_ONLY contexts are not judged")
    c.add_argument("--pr", type=int, help="the pull request <sha> heads: lets a RED read as APPROVAL-OWED (rc 4)")
    c.add_argument("--stage", choices=("review", "verdict", "train", "merge"),
                   help="with --pr: answer head_ready's table for that stage (the reds classed introduced, "
                        "inherited or unread against main's tip); appends stage, answer, cause and reds")
    c.add_argument("--ciproxy-lane", action="store_true",
                   help="with --stage: allow a verified ciproxy PASS receipt to clear pending GH checks at train/merge")
    c.add_argument("--json", action="store_true",
                   help="with --stage: emit schema-1 JSON verdict")
    i = sub.add_parser("introduced", parents=[common],
                       help=f"the {SELFTESTS} steps red at <sha> that the diff from its merge base (or --base) reaches: "
                            "INTRODUCED lines, rc 1 when any, 0 none, 3 its job still runs, 2 unreadable (fail closed)")
    i.add_argument("sha")
    i.add_argument("--base", help="the diff's left side (default: git merge-base origin/main <sha>)")
    # The required set a `## Red checks` obligation is judged against
    # (policy_lint.mjs --pr-body): the one owner, read live.
    pv = sub.add_parser("posted-verdict", parents=[common],
                        help="`VERDICT <head> <comment id>` (rc 0) when the newest posted verdict on <pr> is "
                             "verdict/<pr>'s tip and merge (the add check's read); else why not, rc 1")
    pv.add_argument("pr", type=int)
    ga = sub.add_parser("green-at", parents=[common],
                        help="carry 9: per merged pull request, the earliest instant classify reads GREEN over its "
                             "merged head's check-run history, folded into OUT ({pr: iso}, merge_throughput.py "
                             "flow --bench-green's file); rc 1 when any has none, 2 unreadable")
    ga.add_argument("out")
    ga.add_argument("prs", type=int, nargs="+")
    br = sub.add_parser("blast-replay", parents=[common],
                        help="re-merges and lost merge verdicts of --watch over a window's main moves, under the "
                             "realized order and the blast order (`blast_replay`); read-only")
    br.add_argument("--since", required=True)
    br.add_argument("--until", required=True)
    br.add_argument("--watch", required=True, help="comma-separated pull request numbers")
    sub.add_parser("owed-reds", parents=[common],
                   help="the check names whose red a pull-request body owes an answer, one per line: "
                        "judged(gating_names(required(pr_head=True))); an unreadable ruleset is rc 2")
    return p


def main(argv: list[str]) -> int:
    # A daemonized launch's stdout is a file, and Python block-buffers a file:
    # every beat and banner sat in an 8KB buffer a kill dropped, and a healthy
    # train read as dead (tvofi, 2026-10-14, tag traintest: 8+ minutes, a log
    # holding only the wrapper's launch line). The instrument is
    # self-sufficient -- it cannot rely on the launcher passing -u -- so the
    # entry point goes line-buffered before anything else runs.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    if argv[:1] == ["--self-test"]:
        with tempfile.TemporaryDirectory() as st:  # the fakes' ETag files never reach the host's state dir
            os.environ["HPO_STATE_DIR"] = st
            return _self_test()
    if argv[:1] == ["job-log"]:  # `job-log <job id> <owner/repo>`: job_log for a shell caller
        if len(argv) != 3:
            print("usage: merge_train.py job-log <job id> <owner/repo>", file=sys.stderr)
            return 2
        text = job_log(None, argv[2], argv[1])
        sys.stdout.write(text or "")
        return 0 if text is not None else 1
    stop_on_signal()
    rest: list[str] = []
    if argv[:1] == ["add"] and "--" in argv:  # the train.sh flags a started train gets
        argv, rest = argv[:argv.index("--")], argv[argv.index("--") + 1:]
    a = _parser().parse_args(argv)
    if hasattr(a, "state_dir"):
        a.state_dir = resolve_state_dir(a)
    if a.cmd == "add":
        if a.auto and rest:
            print("REFUSE add: --auto is the started train's flags; give it or `-- <train.sh flags>`, not both")
            return 2
        t = Train(a.repo, Path(a.state_dir), a.mandate, a.approver_role, (), a.min_runs, stamp=a.stamp)
        if a.front and a.remove:
            print("REFUSE add: --front and --remove are two edits; give one")
            return 2
        if a.remove:
            return spool_edit(t, a.pr, "remove")
        if a.wait_post_approval and a.verdict:
            rc = post_approval_wait(t, a.pr, a.verdict, a.poll, a.budget_hours * 3600)
            if rc:
                return rc
        if a.verdict is None:
            if a.front:
                return spool_edit(t, a.pr, "front")
            print("REFUSE add: <verdict> is owed (only --remove, or --front on a spooled entry, goes without)")
            return 2
        item = {"pr": a.pr, "verdict": a.verdict, "verdict_comment": a.verdict_comment,
                **({"priority": True} if a.priority else {})}
        return train_add(t, item, auto_train_argv(a.repo, a.state_dir, a.mandate) if a.auto else
                         ["bash", str(ROOT / "tools/audit/seat/train.sh"), "--repo", a.repo,
                          "--state-dir", a.state_dir, *rest], front=a.front, only=a.only)
    if a.cmd == "wait-ci":
        red = Train(a.repo, Path("."), None, "", (), a.min_runs).wait_ci(a.sha)
        print("DONE", a.sha, "red:", " ".join(red) or "none")
        return 1 if red else 0
    if a.cmd == "posted-verdict":
        try:
            got = Train(a.repo, Path("."), None, "", (), a.min_runs).bus_posted(a.pr)
        except Stop as s:
            got = f"{s.step}: {s.why}"
        print(got if isinstance(got, str) else f"VERDICT {got[0]} {got[1]}")
        return 1 if isinstance(got, str) else 0
    if a.cmd == "green-at":
        return green_at_cmd(Train(a.repo, Path("."), None, "", (), a.min_runs), a.prs, Path(a.out))
    if a.cmd == "blast-replay":
        try:
            blast_replay(Train._run, a.since, a.until, [int(n) for n in a.watch.split(",") if n.strip()])
        except (RuntimeError, ValueError) as e:
            print(f"REFUSE blast-replay: {e}")
            return 2
        return 0
    if a.cmd == "owed-reds":
        rc, out = owed_reds(Train(a.repo, Path("."), None, "", (), a.min_runs))
        print(out)
        return rc
    if a.cmd == "introduced":
        try:
            rc, out = introduced_cmd(Train(a.repo, Path("."), None, "", (), a.min_runs), a.sha, a.base)
        except Stop as s:
            print(f"REFUSE {s.step}: {s.why}")
            return 2
        print(out)
        return rc
    if a.cmd in ("unstale", "classify"):
        # classify's stdout is its one verdict line; its deferral log goes to stderr
        t = Train(a.repo, Path("."), None, "", (), a.min_runs,
                  **({"log": lambda m: print(m, file=sys.stderr)} if a.cmd == "classify" else {}))
        try:
            if a.cmd == "unstale":
                t.unstale(a.sha)
                return 0
            rc, line = classify_cmd(t, a.sha, a.pr, a.main, a.stage,
                                    ciproxy_lane=a.ciproxy_lane, as_json=a.json)
        except Stop as s:
            print(f"REFUSE {s.step}: {s.why}")
            return 1 if a.cmd == "unstale" else 2
        print(line)
        return rc
    if a.cmd == "sweep":
        t = Train(a.repo, Path(a.state_dir), a.mandate, "", (), a.min_runs, stamp=a.stamp)
        return sweep(t, auto_train_argv(a.repo, a.state_dir, a.mandate))
    if a.cmd == "queue":
        to_stdout = a.out == "-"  # the queue alone on stdout, its lines on stderr
        t = Train(a.repo, Path("."), None, "", (), a.min_runs, stamp=a.stamp,
                  log=(lambda m: print(m, file=sys.stderr)) if to_stdout else print)
        try:
            queue = t.build_queue()
        except Stop as s:
            print(f"REFUSE {s.step}: {s.why}")
            return 2
        text = json.dumps(queue, indent=2) + "\n"
        sys.stdout.write(text) if to_stdout else Path(a.out).write_text(text)
        return 0
    queue = json.loads(Path(a.queue).read_text())
    if a.cmd == "run" and queue and all(isinstance(b, list) for b in queue):
        print("REFUSE queue: `run` takes one flat queue; several batches are `batch`'s")
        return 2
    # A batch/ rehearsal merges nothing into main and takes no repository lock.
    main_train = (a.base if a.cmd == "batch" else "main") == "main"
    with (repo_train(a.repo, a.state_dir) if main_train else contextlib.nullcontext()) as refused:
        if refused:
            print(f"REFUSE {refused}")
            return 2
        ignore = tuple(a.ignore_red) if a.ignore_red else ("tests / nightly-status",)
        opts = dict(approval_carry=a.approval_carry, main_moved_tries=a.main_moved_tries,
                    bot_prs=a.bot_prs, pre_flight=a.pre_flight, free_holders=a.free_holders)
        wire_quiet(a, opts)
        if a.cmd == "batch":
            return Train(a.repo, Path(a.state_dir), a.mandate, a.approver_role, ignore, a.min_runs,
                         base=a.base, skip_bad=a.skip_bad, overlap=a.overlap, **opts).batch(queue, a.tag)
        return Train(a.repo, Path(a.state_dir), a.mandate, a.approver_role, ignore, a.min_runs,
                     **opts).train(queue)


#: Self-test only: Train wraps an injected `run` so a stub refuses a paged read
#: whose `--jq` is not the object key the path serves (mutation proof for the
#: `key` argument of Train.pages and each call site).
_JQ_CHECK = False
_PAGED_KEY = (("check-runs", "check_runs"), ("/jobs?", "jobs"), ("actions/", "workflow_runs"))


def _jq_checked(run):
    def checked(argv, *a, **k):
        if argv[:2] == ["gh", "api"] and "--jq" in argv and re.search(r"[?&]page=\d+", argv[2]):
            want = next((key for frag, key in _PAGED_KEY if frag in argv[2]), None)
            jq = argv[argv.index("--jq") + 1]
            if want and jq != f".{want}[]":
                return 1, f"unexpected --jq {jq!r} for {argv[2]}"
        return run(argv, *a, **k)
    return checked


def _jl(items) -> str:
    """A paged read's stub answer: one compact JSON item per line (`--jq .[]`)."""
    return "".join(json.dumps(x) + "\n" for x in items)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
