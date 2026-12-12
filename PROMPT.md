CLOUD FIXER seat for tvofi/heatpump_optimizer, topic r11-train-throughput-p2-blast-rank, at head 67722f94e4f809e1cd3de5413ab5781a52310de7. Never send push notifications. Seat key: group=- role=fixer dimension=- model=opus seat=fixer-r11-train-throughput-p2-blast-rank
Fetch 67722f94e4f809e1cd3de5413ab5781a52310de7 for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-train-throughput-p2-blast-rank before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-train-throughput-p2-blast-rank, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-train-throughput-p2-blast-rank, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-train-throughput-p2-blast-rank, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-train-throughput-p2-blast-rank <body.md>`, which pushes refs/heads/handoff-body/r11-train-throughput-p2-blast-rank; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-train-throughput-p2-blast-rank`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-train-throughput-p2-blast-rank names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-train-throughput-p2-blast-rank and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-train-throughput-p2-blast-rank and refs/heads/handoff-wip/r11-train-throughput-p2-blast-rank-body.

Brief (snapshotted when this payload was rendered):
STANDING TERMS (identical for every repair seat this round; the per-PR task follows the line PER-PR TASK).
- Contract: dev/governance/roles/fixer.md and CLAUDE.md at origin/main bind you; read both first. Mandate 6893738184 (scope all) is in force.
- Identity: git user.name tvofi, user.email 70032254+tvofi@users.noreply.github.com. You push refs only (handoff/<topic>, handoff-wip/<topic>, handoff-body/<topic> via tools/audit/seat/handoff_push.sh / body_push.sh / bus.sh); never open, edit, close or merge a pull request, never post a comment, never touch the merge train, a ruleset or an approval.
- Start from the PR's live head, not from main: fetch it, then merge origin/main with tools/audit/seat/remerge_main.sh when the task names a conflict or a stale tree. A conflict resolution keeps both sides' intent; never delete working functionality to make a merge or a check pass.
- Budgets: never loosen a *_budgets.json cap quietly. If only a raise is sound, record the payments tried and the archscore dS in the body's `## Raise justification` (CLAUDE.md rule 2, mandate scope all).
- Golden fixtures are claimed, not re-recorded (CLAUDE.md rule 3). Never touch VERSION, the manifest version or RELEASE_NOTES headings.
- If tests/closures.json moves, re-derive with ./tests/derive_closures.sh --single <script> only; never a full derive.
- Proof: scoped prepr (GATE_SCOPE=auto) is enough; CI is the authority. Null control for every claim: the PR's own tests and main's tests both pass at the tree you hand off.
- Body: update the PR body so it names every red check under `Red checks` and every finding item has a valid `Carry:`; push it with body_push.sh under the same topic as the code.
- Comms: heartbeat a handoff-wip/<topic> push at least every 45 min while working; if re-fired, resume from the refs a previous seat left under your topic.
- Before handoff (coordinator, 2026-12-09 20:45Z; first-pass yield 0.58 against the 0.6 bar): run `python3 tests/mutation_table.py --pin-killed --base origin/main` and the 40-word sentence check on tests/features_plan.py (tests/doc_claims.py's comment ratchet), and commit what they pin or shorten.
- Hand off: push handoff/<topic> + handoff-body/<topic>, then stop. Report the handoff sha, the files resolved and the checks you ran in your final message.

PER-PR TASK
OWNER ORDER (tvofi 2026-12-12, verbatim: "start that half"), relayed by the orchestrator. Group R11-TRAIN-THROUGHPUT-P2. Build only its carried item: carry items 8ffdacdb and 8f089ac0 (from r11-ci-mergemain-verdict-safe, #4257), the blast-rank batch order in tools/audit/seat/merge_train.py. An owner order, exempt from the instrument freeze and the cap. The group's other carries stay unbuilt and open; do not mark them.

What it is: the churn-minimising train order. Of the ready PRs, those whose merge stales the fewest other open PRs land first, and main moves once per non-interfering batch. Today the order is arrival order with tiers (`Train.drain_order`), and nothing weighs which merge breaks the most other PRs.

Carry 8f089ac0 said the prototype was on no origin ref. Its source and its proposal are appended below, verbatim apart from one local path scrubbed. Port the rule into merge_train.py, reusing its existing readers (churn_guard.parse_verdict, review_carry.classify, merge_train.record_pr, roster_lib.dispatch_rank). Do not vendor the prototype file, and add no new top-level instrument unless closure and structure accept it.

Rule to port (the prototype's ORDER and BATCH):
- BLAST(A): the open PRs B that git merges clean onto main but that conflict once A is on main, with this repository's claimnotes and ledgermerge merge drivers applied.
- SOFT(A): the open PRs sharing a changed file with A that still merge clean.
- ORDER: tier (dispatch_rank) first, then hard blast over ready and near-ready PRs, then hard blast over all open PRs, then soft, then roster dependents unblocked (descending), then PR number.
- BATCH: walk the order accumulating main+A1+A2...; an entry that conflicts with the accumulated tip is left out with its reason.
- A record PR is never a candidate.
- The critical-path, outside and hotfix tier stays first: blast only orders within a tier, never across tiers.

Control the PR must show (the owner order states it):
1. A replay over 2026-12-12's churn shows fewer re-merges (head absorbs of main) and fewer lost merge verdicts under the new order than under the current drain_order. The events are the CHURN dispositions for:
   - #4154: MAIN-ABSORB+REVIEW-BLOCK, 09:50Z, head c473240c -> 45579077;
   - #4179: MAIN-ABSORB+AUTOFIX-RACE, 09:50Z, then 12:16-12:24Z at d5f41cff -> e407d2bc -> 7351bd8f -> 16f883df;
   - #4224: MAIN-ABSORB+REVIEW-BLOCK, 14:47Z, at 4ab2ae83;
   - #4222: bot 'ci: merge main' 11:10Z ea271c3c -> 89f1a265, then 17:15Z at ef616f85.
   Reconstruct them from GitHub history (each PR's commits, main's first-parent merges that day). Print one line per PR: re-merges and verdicts lost under the old order, then under the new.
2. Null control: a replay or fixture in which the PRs share no files, where the new order is a no-op (the same sequence and the same counts as drain_order).
3. merge_train.py's self-test gains failing-first checks for BLAST, the tier fence and the batch tip, plus mutation entries that are killed (drop the blast term, cross the tier fence).
4. Update merge_train's instrument page under tools/audit/seat/instruments/.

Run the self-test, scoped `GATE_SCOPE=auto ./tests/run.sh` (key on the MODE line), `python3 tests/structure.py` (no budget raise; if a ratchet refuses, pay it in code or stop and ask on the stop channel), `python3 tests/closure.py check`, and the scoped prepr `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` with the body. The body names carry items 8ffdacdb and 8f089ac0 as implemented and states the replay numbers. Lint it with `node tools/policy/policy_lint.mjs --pr-body BODY.md` and `python3 tools/audit/carry_audit.py check --body BODY.md --pr-group R11-TRAIN-THROUGHPUT-P2`.

Push handoff/r11-train-throughput-p2-blast-rank and handoff-body/r11-train-throughput-p2-blast-rank, then stop. The relay opens the PR.

===== APPENDED: the prototype's PROPOSAL.md (reference only, not a file to add) =====
# P-R11-MERGE-ORDER: a churn-minimising merge order, batch and hold list

Status: local prototype (instrument freeze: overlay plus proposal). Nothing tracked changed;
nothing pushed. Prototype: `r11/proto/merge-order/merge_order.py` (`--self-test`: 30 checks, 0
failed; `python3 mutants.py`: 7 of 7 mutants killed).

## Cause

churn_guard.py names MAIN-ABSORB+AUTOFIX-RACE+REVIEW-BLOCK on most open PRs. The mechanism, read
from the tree and the ruleset:

- `main-protect-checks` has `strict_required_status_checks_policy=false`
  (`gh api repos/tvofi/heatpump_optimizer/rules/branches/main`). A merge to main therefore breaks
  another PR's readiness (merge verdict or CARRY plus ciproxy PASS at the live head) only when
  that PR's head moves. A head has to move only when git's merge of the new main with it
  conflicts, with the claimnotes/ledgermerge drivers applied (orchestrator.md section 6).
- Every other absorb is self-inflicted. It loses the ciproxy PASS every time. It often also
  loses the verdict: review_carry answers FRESH-REVIEW whenever the absorb carries a
  hand-resolved or re-pointed claim line. It also re-triggers the autofix closures/mutation
  re-records (AUTOFIX-RACE).
- A stamp changes VERSION. Every open PR whose diff touches a claim file must then re-point
  `claims-for:`. That is a branch-own commit, so FRESH-REVIEW. The v10.4.0 stamp did this to
  #4154, #4155, #4159, #4175 and #4183 (seat-ledger 12-12 11:34Z-13:08Z).
- The merge order is arrival order with tiers (`Train.drain_order`). Nothing weighs which merge
  breaks the most other ready PRs.

## What the prototype does (read-only)

`merge_order.py plan` reuses `churn_guard.parse_verdict`, `review_carry.classify`,
`merge_train.record_pr`, `roster_lib.dispatch_rank/group_for_*` and `churn_guard.standing`. It also
reads the ciproxy RESULT.md at `ciproxy/<n>-<head8>`. It prints the following:

1. READY set: verdict at the live head (or CARRY) plus PASS at the live head. Record PRs are
   HELD-FOR-STAMP.
2. Per candidate:
   - dirty blast: the open PRs a driver-free text merge (what GitHub's merge and the train's
     recarry test make) newly reports as conflicting. Such a PR must absorb once before GitHub
     merges it.
   - hard blast: the open PRs that are clean on main but conflict on main+A (`git merge-tree
     --write-tree` with the configured drivers).
   - soft overlap: shared changed files. A claim file, closures or `*_budgets.json` counts as the
     re-run class.
3. RANK: tier (hotfix, then CP/outside, then other), then hard blast over ready/near-ready PRs,
   then hard blast over all open PRs, then soft re-run overlap, then roster dependents, then
   number.
   BATCH: a greedy accumulation main+A1+A2...; a PR that conflicts with the tip is left out. Main
   moves once per batch (`merge_train.py batch`).
4. HOLD list for every other open PR. Each gets one of:
   - ABSORB-NOW: it conflicts with main already.
   - DIRTY-NOW: the drivers resolve it but GitHub cannot, so it absorbs once at its merge turn
     and not before.
   - HOLD-DIRTY: the batch would make it DIRTY.
   - HOLD-ABSORB: the batch makes it conflict, so absorb once, after the batch.
   - NO-ABSORB: it is clean on the batch tip, so leave its head alone.
5. STAMP advice: the open PRs a stamp would force to re-point, now and after the batch.
6. PROSPECTIVE rank/batch over every PR already holding a merge verdict at some head or a PASS.
   This tells dispatch which reviews and ciproxy runs to finish first.

## Measured effect

All commands are run from `r11/proto/merge-order/`. The replay window is 2026-12-09T13:40Z to
2026-12-12T13:40Z. In it: 65 main moves (59 PR merges), 85 PRs, and 220 absorbs (first-parent
commits of a PR head whose second parent is on main). Command:
`python3 merge_order.py replay --since 2026-12-09T13:40:00Z --until 2026-12-12T13:40:00Z`
(output `replay-run.txt`).

**Absorbs and what each one cost**

| class of absorb (merge of main into a head) | count | merge verdict at h0 | verdict lost (review_carry FRESH-REVIEW) |
|---|---|---|---|
| clean even in a driver-free text merge (AVOIDABLE: hold, NO-ABSORB) | 102 | 8 | 0 |
| text conflict only, drivers resolve it (DIRTY-ONLY: GitHub cannot merge) | 114 | 13 | 12 |
| real conflict with the drivers (NEEDED) | 4 | 0 | 0 |

By author (`git log -1 --format=%an <absorb>`; loop in the session log):
- tvofi/App seat pushes: 100 AVOIDABLE, 38 DIRTY-ONLY (3 LOST), 2 NEEDED.
- `github-actions[bot]` "ci: merge main" (the CI autofix): 73 DIRTY-ONLY (9 LOST).
- hpo-fixer: 2 AVOIDABLE, 3 DIRTY-ONLY, 2 NEEDED.

The 12 lost verdicts are DIRTY-ONLY absorbs whose merge left `tests/closures.json` other than
main's (review_carry, e.g. `review_carry.py 34d04081 d310af0f --main 187d6b2c`: "leaves the
merge-driver file tests/closures.json other than main's").

**Avoidable, as an upper bound:**
- Hold rule (NO-ABSORB on a text-clean head): **102 re-runs** (each absorb drops the ciproxy PASS).
- Absorb once, at the PR's merge turn, instead of after every main move: 86 of the 114 DIRTY-ONLY
  absorbs are a second-or-later absorb on the same PR (28 PRs). Command:
  `grep '^  ABSORB' replay-run.txt | grep DIRTY-ONLY | awk '{print $2}' | sort | uniq -c`.
- Together that is **188 of 220 absorbs**, plus **up to 12 lost verdicts**, if the one remaining
  absorb is made with the drivers (remerge_main / train recarry), which review_carry CARRYs.

It is an upper bound because some absorbs were made for reasons the replay does not see: an
inherited red fixed on main, or a stale CI pin. Of the 220, 73 are the CI autofix's own "ci:
merge main", which only a tracked workflow change can defer. Cross-check with a different
definition: churn_guard counted 45 distinct lost merge verdicts in the same window
(`awk '$1>="2026-12-09T13:40"' s9/events.txt | grep -o "lost-merge-verdicts=[0-9]* ([0-9a-f ]*)" | grep -o "[0-9a-f]\{8\}" | sort -u | wc -l`).

**Ordering alone, with null controls (ORDER line).** At each of the 59 PR merges, the ready set
is the PRs whose merge verdict names the head live then and which merge clean onto main. That is
21-27 PRs, an optimistic set, because ciproxy only began 12-10 and PASS is not required. The count
is ready PRs that the step's merge brings into a real (driver-level) conflict:

| order | ready PRs broken |
|---|---|
| realized | 7 |
| random (exact mean over the set) | 6.2 |
| FIFO (oldest verdict) | 0 |
| merge_order | 0 |

So the realized order is about as blind to blast as random, and merge_order avoids those 7 breaks.
FIFO also avoids them in this replay, so the 72 h data shows no gain of the blast rank over FIFO.

Limits:
- The comparison is myopic (one merge per step, pairwise, not chained).
- A pair's result is reused while neither head moves.
- Pairs sharing only ledgermerge files are not re-merged; none of the 4 real conflicts was in one.

**Forward check on today's own merges.** At about 13:25Z, `plan`'s PROSPECTIVE list gave:
- #4223 (tier 1): hard blast {#4224, #4222, #4206, #4175, #4159, #4155, #4154}.
- #4224 (tier 1): {#4223}.
- #4173: {#4175}.

Merged at 15:34-15:53Z, in an order that put #4223 before #4224:
- #4223's merge (15612092) is the first main where #4154, #4155, #4159 and #4222 conflict.
- #4224 now conflicts on duty_switch.py, the file the plan named.
- #4173's merge (a5d3b17e) is the first where #4175 conflicts.

Every predicted break that can still be checked happened. Command: the per-merge merge-tree loop
over `dc0facba..b6d33394` in the session log; each PR is clean at dc0facba. Ranking #4224 first
would have broken #4223 only (1 PR instead of 5). Attribution: `forward-check-attribution.txt`; #4224's
first break is 15612092 too.


## What the measurement says to change, by size

1. Largest: stop absorbing main into a head that merges clean. This is 102 of 220 absorbs, all
   seat pushes. It needs no new code, only the HOLD list read before `remerge_main.sh` and
   `update_pr.sh`.
2. Next: absorb a DIRTY-only head once, at its merge turn, with the drivers. That covers 86 more
   absorbs and up to 12 lost verdicts. 73 of the DIRTY-only absorbs are CI's own `ci: merge
   main` autofix commit, which resolves closures.json other than main and so loses the verdict.
   Deferring that is a tracked CI change: the autofix job either does not absorb main into a
   head with a merge verdict, or absorbs with the ledgermerge driver.
3. Smallest: the blast rank. It beats the realized and random orders but not FIFO on the 72 h
   replay. Its value is the CP-vs-CP case seen today: #4223 before #4224 broke 5 PRs where the
   other order breaks 1. It needs a tracked change to `Train.drain_order` inside a tier.
4. Stamp advice: 6 open PRs carry claim files now (#4154 #4155 #4159 #4175 #4183 #4240). The
   v10.4.0 stamp re-pointed 5 of them, each by a fixer seat plus a delta review (seat-ledger
   12-12 11:34Z-13:08Z).

## Cost

- Run time: about 100-180 s per `plan` on 25 open PRs. Most of it is `review_carry.classify`
  through `app_approve.sh --carry`; the merge-trees are memoised.
- Writes: refs/morder/* (deleted at exit) and loose commit-tree objects for gc.
- No new API reads beyond one `gh pr list`, one `ls-remote` and one fetch.

## How it plugs in (proposed tracked change, next round's instrument triage)

1. **Merge seat (standing-merge.md):** before each train launch, run `merge_order.py plan`. Pass
   its BATCH as the queue (`merge_train.py batch` over a list-of-lists, or `train.sh add` in RANK
   order), replacing arrival order inside a tier. It never reorders across tiers, so the
   CP-first ruling stands.
2. **Dispatch / relay (standing-dispatch.md, cloud_relay.sh, remerge_main.sh callers):**
   - Read HOLD before any `remerge_main.sh` or `update_pr.sh` absorb.
   - ABSORB-NOW is the only state that absorbs now.
   - HOLD-ABSORB waits for the batch's merges.
   - NO-ABSORB never absorbs. Its PASS and verdict stay valid at its head.

   This is orchestrator.md section 6 made mechanical. churn_guard's `hold-owed` tail then has a
   writer.
3. **Stamp step (web-stamp.js / stamp.py caller):** print the STAMP line. When it names N > 0 open
   PRs, the stamp is timed after the next batch drains them, unless a stamp is owed for a product
   threshold. The owner's admin-stamp rulings stand.
4. **Tracked form:**
   - A `merge_train.py order` subcommand reusing `Train.build_queue` for readiness, plus a
     `ciproxy` arm gated on the ruling as in P-R11-CIPROXY-GATE-READ.
   - Self-test arms as in the prototype: blast, tier-over-blast, batch exclusion, hold states, the
     null world, and the driver-honoured arm.

===== APPENDED: the prototype merge_order.py (reference only; port the rule, do not vendor) =====
#!/usr/bin/env python3
"""merge_order.py -- a read-only, churn-minimising merge plan over the open pull requests.

    python3 merge_order.py plan   [--repo O/R] [--checkout DIR] [--json FILE]
    python3 merge_order.py replay [--repo O/R] [--checkout DIR] --since ISO [--until ISO] [--seed N]
    python3 merge_order.py --self-test

P-R11-MERGE-ORDER prototype (overlay; instrument freeze). It merges nothing, pushes nothing,
posts nothing. Its only writes are fetches into refs/morder/* (deleted at exit) and the
loose objects `git commit-tree` leaves for gc.

WHY. Each main move re-bases every open head; a head that absorbs main (or is re-pointed
after a stamp) loses its ciproxy PASS and often its merge verdict (churn_guard.py's
MAIN-ABSORB+AUTOFIX-RACE+REVIEW-BLOCK). The ruleset is not strict (main-protect-checks
strict_required_status_checks_policy=false), so a merge breaks another head's readiness
only when git's merge of the new main and that head conflicts, with this repository's
claimnotes/ledgermerge drivers applied (orchestrator.md section 6). This tool measures
that per pair and orders merges so main moves once per non-interfering batch.

READY = newest parsed verdict on verdict/<n> (churn_guard.parse_verdict) is `merge` at the
live head, or at a head review_carry.classify answers CARRY for; AND refs/heads/ciproxy/
<n>-<head8> RESULT.md carries head=<live> and `VERDICT: PASS`. A record PR
(merge_train.record_pr) is HELD-FOR-STAMP and never a candidate. Tier is
roster_lib.dispatch_rank (hotfix 0, critical path/outside 1, other 2).

BLAST(A) = the open PRs B that git merges clean onto main but that conflict once A is on
main (hard: absorb + re-run + maybe re-review); SOFT(A) = open PRs sharing a changed file
with A that merges clean (re-run class when the file is a claim file, closures/case
closures or a *_budgets.json, since the combined tree re-measures them).

ORDER: tier, then hard blast over ready/near-ready PRs, then hard blast over all open PRs,
then soft, then roster dependents unblocked (descending), then PR number.
BATCH: walk the order, accumulating main+A1+A2...; an entry that conflicts with the
accumulated tip is left out (it is then on the hold list with its reason).
HOLD: every open PR outside the batch, with what to do: HOLD-ABSORB (the batch would make it
conflict: absorb once, after the batch), ABSORB-NOW (already conflicts with main),
NO-ABSORB (clean on the batch tip: do not move its head).
STAMP: the open PRs whose diff touches a claim file; a stamp re-points each.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import random
import re
import subprocess
import sys
import tempfile

DEFAULT_CHECKOUT = "."  # (local path scrubbed)
NS = "refs/morder"
CLAIM_FILES = ("tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt")
RERUN_RE = re.compile(r"(^tests/(case_)?closures\.json$|_budgets\.json$|^tests/golden/(card_)?claimed_drift\.txt$)")
# Files tools/merge/ledger_merge.py merges key by key (.gitattributes merge=ledgermerge). The replay's
# order phase does not run the (slow) driver merge for a pair whose only shared files are these: in the
# 72 h absorb replay none of the 3 driver-level conflicts was in one (features_frozen_budgets.json x2,
# claimed_drift.txt x1). A stated approximation of the replay only; `plan` merges every shared pair.
LEDGER_FILES = frozenset({"tests/mutation_budgets.json", "tests/structure_budgets.json", "tests/closures.json",
                          "dev/audit/config/bugclasses.json", "tests/case_closures.json",
                          "dev/audit/rounds/round4/D6/claims.json", "dev/audit/rounds/round4/D6/claims.md"})
RESULT_HEAD = re.compile(r"^head=([0-9a-f]{40})$", re.M)
RESULT_PASS = re.compile(r"^VERDICT: PASS\s*$", re.M)


# ------------------------------------------------------------------ git
class Git:
    def __init__(self, cwd):
        self.cwd = cwd

    def run(self, *a, check=True):
        p = subprocess.run(["git", *a], cwd=self.cwd, capture_output=True, text=True)
        if check and p.returncode not in (0, 1):
            raise RuntimeError(f"git {' '.join(a[:3])}: rc={p.returncode} {p.stderr.strip()[:200]}")
        return p

    def out(self, *a):
        p = self.run(*a)
        if p.returncode:
            raise RuntimeError(f"git {' '.join(a[:3])}: rc=1 {p.stderr.strip()[:200]}")
        return p.stdout

    TEXT = ("-c", "merge.claimnotes.driver=git merge-file -q %A %O %B",
            "-c", "merge.ledgermerge.driver=git merge-file -q %A %O %B")

    def merge(self, ours, theirs, text=False):
        """(tree or None, conflict files): git's merge with the configured drivers, or with text=True the
        driver-free text merge GitHub's merge button and merge_train's recarry test make (a DIRTY head)."""
        pre = self.TEXT if text else ()
        p = self.run(*pre, "merge-tree", "--write-tree", "--name-only", "--no-messages", ours, theirs)
        lines = p.stdout.split("\n")
        if p.returncode == 0:
            return lines[0].strip(), []
        return None, sorted({x for x in lines[1:] if x.strip()})

    def commit(self, tree, *parents):
        args = ["commit-tree", tree]
        for q in parents:
            args += ["-p", q]
        p = subprocess.run(["git", *args, "-m", "merge_order sim"], cwd=self.cwd, capture_output=True, text=True,
                           env={**os.environ, "GIT_AUTHOR_NAME": "sim", "GIT_AUTHOR_EMAIL": "sim@invalid",
                                "GIT_COMMITTER_NAME": "sim", "GIT_COMMITTER_EMAIL": "sim@invalid",
                                "GIT_AUTHOR_DATE": "1700000000 +0000", "GIT_COMMITTER_DATE": "1700000000 +0000"})
        if p.returncode:
            raise RuntimeError("commit-tree: " + p.stderr.strip()[:200])
        return p.stdout.strip()

    def changed(self, base, head):
        mb = self.out("merge-base", base, head).strip()
        return sorted(x for x in self.out("diff", "--name-only", mb, head).splitlines() if x)


class Oracle:
    """Memoised merge questions over one repository."""

    def __init__(self, git, text=False):
        self.g, self.memo, self.text = git, {}, text

    def onto(self, tip, head):
        """(new tip commit or None, conflict files) of merging head onto tip."""
        k = (tip, head)
        if k not in self.memo:
            tree, files = self.g.merge(tip, head, self.text)
            self.memo[k] = (self.g.commit(tree, tip, head) if tree else None, files)
        return self.memo[k]


# ------------------------------------------------------------------ pure core
def readiness(verdict, live, carry, ciproxy_result):
    """-> (verdict_ok, verdict_why, pass_ok). `verdict` is (kind, head40, cls) or None;
    `carry(reviewed, live)` answers 'CARRY'/'FRESH-REVIEW'/'UNDECIDABLE'."""
    if verdict is None:
        vok, vwhy = False, "no-verdict"
    elif verdict[0] != "merge":
        vok, vwhy = False, f"blocked {verdict[1][:8]} {verdict[2]}".strip()
    elif verdict[1] == live:
        vok, vwhy = True, "merge@head"
    else:
        c = carry(verdict[1], live)
        vok, vwhy = c == "CARRY", f"merge@{verdict[1][:8]} {c}"
    pok = bool(ciproxy_result and RESULT_PASS.search(ciproxy_result)
               and (RESULT_HEAD.search(ciproxy_result) or [None, None])[1] == live)
    return vok, vwhy, pok


def state_of(vok, pok):
    return "ready" if vok and pok else ("near" if vok or pok else "open")


def interference(oracle, main, prs, cands, toracle=None):
    """{a: {"hard": [b...], "dirty": [b...], "soft": [(b, files, rerun)], "conf": files_vs_main}}, base[b].

    hard: clean on main with the drivers, conflicting on main+A with them (a real resolution, re-review).
    dirty: clean on main in a driver-free text merge, conflicting on main+A in one (GitHub cannot merge it,
    the train recarries: the head moves and loses its PASS; review_carry usually CARRYs the driver's output).
    """
    base = {n: oracle.onto(main, p["head"])[1] for n, p in prs.items()}
    tbase = {n: toracle.onto(main, p["head"])[1] for n, p in prs.items()} if toracle else {}
    out = {}
    for a in cands:
        tip, conf = oracle.onto(main, prs[a]["head"])
        ttip = toracle.onto(main, prs[a]["head"])[0] if toracle else None
        hard, soft, dirty = [], [], []
        for b, pb in prs.items():
            if b == a:
                continue
            if not set(prs[a]["files"]) & set(pb["files"]):
                continue  # no shared file: git's merge cannot conflict, with or without drivers
            if ttip and not tbase[b] and toracle.onto(ttip, pb["head"])[0] is None:
                dirty.append(b)
            if tip and not base[b] and oracle.onto(tip, pb["head"])[0] is None:
                hard.append(b)
                continue
            shared = sorted(set(prs[a]["files"]) & set(pb["files"]))
            if shared:
                soft.append((b, shared, any(RERUN_RE.search(f) for f in shared)))
        out[a] = {"hard": hard, "dirty": dirty, "soft": soft, "conf": conf}
    return out, base


def rank_key(n, prs, inter):
    st = {b: prs[b]["state"] for b in prs}
    hard = inter[n]["hard"]
    hard_ready = sum(1 for b in hard if st[b] in ("ready", "near"))
    soft_rerun = sum(1 for _, _, r in inter[n]["soft"] if r)
    dirty_ready = sum(1 for b in inter[n].get("dirty", []) if st[b] in ("ready", "near"))
    return (prs[n]["tier"], hard_ready, len(hard), soft_rerun, len(inter[n]["soft"]),
            -prs[n]["dependents"], dirty_ready, len(inter[n].get("dirty", [])), n)


def order(prs, inter, cands):
    def k(n):
        r = rank_key(n, prs, inter)
        return (r[0], r[1], r[6], r[2], r[7], r[3], r[4], r[5], r[8])
    return sorted(cands, key=k)


def build_batch(oracle, main, prs, ranked):
    tip, batch, left = main, [], {}
    for n in ranked:
        new, files = oracle.onto(tip, prs[n]["head"])
        if new is None:
            left[n] = "conflicts with batch tip: " + ",".join(files[:4])
            continue
        tip = new
        batch.append(n)
    return batch, tip, left


def holds(oracle, main, tip, prs, batch, base, left, toracle=None):
    rows = []
    ttip = None
    if toracle:  # the batch tip as the driver-free merge builds it, when it builds
        ttip = main
        for n in batch:
            ttip = toracle.onto(ttip, prs[n]["head"])[0] if ttip else None
    for b in sorted(prs):
        if b in batch:
            continue
        tb = toracle.onto(main, prs[b]["head"])[1] if toracle else []
        if base[b]:
            act, why = "ABSORB-NOW", "conflicts with main already: " + ",".join(base[b][:4])
        elif tb:
            act, why = "DIRTY-NOW", ("drivers resolve it, GitHub cannot: " + ",".join(tb[:4])
                                     + "; one absorb at its merge turn (train recarry), not before")
        elif oracle.onto(tip, prs[b]["head"])[0] is None:
            act, why = "HOLD-ABSORB", "batch makes it conflict: " + ",".join(oracle.onto(tip, prs[b]["head"])[1][:4]) \
                + "; absorb once, after the batch"
        elif toracle and (ttip is None or toracle.onto(ttip, prs[b]["head"])[0] is None):
            act, why = "HOLD-DIRTY", "the batch makes it DIRTY (drivers resolve it); absorb once, after the batch"
        else:
            act, why = "NO-ABSORB", "clean on the batch tip; leave its head (ruleset not strict)"
        if b in left:
            why = left[b] + "; " + why
        rows.append((b, prs[b]["state"], act, why))
    return rows


def base_conf(oracle, main, p):
    return oracle.onto(main, p["head"])[1]


def owes(p):
    w = []
    if not p["vok"]:
        w.append("verdict(" + p["vwhy"] + ")")
    if not p["pass"]:
        w.append("ciproxy PASS")
    return "+".join(w) or "-"


def stamp_advice(prs, batch):
    touch = sorted(n for n, p in prs.items() if set(p["files"]) & set(CLAIM_FILES))
    after = [n for n in touch if n not in batch]
    return touch, after


# ------------------------------------------------------------------ live read
def import_seat(checkout):
    seat = os.path.join(checkout, "tools/audit/seat")
    for d in (seat, os.path.join(checkout, "tools/release"), os.path.join(checkout, "tools/audit")):
        if d not in sys.path:
            sys.path.insert(0, d)
    import churn_guard, roster_lib, review_carry  # noqa: E401
    try:
        import merge_train
        record = merge_train.record_pr
    except Exception as e:  # the record rule is optional for the plan, never silently true
        print(f"warn: merge_train.record_pr unreadable ({e}); record PRs not separated", file=sys.stderr)
        record = lambda paths: False  # noqa: E731
    return churn_guard, roster_lib, review_carry, record


def gh_json(*a):
    p = subprocess.run(["gh", *a], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("gh " + " ".join(a[:3]) + ": " + p.stderr.strip()[:200])
    return json.loads(p.stdout)


def read_live(repo, checkout):
    cg, rl, rc, record = import_seat(checkout)
    g = Git(checkout)
    raw = gh_json("pr", "list", "-R", repo, "--state", "open", "--limit", "100", "--json",
                  "number,headRefOid,headRefName,isDraft,title")
    refs = {}
    for ln in g.out("ls-remote", "origin", "refs/heads/verdict/*", "refs/heads/ciproxy/*").splitlines():
        sha, ref = ln.split("\t")
        refs[ref] = sha
    specs = [f"+refs/heads/main:{NS}/main"]
    for p in raw:
        n, h = p["number"], p["headRefOid"]
        specs.append(f"+refs/pull/{n}/head:{NS}/pull/{n}")
        if f"refs/heads/verdict/{n}" in refs:
            specs.append(f"+refs/heads/verdict/{n}:{NS}/verdict/{n}")
        if f"refs/heads/ciproxy/{n}-{h[:8]}" in refs:
            specs.append(f"+refs/heads/ciproxy/{n}-{h[:8]}:{NS}/ciproxy/{n}")
    g.out("fetch", "-q", "--no-tags", "origin", *specs)
    main = g.out("rev-parse", f"{NS}/main").strip()
    try:
        ref = rl.reader_ref(checkout, None)
        roster = rl.show_roster(checkout, ref)
        crit, why = rl.critical_path_read(checkout, ref)
        crit = crit or set()
    except Exception as e:
        print(f"warn: roster unreadable ({e}); every PR tier 2", file=sys.stderr)
        roster, crit = {"groups": []}, set()

    def carry(reviewed, live):
        try:
            return rc.classify(checkout, reviewed, live, main)[0]
        except Exception:
            return "UNDECIDABLE"

    prs = {}
    for p in raw:
        n, h = p["number"], p["headRefOid"]
        verdict = None
        if f"refs/heads/verdict/{n}" in refs:
            for subj in g.out("log", "--format=%s", f"{NS}/verdict/{n}").splitlines():
                verdict = cg.parse_verdict(subj)
                if verdict:
                    break
        res = None
        if f"refs/heads/ciproxy/{n}-{h[:8]}" in refs:
            res = g.run("show", f"{NS}/ciproxy/{n}:RESULT.md").stdout
        files = g.changed(main, h)
        gid = rl.group_for_branch(roster, p["headRefName"] or "") or rl.group_for_pr(roster, n)
        try:
            st = cg.standing(roster, crit, {n: gid}, {}, n)
            deps = st["cp_dependents"] + st["other_dependents"]
        except Exception:
            deps = 0
        tier = rl.dispatch_rank(roster, gid, crit) if gid else rl.RANK_OTHER
        vok, vwhy, pok = readiness(verdict, h, carry, res)
        prs[n] = {"head": h, "files": files, "gid": gid, "tier": tier, "dependents": deps,
                  "draft": p["isDraft"], "record": bool(record(files)), "vok": vok, "vwhy": vwhy,
                  "pass": pok, "state": state_of(vok, pok), "branch": p["headRefName"]}
    return g, main, prs


def cleanup(g):
    for ln in g.run("for-each-ref", "--format=%(refname)", NS).stdout.split():
        g.run("update-ref", "-d", ln)


# ------------------------------------------------------------------ plan
def plan(g, main, prs, out=print):
    oracle, toracle = Oracle(g), Oracle(g, text=True)
    cands = [n for n, p in prs.items() if p["state"] == "ready" and not p["record"]]
    inter, base = interference(oracle, main, prs, cands, toracle)
    cands = [n for n in cands if not base[n]]  # a ready head that conflicts with main is not mergeable
    ranked = order(prs, inter, cands)
    batch, tip, left = build_batch(oracle, main, prs, ranked)
    out(f"MAIN {main[:10]}  open={len(prs)} ready={sum(p['state'] == 'ready' for p in prs.values())} "
        f"near={sum(p['state'] == 'near' for p in prs.values())} record={sum(p['record'] for p in prs.values())}")
    for n, p in sorted(prs.items()):
        out(f"PR #{n} {p['head'][:8]} {p['state']:5} tier={p['tier']} verdict={p['vwhy']} pass={'yes' if p['pass'] else 'no'}"
            f"{' RECORD(held-for-stamp)' if p['record'] else ''}{' DRAFT' if p['draft'] else ''} group={p['gid'] or '-'}")
    for i, n in enumerate(ranked, 1):
        k = rank_key(n, prs, inter)
        out(f"RANK {i} #{n} tier={k[0]} hard-ready={k[1]} hard-all={k[2]} soft-rerun={k[3]} soft={k[4]} "
            f"dependents={-k[5]} hard={','.join('#%d' % b for b in inter[n]['hard']) or '-'} "
            f"dirty={','.join('#%d' % b for b in inter[n]['dirty']) or '-'}")
    out("BATCH " + (" ".join(f"#{n}" for n in batch) or "(empty)") +
        f"  -> main moves once (merge_train.py batch); tip {tip[:10]}")
    for b, st, act, why in holds(oracle, main, tip, prs, batch, base, left, toracle):
        out(f"HOLD #{b} {st} {act} -- {why}")
    # PROSPECTIVE: the same order over every PR a merge verdict or a PASS already names (ready, near, or a
    # merge verdict at an earlier head), so dispatch finishes reviews/ciproxy in the order that merges cleanest.
    pros = [n for n, p in prs.items() if not p["record"] and not base_conf(oracle, main, p) and n not in batch
            and (p["state"] in ("ready", "near") or p["vwhy"].startswith("merge@"))]
    if pros:
        pi, _ = interference(oracle, main, prs, pros, toracle)
        pr_rank = order(prs, pi, pros)
        pb, ptip, pleft = build_batch(oracle, main, prs, pr_rank)
        for i, n in enumerate(pr_rank, 1):
            k = rank_key(n, prs, pi)
            out(f"PROSPECTIVE {i} #{n} {prs[n]['state']} tier={k[0]} hard-ready={k[1]} hard-all={k[2]} soft-rerun={k[3]} "
                f"soft={k[4]} hard={','.join('#%d' % b for b in pi[n]['hard']) or '-'} "
                f"dirty={','.join('#%d' % b for b in pi[n]['dirty']) or '-'} owes={owes(prs[n])}")
        out("PROSPECTIVE-BATCH " + " ".join(f"#{n}" for n in pb) +
            (" | left out: " + "; ".join(f"#{n} {w}" for n, w in pleft.items()) if pleft else ""))
    touch, after = stamp_advice(prs, batch)
    out(f"STAMP a stamp now re-points claims-for on {len(touch)} open PR(s) {' '.join('#%d' % n for n in touch) or ''}; "
        f"after this batch {len(after)}" + (" -- stamp after the drain" if touch else ""))
    return {"ranked": ranked, "batch": batch, "inter": {a: {"hard": v["hard"]} for a, v in inter.items()},
            "stamp_touch": touch}


# ------------------------------------------------------------------ replay
def t_of(iso):
    return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def replay(repo, checkout, since, until, seed, out=print, rand_n=30):
    """Rebuild, at each main move in [since, until], the ready set and what each move broke.

    History per PR: the first-parent commits of its final head (refs/pull/<n>/head), each live from
    its committer time to the next one's; a force-push loses the rewritten heads (an undercount).
    READY(t) = a merge verdict on verdict/<n> committed at or before t naming the head live at t.
    (ciproxy began 2026-12-10, so PASS is not required in the replay: a stated relaxation.)
    For each absorb (a first-parent commit of a PR whose second parent is on main), with h0 its
    first parent, m its main parent: NEEDED when merge-tree(m, h0) conflicts with drivers, else
    AVOIDABLE-BY-HOLD; LOST-VERDICT when a merge verdict named h0 before the absorb and
    review_carry.classify(h0 -> absorb head) is FRESH-REVIEW at that main.
    ORDER COUNTERFACTUAL: at each main move i (merge of A_i), the ready PRs B, clean against main
    before it, that conflict after it. An order picks, among the same ready set R_i, a sequence; its
    cost is the ready PRs a merged one newly breaks. Policies: realized, FIFO (verdict time),
    random (seeded, mean of 200), merge_order (rank_key greedy). Same R_i, same oracle, so the
    difference is the order alone.
    """
    cg, rl, rc, record = import_seat(checkout)
    g = Git(checkout)
    t0, t1 = t_of(since), t_of(until)
    moves = []
    for ln in g.out("log", "--first-parent", "--format=%H %ct %P%x09%s", "origin/main").splitlines():
        meta, _, subj = ln.partition("\t")
        sha, t, *par = meta.split()
        t = float(t)
        if t < t0:
            break
        if t <= t1:
            m = re.match(r"Merge pull request #(\d+)", subj)
            moves.append({"sha": sha, "t": t, "prev": par[0], "pr": int(m[1]) if m else None,
                          "head": par[1] if len(par) > 1 else None, "subj": subj})
    moves.reverse()
    since_q = datetime.datetime.fromtimestamp(t0 - 4 * 86400, datetime.timezone.utc).strftime("%Y-%m-%d")
    raw = gh_json("pr", "list", "-R", repo, "--state", "all", "--limit", "300", "--search", f"updated:>={since_q}",
                  "--json", "number,headRefOid,createdAt,closedAt,mergedAt,state")
    raw = [p for p in raw if t_of(p["createdAt"]) <= t1 and (not p["closedAt"] or t_of(p["closedAt"]) >= t0)]
    refs = {}
    for ln in g.out("ls-remote", "origin", "refs/heads/verdict/*").splitlines():
        sha, ref = ln.split("\t")
        refs[ref] = sha
    specs = []
    for p in raw:
        specs.append(f"+refs/pull/{p['number']}/head:{NS}/pull/{p['number']}")
        if f"refs/heads/verdict/{p['number']}" in refs:
            specs.append(f"+refs/heads/verdict/{p['number']}:{NS}/verdict/{p['number']}")
    for i in range(0, len(specs), 60):
        g.run("fetch", "-q", "--no-tags", "origin", *specs[i:i + 60])
    hist, verd, absorbs = {}, {}, []
    for p in raw:
        n = p["number"]
        if g.run("rev-parse", "-q", "--verify", f"{NS}/pull/{n}").returncode:
            continue
        chain = []
        for ln in g.out("log", "--first-parent", "--format=%H %ct %P%x09%an", f"{NS}/pull/{n}", "^origin/main").splitlines():
            meta, _, an = ln.partition("\t")
            sha, t, *par = meta.split()
            chain.append((float(t), sha, par, an))
        if p["mergedAt"]:  # its merged head's chain is on main; read it from the merge's second parent
            mv = next((m for m in moves if m["pr"] == n), None)
            if mv and mv["head"]:
                chain = []
                for ln in g.out("log", "--first-parent", "--format=%H %ct %P%x09%an", mv["head"], f"^{mv['prev']}").splitlines():
                    meta, _, an = ln.partition("\t")
                    sha, t, *par = meta.split()
                    chain.append((float(t), sha, par, an))
        chain.sort()
        hist[n] = chain
        vs = []
        if f"refs/heads/verdict/{n}" in refs:
            for ln in g.out("log", "--format=%ct%x09%s", f"{NS}/verdict/{n}").splitlines():
                t, _, s = ln.partition("\t")
                v = cg.parse_verdict(s)
                if v:
                    vs.append((float(t), *v))
        verd[n] = sorted(vs)
        on_main = lambda sha: g.run("merge-base", "--is-ancestor", sha, "origin/main").returncode == 0
        for i, (t, sha, par, an) in enumerate(chain):
            if t0 <= t <= t1 and len(par) == 2 and on_main(par[1]):
                absorbs.append({"pr": n, "t": t, "sha": sha, "h0": par[0], "m": par[1]})

    def live_at(n, t):
        h = None
        for ct, sha, _, _ in hist.get(n, []):
            if ct <= t:
                h = sha
        return h

    def merge_verdict_at(n, h, t):
        return next((vt for vt, k, vh, _ in verd.get(n, []) if k == "merge" and vh == h and vt <= t), None)

    oracle, toracle = Oracle(g), Oracle(g, text=True)
    # --- absorbs: needed vs avoidable, verdicts lost
    ab_rows = []
    for a in absorbs:
        _, tconf = toracle.onto(a["m"], a["h0"])
        conf = oracle.onto(a["m"], a["h0"])[1] if tconf else []
        a["dirty"] = bool(tconf)
        had = merge_verdict_at(a["pr"], a["h0"], a["t"]) is not None
        lost = None
        if had:
            try:
                lost = rc.classify(checkout, a["h0"], a["sha"], a["m"])[0] != "CARRY"
            except Exception:
                lost = None
        ab_rows.append({**a, "needed": bool(conf), "conf": conf, "had_verdict": had, "lost": lost})
    out(f"REPLAY {since} .. {until}: main moves={len(moves)} (PR merges {sum(1 for m in moves if m['pr'])}), "
        f"PRs={len(hist)}, absorbs={len(ab_rows)}")
    nd = sum(r["needed"] for r in ab_rows)
    dd = [r for r in ab_rows if r["dirty"]]
    out(f"ABSORBS text-conflict(DIRTY: GitHub cannot merge, train recarries)={len(dd)} "
        f"[verdict@h0 {sum(r['had_verdict'] for r in dd)}, lost {sum(1 for r in dd if r['lost'])}]; "
        f"clean in text too={len(ab_rows) - len(dd)} "
        f"[verdict@h0 {sum(r['had_verdict'] for r in ab_rows if not r['dirty'])}, "
        f"lost {sum(1 for r in ab_rows if r['lost'] and not r['dirty'])}]")
    out(f"ABSORBS needed(conflict with drivers)={nd} avoidable-by-hold={len(ab_rows) - nd}; "
        f"with a merge verdict at h0: {sum(r['had_verdict'] for r in ab_rows)} "
        f"(of which avoidable {sum(r['had_verdict'] and not r['needed'] for r in ab_rows)}); "
        f"verdict lost (FRESH-REVIEW) {sum(1 for r in ab_rows if r['lost'])}, "
        f"of which avoidable {sum(1 for r in ab_rows if r['lost'] and not r['needed'])}, undecidable {sum(1 for r in ab_rows if r['had_verdict'] and r['lost'] is None)}")
    for r in ab_rows:
        out(f"  ABSORB #{r['pr']} {r['sha'][:8]} {datetime.datetime.fromtimestamp(r['t'], datetime.timezone.utc).strftime('%m-%dT%H:%MZ')} "
            f"h0={r['h0'][:8]} main={r['m'][:8]} {'NEEDED ' + ','.join(r['conf'][:3]) if r['needed'] else ('DIRTY-ONLY' if r['dirty'] else 'AVOIDABLE')}"
            f"{' verdict@h0' if r['had_verdict'] else ''}{' LOST' if r['lost'] else ''}")
    fcache, pair = {}, {}

    def files_of(h, base):
        k = (h, base)
        if k not in fcache:
            fcache[k] = set(g.changed(base, h))
        return fcache[k]

    # --- order counterfactual: one merge per step, pairwise, not chained (a stated simplification)
    tot = collections.Counter()
    per = []
    for mv in moves:
        if not mv["pr"]:
            continue
        ready = {}
        for n in hist:
            h = mv["head"] if n == mv["pr"] else live_at(n, mv["t"] - 1)
            if h and merge_verdict_at(n, h, mv["t"] + 60) is not None:
                ready[n] = h
        ready.setdefault(mv["pr"], mv["head"])
        rd = {n: h for n, h in ready.items() if not toracle.onto(mv["prev"], h)[1]}
        if mv["pr"] not in rd or len(rd) < 2:
            continue
        base = mv["prev"]
        fl = {n: files_of(h, base) for n, h in rd.items()}
        breaks = {}   # x -> (0, driver-breaks among rd); the text level is not replayed (see ORDER line)
        for x, hx in rd.items():
            peers = [y for y in rd if y != x and (fl[x] & fl[y]) - LEDGER_FILES]
            db = []
            for y in peers:
                k = (hx, rd[y])
                if k not in pair:  # first base both heads met; reused while neither head moves (stated)
                    tip_d = oracle.onto(base, hx)[0]
                    pair[k] = bool(tip_d and oracle.onto(tip_d, rd[y])[0] is None)
                if pair[k]:
                    db.append(y)
            breaks[x] = (0, len(db))
        vt = {n: merge_verdict_at(n, h, mv["t"] + 60) or 0 for n, h in rd.items()}
        fifo = min(rd, key=lambda n: (vt[n], n))
        mo = min(rd, key=lambda n: (breaks[n][1], breaks[n][0], n))
        rnd = tuple(sum(breaks[n][i] for n in rd) / len(rd) for i in (0, 1))
        row = (mv["pr"], len(rd), breaks[mv["pr"]], breaks[fifo], rnd, breaks[mo])
        for name, v in (("realized", row[2]), ("fifo", row[3]), ("random", row[4]), ("merge_order", row[5])):
            tot[name + "_text"] += v[0]
            tot[name + "_driver"] += v[1]
        tot["steps"] += 1
        per.append(row)
        print(f"progress step #{mv['pr']} ready={len(rd)}", file=sys.stderr, flush=True)
    out(f"ORDER {tot['steps']} PR merges with >=2 ready (merge verdict at live head) and clean PRs; ready PRs the "
        f"step's merge breaks, 0(text level not replayed)/drivers(real conflict: re-resolution + re-review): "
        + " ".join(f"{k}={tot[k + '_text']:.1f}/{tot[k + '_driver']:.1f}" for k in ("realized", "fifo", "random", "merge_order")))
    for row in per:
        if any(sum(v) for v in row[2:]):
            out(f"  STEP merged #{row[0]} ready={row[1]} realized={row[2]} fifo={row[3]} "
                f"random=({row[4][0]:.2f}, {row[4][1]:.2f}) merge_order={row[5]}")
    return {"absorbs": ab_rows, "order": dict(tot), "steps": per}


# ------------------------------------------------------------------ self-test
def self_test():
    ok = fail = 0

    def check(name, got, want):
        nonlocal ok, fail
        if got == want:
            ok += 1
        else:
            fail += 1
            print(f"FAIL {name}: got {got!r} want {want!r}")

    # readiness: pure
    H, O = "a" * 40, "b" * 40
    res = lambda h, v="PASS": f"head={h}\nVERDICT: {v}\n"  # noqa: E731
    car = lambda r, l: "CARRY"  # noqa: E731
    fresh = lambda r, l: "FRESH-REVIEW"  # noqa: E731
    check("ready merge@head", readiness(("merge", H, ""), H, fresh, res(H))[0::2], (True, True))
    check("carry", readiness(("merge", O, ""), H, car, res(H))[0], True)
    check("fresh", readiness(("merge", O, ""), H, fresh, res(H))[0], False)
    check("blocked", readiness(("blocked", H, "x"), H, car, res(H))[0], False)
    check("pass other head", readiness(("merge", H, ""), H, car, res(O))[2], False)
    check("fail", readiness(("merge", H, ""), H, car, res(H, "FAIL"))[2], False)
    check("no result", readiness(("merge", H, ""), H, car, None)[2], False)
    check("state", [state_of(1, 1), state_of(1, 0), state_of(0, 1), state_of(0, 0)], ["ready", "near", "near", "open"])

    # a throwaway repository: A conflicts with B and C (B, C independent), D clean, E touches budgets with F
    d = tempfile.mkdtemp(prefix="merge_order_st.")
    g = Git(d)
    g.out("init", "-q", "-b", "main")
    g.out("config", "user.email", "t@invalid")
    g.out("config", "user.name", "t")

    def write(path, text):
        os.makedirs(os.path.dirname(os.path.join(d, path)) or d, exist_ok=True)
        with open(os.path.join(d, path), "w") as f:
            f.write(text)

    write("x.txt", "1\n2\n3\n4\n5\n6\n7\n8\n9\n")
    write("y.txt", "a\n")
    write("tests/structure_budgets.json", '{\n "k": 1\n}\n')
    g.out("add", "-A")
    g.out("commit", "-qm", "base")

    def branch(name, edits):
        g.out("checkout", "-q", "-b", name, "main")
        for p, t in edits.items():
            write(p, t)
        g.out("commit", "-qam", name)
        sha = g.out("rev-parse", "HEAD").strip()
        g.out("checkout", "-q", "main")
        return sha

    heads = {
        1: branch("A", {"x.txt": "1\nA\n3\n4\n5\n6\n7\nA\n9\n"}),
        2: branch("B", {"x.txt": "1\nB\n3\n4\n5\n6\n7\n8\n9\n"}),
        3: branch("C", {"x.txt": "1\n2\n3\n4\n5\n6\n7\nC\n9\n"}),
        4: branch("D", {"y.txt": "d\n"}),
        5: branch("E", {"tests/structure_budgets.json": '{\n "k": 1\n}\n// e\n'}),
        6: branch("F", {"tests/structure_budgets.json": '// f\n{\n "k": 1\n}\n'}),
    }
    main = g.out("rev-parse", "main").strip()
    prs = {n: {"head": h, "files": g.changed(main, h), "tier": 2, "dependents": 0, "state": "ready",
               "record": False} for n, h in heads.items()}
    oracle = Oracle(g)
    inter, base = interference(oracle, main, prs, list(prs))
    check("A blast", inter[1]["hard"], [2, 3])
    check("B blast", inter[2]["hard"], [1])
    check("D blast", inter[4]["hard"], [])
    check("E soft rerun", [(b, r) for b, _, r in inter[5]["soft"]], [(6, True)])
    check("base clean", [n for n in base if base[n]], [])
    ranked = order(prs, inter, list(prs))
    check("A last", ranked[-1], 1)
    batch, tip, left = build_batch(oracle, main, prs, ranked)
    check("batch excludes A", 1 in batch, False)
    check("batch has B C D", {2, 3, 4} <= set(batch), True)
    check("left A", sorted(left), [1])
    # cost: merge_order 1 break (A) vs A-first 2 breaks (B, C)
    rd = {n: prs[n]["head"] for n in (1, 2, 3)}

    def cost(seq):
        t, br = main, 0
        for n in seq:
            new, _ = oracle.onto(t, rd[n])
            if new is None:
                br += 1
            else:
                t = new
        return br

    check("A-first cost", cost([1, 2, 3]), 2)
    check("merge_order cost", cost(order({n: prs[n] for n in rd}, inter, list(rd))), 1)
    # tier beats blast: a critical-path A goes first even with the larger blast
    prs_cp = {n: dict(p) for n, p in prs.items()}
    prs_cp[1]["tier"] = 1
    check("cp first", order(prs_cp, inter, list(prs_cp))[0], 1)
    # hold rows
    rows = {b: act for b, _, act, _ in holds(oracle, main, tip, prs, batch, base, left)}
    check("hold A", rows.get(1), "HOLD-ABSORB")
    # null control: no interference at all -> order is by number, batch is everything, holds empty
    nul = {n: prs[n] for n in (4, 5)}
    nul5 = {**nul[5], "files": []}
    nul = {4: nul[4], 5: nul5}
    i2, b2 = interference(oracle, main, nul, list(nul))
    r2 = order(nul, i2, list(nul))
    bt2, tip2, l2 = build_batch(oracle, main, nul, r2)
    check("null order", r2, [4, 5])
    check("null batch", bt2, [4, 5])
    check("null holds", holds(oracle, main, tip2, nul, bt2, b2, l2), [])
    # stamp
    sp = {1: {"files": ["tests/golden/claimed_drift.txt"]}, 2: {"files": ["a"]}, 3: {"files": ["tests/golden/card_claimed_drift.txt"]}}
    check("stamp", stamp_advice(sp, [1]), ([1, 3], [3]))
    # driver honoured: a merge=union attribute resolves a conflict merge-tree would otherwise report
    write(".gitattributes", "u.txt merge=union\n")
    write("u.txt", "0\n")
    g.out("add", "-A")
    g.out("commit", "-qm", "attr")
    m2 = g.out("rev-parse", "HEAD").strip()
    u1 = branch("U1", {"u.txt": "1\n"})
    u2 = branch("U2", {"u.txt": "2\n"})
    tip_u, _ = Oracle(g).onto(m2, u1)
    check("union driver resolves", Oracle(g).onto(tip_u, u2)[0] is not None, True)
    write(".gitattributes", "u.txt merge=union\nv.txt merge=ledgermerge\n")
    write("v.txt", "0\n")
    g.out("add", "-A")
    g.out("commit", "-qm", "attr2")
    g.out("config", "merge.ledgermerge.driver", "cat %B > %A")
    m3 = g.out("rev-parse", "HEAD").strip()
    v1 = branch("V1", {"v.txt": "1\n"})
    v2 = branch("V2", {"v.txt": "2\n"})
    t1 = Oracle(g).onto(m3, v1)[0]
    check("driver resolves", Oracle(g).onto(t1, v2)[0] is not None, True)
    check("text mode is DIRTY", Oracle(g, text=True).onto(t1, v2)[1], ["v.txt"])
    pv = {7: {"head": v1, "files": ["v.txt"], "tier": 2, "dependents": 0, "state": "ready"},
          8: {"head": v2, "files": ["v.txt"], "tier": 2, "dependents": 0, "state": "ready"}}
    iv, bv = interference(Oracle(g), m3, pv, [7], Oracle(g, text=True))
    check("dirty blast", (iv[7]["hard"], iv[7]["dirty"]), ([], [8]))
    hv = holds(Oracle(g), m3, t1, pv, [7], bv, {}, Oracle(g, text=True))
    check("hold dirty", [r[2] for r in hv], ["HOLD-DIRTY"])
    print(f"merge_order self-test: {ok} checks, {fail} failed")
    return 1 if fail else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["plan", "replay"])
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--repo", default="tvofi/heatpump_optimizer")
    ap.add_argument("--checkout", default=DEFAULT_CHECKOUT)
    ap.add_argument("--json")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--random-n", type=int, default=30)
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.cmd == "plan":
        g, main_sha, prs = read_live(a.repo, a.checkout)
        try:
            r = plan(g, main_sha, prs)
        finally:
            cleanup(g)
        if a.json:
            json.dump({"main": main_sha, "prs": prs, **r}, open(a.json, "w"), indent=1, default=str)
        return 0
    if a.cmd == "replay":
        until = a.until or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        g = Git(a.checkout)
        try:
            r = replay(a.repo, a.checkout, a.since, until, a.seed, out=lambda m: print(m, flush=True), rand_n=a.random_n)
        finally:
            cleanup(g)
        if a.json:
            json.dump(r, open(a.json, "w"), indent=1, default=str)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
