R12-CI-STRESS-SCOPE implements P807 and P845 (with P831) from `dev/programme/triage/r11-roundend.md`:

- **P807(a)** (`tests/run.sh`, `tests/entities.py`): `lane_stress` runs `tests/stress.py` on a pull request under a scoped gate when the three-dot `--no-renames` diff against `GATE_SCOPE_BASE` touches `tests/stress.py` or `tests/stress_budgets.json`, skips it otherwise, and fails closed (runs it) when the diff is unreadable. Push and local runs continue to run it. Updated `_gl_stress_off_pull_requests` in `tests/entities.py` to drive throwaway git cases (readme, stress, budgets, rename, bad_base, full, push, local).
- **P807(b)** (`tests/stress.py`, `tests/stress_budgets.json`): added `MIN_RSS_ATTRIB_MB = 1.0` and enforced it in `budget_table_problems` on `rss_attrib_mb`. `traced_peak_mb` stays unfloored because `tracemalloc` spreads by ~1% (its six `1z/space` rows sit at 0.81-0.87 MiB, and flooring them to 1.0 MiB would push `traced_fail_threshold` from 1.215 to 1.50 MiB, 1.85x of peak). Raised the four `rss_attrib_mb` rows below 1.0 MiB in `tests/stress_budgets.json` to `1.0`: `summer/1z/space` 0.5 -> 1.0, `summer/1z/space/valve` 0.4 -> 1.0, `summer_negative/1z/space` 0.5 -> 1.0, `winter_mild/2z/space` 0.8 -> 1.0.
- **P845 (+P831)** (`tests/stress.py`): added `SWEEP_BASE_TARGET = 1.10`, `SWEEP_BASE_FACTOR = 1.05` (geometric midpoint `1.10 ** 0.5 = 1.0488`, rounded to `1.05`, overridable via `STRESS_SWEEP_BASE_FACTOR`), and `sweep_budget_verdict` so the whole-sweep check compares summed solve CPU against the same-host `baseline_work` when positive finite `solve_cpu_ms` is present for shared scenarios, falling back to `SWEEP_BUDGET_RATIO` (`68.54`) otherwise. Added a detection guard in `_blind` for `SWEEP_BASE_FACTOR >= SWEEP_BASE_TARGET`.

Notice: this change modifies `tests/stress_budgets.json`, raising four `rss_attrib_mb` entries to `1.0` MiB. `budget-raise-gate` applies; `dev/programme/RULINGS.md` lists mandate `6893738184` as ending `2026-12-15T12:00Z`, so owner review approval is required to merge.

## Head

`6f8b22c581603bce6493dfc0c67ce2fd4f288cc6` (base `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22T13:35Z`).

## Mutation proof

`mutant_run.py --list --diff a8912b46825f7ab650b45c172e1630d8f8c82538...HEAD` drew 0 mutants (all four edited files live under `tests/`). Hand-mutated each added predicate in a `git archive HEAD` copy and ran the killing checks (`budget_table_problems`, `load_budget_table`, `sweep_budget_verdict`, and `_gl_stress_off_pull_requests`):

- `control_unmutated`: `rc=0 GREEN`
- `p807a_always_skip`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `stress`, `budgets`, `rename`, `bad_base`)
- `p807a_drop_budgets`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `budgets`, `rename`)
- `p807a_drop_no_renames`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `rename`)
- `p807a_fail_open`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `bad_base`)
- `p807b_floor_zero` (`MIN_RSS_ATTRIB_MB = 0.0`): `rc=1 KILLED` (`p807b_accepted_0.2; p807b_accepted_0.99`)
- `p845_factor_1_10` (`SWEEP_BASE_FACTOR` default `1.10`): `rc=1 KILLED` (`p845_slow_passed`)
- `p845_always_fallback` (`if False:` in `sweep_budget_verdict`): `rc=1 KILLED` (`p845_4301_failed; p845_4349_failed; p845_slow_passed`)

## Null control

At base `a8912b46825f7ab650b45c172e1630d8f8c82538`:

