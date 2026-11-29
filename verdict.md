Fix review: merge 4721cd36754ee34204e4307916c8dc1bc0e5317d

bus-nonce: b9e86b8b882fd6ba99e4e69877184c47
pending-ci: gate

## Findings

- Note: round: this is the fifth review of #3907 (46cdd1f919 introduced-red, 6ade1643e2 mutation-vacuous, 8c3f64114f introduced-red, 4eb26dc4af introduced-red, now 4721cd3675). fix-review.md says a re-cut is owed from the fourth round. This head answers the fourth round's block with a manifest raise and no re-cut. Carry: dismissed: the re-cut is the orchestrator's dispatch decision, and this round's delta repairs the block
- Note: ruling-unrecorded: the commit message of d66973b406 and the body's `## Raise justification` cite "the owner's freeze ruling for #3907". It is not in `dev/programme/RULINGS.md` at origin/main d33d125f6d, and tvofi has posted no comment on the PR. This seat saw it only as the orchestrator's relay in `dispatch/fixer-repair-3907` (3828ff0b8b, line 12). The raise does not rest on the ruling. `features_freeze.py`'s docstring already allows a raise of `lines` or a new span id through budget-raise-gate ("A raise of `lines`, a new span id or a new pin merges only on the owner's approving review or under a mandate's `## Raise justification`"). Carry: dismissed: budget-raise-gate holds the merge until the owner or the mandate approves at this head; the approval at 4eb26dc4af does not carry to this head
- Note: stale-figure: the body's `## Figures` gives the block as 18 checks and says it passed 19 on a rerun. At this head it reads `ALL 24 FEATURES BLOCK PASSED` (`ev/block_head.txt`), the same count the round-3 verdict measured. Carry: dismissed: paperwork; the block passes at this head
- Note: stacked-predecessor: #3805 (R11-OUTSIDE-HONEST-DHW-RUNS) is still open at fb64bafc2d. This PR's three-dot diff against main carries #3805's code, its golden claims (`cycling_cost`, `everything_on`) and its features span, which this raise now admits. Carry: dismissed: the merge order of #3805 and #3907 is the orchestrator's; the merge train re-proves this head on current main

## Evidence

- Head measured: 4721cd36754ee34204e4307916c8dc1bc0e5317d (`ev/HEAD.txt`). The body's `## Head` names it.
- Roles drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Round 5. This is a delta review over 4eb26dc4af (fix-review.md step 12). `review_carry.py 4eb26dc4af <head>` prints FRESH-REVIEW because the delta has an authored commit.
- The delta, isolated: `git merge-tree --write-tree <head>^2 4eb26dc4af` gives tree a183a2f683. Diffed against the head, it shows two files (`ev/delta.txt`):
  - `tests/features_frozen_budgets.json`: `lines` 105810 -> 107359, and two span ids added.
  - `tests/golden/claimed_drift.txt`: the claim driver's reorder of main's `config_flow` claim against #3805's two claims. No claim is added or dropped.
- There is no production delta, so the scope is not widened. Earlier rounds' mutation, figure and harness checks carry, because the code is unchanged.
- The raise is the PR's own growth, measured exactly:
  - `tests/features.py` has 107359 lines at the head and 105810 at origin/main d33d125f6d. Three-dot numstat: 1574 insertions, 25 deletions.
  - The manifest at origin/main records 105810.
  - The two spans added are the two the freeze refused at 4eb26dc4af.
  - `features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/freeze_head.txt`). Main has not touched `tests/features.py` since the head's merge base.
- Step 14, mechanism removed (`ev/freeze_mutants.txt`):
  - Dropping the START-APPROACH span id gives `REFUSED (1 refusal(s))`.
  - Setting `lines` to 107358 gives `REFUSED (1 refusal(s))`, `107359 ... above the 107358`.
  - The raise therefore has no slack.
- Payments judged, as listed in the body:
  - Netting out the lines would delete working checks, which CLAUDE.md rule 2 forbids.
  - Compressing the text is a mechanical shape.
  - Moving to seam scripts needs two new scripts, because `--seam` homes the spans in `surface` and `plan` and the freeze refuses a span outside its home. Each script raises `script_runs_per_push` and `script_runs_full_case_pr` by 2 (the harness docstring), which is a raise on another budget plus standing CI runs on every push. It does not avoid a raise.
  - No missed payment found. The prior rounds' instruction "never re-record spans" is superseded by the harness docstring's gate path quoted above.
- The block still has teeth at this head:
  - Control: `ALL 24 FEATURES BLOCK PASSED`, rc 0.
  - Mutant `accuracy.py:1305` `if experiment or approach:` -> `if experiment:` gives `2 of 24 FEATURES BLOCK FAILED`, rc 1. The two failing checks are the COP-fold refusal and the expected-draw check (`ev/block_mut_accuracy.txt`). The line was restored.
- `PYTHONPATH=tests/hastub python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` at the head.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exits 0 at origin/main d33d125f6d, with `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`).
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- Live checks at the head are in `ev/checks.txt`, and `merge_train.py owed-reds` is in `ev/owed_reds.txt`. `budget-raise-gate` is failure: it waits for the raise's approval, which follows this verdict.
- Not re-derived by this seat: the harness-arm figures, the axis grep counts, the closures counts, `tests/entities.py`'s 2802 count and the architecture-score dS. A delta round with no production change does not reopen them, and CI's runs measure them.
- CI: `merge_train.py classify 4721cd36754ee34204e4307916c8dc1bc0e5317d --pr 3907` polled about every 65 s from 06:26Z to 06:56Z, and every read was `WAIT ... pending: gate red: none` (`ev/classify_poll.txt`). Still running at the last read: `tests / mutation-pins` shards 1 to 12, `tests / coverage`, `tests / closures`, `tests / replay` and `tests / arch-instrument`. The relay posts this verdict once `gate` is green at this head.
