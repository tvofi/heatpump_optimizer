Fix review: merge 98cee42b4de2b675a8c938daabc259512ce17c38
pending-ci: gate

Round 2, a delta review. TOOLING group R12-GOV-merge-classes, `git diff 3f7d68579cb12cb7a757d273b7fb2b743d705dc8 98cee42b4de2b675a8c938daabc259512ce17c38`: one automatic merge of main at 88b4b39842505cf7c2b084d1c38ee3a5de9623ee (its remerge diff is empty) and four commits of the branch's own. No pull request is open. Policy text in the group's diff, unchanged since round 1: `CLAUDE.md` rule 2 and decision 0013.

**This is not an approval of the policy change.** It must not merge without tvofi's own approving review (finding 5).

## Round 1's findings

**1. Blocking, the carry fails in the train and the tick when a merge driver prints: resolved.** Both callers now read through `git_reader` in `tools/policy/budget_raise_gate.py`, which returns stdout alone. I repeated round 1's reproduction with each program's real reader, on this repository, with its drivers installed. The approval is at 98cee42b4d, the head is a plain merge of origin/main 638ef80fdb into it, and `ledgermerge` wrote to stderr:

| reader | clean merge | head keeping the old tree | head not descending from the approval |
|---|---|---|---|
| round 1's `Train._carries_to` | refused (the defect) | refused | refused |
| `Train._carries_to` | carries | refused | refused |
| `Tick.git_read` | carries | refused | refused |
| the train the tick builds | carries | refused | refused |
| the CI check's reader | carries | refused | refused |

The failing-first arms are real. At e110ca0d15, which has the arms and no repair, `merge_train.py --self-test` and `orchestrator_tick.py --self-test` each fail exactly one check, the real-merge arm.
Carry: dismissed: resolved at this head

**2. Note: carry-text: resolved.** The `approval_carries` docstring now names `agy_cloud_admin_merge.py` `owner_approval` as the exception.
Carry: dismissed: resolved at this head

**3. Note: adjacent-caps: resolved.** The body names it as a third behaviour to know.
Carry: dismissed: resolved in the body

**4. Note: stale-main: resolved.** `Tick.owner_reviews` fetches main once per pass before it asks. Removing the fetch turns its real-merge arm red.
Carry: dismissed: resolved at this head

**5. Note: policy-source: open.** Decision 0013 still rests on a decision of tvofi's "relayed by the round-12 orchestrator". I found no entry for it in `dev/programme/RULINGS.md` on origin/main 638ef80fdb or on the roster branch, and no comment on #4546. The roster row lists #4546 as pending owner confirmation. The body says so and asks tvofi's approving review to confirm it. A review posted under a mandate would not supply that confirmation.
Carry: #4546

**6. Note: row-unmet: open.** The row's own subject, D13-s1-04, is still not built. The body puts the question to tvofi, so the row stays open after this change.
Carry: R12-GOV-merge-classes

**7. Note: body-refusal: resolved.** The body ref no longer holds a `REFUSAL` file, and the structure ratchet passes at this head and at its merge with origin/main 638ef80fdb.
Carry: dismissed: resolved at this head

## New in this round

8. Note: reader-barrier: `_own_runners` matches names. It catches a lambda, another name, a missing reader and `approval_carries(*args)`. It does not catch the function imported under another name, a `functools.partial` of it, or a local runner that is itself called `git_reader`. No caller in the tree does any of these, and the two real-merge arms test the train's and the tick's behaviour directly.
Carry: dismissed: no such caller exists

## What was run

- Finder's detector (sha1 39788a9e91f251fa8c4ef7b8f311001f8fa485e6): 5 instances at the base 3ed506859c, 1 at this head. It reads source text and cannot see finding 1.
- Fixer's companion harness, disclosed as the fixer's: owed heads accepted 1 of 4 at the base, 2 of 4 at round one (91bcdd3a88), 4 of 4 here. Wrongly accepted 0 of 5 at all three. These match the body.
- Self-tests at this head, 0 failed: `budget_raise_gate.py` 364, `merge_train.py` 973, `orchestrator_tick.py` 437. These match the body.
- My mutants of this round's lines, 9 of 9 killed. In the gate: stderr added to the reader, the CI call given a runner of its own, undecodable bytes replaced, the directory dropped. In the train: the reader put back on `run`. In the tick: the reader put back on `git`, its train left without the reader, the fetch removed, the checkout dropped. Round 1's mutants of the rule itself were not re-run, because its statements are unchanged.
- The one budget move, `inherited_excess_loc` 811 to 810, is main's: plain 88b4b39842 measures 810 with none of this branch in it. No budget rises.
- `structure.py` exit 0 at this head and merged with main. `class_ratchet.py` failed=0. `policy_lint.mjs` 0 errors. `doc_claims.py` ALL 487 checks PASSED.
- Merges with origin/main 638ef80fdb without conflict. `dev/governance/roles/` has not changed on main since the merge base.
- The group's diff touches no production file, golden, claim file, `VERSION` or release notes, so the drift, D12 and visual steps do not apply.

Not verified: `tests/entities.py` had not finished here after 30 minutes, so the body's 3340 checks passed are not confirmed; the gate runs it. The body's count of over 150 other calls through the two old runners was not re-derived. `mutation_table.py` was not run. The history of red checks between main and this head was not read here, and the gate has not run at this head.
