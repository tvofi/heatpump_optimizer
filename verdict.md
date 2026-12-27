Fix review: merge d537e8007593dd859190944229cfba15c05a5b47
pending-ci: gate

Adversarial review of Mutation-Survivor Triage Batch 3 (`open_meteo.py` 19, `accuracy.py` 13, `tariff.py` 14 including `2a84495f`, `inputs.py` 10; 56 total) on `5611498b4ebc778f4cd4d701c5237d5a0f93e474...d537e8007593dd859190944229cfba15c05a5b47` (body `3371ab4e26f06608b89716eabe30456f18d94631`). No blockers.

## Scope & Ledger Checks

- 61 files changed (`tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/open_meteo.py`, `tests/mutation_survivors.json`, 56 new JSONs under `tests/mutation_ledger/`).
- 0 production files, 0 `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and 0 `tests/features.py` lines touched.
- `tests/mutation_survivors.json`: 218 -> 162 (56 removed, 0 added), 0 remaining rows in `open_meteo.py`, `accuracy.py`, `tariff.py`, `inputs.py`.
- 56/56 new ledger JSON files match removed survivor keys 1-to-1 with valid schemas (32 `killed_by`, 24 `survivor_triage` with `verdict: "equivalent"`).
- `tests/mutation_table.py`: 195 unpinned sites of 11746 (down from 254 at `5611498b4ebc`), 0 unpinned sites in the 4 target modules, `ledger_form_problems: 0`.
- `tests/mutation_table.py --routing`: 162 open, 154 routed, 8 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due; 0 unrouted in the 4 target modules.
- `tests/closure.py` `UNIT_DIRS`: all 56 new JSON files collapse into the existing classified entry `tests/mutation_ledger/`.
- `git merge-tree --write-tree origin/main HEAD`: `b56c4ed13318c9bcbf2942e322a625191a66d677` (exit 0).
- `ref_privacy.py --check` and `tmp_paths.py --check` on `5611498b4ebc..d537e8007593`: 0 refused, 0 stale allow entries.

## Verification Suite

- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/open_meteo.py`: `ALL OPEN-METEO CHECKS PASSED`.
- `PYTHONPATH=tests/hastub tests/features_inputs.py`: `ALL 383 FEATURE CHECKS (inputs) PASSED`.
- `PYTHONPATH=tests/hastub tests/features_model.py`: `ALL 747 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/features_plan.py`: `py_compile` clean; standalone `R12-SURV-b3-tariff` slice `ALL 1 FEATURE CHECKS (PLAN SEAM) PASSED` (full `features_plan.py` left to CI).

## Equivalence Audit & Mutated-Copy Probes

All 24 `equivalent` entries in `tests/mutation_ledger/survivor_triage/` were audited line-by-line against production source, plus the sibling claim on `killed_by/accuracy.py/AccuracyTracker.sigma.CMP_BOUND.bf74f254.json`:

- `2a84495f` (`tariff.py:_smooth_topk_sum_batch` `over = count > k`): equivalent; `over` is masked out when `done` is True, and when `done` is False `close` (`abs(count - k) < 1e-6`) was False, so `count != k` strictly (NaN is False for both `>` and `>=`). Also checked on slice (`rc=0`).
- `882f6ce6` / `b17b660c` (Sterbenz): verified `Fraction(1e-6) = 4722366482869645 / 2**72` (odd numerator) cannot equal any integer multiple of `2**-53` in `[k/2, 2k]` for integer `k >= 1`; outside `[k/2, 2k]`, `abs(count - k) >= 0.5 > 1e-6`.
- `bf74f254` (`accuracy.py:AccuracyTracker.sigma`): `#0` (`< 1e-12`) killed (`rc=1`, `hi=1.0`); `#1` sibling (`lead >= best[2]`) verified equivalent (`rc=0` and Python dict keys are unique with `-0.0 == 0.0`).
- `bc58bfe0` (`accuracy.py:AccuracySample.from_dict`): verified `stored_instant(str(raw), timezone.utc)` returns `None` for all falsy JSON values (`None`, `''`, `0`, `0.0`, `False`, `[]`, `{}`).
- `b0012fc0` (`open_meteo.py:IrradianceSeries.mean_over`): confirmed `IrradianceSeries(` is constructed only inside `open_meteo.py` (`_EMPTY` and `_parse_block`), where values are finite in `[0, max_value]`; slice mutant probe stayed green (`rc=0`).
- Remaining `equivalent` entries (`39de6bac`, `2997b054`, `69557675~2`, `b46fca00`, `f5aa49a8`, `9e74df4f` CMP_BOUND/GUARD_OFF, `e9d28106` CMP_BOUND/GUARD_OFF, `ddea020a`, `1a3dc2b0`, `74e2bb7d`, `b77e0794`, `eb0a46c5`, `061a975f`, `c58ef9ab` x3, `7dc71536`) all hold against the production lines read.

Independent mutated-copy overlay probes (mutated copy of production module loaded against the actual test code; `ev/results.txt`): 14 newly killed anchors (16 mutant edits) confirmed RED across all 4 modules (`tariff.py`: `6bee434a`, `0dfd48b8`, `fcbb72fb`; `accuracy.py`: `a52926e2`, `19359fcf`, `bf74f254#0`, `ba96e49d#0/#1`; `inputs.py`: `52401ac6`, `7f8163c5` BOOLOP/GUARD_OFF, `4ad3ceeb`; `open_meteo.py`: `bc617fb2`, `0081425f#0/#1`, `3a77091d`, `0b1721c6`, `756e886c`), 3 equivalence probes confirmed PASS (`2a84495f`, `bf74f254#1`, `b0012fc0`), and 4 baselines confirmed PASS.

## Notes

- Note: minor wording slip in `tests/mutation_ledger/survivor_triage/tariff.py/_one_per_day.CMP_BOUND.b77e0794.json`: the reason names `_ranked_peaks`, while the actual function in `tariff.py` is `_stored_peaks` (lines 533-562). Equivalence still holds; non-blocking.
- Note: `tests/entities.py` was stopped early after spending 17+ min in retry/sleep selftests under high container load; `tests/closure.py` confirmed all 56 new JSON files map to existing `UNIT_DIRS` entry `tests/mutation_ledger/`.
- Note: full `tests/features_plan.py` was not run (left to CI); standalone `R12-SURV-b3-tariff` slice and its 3 mutated-copy probes passed.
