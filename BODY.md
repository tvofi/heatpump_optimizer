An owner approval now follows a pull request to a new head when the pull request's own diff has not changed. Until now five gates compared the approval's commit with the head exactly, so a plain merge of `main` made the owner approve the same diff again.

**This changes policy.** `CLAUDE.md` rule 2 and decision 0013 said the approval must be on the head. Both now say it may also carry to it. The decision is tvofi's of 24 December 2026, as this group's brief relays it. I found no entry for it in `dev/programme/RULINGS.md` and no comment on #4546, so the approving review on this pull request is where it gets confirmed.

Closes #4546

**The rule** is `approval_carries` in `tools/policy/budget_raise_gate.py`. All three must hold, and anything that cannot be read does not carry:

- the head descends from the approved commit;
- the head's tree is git's automatic merge of that commit onto the `main` it now sits on;
- the pull request's patch is the same at both, line numbers and blob ids apart.

**Who asks it:** the `budget-raise-gate` check, `merge_train.py`'s policy gate, policy post, queue admission and raise hold, and `orchestrator_tick.py`'s stale-review line.

**Alternatives not taken:**

- `app_approve.sh --carry`, the rule for a reviewer's verdict. It lets a bot-subject commit write a budget file, and a subject and author are text anyone who can push may write. An approved raise could then grow after the approval. CI also restores only the `.py` graders from the base, so the shell script would have been the pull request's own copy.
- Comparing the patch alone. It ignores line numbers, so it accepts a change moved to other code with the same context. A self-test arm covers this.

**Two behaviours to know:**

- `policy_approval_due` leaves a carried approval alone only when it cites the mandate in use. Otherwise the policy gate would refuse it at the merge, so the train posts a new one, as today.
- `agy_cloud_admin_merge.py` calls `approval` without the carry and stays on the exact head. It was not among the five gates, and it runs with the ruleset switched off.

**One budget row moves down.** `inherited_excess_loc` goes from 811 to 810 in `tests/structure_budgets.json`. #4918 landed that drop without recording it, and the review packet refuses every head, plain `main` included, until the table holds it. No budget rises.

**Not built, and why**

- **D13-s1-04: which merge classes need no fix-review verdict.** It still reproduces: no policy sentence names the record, absorb or dependabot lanes as exempt. The group's row says the choice is the owner's, and I found no ruling, so `fix-review.md` is unchanged. Question for tvofi: which of `record/*`, `handoff/selftest-absorb` and dependabot pull requests may merge on their approving review alone? The sentence would read "A `record/*`, `handoff/selftest-absorb` or dependabot pull request needs no fix-review verdict; its approving review stands in", less any class not exempted. That file is 2 tokens under its cap, so the sentence needs a matching cut.
- **#4645, who pushed `verdict/<pr>` and `probe/ci-*`.** This no longer reproduces at the base. `merge_train.py` `_verify_ciproxy_sig` refuses a receipt without a valid signature, and `agy_cloud_admin_merge.py` `verify_app_verdict` requires the approver App's own comment naming the reviewed head.
- **#4645, retiring the ruleset switch-off.** The rulings of 23 December 2026 order admin merges with the ruleset disabled, so retiring it would contradict them. The other routes, a bypass actor or the receipt as a required check, are GitHub settings only the owner changes. Question for tvofi: keep the switch-off, or replace it with one of these?
- **#4597** is accepted as it is while a mandate is in force, and is closed.

## Head

91bcdd3a88a37f43c74eae47fb61e79e91e60de4

Cut from 3ed506859c7eb4922c8154e888eacd2f318eee49, with `main` at 88b4b39842505cf7c2b084d1c38ee3a5de9623ee merged in. The base readings below are from the first of these; `main` changed none of the three programs in between.

## Approval

Owed: tvofi's approving review, for `CLAUDE.md` and `dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md`.

## Mutation proof

The new line that decides, reverted to the exact comparison:

`PROOF tools/audit/seat/merge_train.py:3557 LINE_REVERT: killed by tools/audit/seat/merge_train.py, which the diff changed; green on the head and on an inert edit`

It was taken at 17bb3aea34; that line has not changed since. I also applied every mutant `tools/audit/seat/mutant_run.py --list` draws on the changed production lines, one self-test each: 57 of 57 killed in `budget_raise_gate.py`, 6 of 6 in `orchestrator_tick.py`, 15 of 15 in `merge_train.py`. Nine survived a first pass and each got an arm. One of those was a real hole: a mandate cited only by an approval that does not carry would have counted.

## Null control

At the base the companion harness refuses the merged head: it accepts 1 of the 2 heads it owes. At this head it accepts 2 of 2. Both trees refuse all three heads that must be refused: one more line of the branch's own, a line smuggled into the merge of `main`, and a bot-subject commit raising another budget.

The finder's detector reads 5 exact-head comparisons at the base and 1 here. The one left is in `policy_approval_due`, which asks the carry in the same expression; the detector knows only the older helper names. The finder's `probe.py` calls `approval` without the new argument, so it reads the same at both ends. The companion harness covers that case.

## Figures

- companion harness, owed heads accepted 1 of 2 at the base and 2 of 2 here, wrongly accepted 0 of 3 at both: `python3 -I dev/audit/harnesses/r12_4546_approval_carry.py`, the base with `--tree` naming an export of it
- the finder's detector, 5 instances at the base and 1 here: `$EXPORT/harnesses/N-approval-rebuy/detect.py` (sha1 39788a9e91f251fa8c4ef7b8f311001f8fa485e6, from `refs/heads/r12pre/find/D14-k1`)
- `359 checks, 0 failed`, 320 at the base: `python3 tools/policy/budget_raise_gate.py --self-test`
- `972 checks, 0 failed`, 962 at the base: `python3 tools/audit/seat/merge_train.py --self-test`
- `431 checks, 0 failed`, 428 at the base: `python3 tools/audit/seat/orchestrator_tick.py --self-test`
- unpinned sites 474 before and 474 after, no production file in scope: `python3 tests/mutation_table.py --scope changed --base origin/main`
- `ALL 3340 ENTITY CHECKS PASSED`: `python3 tests/entities.py`
- other comparisons of a review's commit in `tools/`, 2, each on the self-test's allow list with its reason: `python3 tools/policy/budget_raise_gate.py --self-test`

The history of red checks between `main` and this head was not read here; the pull request's own check reads it.

## Red checks

none

## Forward-carry

n/a: the carry check reads the round-11 roster, which does not hold this group. The two questions for tvofi are under "Not built, and why" above, and #4645 stays open.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
