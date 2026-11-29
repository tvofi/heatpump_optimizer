Fix review: merge fe593ee21eb273dd306c5adb868cdf987a6988fc

bus-nonce: b8a0fe99100b1830d9539992589b4c8a
pending-ci: gate

## Scope

- Round 7 on this PR. It is a delta review against the blocked verdict at 3eafef42 (`verdict/3897` 91b12eb6, `probe/rev-3897-fdbb508c`), whose block was `tests-red` in main's R11-OWNER-FROST-HOLD block. The last `merge` verdict was at 83fcaa71 (`probe/rev-3897-fcad7d19`). `review_carry.py 3eafef42 fe593ee2` prints `FRESH-REVIEW` (`ev/delta.txt`).
- The delta `3eafef42..fe593ee2` changes no file under `custom_components/` (0 diff lines, `ev/delta.txt`). It holds three things:
  - a2973e9d: `_fh_run`'s plan becomes `_r11ar_plan(duties, _SA_T0)`, and the features manifest is re-recorded (`ev/fixture_fix.diff`);
  - a clean merge of main d33d125f6d, whose own diff from dc6e593d touches only `tests/closures.json` among `custom_components/` and `tests/`;
  - 91b50ad1, a closures re-record that adds `frost_hold.py` to one script's closure.
- No production code moved, so steps 1 to 6 carry from rounds 5 and 6 unchanged. This round re-proves the previous block and the delta's figures.

## Notes

- Note: round: this is round 7, and from the fourth round `fix-review.md` owes a re-cut. Rounds 5 to 7 were blocked only by main merges: a conflict, a freeze refusal, and main's fixture under this branch's step tick. Round 5 returned `merge` on the code. Whether to re-cut is the orchestrator's call. Carry: dismissed: round-count note for the orchestrator; no code defect was found this round

## Findings

- Follow-up: M2 is the round-5 open item, the cycle-side `tail_lock` left unpinned. This delta does not change it, and it keeps its existing carry. Carry: R11-ARBITER-PLANT

## Evidence

- RESULT head=fe593ee21eb273dd306c5adb868cdf987a6988fc prior-head=3eafef42fc024b822a5407f2f79840bdb6a149b2 scope=delta round=7
- RESULT prior block resolved. The frost block (`features_block.py`, bounded from `R.section("R11-OWNER-FROST-HOLD: ...")` to the next `R.section`, with the prelude derived at this head, `ev/preludeF.py`) gives `ALL 67 FEATURES BLOCK PASSED`, rc=0 (`ev/blockF_head.txt`). The body's 67 is re-derived.
- RESULT failing-first control: reverse-applying a2973e9d's `tests/features.py` hunk at this head brings back the round-6 crash. The run ends rc=1 after 41 `ok` lines with `AttributeError: 'types.SimpleNamespace' object has no attribute 'prices'` (`ev/blockF_head_oldfixture.txt`).
- RESULT mutant: replacing `frost_hold.gate`'s `held.frost_holding = _active(held, inp)` with `= False` gives `21 of 67 FEATURES BLOCK FAILED` (`ev/blockF_mutant_frost_off.txt`). Six of the failures are `frost hold, real coordinator: ...` checks driven through `_fh_run`, so the new fixture keeps those checks live under the step tick's re-cut. Restored afterwards; `git status` was clean.
- RESULT `tests/features.py` has 106833 lines at the head, matching `features_frozen_budgets.json` `lines` 106833. `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/features_freeze_check.txt`).
- RESULT merge-tree: clean against origin/main a07ed5fb1a, rc=0 (`ev/merge_tree.txt`). The `LEDGER-MERGE` driver unions `tests/structure_budgets.json`.
- RESULT VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched three-dot against merge base d33d125f6d (`ev/version_budgets.txt`).
- RESULT structure budgets, three-dot: `class_excess_loc` +14 and `max_class_loc` +13, the same raise rounds 5 and 6 judged under mandate 6893738184. `module_excess_loc` falls 21607 -> 21594 and `seam_cut_total` falls 413 -> 412 (`ev/version_budgets.txt`). `budget-raise-gate` is red only on the owed approval of that raise.
- Not re-run: the full `tests/features.py`, the finder harnesses, the mutation table and the body's mutation proof. The delta writes no production line. CI's `tests / fast` and `tests / mutation` at this head are the authority for the full scripts.
- RESULT classify: WAIT at every poll from 07:28 to 07:58 UTC, `pending: gate red: none` (`ev/classify_poll.txt`, `ev/classify_final.txt`). Waiting stopped at 30 minutes per the brief; the relay posts this verdict once CI is green at this head.
- RESULT owed reds: `budget-raise-gate` (job 141267286654) lists 5 raises against merge base d33d125f6d: `ci_budgets` `script_runs_full_case_pr` 68 -> 70 and `script_runs_per_push` 56 -> 58, `features_frozen_budgets` `lines` 105810 -> 106833, and `structure_budgets` `class_excess_loc` +14 and `max_class_loc` +13. It ends `REFUSED: tvofi's approval is on 83fcaa719837, not this head fe593ee21eb2`. That is the owed approval, which follows this verdict. Of those raises, this delta moves only `lines` (106836 -> 106833, a fall). The aggregate `gate` red follows it. `tests / nightly-status` is red, but it is not in the owed set (`ev/owed-reds.txt`).
