Fix review: blocked 6c618e018eb24836d29f9e213632fdd8c9f738eb test-red: the laundering null control in tests/entities.py fails at this head because the main merge left tests/features.py 2 lines under the manifest cap

bus-nonce: c32fbf54866a591ef33c06030ce35a8c
pending-ci: gate

Round 2. This is a delta review over reviewed head 272427ac6cf7048249aac55ae639bd42d16cbba2, done from a detached worktree at 6c618e018eb24836d29f9e213632fdd8c9f738eb. The new merge base with main is 39c91a61a1.

## Block

- `tests / fast (3.14, 2/4)` fails at this head on one check in tests/entities.py: "null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry ...". The job ends `1 of 2828 ENTITY CHECKS FAILED` and `>>> FAILED: python3 tests/case_select.py run tests/entities.py --sample`. That check is part of this PR's freeze section. It also turns `gate` red.
- Cause, reproduced (ev/laundering_repro.txt): the main merges brought in #3845, which moved checks out of tests/features.py. At this head tests/features.py has 105518 lines, but tests/features_frozen_budgets.json still has `lines` 105520. The check plants 2 lines (`_FFZ_PLANT`) and expects the re-recorded manifest to be a `lines` raise. 105518 + 2 = 105520 is not above the cap, so `file_raises` reports only the `spans` raise and the check's `any(": lines:" in r ...)` is false.
- Control (ev/laundering_repro_rerecorded.txt): I re-recorded `lines` down to 105518, which the check itself calls routine. The same probe then reports both raises, and `features_freeze.py --check` still prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. At 272427ac6c the file and the manifest were equal (105520), which is why that head was green.
- There are two possible repairs. One is to re-record the manifest's `lines` to the head's `wc -l`. The other is to make the probe plant enough lines to exceed `_FFZ_MAN["lines"]` whatever the headroom. The second is sounder: the freeze allows tests/features.py to shrink, so any later merge that moves checks out would turn this check red again.

## Red checks

- `tests / fast (3.14)` (owed-reds set). Note: root-cause-detectable: the red came from the hand-resolved merge db884f190 (a conflict on tests/features.py) and the merges pushed after it. Running the freeze section of tests/entities.py, or `tools/pr/prepr.sh`'s scoped gate, on the merged head before the push would have shown it.
- `tests / nightly-status` is red as it was at the previous head. It is not in the owed-reds set, so it needs no answer.

## Evidence

- RESULT review_carry: `review_carry.py 272427ac6c 6c618e018eb24836d29f9e213632fdd8c9f738eb` prints `FRESH-REVIEW` because db884f190 is not the automatic merge of its parents. Its resolution moves main's new `opt_config=getattr(self, "opt", None),` line from `_PaCoord` in tests/features.py into `_PaCoord` in tests/plants.py, and removes the conflicted copy (git diff of the auto merge-tree against db884f190).
- RESULT own-diff: the PR's diff against each merge base is identical at both heads for every file except three (ev/own_diff_compare.txt). tests/features.py differs only by the moved `opt_config` line (ev/features_owndiff_delta.txt), tests/plants.py by the same line, and tests/closures.json by one doc_claims timing that main already carries (ev/closures_owndiff_delta.txt). There is no custom_components/ delta of the PR's own, so the review is not widened.
- RESULT byte-identity (ev/byte_identity.txt): all 61 non-import top-level statements in tests/plants.py at the head appear verbatim in tests/features.py at the new merge base 39c91a61a1, the opt_config line included. None of them is still bound in tests/features.py at the head.
- RESULT freeze: `features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze_head.txt). The manifest's `lines` is 105520 and `wc -l tests/features.py` is 105518.
- RESULT merge: `git merge-tree --write-tree origin/main 6c618e018eb24836d29f9e213632fdd8c9f738eb` exits 0 against origin/main 39c91a61a1.
- Role contract: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- CI: I polled `merge_train.py classify 6c618e018eb24836d29f9e213632fdd8c9f738eb --pr 3973` from 20:23 to 20:53 UTC. Every run printed `WAIT 6c618e018eb24836d29f9e213632fdd8c9f738eb pending: gate red: none` (ev/classify.txt, ev/classify_final.txt). Read from the check-runs API, the required `gate` run has already concluded failure (id 142131582468) and `tests / fast (3.14, 2/4)` failure (id 142130882468), with `tests / closures` still in progress. The block above does not depend on classify's result: I reproduced the red locally.
- Previous verdict's finding: the residual on condition 4's ast.dump copy predicate is unchanged by this delta and is carried again below.

## Findings

- Residual: condition 4 recognises a copy only when its ast.dump matches. A copy that differs only in the names of the imported aliases it reads passes the guard. tests/features_plan.py's `_dhw_ctx` and `_hsr_opt` remain such copies. Carry: dismissed: outside the approved design's same-text copy predicate; an instrument proposal for round-end triage beside the design's section 8 binder proposal
