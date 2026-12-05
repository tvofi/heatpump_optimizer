Fix review: blocked 9822eebb88580487feb1d7dadc1e09128fca4f52 main-conflict: the head no longer merges with origin/main 37086c73d8 (v10.2.0 stamp and #4013); tests/entities.py and tests/golden/claimed_drift.txt conflict

bus-nonce: fb0bf94c9f22eaca1f1143a37f2f62f8

Round 3 on #4067: a delta review from edbd6ac42c (round 2's merge verdict) to 9822eebb88. The delta covers main merges 1646741c6d, c83910a5dc and 9822eebb88. They resolve the `tests/features_plan.py` conflict and take the union of `inert_reads`.

## Block

- `git merge-tree --write-tree origin/main 9822eebb88` exits 1 (ev/merge_tree.txt). origin/main is now 37086c73d8. Since this head's base 86fe6ee5e1, main has landed the v10.2.0 stamp (d0f1058f4f) and #4013. Two files conflict:
  - `tests/golden/claimed_drift.txt`: the `claimnotes` driver refuses with `CONFLICTING CLAIMS`. The base and this branch carry `claims-for: 10.1.18`, but main's carries `10.2.0`. The branch's claims must be re-stated under `claims-for: 10.2.0`, keeping only the claims that describe this PR's own diff (claim-files.md).
  - `tests/entities.py`: a content conflict. Main added 1 line and the branch changed 35+/9-.
- Repair: merge origin/main again, resolving both files. Then re-run `tests/env_drift.py --all <merge-base>` and the scoped gate. A follow-up round reviews only that merge.

## Notes

- Note: figure-stale (round 2's only note). The body's Structure figures predate this head. At 9822eebb88, `tests/structure.py` prints `class_excess_loc 17073`, `max_class_loc 7631` and `module_excess_loc 21716`, each equal to its budget (ev/structure.txt). Carry: dismissed: paperwork on this PR's body; the budget file carries the measured figures and the train re-proves the head

## Evidence

- Delta, PR's own: I compared the PR's diff at edbd6ac42c (against merge-base 53923146b8) with its diff at 9822eebb88 (against 86fe6ee5e1). Every changed `+`/`-` line is the same except one: `tests/features_plan.py` gains one blank line, the separator before main's `R11-HOTFIX-SOLVE-COST` section, which now follows this PR's section. Every other line of that diff is a moved hunk offset or an index hash. No file was dropped or added (ev/own_diff_delta.txt).
- `inert_reads` union: `tests/closures.json` holds 1777 `inert_reads` entries at 9822eebb88, against 1776 on main 86fe6ee5. That is main's set plus this PR's one entry, a set union with nothing lost.
- Budget raises: the sizes are unchanged from round 2, and only the bases moved with main.
  - `class_excess_loc` 17028 -> 17073 (+45).
  - `max_class_loc` 7630 -> 7631 (+1).
  - `module_excess_loc` 21678 -> 21716 (+38).
  - `STRUCTURE RATCHET PASSED` at the head (ev/structure.txt).
- Raise payment: this delta adds no production line, so it creates no new payment opportunity and closes none. The question of whether the +45/+1/+38 could be paid stands as round 1/2 left it, for the mandate approval that follows. I did not re-run archscore this round.
- Seam and harness at 9822eebb88 (ev/seam_and_harness.txt):
  - `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 120 FEATURE CHECKS (PLAN SEAM) PASSED`. That is 114 at round 2 plus main's new sections.
  - `dev/audit/harnesses/r11_owner_wood_cost_saving.py` prints `RESULT summary: 0 failed []`.
- Kernels: not re-run. The delta has no `custom_components/` line of this PR's own. Main's production changes came in by merge, and round 2's kernel run covered the PR's production lines.
- CI: `merge_train.py classify 9822eebb88 --pr 4067` exited 4: `APPROVAL-OWED 9822eebb88580487feb1d7dadc1e09128fca4f52 3 budget raise(s), first tests/structure_budgets.json: class_excess_loc: 17028 -> 17073 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 1646741c6d49, not this head 9822eebb8858: an approval covers only the commit it was given on` (ev/classify.txt). Apart from the conflict, the head is judged GREEN.
- Reds: `tests / nightly-status` is red but is not in the `owed-reds` set (ev/owed_reds.txt), so no answer is owed. `gate` and `budget-raise-gate` are red only on the owed raise approval.
- Prior findings: round 2's only note (figure-stale) is paperwork, and its successor is above. Round 2 recorded no defect findings, so none remain open.
