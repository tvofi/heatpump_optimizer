Implements `R12-RATCHET-LOCAL-ROWS` (`dev/programme/triage/r11-roundend.md` P808, plus P826's budget-table census for `R11-RATCHET-NEW-ROW-OWN-PR`, `dev/audit/rca/R11-RCA-MODEX.md`).

For any row in `tests/structure_budgets.json` absent from the upstream merge base's table (`origin/main`, falling back to `main`), `tests/structure.py`'s `ratchet()` now judges the PR's own delta instead of the absolute count: it extracts only `custom_components/heatpump_optimizer` and `tests/seam_map.json` from the merge base and `recorded_at` commits with `git archive` (deduplicated when both resolve to the same 40-char commit SHA), measures them with HEAD's `measure()`, and passes iff `head_val - base_val <= budget - at_recorded` (`local_row_verdict()`). A gain on a PR-local row owes nothing (excluded from `improvement_rows()`), a breach on a PR-local row suppresses the `--record` offer alongside non-local gains, and an unmeasurable merge base, `recorded_at`, or unreadable base budget table fails loudly (`rc=1`, never passes by skipping). When `BUDGET_FILE` sits outside `REPO_ROOT` (throwaway tables in unit tests) or no upstream ref exists (git-less census trees), or when the budget file is absent at the merge base, existing absolute checks stand unchanged with zero extra measurements.

Group files: `tests/structure.py`, `dev/governance/config/policy_budgets.json`. Only `tests/structure.py` is modified; `dev/governance/config/policy_budgets.json` matched `git grep -l -F "tests/structure.py" -- '*_budgets.json'` only in its `_comment` field and was left untouched (no cap changed or raised).

Review note: this change modifies what `CLAUDE.md` rule 2's ratchet checks for a row absent from the merge base, and the group covers `dev/governance/**` and `*_budgets.json` (`dev/governance/config/policy_budgets.json`), so policy, code-owner, and mandate review applies before merge (P808: merges only on the owner's approving review).

## Head

`2523c9d4910e7b40fbf7237fba1e9966f389f03f`
Base (`origin/main`): `a8912b46825f7ab650b45c172e1630d8f8c82538`
Measured at: `2026-12-22T16:21Z`

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538...HEAD --path tests/structure.py --list` returned 0 mutants because `tests/` is outside `mutant_run.py`'s diff-draw scope. Added predicates in `tests/structure.py` were hand-mutated in temporary copies and executed with `python3 -c "import sys; sys.path.insert(0, TD); import structure; sys.exit(structure.self_check())"` (unmutated HEAD: `ok   126 counting rules hold`, `rc=0`):

- `local_row_verdict` `>` -> `>=`: `rc=1`, `FAIL  local_row_verdict passes #3735 Run A (main +61, own_delta=0)`
- `local_row_verdict` `>` -> `<`: `rc=1`, `FAIL  local_row_verdict fails #3735 Run B (own_delta=+10 > 0)`
- `local_row_verdict` `own_delta = base_val - head_val`: `rc=1`, `FAIL  local_row_verdict fails #3735 Run B (own_delta=+10 > 0)`
- `local_row_verdict` `allowed = rec_val - budget`: `rc=1`, `FAIL  local_row_verdict honours positive allowed delta at boundary`
- `ratchet` `local_keys = set()`: `rc=1`, `FAIL  ratchet passes #3735 Run A with two rev measurements`
- `ratchet` `abs_budget_keys = dict(budget_keys)`: `rc=1`, `FAIL  ratchet passes #3735 Run F gain instance with exit 0 (not 2)`
- `ratchet` drop `local_failures or` in `breached=`: `rc=1`, `FAIL  ratchet suppresses --record offer when a local row breaches alongside a non-local gain`
- `ratchet` `if base_err is not None:` -> `if False:`: `rc=1`, `FAIL  ratchet fails on base budget error and keeps absolute check`
- `ratchet` skip `if resolved not in measured_revs:`: `rc=1`, `FAIL  ratchet deduplicates measure_at_rev when recorded_at resolves to base_sha`
- `ratchet` skip `key not in base_m` / `key not in rec_m`: `rc=1`, `KeyError: 'module_excess_loc'`
- `merge_base_budgets` drop outside-`REPO_ROOT` guard: `rc=1`, `FAIL  merge_base_budgets skips when BUDGET_FILE is outside REPO_ROOT`
- `merge_base_budgets` drop absent-file fallback: `rc=1`, `FAIL  merge_base_budgets falls back when file is absent at base`
- `merge_base_budgets` drop `isinstance(table, dict)`: `rc=1`, `FAIL  merge_base_budgets errors on non-object JSON`
- `resolve_commit` drop `rev.startswith("-")`: `rc=1`, `FAIL  resolve_commit rejects empty, unknown, and flag-like revisions without git`
- `measure_at_rev` `if archive.returncode != 0 or not archive.stdout:` -> `if False:` (with valid tar bytes on `rc=1`): `rc=1`, `FAIL  measure_at_rev errors on failed git archive`
- `measure_at_rev` `if not pkg.is_dir():` -> `if False:`: `rc=1`, `FAIL  measure_at_rev errors when package dir is absent`
- `measure_at_rev` drop global restore in `finally`: `rc=1`, `FAIL  measure_at_rev errors when seam_map.json is absent and restores globals`

