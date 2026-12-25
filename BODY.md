An owner approval now follows a pull request to a new head when the pull request's own diff has not changed. Until now five gates compared the approval's commit with the head exactly, so a plain merge of `main` made the owner approve the same diff again.

**This changes policy.** `CLAUDE.md` rule 2 and decision 0013 said the approval must be on the head. Both now say it may also carry to it. The decision is tvofi's of 24 December 2026, as this group's brief relays it. I found no entry for it in `dev/programme/RULINGS.md` and no comment on #4546, so the approving review on this pull request is where it gets confirmed.

Closes #4546

**The rule** is `approval_carries` in `tools/policy/budget_raise_gate.py`. All three must hold, and anything that cannot be read does not carry:

- the head descends from the approved commit;
- the head's tree is git's automatic merge of that commit onto the `main` it now sits on;
- the pull request's patch is the same at both, line numbers and blob ids apart.

**Who asks it, and how it reads git:** the `budget-raise-gate` check, `merge_train.py`'s policy gate, policy post, queue admission and raise hold, and `orchestrator_tick.py`'s stale-review line. All of them read git through one runner, `git_reader` in the same file, which returns standard output only. The first round let each caller bring its own. The train's and the tick's put error output behind the answer, so a clean merge of `main` that ran one of this repository's merge drivers was refused in four of the five gates. A self-test now refuses a caller that brings its own runner, and the train and the tick are each tested over a real merge whose driver writes to stderr. The tick also fetches `main` before it asks, because an old `main` made a clean merge read as edited.

**Alternatives not taken:**

- Making `Train._run` and `Tick.git` themselves return standard output only. Over 150 other calls go through them, many of which report git's or gh's error text to the reader, and none has this defect: the train's other `merge-tree` calls switch the drivers off or read only the first line.
- `app_approve.sh --carry`, the rule for a reviewer's verdict. It lets a bot-subject commit write a budget file, and a subject and author are text anyone who can push may write. An approved raise could then grow after the approval. CI also restores only the `.py` graders from the base, so the shell script would have been the pull request's own copy.
- Comparing the patch alone. It ignores line numbers, so it accepts a change moved to other code with the same context. A self-test arm covers this.

**Three behaviours to know:**

- `policy_approval_due` leaves a carried approval alone only when it cites the mandate in use. Otherwise the policy gate would refuse it at the merge, so the train posts a new one, as today.
- `agy_cloud_admin_merge.py` calls `approval` without the carry and stays on the exact head. It was not among the five gates, and it runs with the ruleset switched off.
- When `main` changes the line next to a changed budget line, the approval does not carry, because the pull request's patch then has other context. That is the rule as stated, and it refuses safely.

**One budget row moves down.** `inherited_excess_loc` goes from 811 to 810 in `tests/structure_budgets.json`. #4918 landed that drop without recording it, and the review packet refuses every head, plain `main` included, until the table holds it. No budget rises.

**Not built, and why**

- **D13-s1-04: which merge classes need no fix-review verdict.** It still reproduces: no policy sentence names the record, absorb or dependabot lanes as exempt. The group's row says the choice is the owner's, and I found no ruling, so `fix-review.md` is unchanged. Question for tvofi: which of `record/*`, `handoff/selftest-absorb` and dependabot pull requests may merge on their approving review alone? The sentence would read "A `record/*`, `handoff/selftest-absorb` or dependabot pull request needs no fix-review verdict; its approving review stands in", less any class not exempted. That file is 2 tokens under its cap, so the sentence needs a matching cut.
- **#4645, who pushed `verdict/<pr>` and `probe/ci-*`.** This no longer reproduces at the base. `merge_train.py` `_verify_ciproxy_sig` refuses a receipt without a valid signature, and `agy_cloud_admin_merge.py` `verify_app_verdict` requires the approver App's own comment naming the reviewed head.
- **#4645, retiring the ruleset switch-off.** The rulings of 23 December 2026 order admin merges with the ruleset disabled, so retiring it would contradict them. The other routes, a bypass actor or the receipt as a required check, are GitHub settings only the owner changes. Question for tvofi: keep the switch-off, or replace it with one of these?
- **#4597** is accepted as it is while a mandate is in force, and is closed.

## Head

98cee42b4de2b675a8c938daabc259512ce17c38

It holds `main` at 88b4b39842505cf7c2b084d1c38ee3a5de9623ee, and was cut from 3ed506859c7eb4922c8154e888eacd2f318eee49, where the base readings below were taken. "Round one" is 91bcdd3a88a37f43c74eae47fb61e79e91e60de4, the head this repairs.

## Approval

Owed: tvofi's approving review, for `CLAUDE.md` and `dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md`.

## Mutation proof

The CI check's call, reverted to the caller's own runner:

`PROOF tools/policy/budget_raise_gate.py:861 LINE_REVERT: killed by tools/policy/budget_raise_gate.py, which the diff changed; green on the head and on an inert edit`

The deciding lines in the train and the tick are added lines, so I mutated those by hand, one self-test each: 23 of 23 killed over the three files. Giving either program its old runner back reddens its real-merge arm: "_carries_to, the train's real reader over a real merge whose driver writes to stderr" and "owner review, real git with a driver on stderr: merged". Removing the tick's fetch of `main` reddens the second one too.

The first round's 78 mutants were not run again. They sit on the rule itself, which this round leaves alone apart from where it gets its runner.

## Null control

At round one, with the two new arms and no repair, each self-test had exactly one red: its real-merge arm. The companion harness now sends the merge of `main` through a driver that writes to stderr, and asks the train and the tick as well as the CI check. It accepts 1 of the 4 heads it owes at the base, 2 of 4 at round one and 4 of 4 here. All three trees refuse all five heads that must be refused.

The finder's detector reads 5 exact-head comparisons at the base and 1 here. The one left is in `policy_approval_due`, which asks the carry in the same expression. It reads source text, so it could not see this round's defect; the companion harness does.

## Figures

- companion harness, owed heads accepted 1 of 4 at the base, 2 of 4 at round one and 4 of 4 here, wrongly accepted 0 of 5 at all three: `python3 -I dev/audit/harnesses/r12_4546_approval_carry.py`, the other two with `--tree` naming an export
- the finder's detector, 5 instances at the base (first round's reading) and 1 here: `$EXPORT/harnesses/N-approval-rebuy/detect.py` (sha1 39788a9e91f251fa8c4ef7b8f311001f8fa485e6, from `refs/heads/r12pre/find/D14-k1`)
- `364 checks, 0 failed`, 359 at round one: `python3 tools/policy/budget_raise_gate.py --self-test`
- `973 checks, 0 failed`, 972 at round one: `python3 tools/audit/seat/merge_train.py --self-test`
- `437 checks, 0 failed`, 431 at round one: `python3 tools/audit/seat/orchestrator_tick.py --self-test`
- `MUTATION TABLE PASSED (empty scope)`: `python3 tests/mutation_table.py --scope changed --base origin/main`
- structure ratchet, exit 0: `python3 tests/structure.py`
- `ALL 487 checks PASSED`: `python3 tests/doc_claims.py`
- class ratchet, `failed=0`: `python3 tests/class_ratchet.py`
- `ALL 3340 ENTITY CHECKS PASSED`: `python3 tests/entities.py`
- callers of `approval_carries` in `tools/`, self-tests apart, with a runner of their own: 0; the planted ones are all caught: `python3 tools/policy/budget_raise_gate.py --self-test`, the "readers" arms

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
