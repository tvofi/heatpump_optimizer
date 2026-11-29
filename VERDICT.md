Fix review: merge ea503a33147bccdb227140c8ec1babac3d40785e

bus-nonce: ef2d91dc96ea387555e4058a75b6cef1

## Round

This is the fifth review round of #3882, counting the verdicts on review/3882 (87e29eb0, d8f660ba and 20172e18 blocked; f3ddc6f4/abd5f0bc merge at 809ae0c7). Its scope is the delta 809ae0c7..ea503a33. `review_carry.py 809ae0c7 ea503a33` prints `FRESH-REVIEW` because 7d5ee558 is not the automatic merge of its parents (ev/review_carry.txt). A re-cut is not owed, because the last verdict was `merge`.

## Evidence

- Head: the PR head is `ea503a33147bccdb227140c8ec1babac3d40785e` (`git ls-remote origin refs/pull/3882/head`). Merge base with origin/main: 1059c04a8b. The role contracts are current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Delta, by comparing the PR's own three-dot diff at 809ae0c7 (base 265e061f) with the diff at this head (base 1059c04a). Six files change: `custom_components/heatpump_optimizer/pump_arbiter.py`, `tests/features.py`, `tests/features_frozen_budgets.json`, `tests/structure_budgets.json` and two new killed_by pins (`frost_hold.py/_active.BOOLOP.294fc7ba`, `_active.GUARD_OFF.294fc7ba`). The only production delta is the a536e987 resolution against main's #3883 (ev/pump_arbiter_interdiff.txt). Three changes come from it. `ArbiterState` gains main's `served`. `desired` keeps `_hold_floor_c(inp) if frost else _space_target(..., settle=_settle(...))`. `_arbitrate` calls main's `_note_served(held, inp, served, now)` before `desired(..., frost=held.frost_holding)`, and `_note_served` calls the renamed `ran_kw`. This reads as a faithful union of both sides.
- RESULT frost-hold block at head (`features_block.py` with markers `R.section("R11-OWNER-FROST-HOLD` .. `R.section("duty-switch restart learning, part A`, prelude from `--emit-prelude`): `ALL 67 FEATURES BLOCK PASSED`, the T11 check included (ev/frost_block_head.txt).
- RESULT mutants on the delta lines, one at a time on the head worktree, file restored after each. Frost block 67 checks; main's STEP-KICK block 12 checks (markers `# --- R11-OWNER-STEP-KICK: the step-start kick` .. `# --- R11-SEAM-learners: one freeze predicate`):
  - `_note_served(...)` dropped from `_arbitrate`: frost `1 of 67 FEATURES BLOCK FAILED`, T11 alone (`held (None, 25) | not held (None, 25)`). This reproduces the body's T11 mutation proof.
  - `_hold_floor_c(inp) if frost` to `if False`: frost block fails (the first 6 FAIL lines read: the Tuya and GCHV hold rows and four floor checks, e.g. `55 != 25.0`). The body states 8 of 67; I read only the first 6 lines and did not re-count the total.
  - `_note_served` moved after `_command` (order of the union): frost block passes, and STEP-KICK `1 of 12 FEATURES BLOCK FAILED` (`STEP-KICK end to end ...`). The resolution's order is load-bearing and pinned.
  - `settle=` replaced by `None` in the merged `desired` line: STEP-KICK `1 of 12 FEATURES BLOCK FAILED`.
  - `ran_kw(inp)` replaced by `None` in `_note_served`: STEP-KICK raises `TypeError` (killed). The frost block passes.
  - Null control, a comment-only edit: `ALL 67 FEATURES BLOCK PASSED`.
- Outside the delta: dropping the `and not frost` term of `desired`'s feedback guard passes the frost block. That line is unchanged since the 809ae0c7 merge verdict and carries the pinned `desired.BOOLOP.5c818d6f` / `GUARD_OFF.5c818d6f` (killed by `tests/features.py`). I did not run the whole of `tests/features.py` under that term-drop. It is outside this round's delta (fix-review.md step 12).
- RESULT `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, `max_class_loc 7754 <= 7754`, `module_excess_loc 21607 <= 21607`. Against main 1059c04a's table (21590, 7753) this is the same +17 / +1 raise the body justifies. The body's latest stated pair (21627 -> 21644 over 9ffb388f) belongs to the 581d10e0 head and is labelled as such.
- RESULT `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. I did not re-derive the manifest figure 105810 (main 105273 + 537) line by line. The check holding is the figure's own instrument.
- RESULT `python3 tools/audit/archscore/score.py --diff <merge base>`: `coord_footprint 2533 -> 2534  -0.0006`, as the body states.
- RESULT `budget-raise-gate / budget-raise-gate`: success at this head, every run.
- Claim files: the three-dot diff adds the one `config_flow` line to `tests/golden/claimed_drift.txt`, unchanged since the last verdict, and does not touch `card_claimed_drift.txt`. I did not re-run `env_drift.py --all`: this host's baseline worktree add failed (`baseline worktree add failed ... exit 129`), and no golden-relevant line is in the delta.
- VERSION, `manifest.json` and the `RELEASE_NOTES.md` heading: `git diff <merge base>...HEAD` over the three is empty.
- Merge with main: `git merge-tree --write-tree origin/main ea503a33` exits 0 against origin/main 81301a74 (ev/merge_tree.txt).
- RESULT CI: `merge_train.py classify ea503a33147bccdb227140c8ec1babac3d40785e --pr 3882` printed `WAIT ... pending: gate`, then `GREEN ea503a33147bccdb227140c8ec1babac3d40785e pending: none red: none`, rc 0 (ev/classify.log).
- Forward-carry: the body's four carries are routed. `carry_audit` at the head reads `5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)`. Carry 2 (T11) is built in this delta and verified by the `_note_served` mutant above.

## Red checks

- `gate` (owed set) went red once at this head, run 141207979428: `FAIL run(s) [46218505263] at this head are still being judged; their gate decides`. Run 46218505263's own `gate` (141209363605) then concluded success, and every later `gate` run at this head is success. This is an ordering red with no defect behind it, so no cheaper detector applies.
- `tests / nightly-ha (2025.2.0)`, `tests / nightly-ha (stable)` and `tests / nightly-status` are red, but none is in `merge_train.py owed-reds`, so none is owed or blocks.

## Findings

none
