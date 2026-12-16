Fix review: merge 416ae3a447d1ac93f1b071d118a1f7c209c2a58a

bus-nonce: d6586ef2cef7fa7310ff8ae3c2e780ce

Round: second (delta re-review of `git diff 56d0de39ffad3e57a11f4cdb0c7727bd4097ef0a 416ae3a447d1ac93f1b071d118a1f7c209c2a58a`, later-rounds rule 2026-11-09). The scope was not widened: the delta's production change is AST-identical, so it puts no reviewed behaviour at risk.

## Prior block resolution

- Prior block `metric-gamed: tests/structure.py module_excess_loc` (verdict/4296 at 56d0de39ff): resolved. `720cad3b0d` restores main's wrapping. The `optimizer.py` AST is identical at 56d0de39ff, 720cad3b0d and the head (`ast.dump` comparison). `tests/structure.py` at the head reads `module_excess_loc=21607`, `class_excess_loc=16588`, `methods_over_150=14` and `functions_cc_over_15=25` (`ev/structure-head.txt`). That matches the prior reviewer's restored measurement: 21604, plus the 3 lines of the `trajectory` re-wrap at base 5130 that it left in place. The budget file no longer carries a re-wrap payment. It raises `module_excess_loc` 21573 -> 21607 (+34) against main, and nothing else moves except `recorded_at` (three-dot against merge base `0e8b08c803ef`). The commit message of `9c299eeff9` gives the reason. The PR body carries `## Raise justification` with `Architecture score: dS +0.0000 NULL`, under mandate 7761231887.
- Prior note `doc-claim` (how-it-works rounds): resolved by `7d38a945b5`. The text now states up to six space-and-hot-water rounds, then up to three re-pricing passes with space held, then the last plan ships. This matches `range(_DESCENDED_PRICING_ROUNDS + 3)` with `_DESCENDED_PRICING_ROUNDS = 6`.

## Findings

- Note: body-stale: under its shape bullets and in `## Raise justification`, the body lists "drop two unused weather locals in `_optimize_space_only`" as a LOC payment. The three-dot production diff against merge base `0e8b08c803ef` contains no `_optimize_space_only` change. Its real payments are the `_MULTI_START_SOLVES` comment (11 lines), the `_space_breach_due` helper inline and the `_avoid_priced_switches` edits, so that payment is not in the tree. The raise figure (+34, re-measured) is unaffected. Carry: dismissed: paperwork in the PR body; the measured raise is re-derived at the head

## Evidence

- Head: `416ae3a447d1ac93f1b071d118a1f7c209c2a58a` (`ev/HEAD.txt`), re-read from the PR API before this verdict. The delta is in `ev/delta.diff`: `optimizer.py` (formatting only), `docs/how-it-works.md` and `tests/structure_budgets.json`.
- CI: `merge_train.py classify 416ae3a447d1ac93f1b071d118a1f7c209c2a58a --pr 4296` printed `APPROVAL-OWED ... module_excess_loc: 21573 -> 21607 ... no decisive review by tvofi` (rc 4, run twice). Per the brief, the head is judged GREEN. `gate` is red only through `FAIL budget-raise-gate / budget-raise-gate` (gate job 153351917521 log). An earlier `pr-contract / pr-contract` failure (10:25Z) was superseded by a success at 10:39Z. `tests / nightly-status` is red, but it is not in the `owed-reds` set. `review_packet.py render` refused `head-ready` and `required-red` only because its classify read used GraphQL (HTTP 403 in this session).
- Step 14 on the raise. I judged each payment the body lists:
  - Re-wrap: refused. Reverted, as above.
  - `_coopt_due` inline: re-measured here (`ev/inline-coopt-due.txt`). The head with the helper inlined reads `module_excess_loc=21602` and `FAIL functions_cc_over_15 26 > 25`, so the body's claim holds.
  - Shared `_build_result` keywords, folding the all-off loop (the off-arm byte-identity row of the approved design), and a new module that would import back from `optimizer.py`: each refusal is sound.
  - Payment hunt: the only removable lines in the added code are the duplicated `kept_score`/`cand_score` fallback expressions in `_self_priced_descent`, two lines that a helper would not shorten. I found no missed payment that improves the code.
  - The +34 is earned by new functionality (`_self_priced_rounds`, `_self_priced_descent`, `_coopt_due`, `wood_temps`), net of real deletions.
  - CI `arch-score / arch-score` (job 153347281801): `Architecture score: dS +0.0000 NULL` / `PASS: dS +0.0000 NULL, no gate metric rose`.
- Step 1 (mutation): the production AST has not changed since 56d0de39ff, where the prior reviewer killed m1 to m4 on `tests/features_plan.py`, so those kills carry. The round note's `vacuous_probe.py` at this head printed `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`). `tests / mutation` is green at this head.
- Kernels: `cloud-setup.sh --kernels python3 tests/features_plan.py` (`PYTHONPATH=tests/hastub`) printed `ALL 347 FEATURE CHECKS (PLAN SEAM) PASSED` under each kernel and `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels-summary.txt`). This closes the sweep the prior verdict left to this review.
- Steps 4 and 5: the three-dot diff against `0e8b08c803ef` leaves `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` untouched.
- Step 13: `git merge-tree --write-tree origin/main 416ae3a447d1ac93f1b071d118a1f7c209c2a58a` exits 0 (clean).
- Step 6 (D12 matrix): unchanged from the reviewed head, because the production AST is identical. The prior review did not block on it.
