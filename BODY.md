R11-RECARRY-HEAD-RULE closes the two open halves of the head-move carry (PC-1113-10, PC-1113-19; roster db492eae):

1. **`## Head` at a recarried head now goes through `review_carry.py`'s rule.** `checkPrBody` (`tools/policy/policy_lint.mjs`, `carriedHead`) passes a head that the body does not name, and that is no autofix chain, when `review_carry.py <named> <head>` prints CARRY for a commit `## Head` names. The candidates are the head's commits outside origin/main (`git rev-list <head> --not origin/main`) that the section names, by the same rule the direct check uses (a full SHA or its 7-character prefix), so there is no second SHA grammar; `app_approve.sh --carry` beneath it does the `git ls-remote` branch-tip check against pr-contract's own `origin`. Any other exit (FRESH-REVIEW, cannot decide, program missing) keeps the refusal, with the carry's reason appended. pr-contract restores `tools/audit/seat/review_carry.py` from the base, like every other program policy_lint spawns. `tests/entities.py`'s `_PCR` rule enumerates those programs, and it now includes this one.
2. **The stale-checkout check.** `train.sh` (launch and `add`) and `remerge_main.sh` fetch origin main into the checkout their tools run from, then ask `pr_args.sh`'s `pr_tools_fresh`, the rule and `HPO_ALLOW_STALE_TOOLS` override that `open_pr.sh` and `update_pr.sh` already use. A refusal is `train.sh: REFUSE: STALE CHECKOUT …` (rc 2) or a single `REMERGE FAILED <pr> at fresh: …` line, the shape merge_train.py reads, and comes before the reset and merge.

Decisions. I kept `app_push.sh --recarry`'s head note: it records which head the recarry made and whether prepr ran, and pr-contract no longer depends on it. Deleting it would add churn to app_push.sh's self-tests and gain nothing. The alternative of re-rendering the body at every bot or recarry head (merge-main.yml, or a recarry PATCH) lost: it adds a second writer that can race the seat's own body edit. The carry predicate already answers the question, so asking it adds no second copy. `train.sh` fetches with plain git, unretried: by that point the seat venv's python3 is first on PATH, and the self-test stubs that interpreter. A transient failure refuses the launch with its reason, and the caller relaunches. `train.sh --self-test` now runs from a throwaway clone of a local bare origin, so it never fetches this repository, and a branch behind main does not refuse its own self-test.

Carry 0: both halves are built here. (1) `## Head` at a recarried head goes through `review_carry.py`'s rule, and the control is the agreement pair over built commit chains in `tests/entities.py` (`_recarry_head_fixture`, next to `_autofix_head_fixture`). (2) `grep -c pr_tools_fresh tools/audit/seat/train.sh tools/audit/seat/remerge_main.sh` prints 0 and 0 at the base and 2 and 2 at the head.

## Head

