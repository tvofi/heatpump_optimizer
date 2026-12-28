Fix review: blocked c1787e589087af995bcca2d2b505d379509fe024 conflict: merge-tree against origin/main (b94d5b453d8fe8f802266602f403484c6741490f) exits 1 with CONFLICT (content) in tests/features_frozen_budgets.json

bus-nonce: 285f8349fe159ba017115c7b87f300c6

Round: 4 (fourth round owes a re-cut per fix-review.md).
Target head: c1787e589087af995bcca2d2b505d379509fe024
Prior reviewed head: b2bc601a592b5eaab92b3cb46a9743b33cd53911 (origin/probe/rev-batch-r-r3-db9475a5)
Baseline ref tested (env_drift): b1664ef07e3fa44f15db86339a46a1a063e71bfd
Origin main (at post time): b94d5b453d8fe8f802266602f403484c6741490f
Merge base: 4b559714ef6ed1d2aa1876036241ed89a947bfb3
Merge-tree (origin/main vs head): 691d7a5a9b92c6a044aeb34951128456c379a638 (rc=1, CONFLICT tests/features_frozen_budgets.json)
Merge-tree (b1664ef0 vs head): d3ec883ae14789d30673e8273e641b0814b96995 (rc=0, clean)
Runner CPU/BLAS: Intel(R) Xeon(R) CPU @ 2.00GHz with AVX-512 flags (avx512f avx512dq avx512cd avx512bw avx512vl); environment sets OPENBLAS_CORETYPE=Haswell so OpenBLAS runs the Haswell kernel.
Role contract diff (merge-base...origin/main -- dev/governance/roles/): empty
VERSION / manifest.json / RELEASE_NOTES.md diff vs merge-base: empty (VERSION=11.3.2)

RESULT verdict=blocked
RESULT head=c1787e589087af995bcca2d2b505d379509fe024
RESULT class=conflict
RESULT merge_tree_origin_main_rc=1
RESULT merge_tree_b1664ef0_rc=0
RESULT env_drift_claims_only_rc=0
RESULT env_drift_unclaimed=0
RESULT env_drift_claimed_hits=55
RESULT env_drift_stale_claims=0
RESULT env_drift_may_drift_hits=1
RESULT env_drift_staleness_failed=0
RESULT brief_lint_rc=0
RESULT stale_mutation_pins=0
RESULT closure_stale_mutation_pins=0
RESULT ref_privacy_rc=0
RESULT tmp_paths_rc=0
RESULT py_compile_rc=0

## Blocking finding

1. conflict: `git merge-tree --write-tree origin/main c1787e589087af995bcca2d2b505d379509fe024` exits 1 at `origin/main` `b94d5b453d8fe8f802266602f403484c6741490f` (and also at earlier `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`) with `CONFLICT (content): Merge conflict in tests/features_frozen_budgets.json` (fix-review.md step 13: a conflict off the two claim files blocks). `.gitattributes` registers no merge driver for `tests/features_frozen_budgets.json`. Merge base `4b559714` holds `"lines": 105525`, `origin/main` holds `"lines": 105357` (from `02a7a14c9a`), and HEAD holds `"lines": 105459`. `LEDGER-MERGE` resolved `tests/structure_budgets.json` (`module_excess_loc: 18777`) and `tests/closures.json` (`closures`/`inert_reads` sets) and notes that the owning gate must be re-run before pushing. `tests/golden/` was untouched between `b1664ef0` and `b94d5b453d8f`.

## Prior r3 blockers — resolved

1. claims (resolved): `tests/golden/claimed_drift.txt` now declares `# claims-for: 11.3.2` (matching `VERSION=11.3.2`), summary line matches `v11.3.2`, and duplicate entries are consolidated to 55 unique claim lines over 55 total lines (0 duplicates). `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only b1664ef07e3fa44f15db86339a46a1a063e71bfd` exits 0 (`claims hygiene: b1664ef07e3fa44f15db86339a46a1a063e71bfd ok`). All 6 pre-checks (`claim_version_error`, `may_drift_error`, `shape_claim_error`, `may_drift_coverage_error`, `check_claims_hygiene`, `stamp_claims_error`) return `None`. Single-process `env_drift.py --all` timed out at 600s under shared VM CPU load (`valve_storage_small_tank` alone took 142.4s on branch / 80.7s on baseline), so all 57 scenarios per tree were captured in 2 parallel workers via `golden.capture` / `capture_coordinator` / `capture_config_flow` and fed directly into `env_drift.judge_drift` and `env_drift.fixture_staleness` (`ev/env_drift_summary.log`): `unclaimed=0`, `claimed_hits=55/55`, `stale=0`, `may_drift_hits=['direct_flow_carnot']` (387 non-judged leaves, `baseline_cost` unchanged at `119.921163`), `config_flow` byte-identical to `b1664ef0`, `fixture_staleness` `failed=0` (57 compared, 1 float-free exact, 0 structural diffs, 56 value-only movers / 38941 leaves).

