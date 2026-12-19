# Coverage -- D7 step M7, coupling family (slice a5)

Baseline 20d2f3a9e5, WT wt-a5 (clean at the end: `git status` shows only the untracked harnesses/ copy;
`score.py --diff HEAD` -> `dS +0.0000 NULL` after the last revert).

## Enumerated (all instances of the six metrics)
`harnesses/m7_coupling_enum.py` prints every instance with file:line, reading the metric modules themselves
(`layering.measure` details, `footprint.params_over_10_sites`, `shared_inplace_writes.measure` details, and the
`counters.reflective_writes` / `computed_attr_access` node tests applied per node). Totals equal the baseline vector:
7 / 2 / 8 / 1 / 10 / 27 = 55 instances. Line numbers of shared_inplace_writes come from the flattened tree, and
coordinator.py is not rewritten by flatten, so they are the source's (6523 checked).

| metric | instances | findings | non-findings | not prototyped |
|---|---|---|---|---|
| private_cross_module | 7 | 1 (`coordinator -> price_model._raw_value`) | 6 (rename-only) | -- |
| layer_violations | 2 | 0 | 1 (setpoint_check, glue by function) | 1 (snapshots -> store split) |
| params_over_10 | 8 | 1 (`comfort_band._pair_violations`) | 7 (recorded dispositions re-read) | -- |
| shared_inplace_writes | 1 | 1 (`_background_tasks.clear`) | -- | -- |
| reflective_writes | 10 | 0 | 10 (gate-only, weight 0; one group measured inadmissible) | -- |
| computed_attr_access | 27 | 0 | 27 (same) | -- |

## Scores (score.py --diff HEAD inside WT)
- comfort_band pair: dS +0.1699 IMPROVES (params_over_10 8 -> 7)
- known_prices total: dS +0.1926 IMPROVES (private_cross_module 7 -> 6)
- background_tasks clear: dS +5.4429 IMPROVES (shared_inplace_writes 1 -> 0); swap variant inadmissible (footprint +1, multiassigned +1)
- combined (all three): dS +5.8054 IMPROVES, the three terms only, no rise
- tripwire probe (release_registrations): dS -0.0023 WORSENS (inadmissible, coord_footprint 2518 -> 2522)
- reverted: dS +0.0000 NULL

## Behaviour tests run
Per prototype in WT (comfort_band, the only one with a test-file edit): config_flow_steps 1039/1039 (baseline 1039),
features_surface 828 (baseline 828), structure PASSED, arch_score_head 18 PASSED. Differential harness 40000 cases, 0 differing.
Combined copy (`proto-all` = git archive of HEAD + the three patches): guard_pins 606 PASSED, block_duty 282 PASSED,
manual_plan 159 PASSED, assistant 172 PASSED, dst_checks 8 of 142 FAILED -- the same ok/FAIL lines as the baseline copy
(`diff` identical), so not caused by the patches. features.py: "1 of 6488 FEATURE CHECKS FAILED". The one failure is `and the path that proceeds still stamps a resolvable recorded_at (#363)  [recorded_at = 'unknown']`, which asserts a 40-character sha from `git rev-parse HEAD` (tests/structure.py:3347), and the copy is a git archive with no .git. It is environmental and does not touch the patched code. The checks that read the changed lines all passed: `a spawned task is tracked until it lands`, `shutdown lets a pending background save finish`, `a stale price list is not read as today's prices`, `hourly entries cover their own four quarters`, `quarter-hour entries are not stretched to hours`, and `D2-s3-01: under quarter-hour entries the current price is the covering quarter's...`. No baseline total for features.py was taken on this host (a run takes about 40 min under this load), so "no check lost" rests on the patches deleting no check: the diffs touch no test except the one arch_score_head table row

## Not reached, with reason
- **snapshots -> store layering split (layer_violations 2 -> 1 expected): not prototyped.** The move is to split store.py's pure
  domain-declaration half (~lines 92-922) into a pure module that snapshots, boost and coordinator import, and to leave
  QuarantiningStore and LedgerStore in store.py. Why not: it creates a tracked file that must be classified (closure or `INERT`,
  `tests/entities.py`); it moves about 830 lines; four privates the HA half uses (`_sanitize`, `_bound_instants`, `_tries`,
  `_unflag_numbers`) would have to become public or private_cross_module rises by 4; and tests pin store.py by file and function
  name (tests/entities.py:47933 `("store.py", "_bound_instants")`, `store_mod._tries`, `store._unflag_numbers`, `store.DOMAINS` x12).
  The script that holds those pins, tests/entities.py, is recorded at about 3937 s and could not be run on this host (load
  average about 23 on 4 cores) before the hard stop. This is the one candidate left for a designer or fixer to cost.
- **Long suites not run:** tests/entities.py (about 3937 s recorded), tests/features_plan.py (about 1625 s), tests/stress.py,
  tests/optimality.py, tests/doc_claims.py, tests/card.mjs. All of them reach the touched modules by closures.json, and every
  module reaches roughly 32-37 scripts. The behaviour of the comfort_band change is pinned by the differential instead. For the
  other two changes the checks that read the changed lines are in features.py (`_known_prices_for` at :1176-1210 and :4148-4177,
  the background-task shutdown at :31424-31442).
- **Mutation ledger:** the patches change text-pinned lines (33 rows under killed_by/comfort_band.py/_pair_violations.*, 2 under
  coordinator `_known_prices_for`). `tests/mutation_table.py` completeness was not run. Re-pinning is a PR-time obligation of
  whoever lands these patches.
- Security/privacy: none.