`79d4057c1e8f79a937e443f5cba868f669eb8fcf` (fix head `8405e1e9f089c999deb54e251facd4dd45587350`, then main merged in at `83d09e508b`, the fixture's `.resolve()` at `c547643d16`, and the closure repair below; origin/main `d33d125f6d4c12a100041afb96dec3a21d8f1a81` at `2026-11-29T06:38:02Z`, `git merge-tree --write-tree origin/main HEAD` clean).

Closure repair. `tests/entities.py`'s `_recarry_head_fixture` runs `tools/audit/seat/review_carry.py`, which sat inside the `tools/audit/seat/` INERT prefix, so CI's `closures` job was UNDER-SCOPED on it and closures-autofix ended skip-merge-failed (INERT and read). The file joins `tests/closure.py`'s `INERT_EXCEPT`, the route `topic_grammar.py` took, and `tests/closures.json`'s `tests/entities.py` entry now lists it. The recording was merged in two steps (`closure.py merge --partial --allow-failures`, the route the merge's own refusal names, #1071), because the run's one failing check was the classification check this merge satisfies; a plain `./tests/derive_closures.sh --single tests/entities.py` then recorded it at exit 0 and set the entry's `rc` back to 0.

## Mutation proof

- `carriedHead` call replaced by `{ why: 'mutant' }` in `policy_lint.mjs`, fixture re-run: `FAIL pr-contract's \`## Head\` and review_carry.py agree on every built recarry chain …`. Restored, it passes. The fixture's own mutant arm, review_carry.py deleted from the tree, refuses the clean recarry.
- `python3 -I tools/audit/seat/remerge_main_selftest.py --mutant=remergefresh`: 3 failed (`a checkout behind origin/main by a commit under tools/pr refuses …`, `... and under tools/audit/seat alike`, `HPO_ALLOW_STALE_TOOLS=1 names the stale tools in a NOTICE …`).
- `train.sh` with its `# mut:trainfresh` line deleted, `--self-test`: `train.sh: REFUSE: self-test: the checkout's freshness misjudged: … |add: 0 ran …`. The stale launch and `add` both run the child.
- Unpinned sites: `carriedHead`'s `--not origin/main` bound only saves cost, not correctness. The `names_main` arm shows review_carry.py itself answers FRESH-REVIEW for a commit on main, so widening the range changes no verdict.
- Diff mutants (`MUTANT_CMD`): the only added `.py` lines outside `tests/` and `dev/` are `tools/audit/seat/remerge_main_selftest.py`, the self-test itself. The production changes are shell and `.mjs`, whose mutants are the three listed above, so prepr's step was left unset.

## Null control

- Baseline `policy_lint.mjs` (from a59a1b0) on the same built chains: the clean recarry and the unpushed clean recarry are refused (contract rc 1) where review_carry.py prints CARRY (rc 0). This disagreement is the defect. At the head the two agree on all five arms.
- `remerge_main_selftest.py`: origin/main ahead only under `docs/` is no refusal and the remerge pushes. `train.sh --self-test` arm 12: the same for a launch.
- The finding's own harness at both ends: `grep -c pr_tools_fresh tools/audit/seat/train.sh tools/audit/seat/remerge_main.sh` prints 0 and 0 at a59a1b0 (`git show a59a1b0:<f> | grep -c pr_tools_fresh`) and 2 and 2 at the head.

## Figures

- `python3 -I tools/audit/seat/remerge_main_selftest.py`: `10 checks, 0 failed`.
- `bash tools/audit/seat/train.sh --self-test`: `train.sh self-test: ok (… a checkout behind origin/main under tools/ refuses)`.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`, run at this head under `./tests/derive_closures.sh --single tests/entities.py --record-only --out-dir D`: `ALL 2803 ENTITY CHECKS PASSED`, exit 0, the two R11-RECARRY-HEAD-RULE checks among them (`ok pr-contract's \`## Head\` and review_carry.py agree on every built recarry chain …`, and its mutant arm).
- `PYTHONPATH=tests/hastub python3 tests/closure.py check --in-dir D --partial` over that recording: `closure: committed closures cover every file this run touched`, exit 0. Null control: the same `--single` at `c547643d` (before the `INERT_EXCEPT` entry) ended `closure: files on the INERT list are actually read by tests: tools/audit/seat/review_carry.py`, exit 1.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`, `tests/harness_headers.py`: rc 0. Those two ran at `8405e1e9`, where `tests/closure.py select` at the merge base read `MODE: SCOPED`. At this head the same command reads `MODE: FULL` (reason: `tests/closure.py changes the gate itself`), which leaves the full suite to CI.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

- `tests / closures` at `e8ceb243`: UNDER-SCOPED, `tests/entities.py` reads `tools/audit/seat/review_carry.py` and its closure did not list it. Cheaper detector: one exists and was not in this branch's path — `tools/pr/prepr.sh` step 6d's `ci_predict.py` (self-test-reads / UNDER-SCOPED arm) predicts it locally in seconds against minutes of CI, and the repair is the one above. No new countermeasure: the detector exists, state (b) for that head. Carry: dismissed: the existing detector covers it

## Forward-carry

none

## Friction

none
