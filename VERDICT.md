Fix review: merge f1b16daea54f1e4a9de77a4a6d55db4b0c8982da

bus-nonce: 812e60d6a454d3fa01d92ab3401b3cef

## Round

First round (review scope full, no prior reviewed head).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main f1b16daea54f1e4a9de77a4a6d55db4b0c8982da` exit 0 (tree 1c6a3bab0f); origin/main is the merge base 95e30c6d40, behind 0.
- RESULT roles-current: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty.
- RESULT measure at main: `python3 -I tools/audit/machinery_ratchet.py --measure --head origin/main` prints nonproduction_merges 454, target 430, merges_past_anchor 295, window 580, head 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc. The body's 478 -> 454, 430 and 295 re-derive.
- RESULT check at head: `--check --base origin/main --head HEAD` rc=0: `ok target nonproduction_merges 454 <= 454 + band 5 (0 merge(s) past anchor 95e30c6d40ec, 48 down per 290)`; churn 27944 <= 34898 + band 3636.
- RESULT mutant old-anchor (anchor restored to b3831ff64eca): rc=1, `FAIL target nonproduction_merges 454 <= 406 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`. This matches the body.
- RESULT mutant cap 448: rc=1, both the cap line and the target line FAIL. This matches the body.
- RESULT mutant cap 478 kept with the new anchor (my own plant, under step 14): rc=0. `--check` alone would also pass an anchor move that skipped the record-down. The record-down in this PR is therefore needed for the target to bind at 454, and the anchor move is caught only by budget-raise-gate. That gate is the designed control for a raise, so this is not an instrument defect.
- RESULT null control: origin/main 95e30c6d40 as its own candidate gives rc=1, `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca ...)`. This matches the body.
- RESULT archscore: `score.py --diff origin/main HEAD` gives `Architecture score: dS +0.0000 NULL`. This matches the body.
- RESULT budget-raise-gate (job 143621030758): `RAISE dev/governance/config/machinery_target_budgets.json: anchor: 'b3831ff6...' -> '95e30c6d...'`, `REFUSED: no decisive review by tvofi`. This is the raise the body declares. The gate is not in `merge_train.py owed-reds`, so no `## Red checks` answer is owed, and the review_packet `red-unanswered` signal is moot. `tests / nightly-status` is red and is also outside owed-reds.
- RESULT step 5: the three-dot diff touches only dev/governance/config/machinery_budgets.json, dev/governance/config/machinery_target_budgets.json and dev/programme/delivery/4012.md. VERSION, the manifest, RELEASE_NOTES.md, custom_components/, tests/golden and both claim files are untouched.
- RESULT step 4: no fixture or claim file moved. `env_drift.py --all` was started and killed at its timeout (Exit 143) before it reported, so it gave no result here. Nothing in the diff can move a fixture.
- RESULT step 14 payments: the raise justification lists the payments tried (manufacturing production merges, removing non-production merges, the owner's exemption). I found no missed payment: the window is main's first-parent history and the diff changes no code. step and every_merges are unchanged, so the decline restarts at the same rate.
- RESULT step 6 class: the claim is one seam (the target anchor of one ratchet), so no enumeration rule is owed.
- RESULT finder's harness: none is named (packet). The harness is `machinery_ratchet.py --check` itself. I ran it at both ends: the base fails (null control) and the head passes.
- Note: paperwork: `machinery_target_budgets.json` `_recorded` still says "step is 10% of the recorded cap, rounded half up". At the new cap of 454 that gives 45, but step stays 48. Keeping 48 is a faster decline and therefore stricter, and the body says step is kept deliberately. Only the recorded sentence is stale. Carry: dismissed: paperwork, step 48 is stricter than the rule's 45 and the body states it is kept
- Note: owner approval: the body says the owner approved the anchor raise on 2026-12-02 under mandate 6893738184. I cannot confirm that from the tree. budget-raise-gate holds the merge until the owner's approving review at this head, so this verdict does not stand in for that approval. Carry: dismissed: evidence, not a finding

## Red checks

- RESULT classify: `merge_train.py classify f1b16daea54f1e4a9de77a4a6d55db4b0c8982da --pr 4012` exit 1: `RED f1b16daea54f1e4a9de77a4a6d55db4b0c8982da pending: none red: gate`. The verdict states this red; it does not block on it (C5: the red is not in the code, tests or harness).
- `gate` (job 143630109429) prints `FAIL tests: no run at this head judged base 'main'` and the same for codeql, governance, hassfest and validate. It also lists `budget-raise-gate / budget-raise-gate: failure` and `pr-contract / pr-contract: failure`. It is an aggregate: when it ran, those lanes had not concluded (tests / closures and governance / instrument-self-tests were in_progress, CodeQL queued).
- `pr-contract` (job 143624338845) prints `FAIL closed: no run at this head owns a finished codeql unit for base 'main' after 600 s`. This is a wait timeout on a CodeQL run that was still queued. It says nothing about the PR body or the diff.
- Note: root-cause-unrecorded: pr-contract: the red is a CodeQL queue wait that ran past the 600 s limit of `codescan_wait.py`. pr-contract is itself the cheapest detector. No root-cause answer is recorded in the body. Carry: dismissed: CI queue timing, not a defect of this diff; pr-contract re-evaluates once CodeQL finishes at this head
- `budget-raise-gate`: `REFUSED: no decisive review by tvofi`. This is the declared raise's approval, which is owed after this verdict. It is outside `owed-reds`.

## Findings

none
