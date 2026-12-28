Fix review: blocked baeae985f3951382f1e398ad3e1335f06a146f3c metric-gamed: tests/structure.py: prior r1 blocker unresolved — commit 65915c84f67f remains an ancestor of baeae985f3 with all 5 AST-identical newline/import-packing hunks across config_flow.py, const.py, entry_config.py, and optimizer.py, lowering module_excess_loc by 10 (hiding +4 over origin/main budget 19640: 19644 vs 19640) and class_excess_loc by 5
bus-nonce: a80b4fc35bdb3525d79191008bac968c

Round: 4 (delta review of handoff/r12-pr4964-r4 at `baeae985f3951382f1e398ad3e1335f06a146f3c`, merging `origin/main` `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` into `06ac2a1756f7f3a07a16ca602dab6d4957430d76`; from the fourth round a re-cut is owed per `dev/governance/roles/fix-review.md`; `dev/governance/roles/` unchanged vs `origin/main`).

## RESULT lines
RESULT head=baeae985f3951382f1e398ad3e1335f06a146f3c
RESULT prior_reviewed_head=d0eadbba678e4ec26eb88795badd408e18e085e0
RESULT merge_parents=06ac2a1756f7f3a07a16ca602dab6d4957430d76,0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
RESULT verdict=blocked class=metric-gamed
RESULT round=4 recut_owed=true
RESULT merge_delta_content_only_diff=empty (only tests/features_frozen_budgets.json and tests/structure_budgets.json)
RESULT merge_tree_vs_origin_main=afd673858c46aca65b60f420bccf962825cf4196 (exit 0)
RESULT features_frozen_budgets_lines=105351 (actual 105351, origin/main 105357, 06ac2a1756 105519, tree_refusals=[])
RESULT budget_raise_gate=0 raises (PASS)
RESULT structure_py=STRUCTURE RATCHET PASSED (25/25 ok, 0 raises)
RESULT metric_gamed_65915c84f67f_ancestor=true ast_identical=4/4 modules
RESULT module_excess_loc_head=19634 origin_main=19640 without_65915c84f67f=19644 delta_vs_main=+4
RESULT class_excess_loc_head=15234 origin_main=15335 without_65915c84f67f=15239 delta_vs_main=-96
RESULT mutation_table_scope_changed_max0=PASS (247 unpinned of 11829 candidates, 247 at base 0a62438dcd9d; empty pool with --max 0)
RESULT env_drift_claims_only=PASS (claims hygiene: origin/main ok)
RESULT env_drift_all=INCONCLUSIVE (10m command timeout under 4-core host contention)
RESULT openblas_skylakex=UNAVAILABLE (no AVX-512 flags; matmul SIGILL rc=132)
RESULT features_plan_full=INCONCLUSIVE (10m command timeout under 4-core host contention)
RESULT features_plan_batch_l_targeted=17/17 PASS (6 R12-MOVE-M6-SOLVE-FRAME + 11 R12-OWNER-NIGHT-MINIMUM)
RESULT guard_pins=662/662 PASS
RESULT closure_no_copies=PASS
RESULT config_flow_golden_diffs=5 additive leaves matching claimed_drift.txt (find_setting 227->228, _seeded.find_setting 263->264)
RESULT translations_missing=0 extra=0 (6/6 languages; night_min_offset=4, night_below_limit=5)
RESULT protected_files_changed=0
RESULT live_ci_head=0 check-runs at baeae985f395; PR head 5303cc16fbdb is CONFLICTING/DIRTY with 42/43 SUCCESS/SKIPPED and sweep-self CANCELLED

## Blocking finding (unresolved r1 blocker; fix-review.md step 14 & line 79)
Prior review `refs/heads/probe/rev-4964-d3d65d48` blocked `d0eadbba678e` with `metric-gamed` on commit `65915c84f67f2ae80e7391d7568ed12ae9401b5a`. Checking `baeae985f3951382f1e398ad3e1335f06a146f3c` directly:
- `65915c84f67f` is still an ancestor of `baeae985f3`.
- `ast.dump(..., include_attributes=False)` is byte-identical between `618ba99df8` and `65915c84f67f` on all 4 modules (`config_flow.py` -4, `const.py` -2, `entry_config.py` -3, `optimizer.py` -4).
- All 5 formatting/import-packing hunks remain verbatim in `baeae985f3`:
  - `config_flow.py`: 4 `DEFAULT_*` imports packed onto 1 line; `vol.Schema(_wizard_fields(...))` collapsed (-4 module LOC; `HeatPumpOptimizerConfigFlow` -2 class LOC).
  - `const.py`: `CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY` unwrapped to 1 line (-2 module LOC).
  - `entry_config.py`: `parsed = {...}` folded from 5 lines to 2 lines (`EntryConfig` -3 class LOC).
  - `optimizer.py`: 6 `REASON_*` imports packed onto 2 lines (-4 module LOC).
