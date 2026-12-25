Fix review: blocked 3f7d68579cb12cb7a757d273b7fb2b743d705dc8 carry-runner: Train._run and Tick.git append stderr to the merge-tree output, so four of the five gates refuse a clean merge of main whenever a merge driver prints
pending-ci: gate

Round 1. TOOLING group R12-GOV-merge-classes, measured at 3f7d68579cb12cb7a757d273b7fb2b743d705dc8 against merge base 3ed506859c7eb4922c8154e888eacd2f318eee49, and merged with origin/main 88b4b39842. No pull request is open. Policy text in this diff: `CLAUDE.md` rule 2 and decision 0013.

## Blocking

**1. The carry does not work in the merge train or the tick on a merge that ran a driver.**

`approval_carries` (`tools/policy/budget_raise_gate.py`) documents its runner as `git(*args) -> (rc, stdout)` and compares the whole `git merge-tree --write-tree --no-messages` output with the head's tree id. Two of its three callers do not pass such a runner:

- `tools/audit/seat/merge_train.py` `_run` returns `out + err`. It serves `policy_gate`, `raise_hold`, `policy_approval_due` and `admit_add` through `_carries_to`.
- `tools/audit/seat/orchestrator_tick.py` `Tick.git` returns `r.stdout + r.stderr`. It serves `owner_reviews`.

`.gitattributes` gives `tests/closures.json`, `tests/structure_budgets.json`, `tests/mutation_budgets.json` and others the `ledgermerge` driver, and the two claim files `claimnotes`. `ledgermerge` prints `LEDGER-MERGE: resolved ...` on stderr, and the session-start hook installs the drivers. The tree id then has driver text behind it and never compares equal.

Measured on this branch itself, approval at 3f7d68579cb12cb7a757d273b7fb2b743d705dc8, head = a plain `git merge origin/main` of it with the drivers installed (exit 0, no conflict):

| runner | result |
|---|---|
| `budget_raise_gate._git_try` (the CI check) | carries |
| the same, drivers replaced by the plain text merge | carries |
| `Train._run` | refused: "is not 3f7d68579cb1 merged automatically onto 88b4b3984250" |
| `Tick.git` | refused, same text |
| control: `Train._run`'s rc with stdout only | carries |

A second shape, a branch raising one cap of `tests/structure_budgets.json` while main tightens a distant one: the CI check carries it, `Train._run` refuses it. That is the budget raise this rule is for. So CI passes and the train stops at `raise_hold`, asking for the approval the change says is no longer needed.

It fails closed: no wrong approval is accepted. It blocks because it defeats the body's first sentence and #4546 at four of the five gates named, on files that most pull requests adding a tracked file change (this one changes `tests/closures.json`).

No check sees it. The train and tick self-tests answer the git reads from stubs (`carry_fixture`, `carried_git`) that return a bare tree id, and the companion harness runs only the CI program, in a scratch repository with no driver. All three self-tests pass with the defect present.

Reproduce from a worktree at the head with `tests/hastub`, `tests`, `tools/policy` and `tools/audit/seat` on the path, the drivers installed, and M = the merge of origin/main into the head:

```
run = lambda *a: merge_train.Train._run(["git", *a])
budget_raise_gate.approval_carries(HEAD, M, "origin/main", run)                         # (False, ...)
budget_raise_gate.approval_carries(HEAD, M, "origin/main", budget_raise_gate._git_try)  # (True, ...)
```

Owed: both callers hand over stdout alone (sharing one runner would do), and a failing-first arm that drives each caller's real runner over a real merge whose driver writes to stderr.
Carry: R12-GOV-merge-classes

## Notes

2. Note: carry-text: the `approval_carries` docstring says it is asked "by every gate that judges an owner approval against a head". `agy_cloud_admin_merge.py` `owner_approval` judges one and passes no `carries`. The body discloses this; the docstring should too. The barrier cannot see it, because it looks for `commit_id` comparisons and not for an `approval(` call without the argument.
Carry: R12-GOV-merge-classes

3. Note: adjacent-caps: when main moves a cap on the line next to the raised one, the approval does not carry in either setting. With the driver the patch context differs; with the text merge CI uses, it conflicts. This is the stated rule and it fails closed. The body could name it as a third behaviour to know.
Carry: dismissed: follows the stated rule and refuses safely

4. Note: stale-main: `Tick.owner_reviews` reads `origin/main` without fetching it first, where `_carries_to` fetches. With an older ref a clean merge reads as edited (measured on a scratch repository). It affects a report line only.
Carry: R12-GOV-merge-classes

5. Note: policy-source: decision 0013 now records "tvofi's decision of 2026-12-24, relayed by the round-12 orchestrator". I found no entry for it in `dev/programme/RULINGS.md` on origin/main or on the roster branch, and no comment on #4546. The roster row lists #4546 as pending owner confirmation, not to be acted on until tvofi or the contract moves. The body says this openly. The change must not merge without tvofi's own approving review, and a mandate-posted one would not supply the missing confirmation.
Carry: #4546

6. Note: row-unmet: the roster row's own subject, D13-s1-04 (one sentence in `fix-review.md` naming the exempt merge classes), is not built. The body puts the question to tvofi. The row stays open after this change.
Carry: R12-GOV-merge-classes

7. Note: body-refusal: the body ref holds a `REFUSAL` file: the review packet refused the head merged with main on `tests/structure.py`. At origin/main 88b4b39842 that merge passes the structure ratchet, exit 0, so the refusal does not reproduce now. The packet should be re-run at the next head.
Carry: R12-GOV-merge-classes

## What was run

- Finder's detector (sha1 39788a9e91f251fa8c4ef7b8f311001f8fa485e6): 5 instances at the base, 1 at the head. The one left is `policy_approval_due`, which asks the carry in the same expression. It reads source text, so it cannot see finding 1.
- Fixer's companion harness, disclosed as the fixer's: owed heads accepted 1 of 2 at the base and 2 of 2 at the head, wrongly accepted 0 of 3 at both.
- Self-tests, base then head, all 0 failed: `budget_raise_gate.py` 320 then 359, `merge_train.py` 962 then 972, `orchestrator_tick.py` 428 then 431. These match the body.
- Mutants, 6 of 6 killed: the `policy_gate` citation line back to the exact comparison, the tree comparison, the patch comparison and the ancestor test each removed, the tick back to the exact comparison, and the fetch of main removed. I did not re-run the fixer's full list of 78.
- My own attack harness on the rule, 14 shapes, each answered as expected. Refused: a binary edit, one undecodable byte for another, a mode change, a rename, a whitespace edit, a merge of an unlanded branch, a union-attribute merge, a file marked `-diff`, a merge with strategy `ours` over a lowered cap, a stale main ref and a missing head. Carried: two successive merges, main moved past the head, the same tree re-parented. No shape was wrongly accepted.
- `policy_lint.mjs`: 0 errors. `dev/governance/roles/` has not changed on main since the merge base.
- The diff touches no production file, golden, claim file, budget file, `VERSION` or release notes, so the drift, D12 and visual steps do not apply. It merges with origin/main without conflict.

Not verified: `tests/entities.py` had not finished here when this was published. The body's 536 unpinned sites and the history of red checks were not re-derived here; the gate has not run at this head.
