---
name: steward
description: Driving a pull request in this repository to green, where the general rules would act wrongly
---

# Stewarding a pull request here

Read this before acting on a CI failure or a review comment. It states only
where this repository differs from the general rules; everything not named
here is unchanged, and nothing here loosens a prohibition.

## S1 A red claim, closure or pin check is a bot's job, not yours

IF `fast` fails with `INHERITED CLAIMS`, `closures` prints `UNDER-SCOPED`, or
`mutation` refuses unpinned sites, THEN follow `dev/governance/rules/ci-autofix.md`
(do not duplicate a bot repair while its job reports repairing).

**Read the job's summary line, not its tick.** Green covers both "repaired,
commit coming" and "nothing was owed", and `autofix_repair_failed` in
`tests/closure.py` decides red. Once red, no commit is coming and the rule
against repairing it yourself lapses.

EXAMPLE BAD: emptying the claim file and pushing while the job is still
running. GOOD: reading the summary, seeing `changed`, and waiting for it.

## S2 A conflicted pull request is not red — it cannot run

IF the pull request is `DIRTY`, THEN no workflow fired and there is no result
to read. Confirm with the `merge-tree` check in `dev/governance/rules/claim-files.md`,
merge `origin/main` locally (with its `claimnotes` merge driver installed) and push.

This happens without anyone touching your branch: a merge to the default
branch that moves a claim file flips every open pull request at once.

## S3 Key on the mode line, never the count

IF the scoped selection prints a mode line, THEN follow `CLAUDE.md` rule 1
(key on the mode line, never the count).

## S4 Never move a version

IF a change would touch versioned files, THEN stop and follow `CLAUDE.md` rule 4.

## S5 Leave the claim files alone unless you are claiming

IF your branch moves no fixture, THEN follow `dev/governance/rules/claim-files.md`
and leave both claim files untouched.

## S6 Take no lease by hand for a gate run

IF a local run selects `tests/stress.py`, THEN let `tests/run.sh` take the
gate lease; it does, around that run alone. Holding it by hand is
`.claude/rules/gate-scoping.md`'s; a `stress.py` run outside `run.sh` takes
none, and `dev/audit/README.md` wraps it.

## S7 Merge, never rebase, and never force-push

IF you are updating a branch from the default branch, THEN merge. A rebase
invalidates the head a reviewer measured and every checkout of it.

## S8 A red check owes an answer in the body

IF your branch turned any check red, THEN follow `dev/governance/rules/defect-root-cause.md`
("Enforcement") and `dev/governance/roles/fix-review.md` step 11. The one
required check is `gate`, red whenever a unit is, so answer the units
`pr-contract` lists (`tests / closures`) and each
`code-scanning alert <n> (<rule id>)`, not `gate`.

`delivery-status` is not required. PENDING a row is ordinary; only OVERDUE is a stopped batch. Read its list, or `tests/delivery_status.py --emit`.

## S9 Never re-gate an unchanged head

IF a terminal result already exists at this head, THEN it is the result. Re-run
a job only under the narrow conditions the general rules allow, and never to
see whether it comes out differently.

## S10 Create the commit, then write the body, then push, then confirm

IF a fix also needs the pull-request body corrected, THEN create the commit
first, write the body against the SHA it already has, push last, and check the
head's own checks afterwards.

`pr-contract` runs last in `ci.yml`, on `synchronize`, and reads the body as it stood at push time.
Push before correcting the body and the job measures the stale one.

Both orders leave exactly one failed run. The difference is WHERE, and that is
the whole reason for this order:

* push, then edit — the failure lands on the commit that is your head, and the
  pull request carries it while it is under review;
* edit, then push — the body edit fires an `edited` run against the head of that
  moment, which is the one you are abandoning, so the failure lands on a commit
  that is never the head again.

Measured here at two heads: an `edited` run failing on the outgoing commit
within seconds of a `synchronize` run passing on the incoming one.

A commit's SHA is assigned when the commit is MADE, not when it is pushed --
a cherry-pick assigns it locally too -- so `## Head` can always be written
before the push. What cannot is writing it before the commit exists.

The race is detectable, not preventable, so confirm rather than assume: read
the check runs on the head you just pushed, not on the pull request as a whole.
A failure on an earlier commit is expected and harmless; one on the head is not.

The same applies to a push you did not make. An autofix commit (S1) is a
`synchronize` event, and your body then names the head before the bot's commit.
`pr-contract` accepts it; fix `## Head` only if red.

EXAMPLE BAD: push, then update the body, then explain the red run on your head.
GOOD: commit, read the SHA, write the body, push, then read that head's checks.