- P807(a): `lane_stress` with `HPO_CI_EVENT=pull_request GATE_SCOPE=auto` returned `(ran=False, skip=True)` for `README.md`, `tests/stress.py`, `tests/stress_budgets.json`, and an unreadable `GATE_SCOPE_BASE`.
- P807(b): `tests/stress_budgets.json` had four rows with `rss_attrib_mb < 1.0` (`summer/1z/space/valve` `0.4`, `summer/1z/space` `0.5`, `summer_negative/1z/space` `0.5`, `winter_mild/2z/space` `0.8`), and `stress.budget_table_problems` returned `[]` for a planted `0.2` MiB `rss_attrib_mb` row.
- P845: `stress.SWEEP_BUDGET_RATIO` was `68.54`, `hasattr(stress, "sweep_budget_verdict")` was `False`, `#4301` (`71.98 <= 68.54`) was `False`, and `#4349` (`69.93 <= 68.54` and base `69.69 <= 68.54`) was `False`.

## Figures

- `git grep -l -F tests/stress.py -- '*_budgets.json'` -> `tests/mutation_budgets.json`; row unchanged before and after: `max_unpinned_sites: 779`, `max_survivor_fraction: {"changed": 0.2, "full": 0.3}`.
- `python3 -c 'import json; d=json.load(open("tests/stress_budgets.json")); print([(v["rss_attrib_mb"],k) for k,v in sorted(d.items()) if isinstance(v,dict) and v["rss_attrib_mb"]<1.0])'` -> `[]` (4 rows at base, 0 at head).
- `python3 -c 'import json; d=json.load(open("tests/stress_budgets.json")); print(sorted((v["traced_peak_mb"],k) for k,v in d.items() if isinstance(v,dict) and v["traced_peak_mb"]<1.0))'` -> `6` rows (`0.81` to `0.87`, left unchanged; `rss_peak_mb` minimum is `76.3`).
- `python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED` (exit 0).
- `python3 tests/comment_ratchet.py` -> `RESULT base=a8912b46825f files=243 long_units_base=2251 long_units_head=2251` (`comment_ratchet: OK`, exit 0).
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (exit 0).
- `python3 tools/audit/archscore/score.py --diff a8912b46825f7ab650b45c172e1630d8f8c82538` -> `Architecture score: dS +0.0000 NULL` (exit 0).
- `python3 tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (exit 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 180 line(s) added since a8912b46825f judged, 0 refused` (exit 0).
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok` (exit 0).
- `node tools/policy/fragments_sync.mjs` -> `FRAGMENTS ok: 13 canonical fragment(s)` (exit 0).
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` -> `RESULT uncovered_files=0 count` (exit 0).
- `node tools/policy/brief_lint.mjs` -> `ok` (exit 0).

## Raise justification

Payments tried: no code change can eliminate cross-process `ru_maxrss - baseline_rss` import-floor noise (measured 0.0-0.5 MiB on CI in `attributable_reads_the_tree`), and `tests/stress_budgets.json` must satisfy `MIN_RSS_ATTRIB_MB = 1.0` per P807(b); four `rss_attrib_mb` entries rose to `1.0` (`summer/1z/space` 0.5 -> 1.0, `summer/1z/space/valve` 0.4 -> 1.0, `summer_negative/1z/space` 0.5 -> 1.0, `winter_mild/2z/space` 0.8 -> 1.0). `traced_peak_mb` was left unraised (6 rows at 0.81-0.87 MiB) so tracemalloc detection is not loosened.

Architecture score: dS +0.0000 NULL

## Red checks

- `budget-raise-gate`: red until `@tvofi` approves at the head because four `rss_attrib_mb` rows in `tests/stress_budgets.json` increased to `1.0` MiB per P807(b). No cheaper detector applies: `budget-raise-gate` enforces owner review on raises in `*_budgets.json` (and `prepr.sh --body-check` already reports it locally in seconds, standing cost 0 s).

## Forward-carry

- `.github/workflows/tests.yml` carries a stale comment saying `pull_request` always skips `tests/stress.py` (#3885); file is code-owned and outside this group's file list. Carry: dismissed: comment-only note outside R12-CI-STRESS-SCOPE; behaviour lives in `tests/run.sh`.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
