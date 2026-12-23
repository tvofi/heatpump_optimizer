R12-CI-STRESS-SCOPE implements P807 and P845 (with P831) from `dev/programme/triage/r11-roundend.md`:

- **P807(a)** (`tests/run.sh`, `tests/entities.py`): `lane_stress` runs `tests/stress.py` on a pull request under a scoped gate when the three-dot `--no-renames` diff against `GATE_SCOPE_BASE` touches `tests/stress.py` or `tests/stress_budgets.json`, skips it otherwise, and fails closed (runs it) when the diff is unreadable. Push and local runs continue to run it. Updated `_gl_stress_off_pull_requests` in `tests/entities.py` to drive throwaway git cases (readme, stress, budgets, rename, bad_base, full, push, local).
- **P807(b)** (`tests/stress.py`, `tests/stress_budgets.json`): added `MIN_RSS_ATTRIB_MB = 1.0` and enforced it in `budget_table_problems` on `rss_attrib_mb`. `traced_peak_mb` stays unfloored because `tracemalloc` spreads by ~1% (its six `1z/space` rows sit at 0.81-0.87 MiB, and flooring them to 1.0 MiB would push `traced_fail_threshold` from 1.215 to 1.50 MiB, 1.85x of peak). Raised the four `rss_attrib_mb` rows below 1.0 MiB in `tests/stress_budgets.json` to `1.0`: `summer/1z/space` 0.5 -> 1.0, `summer/1z/space/valve` 0.4 -> 1.0, `summer_negative/1z/space` 0.5 -> 1.0, `winter_mild/2z/space` 0.8 -> 1.0.
- **P845 (+P831)** (`tests/stress.py`): the whole-sweep check sums solve CPU over the scenarios both trees solved (`sweep_budget_verdict`) and judges it against the same-host baseline at the existing `SWEEP_SOLVE_CPU_FACTOR` (`DETECTION_TARGET ** 0.5`, 1.414x), the factor `solve_cpu_median` already uses. `SWEEP_BUDGET_RATIO` (`68.54`) is only the fallback when there is no baseline. The earlier `SWEEP_BASE_FACTOR` 1.05, `SWEEP_BASE_TARGET` 1.10 and the `STRESS_SWEEP_BASE_FACTOR` override are removed.

**Deviation from P845's binding (pending owner confirmation).** The binding asks that "a planted 10% solver slowdown reads fail". This head does not meet that and claims no 10% detection: at the previous head two of three runs read 1.0659x and 1.0508x with no product change in the diff (`probe/r12-4850-retention`), so a factor under 1.10 fails unchanged trees. The smallest uniform slowdown this check fails is one over 1.414x.

**Why the check stays.** The other same-host channels judge covered scenarios only, one scenario at a time or by the median. The sum sees two things they do not: cost in scenarios the branch re-planned, which `judge_work` and the median leave out, and a slowdown outside the kernels confined to a dear minority of covered scenarios, which leaves the median at 1.0. The second is more than re-planning alone. A check in `tests/stress.py` pins both.

Notice: this change modifies `tests/stress_budgets.json`, raising four `rss_attrib_mb` entries to `1.0` MiB. `budget-raise-gate` applies; `dev/programme/RULINGS.md` lists mandate `6893738184` as ending `2026-12-15T12:00Z`, so owner review approval is required to merge.

## Head

`6324fd22305d862a5cb4fabc73a46f979c0283e7` (merge base `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`; `origin/main` at `e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea`, no conflict; measured `2026-12-23T13:38Z`).

## Mutation proof

`mutant_run.py --list --diff 7aaeca63f4714c93fc586e68efb0b3bde8ec762a...HEAD` drew 0 mutants (every edited code file lives under `tests/`), so each added predicate is mutated by hand in a `git archive` copy.

P845, at this head's code, killed by the two `(P845)` checks of `tests/stress.py`:

- `control`: both checks `ok`
- `factor_1.05` (the removed factor put back): KILLED, the recorded-readings check
- `never_fails` (`ok = True`): KILLED, both checks
- `always_fallback` (`if False:`): KILLED, both checks
- `sum_to_median` (the ratio replaced by the scenarios' median): KILLED, the dearest-scenarios check
- `fallback_open` (the fallback always passes): KILLED, the recorded-readings check

P807, taken at `6f8b22c581603bce6493dfc0c67ce2fd4f288cc6` and not re-taken: this change leaves `tests/run.sh`, `tests/entities.py` and `budget_table_problems` alone. `tests/entities.py` was re-run at this head (Figures):

- `control_unmutated`: `rc=0 GREEN`
- `p807a_always_skip`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `stress`, `budgets`, `rename`, `bad_base`)
- `p807a_drop_budgets`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `budgets`, `rename`)
- `p807a_drop_no_renames`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `rename`)
- `p807a_fail_open`: `rc=1 KILLED` (`_gl_stress_off_pull_requests` red on `bad_base`)
- `p807b_floor_zero` (`MIN_RSS_ATTRIB_MB = 0.0`): `rc=1 KILLED` (`p807b_accepted_0.2; p807b_accepted_0.99`)

## Null control

At base `a8912b46825f7ab650b45c172e1630d8f8c82538`:

- P807(a): `lane_stress` with `HPO_CI_EVENT=pull_request GATE_SCOPE=auto` returned `(ran=False, skip=True)` for `README.md`, `tests/stress.py`, `tests/stress_budgets.json`, and an unreadable `GATE_SCOPE_BASE`.
- P807(b): `tests/stress_budgets.json` had four rows with `rss_attrib_mb < 1.0` (`summer/1z/space/valve` `0.4`, `summer/1z/space` `0.5`, `summer_negative/1z/space` `0.5`, `winter_mild/2z/space` `0.8`), and `stress.budget_table_problems` returned `[]` for a planted `0.2` MiB `rss_attrib_mb` row.
- P845: the fixed ratio alone (`<= 68.54`) fails unchanged solvers: #4301 at 71.98x, #4349 at 69.93x and its base at 69.69x, #4867 at 70.4x and its old head at 69.6x (`handoff-wip/r12-fix-4867-vis-comms`).

At this head, the readings that must pass and do, as same-host ratios: #4301 1.003x, #4349 69.93/69.69, #4850 113.7/106.7 = 1.0659x and 115.6/110.0 = 1.0508x, #4867 70.4/69.6. The reading that must fail and does: 1% over the factor.

One further reading of an identical tree on both sides (a scratch probe, one run, not a spread): 0.986x against the capture before the sweep, 1.059x against a second capture after it; the two captures of the same tree differ by 7%. Not pursued into a tuning study, on the orchestrator's instruction.

## Figures

- `git grep -l -F tests/stress.py -- '*_budgets.json'` -> `tests/mutation_budgets.json`; row unchanged before and after: `max_unpinned_sites: 779`, `max_survivor_fraction: {"changed": 0.2, "full": 0.3}`.
- `python3 -c 'import json; d=json.load(open("tests/stress_budgets.json")); print([(v["rss_attrib_mb"],k) for k,v in sorted(d.items()) if isinstance(v,dict) and v["rss_attrib_mb"]<1.0])'` -> `[]` (4 rows at base, 0 at head).
- `python3 -c 'import json; d=json.load(open("tests/stress_budgets.json")); print(sorted((v["traced_peak_mb"],k) for k,v in d.items() if isinstance(v,dict) and v["traced_peak_mb"]<1.0))'` -> `6` rows (`0.81` to `0.87`, left unchanged; `rss_peak_mb` minimum is `76.3`).
- `python3 tests/closure.py selftest` -> `ALL 137 closure shrink pins PASSED` (exit 0).
- `python3 tests/stress.py` with `GOLDEN_REF=7aaeca63f471`, alone on the box -> `ALL 136 STRESS CHECKS PASSED`, exit 0; the sweep line reads 92.1 s vs baseline 96.7 s = `0.9522x` over 54 scenarios, and the covered median `1.096x`, with no product change in the diff.
- `python3 tests/entities.py` -> exit 0.
- `python3 tests/comment_ratchet.py` -> `RESULT base=7aaeca63f471 files=244 long_units_base=2250 long_units_head=2250` (`comment_ratchet: OK`, exit 0).
- Dearest 25 of the 51 synthetic scenarios at 1.99x (the second `(P845)` check): sum `1.6845x`, over the factor; median `1.0`, re-planned or covered.
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (exit 0).
- `python3 tools/audit/archscore/score.py --diff 7aaeca63f4714c93fc586e68efb0b3bde8ec762a` -> `Architecture score: dS +0.0000 NULL` (exit 0).
- `python3 tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (exit 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 203 line(s) added since 7aaeca63f471 judged, 0 refused` (exit 0).
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok` (exit 0).
- `node tools/policy/fragments_sync.mjs` -> `FRAGMENTS ok: 13 canonical fragment(s)` (exit 0).
- `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check` -> `RESULT uncovered_files=0 count` (exit 0).
- `node tools/policy/brief_lint.mjs` -> `ok` (exit 0).

## Raise justification

Payments tried: no code change can eliminate cross-process `ru_maxrss - baseline_rss` import-floor noise (measured 0.0-0.5 MiB on CI in `attributable_reads_the_tree`), and `tests/stress_budgets.json` must satisfy `MIN_RSS_ATTRIB_MB = 1.0` per P807(b); four `rss_attrib_mb` entries rose to `1.0` (`summer/1z/space` 0.5 -> 1.0, `summer/1z/space/valve` 0.4 -> 1.0, `summer_negative/1z/space` 0.5 -> 1.0, `winter_mild/2z/space` 0.8 -> 1.0). `traced_peak_mb` was left unraised (6 rows at 0.81-0.87 MiB) so tracemalloc detection is not loosened.

Architecture score: dS +0.0000 NULL

## Red checks

- `budget-raise-gate / budget-raise-gate`: red until `@tvofi` approves at the head because four `rss_attrib_mb` rows in `tests/stress_budgets.json` increased to `1.0` MiB per P807(b). No cheaper detector applies: `budget-raise-gate` enforces owner review on raises in `*_budgets.json` (and `prepr.sh --body-check` already reports it locally in seconds, standing cost 0 s).

## Forward-carry

- `.github/workflows/tests.yml` carries a stale comment saying `pull_request` always skips `tests/stress.py` (#3885); file is code-owned and outside this group's file list. Carry: dismissed: comment-only note outside R12-CI-STRESS-SCOPE; behaviour lives in `tests/run.sh`.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