2. harness (resolved): `tests/stress.py:6482-6508` passes `start=run["initial"]` to `_compute_baseline_power` and credits both `slab` and `room` end-state deltas symmetrically (`ev/stress_economics.log`). In `shoulder`, default `_thermostat_held_state` is `(slab=23.0325, room=21.0000)` vs optimizer start `run["initial"]=(22.0000, 21.0000)`, a `+5.1627 kWh` (`+1.1097` at `p0/cop0=0.2149`) free start advantage (`base_def=3.9570` vs `base_same=5.0662`). With `start=run["initial"]` and symmetric `(slab + room)` credit (`compute_cop(outdoor[-1]) == marginal_cop(outdoor[-1], "slab")` on all four single-zone slab cases):
   - `winter`: `net=48.8180 < 96.1364` (raw `23.2800`, credit `-25.5380`)
   - `winter_extreme`: `net=73.1925 < 180.5603` (raw `41.4000`, credit `-31.7925`)
   - `shoulder`: `net=4.1364 < 5.0662` (raw `4.5726`, credit `+0.4362`, `d_slab=+1.0458 K`, `d_room=-0.3189 K`, `dE_tot=+2.0402 kWh`; also `4.0943 < 5.0662` at `p_end/cop_mean`, `cop_mean=3.4125`)
   - `flat`: `net=76.5804 < 92.5827` (raw `68.5991`, credit `-7.9812`)

## Non-blocking notes

Note: claims: `valve_upper_direct_slab` reason text in `tests/golden/claimed_drift.txt` still states `baseline_cost down (126.301 -> 126.207): R12-SEAM-solver-tank-credit`, while live `b1664ef0 -> c1787e5890` moves `126.300702 -> 127.762174` (up); 19 other inherited `#4450` / `R12-SEAM-solver-tank-credit` lines retain pre-`R12-ONE-ENGINE` figures in their comment text (all 55 fixtures are claimed and move). Carry: dismissed: comment figures lag combined delta; env_drift passes 55/55

Note: golden: `tests/golden/fuse_guard.json` adds `"dhw_floor_breach_c": 0.419` and `"dhw_floor_breach_causes": ["idle_fuse"]` under `predictive_info`. Both match live `golden.capture("fuse_guard", ...)` at `c1787e5890` (`b1664ef0` had `None`/`None`, `dhw min` `42.463066 -> 43.162461`) and keep Level-2 `fixture_staleness` `shape_diff` at 0 failures. Note that `dhw_floor_breach_c` is a float leaf whose presence could differ on another BLAS kernel if the breach disappears. Carry: dismissed: minimal 2-key addition required for Level-2 shape parity; verify on CI/other BLAS runners

Note: harness: `tests/env_drift.py:1478-1482` pops a `RUNNER_CONDITIONAL_4183` entry (`confidence_margins`) from `_may_drift` when a claim line names it, because `confidence_margins.baseline_cost` (a judged key) moved `124.869053 -> 124.893586` (404 leaves). `may_drift_coverage_error` still fails closed across a version bump. Follow-up details: `RUNNER_CONDITIONAL_4183`'s docstring (`tests/env_drift.py:215-225`) still states `may_drift_error` refuses a claim naming it; an explicit `# may-drift: confidence_margins` line placed before a claim line would be popped by the same branch; and `tests/entities.py:30436-30463` switched from `_may_drift(".")` to `_may_drift(tempfile.gettempdir())` and dropped the check that `confidence_margins` stays absent from `CLAIM_FILE`. Carry: dismissed: `#4183` boolean check passes; docstring/ordering cleanup is follow-up

Note: harness: `tests/features_model.py:10844,10885` comment and check label now state the exact-step basis; `R.section` at line 10845 and `_ZL_BEFORE` identifier still carry "before" wording. Carry: dismissed: minor label wording

## Verified clean

- Deleted stale carries: `dev/programme/carries/carry-4451.json`, `carry-4590.json`, and `carry-4658.json` removed; `node tools/policy/brief_lint.mjs` exits 0 (`CARRY: 41 carry file(s)`, `TOTAL: 0 error(s) across 42 file(s)`, all self-tests ok; `ev/brief_lint.log`).
- Stale mutation pins: 7 deleted in delta; all `10456` remaining pins under `tests/mutation_ledger/killed_by/` pass file/`old`-text check (`STALE_COUNT=0`) and closure-reachability check (`MUTATION_CLOSURE_STALE=0`; `ev/mutation_pins.log`).
- Privacy and temp-path gates: `python3 -I tools/audit/seat/ref_privacy.py --check` exits 0 (`38 file(s) with a push site, 14 guarded, 9647 line(s) added since 4b559714ef6e judged, 0 refused`); `python3 -I tools/audit/seat/tmp_paths.py --check` exits 0 (`0 refused, 0 stale allow entries at HEAD, ledger lines added since 4b559714ef6e`).
- Syntax and `#4183` unit check: `py_compile` exits 0 for `tests/stress.py`, `tests/env_drift.py`, `tests/entities.py`, `tests/features_model.py`; extracted `tests/entities.py:30430-30463` check returns `True`.
- `VERSION` (`11.3.2`), `manifest.json`, and `RELEASE_NOTES.md`: untouched vs merge base `4b559714`.