- Net effect at `baeae985f3` vs `origin/main` (`0a62438dcd`): `module_excess_loc` is reported as `19634` (`-6` vs `19640`), but removing `65915c84f67f`'s `-10` formatting delta yields `19644` (`+4` over `origin/main`'s `19640` budget). Removing its `-5` `class_excess_loc` delta yields `15239` (still `-96` vs `15335` overall).
- Collateral breakage of pinned `EntryConfig.from_mapping.BOOLOP.576e32d5` was absorbed by replacing it with `6b269f15` (`aaac929458`) rather than reverting `65915c84f67f`.
- No explicit owner waiver of `65915c84f67f` or step 14 appears in PR #4964 comments, reviews (two standing-mandate approvals on `62fecd61d359` and `062f6914c7c7` do not mention `65915c84f67f`), or `dev/programme/RULINGS.md`.

Required repair: revert the 5 AST-identical formatting hunks from `65915c84f67f` (restoring pin `576e32d5` via autofix/ledger) and either pay down the real `+4` `module_excess_loc` (`config_flow.py` +2, `const.py` +2) structurally or follow the explicit budget-raise path. At round 4, a re-cut is owed.

## Verified r4 delta items
- Merge resolution (`06ac2a1756f7..baeae985f395`): content-only comparison between `4b559714..06ac2a1756` and `0a62438dcd..baeae985f3` (excluding the two budget JSONs and git `index`/`@@` headers) is empty.
- `tests/features_frozen_budgets.json`: tightened from `105519` (and `origin/main`'s `105357`) to `105351`, exact match to live `tests/features.py` (`105351` lines; Batch L removes 6 lines vs `origin/main`), `features_freeze.tree_refusals() == []`.
- `tests/structure_budgets.json`: `module_excess_loc` resolved cleanly as `19661 + (-6) + (-21) = 19634` (`origin/main` `19640`), `class_excess_loc=15234`, `duplication_copies=0`; `python3 -I tests/structure.py` exits 0 with 25/25 ok lines and `budget_raise_gate.py` reports `0` raises.
- `tests/mutation_table.py --scope changed --base origin/main --max 0`: exits 0 (`247` unpinned of `11829` candidates, matching ratchet base `0a62438dcd9d`; ledger agrees). All prior r1 unpinned sites were pinned by CI autofix (`aaac929458`, `5303cc16fb`). Note: `--max 0` checks inventory agreement and evaluates 0 mutants (`empty pool`).
- `tests/env_drift.py --claims-only origin/main`: exits 0 (`claims hygiene: origin/main ok`). Static `tests/golden/config_flow.json` diff vs `0a62438dcd` matches all 5 additive leaves claimed in `tests/golden/claimed_drift.txt` (`find_setting` `227 -> 228` and `_seeded.find_setting` `263 -> 264`, adding `comfort/night_min_offset`).
- Targeted Batch L checks extracted verbatim from `tests/features_plan.py:11723-11966`: `17/17 PASS` (`6` `R12-MOVE-M6-SOLVE-FRAME` + `11` `R12-OWNER-NIGHT-MINIMUM`).
- `tests/guard_pins.py`: `ALL 662 GUARD PIN CHECKS PASSED`.
- `tests/closure.py no-copies`: passed.
- Translation parity across `da`, `de`, `en`, `fi`, `nb`, `sv`: `missing=0 extra=0`, `night_min_offset=4`, `night_below_limit=5`.
- `VERSION`, `manifest.json`, and `RELEASE_NOTES.md`: untouched vs `origin/main`.
- `review_carry.py` reports `FRESH-REVIEW` against `d0eadbba67`, `5303cc16fb`, and `06ac2a1756` (non-automatic merge resolution of `tests/features_frozen_budgets.json`).

## Notes (non-blocking)
Note: env-drift-runner-limit: full `python3 -I tests/env_drift.py --all origin/main` timed out at 10m under shared 4-core CPU load from concurrent CI jobs on this host; `OPENBLAS_CORETYPE=SkylakeX` loads in `import numpy` but executes `SIGILL` (`rc=132`) on a 64x64 matmul because host Xeon CPU flags lack AVX-512 (only `avx2`/`fma` present).
Note: features-plan-runner-limit: full `tests/features_plan.py` timed out at 10m under the same host CPU contention; lines `11723-11966` (all 17 Batch L checks) passed verbatim in isolation.
Note: ci-status: `baeae985f395` has 0 GitHub check-runs (unpushed handoff head); live PR #4964 head `5303cc16fbdb` is `CONFLICTING`/`DIRTY` against `0a62438dcd9d` with 42/43 checks `SUCCESS`/`SKIPPED` and `sweep-self` `CANCELLED`.
Note: tests-gap: `tests/entities.py` `_error_codes` (`18544-18551`) still omits `"night_below_limit"` (present in `strings.json`, all 6 translations, `_band_cases`, and `tests/features_plan.py`).
Note: process: Round 4 reached (`r1` `d0eadbba67`, `r2` `73fad6dee9`/`062f6914c7`, `r3` `b1350a3961`/`5303cc16fb`, `r4` `baeae985f395`); per `dev/governance/roles/fix-review.md`, a re-cut is owed.

Evidence: `ev/01_delta_and_budgets.txt`, `ev/02_structure_and_metric_gamed.txt`, `ev/03_checks_and_mutations.txt`, `ev/04_live_ci.txt`.
