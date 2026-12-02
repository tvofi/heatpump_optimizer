Re-anchors the machinery target so it stops refusing at origin/main itself. At 95e30c6d40 the target scheduled 430 (295 merges past anchor b3831ff64eca, 48 down per 290) while main measured nonproduction_merges 454, so every non-production pull request carried a red required `governance / policy-docs`, and C8 refused it a merge verdict (#4010 is blocked on that alone).

This takes the round-start step that `dev/governance/rules/ratchet-budgets.md` names under *A target, not a record*. It records `nonproduction_merges` down 478 -> 454, which is what `python3 -I tools/audit/machinery_ratchet.py --measure --head origin/main` prints at 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc. It also moves `anchor` to that commit. `step` (48), `every_merges` (290), `exemptions`, the band and the churn cap are unchanged. A later anchor is a raise (`budget_raise_gate.py`: a moved anchor), approved by the owner 2026-12-02 under mandate 6893738184. Lowering the cap is a down move.

## Head

`2d9c00268cdfcbf8eee2f8d9ceed2ec1b2cbed9e`

## Mutation proof

Measured with `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head <sha>`. Each perturbation is a throwaway commit on the head:

- old anchor b3831ff64eca restored: `FAIL target nonproduction_merges 454 <= 406 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`, rc=1
- cap 448 (measured less band less one): `FAIL nonproduction_merges 454 <= 448 + band 5` and `FAIL target nonproduction_merges 454 <= 448 + band 5 (0 merge(s) past anchor 95e30c6d40ec, 48 down per 290)`, rc=1
- cap 453 (one below measured): passes, rc=0, because the band of 5 absorbs it. The check compares against cap + band, so the first failing cap is 448.

At the head: `ok   target nonproduction_merges 454 <= 454 + band 5 (0 merge(s) past anchor 95e30c6d40ec, 48 down per 290)`, rc=0.

## Null control

The unmodified tree (origin/main 95e30c6d40 as its own candidate) fails: `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`, rc=1.

## Raise justification

Payments tried: none of them pays, so the anchor moves.
- Production merges cannot be manufactured. The window counts merges, and only landed production work lowers nonproduction_merges.
- No non-production merge can be removed, because the window is main's first-parent history.
- The owner's exemption needs a measured improvement of more than 20% in CI time, completion time, right-first-time or token usage. This change claims none.
- step and every_merges are kept, so the decline restarts at the same rate from the new anchor.
Architecture score: dS +0.0000 NULL

## Architecture score

`python3 -I tools/audit/archscore/score.py --diff origin/main 2d9c00268cdfcbf8eee2f8d9ceed2ec1b2cbed9e` prints dS +0.0000 NULL. The change is config only, and no gate metric rises.

## Figures

none

## Red checks

- `budget-raise-gate / budget-raise-gate`: this red is expected. The anchor move is the raise this pull request makes (`dev/governance/config/machinery_target_budgets.json: anchor`), and the check stays red until the owner's approving review at the head (decision 0013, mandate 6893738184). No cheaper detector exists, because the red is the gate working as designed and not a defect.

## Forward-carry

none

## Friction

none
