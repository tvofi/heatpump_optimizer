Fix review: merge 4f1d612c640a2c7253949017b23bd84732645981

Round 2 adversarial delta review of `handoff/r12-d2-combi-v1133` at `4f1d612c640a2c7253949017b23bd84732645981` over prior reviewed head `429de99a5f28ba87d1f805d551c745d4590685d7` (prior verdict `b6824484deb8e342974a7a80aa8e5a02c92233bb`), body `46cdc6bf810b1f74e8c561057eb88fa72b88d227:BODY.md`, and `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`.

Prior blocker resolved: `objective(..., scored=terms)` on `nzone_active` now forwards `scored` through `objective_batch` and `_cost_terms_batch` using `slot_drivers.score_groups`, preserving the exact batched addition order for `totals`, and `slot_drivers.zone_scores` handles two-dimensional per-group floor arrays without filtering a group named `"house"`.

## Delta verification (`429de99a5f28..4f1d612c640a`)

- Files changed: `custom_components/heatpump_optimizer/optimizer.py`, `custom_components/heatpump_optimizer/slot_drivers.py`, `tests/features_plan.py`, `tests/structure_budgets.json`.
- Protected files untouched vs `origin/main`: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `dev/governance/roles/` have empty diffs vs `origin/main`.
- Budget files vs `origin/main`: zero raises. `tests/structure_budgets.json` lowered (`class_excess_loc 15400->15311`, `in_function_copies 2->0`, `max_class_loc 6626->6620`, `methods_over_150 11->10`, `methods_over_200 6->5`, `module_excess_loc 19720->19710`); the delta itself lowered `class_excess_loc 15312->15311` and `module_excess_loc 19711->19710`. `tests/features_frozen_budgets.json` remained lowered (`105525->105459`).
- Prior blocker reproduction (all `status=optimal`, finite objective, exact `sum(terms.values()) == total`, exact `b_tot[0] == b_terms[0].total`, `why_now_at` populated, and `("floor", group)` present for every group; `("floor", "hot_water")` present whenever `dhw_enabled=True`):
  - `two_zone_enabled=False, dhw_enabled=False` (`legacy_zone_groups`, group `house`): `obj=4.793398`, `sum_diff=0.000e+00`, `b0_diff=0.000e+00`, `why=['space']`.
  - `two_zone_enabled=True, dhw_enabled=False` (`upper`, `lower`): `obj=3.410702`, `sum_diff=0.000e+00`, `b0_diff=0.000e+00`, `why=['space']`.
  - `two_zone_enabled=True, dhw_enabled=True` (`upper`, `lower`): `obj=3.410702`, `sum_diff=0.000e+00`, `b0_diff=0.000e+00`, `why=['space']`.
  - `two_zone_enabled=False, dhw_enabled=True` (`house`): `obj=4.793398`, `sum_diff=0.000e+00`, `b0_diff=0.000e+00`, `why=['space']`.
  - `K=3` with a group named `house` (`house`, `attic`, `cellar`), `dhw_enabled=False` and `dhw_enabled=True`: `obj=2.625275`, `sum_diff=0.000e+00`, `b0_diff=0.000e+00`, `why=['space']`.
  - `K=3` with `house`, combi store enabled, `dhw_enabled=True`: `obj=8.165082`, `sum_diff=0.000e+00`, `b0_diff=0.000e+00`, `why=['space']`.
  - `K=2` with `house` and `attic`, `dhw_temperature=30.0`, 32 steps (active hot-water charge `dhw_sum=9.240075`): `why=['space', 'hot_water']`, `("floor", "house")`, `("floor", "attic")`, and `("floor", "hot_water")` all present.
  - `K=3` with `_breach_width_k=0.5`: `sum_diff=3.109e-15`, `b0_diff=0.000e+00` (`_breach_width_k` is only temporarily set during `_with_continuation` and resets to `0.0` in `finally`).
  - Direct `slot_drivers.zone_scores` checks: one-dimensional (`two_zone=False` and `two_zone=True`) and two-dimensional (`two_zone=True` and `two_zone=False`, `K=2` including `house` and `K=1` named `house`) all match expected `terms` and `held`.
