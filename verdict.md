Fix review: blocked d2f8c28c37f127c4a70d812945ddbefa4ef18364 metric-gamed: dev/audit/config/scopes.json D5 ledger.max_units 4500 -> 4513 is not earned at this head: s7 reads 4484 and fits 4500, and the one seat over the cap is s8 at 4502, which a re-cut fits under 4500

bus-nonce: 3c695725df06b78763c9765942dff4e2

## Block

`7a33d92149` raises D5's `ledger.max_units` in `dev/audit/config/scopes.json` from 4500 to 4513. Its commit message and the body's `## Red checks` justify the raise from seat `s7`: s7 holds only `tests/features.py`, it cannot be re-cut further, and it measured 4513 units at `fe81fc49`, so the cap was set to exactly that with no padding. At this head that justification is false, because the last main merge (`d2f8c28c37`, over origin/main `aa8f3a2fe3`) shrank `tests/features.py`. The figures are measured with worktrees at both ends.

- `text_ledger.py --dim D5 units tests/features.py | wc -l`: 4449 at the merge base `aa8f3a2fe3`, 4484 at the head (`ev/d5_units_features.txt`). s7 is under 4500 at the head.
- `check_scopes.py --repo .` at the head (cap 4513): rc=0, `ok D5 ... s7:1f/0loc/4484u, s8:51f/0loc/4502u` (`ev/check_scopes_head.txt`).
- Null control, the same head with the cap reverted to 4500: rc=1, `FAIL D5`. The seat over the cap is **s8** (4502), not s7 (`ev/check_scopes_revert.txt`).
- At the merge base: rc=0, s8 at 4496 (`ev/check_scopes_base.txt`). This PR's own growth puts s8 over the cap: `tests/doc_claims.py` 244 -> 247 and `tests/features_plan.py` 119 -> 122 (`ev/s8_units.txt`).
- The missed payment (fix-review.md step 14) is the one the cap's own `_rule` prescribes: "a seat that grows past it is re-cut here, never sampled" (tvofi 2026-11-13). s8 holds 51 files over three globs, so unlike s7 it can be re-cut. One example, measured: the cap stays at 4500 and the `tests/features_*` glob moves from s8 to s10. `check_scopes.py --repo .` then reads rc=0, `s7 4484u, s8 4321u, s10 2300u` (`ev/recut.diff`, `ev/check_scopes_recut.txt`). Which seat should take the glob, given each seat's theme, is the fixer's choice; the example only shows that a re-cut fits.

The repair: revert `7a33d92149` (cap back to 4500), re-cut D5's s8 in `scopes.json` so that every seat fits under 4500, and then re-run `check_scopes.py --repo .`, `check_scopes.py --repo . --self-test` and `dev/audit/harnesses/owner_only_channel.py` at the new head. Also correct the body's `## Red checks` line about the cap raise.

## Scope

This is a later round. The last `merge` verdict was at `71e3f1eb58`. The last review, at `a508539974`, was blocked on the D5 `instrument-self-tests` red. `review_carry.py a508539974 d2f8c28c37` prints `FRESH-REVIEW` ("not the automatic merge of its parents"). So this round is the delta (fix-review.md step 12): `88259a7372` (an automatic merge), `fe81fc497c` (the bot's mutant pins), `b87acb77f6` (the ninth merge, with a resolution), `7a33d92149` (the cap raise), `19bb4d9b7b` and `f9ac372298` (merges with no resolution), and `d2f8c28c37` (main merge, resolution in `tests/features_frozen_budgets.json`). The production delta since `a508539974` (`coordinator.py`, `inputs.py`, `plan_step.py`, the card, the manifest) is main's alone: no resolution touches `custom_components/` (`git show --remerge-diff`). So the review was not widened beyond the fault hold's mutant re-run below.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main d2f8c28c37` rc=0. origin/main is `aa8f3a2fe3`, which is the merge base.
- RESULT classify: `merge_train.py classify d2f8c28c37 --pr 3872` exits 4: `APPROVAL-OWED ... 2 budget raise(s), first tests/features_frozen_budgets.json: lines: 106526 -> 107127 (a cap went up) ... tvofi's approval is on cb91f625fd36, not this head` (`ev/classify_final.txt`). The head is judged GREEN. `governance / instrument-self-tests` reads success at this head (`ev/review-packet.md`), so the previous round's block no longer reproduces in CI; the block above is the step-14 judgement of the repair that cleared it.
- RESULT resolutions (`ev/remerge_diffs.txt`):
  - `b87acb77f6`, `docs/architecture.md`: main's `inputs` wording, with `fault_hold` kept in the module list.
  - `b87acb77f6`, `tests/features_plan.py`: T2x stays and is followed by main's `R11-SEAM-inputs-freshness` section, both kept.
  - `d2f8c28c37`, `tests/features_frozen_budgets.json`: `lines` 107127. That equals `wc -l tests/features.py` at the head, which is main's 106526 plus this PR's +601.
  - `features_freeze.py --check` at the head: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - `tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`.
- RESULT version: `VERSION` (10.1.13), `manifest.json`, `RELEASE_NOTES.md` and `tests/golden/card_claimed_drift.txt` are untouched three-dot. `claimed_drift.txt` adds only the `config_flow` claim line, and its `claims-for: 10.1.13` equals `VERSION`.
- RESULT mutants: `python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py HEAD`, run in a worktree at this head: every one of the 44 mutant texts matches exactly once, `BASELINE 0 failing`, `RESULT mutants=44`, `RESULT survived=0` (`ev/mutants_head.log`). The body's mutation proof carries over main's coordinator.py changes.
- The scopes.json raise is not one of the raises `budget-raise-gate` counts (classify names only the two `features_frozen_budgets.json` raises). Nothing else gates a raise of that cap, so this review is the only place it is judged.
- The body's forward-carry item 32f67433 is dismissed under design `57d5d278`'s ruling. It asks whether the hold should also suspend the valve, the circulators and the disinfection follower now that #3897 runs them every step. It was read and is not re-litigated here; carry_audit at the head reports `5 routed, 0 unrouted, 0 bad destination(s)`.
- The body's `## Head` says `d2f8c28c37` is "not a clean merge" without naming its resolution. The resolution is the `lines` line above; this matters for the paperwork only.