Failing-test-first step (before implementing helpers, running `structure.self_check()`): `rc=1`, `FAIL  PR-local row helpers exist in tests/structure.py`.

## Null control

Reproduced against isolated repos sharing objects with `origin/main` = the merge base of each `#3735` commit (`git checkout --detach <sha>`, applying the `tests/structure.py` diff so each tree measures its own metric set):

- Run A (`d4bd8ed29e9bd50fa7f17263c9783acbe603faa4`, base `4ebd430fbf`, `recorded_at` `e698fc8ac374`):
  - unmodified (absolute): `rc=1`, `FAIL module_excess_loc 21779 > 21718 (+61)`, `1 STRUCTURE BUDGET(S) BREACHED`
  - patched (delta): `rc=0`, `  ok   module_excess_loc own_delta=+0 allowed=+0 (head=21779 base=21779 budget=21718 at_recorded=21718) [PR-local row]`, `STRUCTURE RATCHET PASSED`
  - raw HEAD `tests/structure.py` copied onto `d4bd8ed29e`: `  ok   module_excess_loc own_delta=+0 allowed=+0 (head=21779 base=21779 budget=21718 at_recorded=21718) [PR-local row]` (the only 2 `FAIL` lines are post-`#3735` metrics `in_function_copies` and `unloaded_package_imports` absent from `d4bd8ed29e`'s budget table)
- Run B (`d4bd8ed29e` + patch + 10 appended lines `_PLANT_0`..`_PLANT_9` in `custom_components/heatpump_optimizer/optimizer.py`):
  - patched (delta): `rc=1`, `FAIL dead_top_level_symbols 11 > 1 (+10)`, `FAIL module_excess_loc own_delta=+10 allowed=+0 (head=21789 base=21779 budget=21718 at_recorded=21718) [PR-local row]`, `2 STRUCTURE BUDGET(S) BREACHED`
- Run F (`382df86816`, base `382df86816^2`, `recorded_at` `ae0ed64af898`, gain instance):
  - unmodified (absolute): `rc=2`, `gain module_excess_loc 21536 (budget 21549, -13; not yet recorded -- see below)`
  - patched (delta): `rc=0`, `  ok   module_excess_loc own_delta=+0 allowed=+0 (head=21536 base=21536 budget=21549 at_recorded=21549) [PR-local row]`, `STRUCTURE RATCHET PASSED`
- Run E (`d4bd8ed29e` + patch, `recorded_at` set to absent SHA `1111111111111111111111111111111111111111`):
  - patched (delta): `rc=1`, `FAIL recorded_at 111111111111 is not an ancestor of origin/main;`, `FAIL module_excess_loc: PR-local row could not be measured (revision '111111111111' could not be resolved) [PR-local row]`, `2 STRUCTURE BUDGET(S) BREACHED`
- Run C (live HEAD `2523c9d4910e7b40fbf7237fba1e9966f389f03f`, no PR-local rows): `python3 tests/structure.py` exits `0`, `STRUCTURE RATCHET PASSED`, 0 extra revision measurements.

## Figures

- `git ls-files '*_budgets.json'`: 11 budget tables in the repository.
- P826 open question (whether the other budget-table checkers compare absolutely): of the 10 other tables, **9 compare strictly absolutely** (no merge-base delta), **1 is mixed**, and **1 (`tests/structure_budgets.json`) is changed here**:
  1. `dev/governance/config/machinery_budgets.json` — `tools/audit/machinery_ratchet.py` `check()`: absolute (`m[c] <= cap + band`)
  2. `dev/governance/config/machinery_target_budgets.json` — `tools/audit/machinery_ratchet.py` `check()`: absolute vs scheduled target (`m[c] > t + band`)
  3. `dev/governance/config/policy_budgets.json` — `tools/policy/policy_lint.mjs` `checkBudgets()`: absolute (per-file exact; 5 aggregates vs `cap + _band`)
  4. `tests/ci_budgets.json` — `tests/ci_ratchet.py` `compare()`: absolute (`cur > budget`; unrecorded derived key fails as `GREW`)
  5. `tests/coverage_budgets.json` — `tests/coverage_ratchet.py` `main()`: absolute (`measured_pragmas` vs `pragma_cap`, floors vs recorded)
  6. `tests/cycle_budgets.json` — `tests/cycle_lane.py` `run()` / `limit_and_ok()`: absolute vs `row[ch]` (with `RATIO` factor on non-`solves` channels)
  7. `tests/features_frozen_budgets.json` — `dev/audit/harnesses/features_freeze.py` `refusals()` (called by `tests/entities.py`): absolute (`lines`, `spans` membership)
  8. `tests/stress_budgets.json` — `tests/stress.py` `scenario_verdict()`: absolute (`ratio > recorded * SCENARIO_BUDGET_FACTOR`)
  9. `tests/typing_budgets.json` — `tests/typing_ruler.py` `ratchet()`: absolute (`current > budget`; missing `by_code` key has budget 0)
  10. `tests/mutation_budgets.json` — `tests/mutation_table.py`: mixed (`max_survivor_fraction` absolute; `max_unpinned_sites` both absolute and `cap > base_cap` in `total_cap_refusal()`; `unpinned_sites` merge-base-relative in `ratchet_refusal()`)
  11. `tests/structure_budgets.json` — `tests/structure.py` `ratchet()`: absolute for rows present at merge base; delta (`own_delta <= allowed`) for rows absent from merge base (this PR)
- `git grep -n -F "tests/structure.py" -- '*_budgets.json'`: 1 match (`dev/governance/config/policy_budgets.json:2`, `_comment`).
- `node tools/policy/policy_lint.mjs --budgets` (before and after, unchanged):
  - `always-loaded: ~3610 tokens, cap 3349 +band 500 = 3849`
  - `corpus:        ~72268 tokens, cap 72206 +band 500 = 72706`
  - `role fixer     ~6268 tokens, cap 5852 +band 500 = 6352`
  - `role record    ~7237 tokens, cap 7405 +band 500 = 7905`
  - `role policy    ~9988 tokens, cap 9958 +band 500 = 10458`
- `python3 tools/audit/archscore/score.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538`: `Architecture score: dS +0.0000 NULL` (rc 0).
- `python3 tests/closure.py select --diff a8912b46825f7ab650b45c172e1630d8f8c82538`: `MODE: SCOPED -- 10 script(s) run, 34 scoped out.` (`tests/arch_score.py`, `tests/arch_score_head.py`, `tests/class_ratchet.py`, `tests/cycle_lane.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`, `tests/harness_headers.py`, `tests/stress.py`, `tests/structure.py`).
- `python3 tests/structure.py`: `ok   126 counting rules hold`, `STRUCTURE RATCHET PASSED` (rc 0).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: 111 of 112 passed; 1 CPU-headroom failure under parallel contention (`dev/audit/rounds/round4/D7/sysid_estimator_frontier.py: cpu=289.2s against 240s`).
- `tests/doc_claims.py` and `tests/entities.py` hit the 600 s local command timeout; targeted contract probes reproducing `tests/features.py`'s AST pins (`uv=['why'] counts=True sha_ok=True`), `_hpo_h_ratchet` (`better` rc=2, `level` rc=0, `worse` rc=1), and `tests/entities.py`'s `_mut_structure_run` (`+0` rc=0, `-1` rc=2, `+1` rc=1) all passed. Full `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, `tests/arch_score.py`, `tests/arch_score_head.py`, `tests/cycle_lane.py`, and `tests/stress.py` are left to CI.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-ratchet-local-rows --commits HEAD --over origin/main`: `ref_privacy OK` (rc 0).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)` (rc 0).
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <BODY.md>`: passed `body path`, `merge-base` (`a8912b46825f7ab650b45c172e1630d8f8c82538`), `receipt` (`RECEIPT: none: not-ancestor`), `transport`, `gate priority` (`0`), `gate mode` (`MODE: SCOPED`), `policy_lint` (`[144s]  FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`), and `heavy slot` before hitting the 600 s local command timeout during the scoped test suite (heavy slot released afterwards via `tests/gate_lock.py slot-release`).

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