- Isolated mutants on the delta (restored clean after each run):
  - Drop `scored=scored` at `optimizer.py:5568`: killed (`IndexError: list index out of range`).
  - Disable `if floors.ndim == 2:` at `slot_drivers.py:137`: killed (`AssertionError` on two-dimensional `zone_scores`, `('floor', 'attic'): 6.0`, `('ceiling', ''): -1.0`).
  - Filter `zone != "house"` in the two-dimensional branch at `slot_drivers.py:138`: killed (`KeyError: 'house'`).
  - Replace `resting[z]` with `resting[zones[0]]` at `slot_drivers.py:148`: killed (`AssertionError`, `('floor', 'house'): 5.0`, `('ceiling', ''): -3.0`).
  - Drop `zone_air=rows` in `_cost_terms_batch`'s `score_groups` lambda at `optimizer.py:3970`: killed on `K=3` (`ValueError: operands could not be broadcast together with shapes (3,16) (1,2,16)`); on `K=2` it shifts `ceiling` from `0.0` to `-958.5241977235314`.

## Fast-local checks

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25 metrics `<= budget`, `class_excess_loc=15311`, `module_excess_loc=19710`, `recorded_at aa618b5ad146`, rc 0).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (rc 0).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes` (rc 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 6065 line(s) added since aa618b5ad146 judged, 0 refused` (rc 0).
- `python3 -I tools/audit/seat/ref_privacy.py guard --strict --ref refs/heads/handoff/r12-d2-combi-v1133 --commits 4f1d612c640a2c7253949017b23bd84732645981 --over origin/main`: rc 0.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD, ledger lines added since aa618b5ad146` (rc 0).
- `git merge-tree --write-tree origin/main HEAD`: `29b14efa9c5f88fc1823a9b467231c3b38aec202` (clean).
- `bash tools/pr/prepr.sh --body-check BODY.md` (`46cdc6bf810b1f74e8c561057eb88fa72b88d227:BODY.md`): rc 0 (`pr-body ok`, `carry ok: 2 routed`, `preflight ok`, `figures ok: 10 resolved, 1 not verified, 0 refused`, `figure blocks ok`, `ref_privacy ok`, `ref_privacy (body) ok`).
- `BODY.md` matches head `4f1d612c640a2c7253949017b23bd84732645981`, describes the delta accurately, and accurately reports row 34 against `origin/main` (`5.296953` vs `5.439086`, `bitwise_equal=False`).
- Full test suites, `tests/entities.py`, `tests/stress.py`, closure derivation, and mutation sweeps are deferred to GitHub Actions CI.

## Notes (non-blocking)

- Note: body-wording: `BODY.md` labels the post-cure `origin/main` comparison as `e69ce81aeed review measurement`, whereas that measurement ran at `429de99a5f28` (prior verdict `b6824484`); the quoted row 34 figures (`5.296953` vs `5.439086`, `bitwise_equal=False`) are accurate.
- Note: test-strength: `_nz_score_runs` in `tests/features_plan.py` checks `("floor", g)` key presence rather than numeric term values (such as `ceiling >= -1e-9` or matching rise magnitudes), so dropping `zone_air=rows` in `_cost_terms_batch` produces a large negative `ceiling` on `K=2` without failing that check (it still raises `ValueError` for `K=3`).
- Note: pre-existing: `objective` at `optimizer.py:5568` omits `store_short` when forwarding `nzone_active` to `objective_batch` (pre-existing from `270a5ff064f`, outside this delta); `objective_batch` itself receives `store_short` via `_at_exo` during optimization.
- Note: ci-owned: `published_plan.py` `UNDER-SCOPED` in 5 closures (`closures-autofix`) and unpinned mutation sites (`mutation-autofix`) remain owned by GitHub Actions CI.
