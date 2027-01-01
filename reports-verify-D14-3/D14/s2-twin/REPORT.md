# Audit Round 13 — D14-s2-twin (`neon-high`)

- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope (`D14-s2`):** `M1, M5`: `open, prototype-only, detector, barriered` (88 classes); `M2, M3, M4`: `detector, barriered` (59 classes: 6 `detector` + 53 `barriered`; 29 `open`/`prototype-only` owned by `D14-s1`).
- **Machine:** linux x86_64 4 vCPU, 6.18.65, python 3.14.7, node v22.23.5 (shared 4-vCPU box; all findings report contention-immune counts).
- **GitHub Inputs:** `r12_d14_gh_inputs.py` window `2026-12-30T00:00:00Z..2026-12-31T19:15:35Z` (`base_sha=0875fa9d26dcabd0adacbb5033cac146ce5ca599`, `errors=[]`, `not_reached=[]` on all 7 rows).

## Exposure

Authorized D14 ledger exception: read dev/audit/config/bugclasses.json (all 88 class entries), dev/audit/config/class_ratchet.json (measured_at=0607c41b14), dev/audit/rca/R11-N-objective-as-money.md, dev/audit/rca/R11-N-orphan-doc.md, pre-fix git commits from the local repo (957f4a1ed7^1, 003f89cf9c^1, 1386441425, c8780ea33d, 9c988fc58^1, 21b1ed140, d7b171229, 7215e39df, 234087a510), and the 7-row GitHub snapshot written by dev/audit/harnesses/r12_d14_gh_inputs.py over 2026-12-30T00:00:00Z..2026-12-31T19:15:35Z (base_sha=0875fa9d26dcabd0adacbb5033cac146ce5ca599, errors=[]). Did not read dev/audit/rounds/round13/D14/s2/, any probe/r13-find-* or handoff/audit-r13-* ref, or call gh directly.

## Findings (4)

| ID | Step | Class | Severity | Type | Metric | Null / Perturb | Harness |
|---|---|---|---|---|---|---|---|
| `D14-s2-71` | `D14.M3` | `N-registry-leak` | medium | bug | `5` (coordinators retained of 5) | null `0` / perturb `0` | `dev/audit/rounds/round13/D14/s2-twin/registry_leak_solve_gate.py` |
| `D14-s2-72` | `D14.M3` | `N-order-coupling` | medium | bug | `3` (leaked attribute assignments across 2 rejected branches) | null `0` / perturb `0` | `dev/audit/rounds/round13/D14/s2-twin/order_coupling_co_optimize.py` |
| `D14-s2-73` | `D14.M3` | `N-livehead-operator-cancel` | medium | bug | `25` (live-head non-bot cancelled ci.yml attempts (260.3 runner-minutes)) | null `0` / perturb `0` | `dev/audit/rounds/round13/D14/s2-twin/livehead_cancel_snapshot.py` |
| `D14-s2-74` | `D14.M1` | `I5` | low | hygiene | `8` (drifted class entries (2 open_but_ratcheted + 6 stale_count)) | null `n/a` / perturb `0` | `dev/audit/rounds/round13/D14/s2-twin/ledger_ratchet_drift.py` |

### D14-s2-71: solve_gate._GATES WeakKeyDictionary retains torn-down coordinators via gate.extras after async_shutdown

- **Claim:** Calling HeatPumpOptimizerCoordinator.async_shutdown between _solve_tail and solve_gate.async_publish_solved leaves 5 of 5 coordinator instances strongly reachable in solve_gate._GATES across two gc.collect() passes.
- **Mechanism:** HeatPumpOptimizerCoordinator._solve_tail (custom_components/heatpump_optimizer/coordinator.py:4164-4165) stores functools.partial(self._maybe_run_fuse_advisor, record) and functools.partial(self._maybe_refresh_price_tile, record) in solve_gate.gate_for(self).extras. Because _GATES (solve_gate.py:217) is a module-level WeakKeyDictionary keyed by coordinator, any strong reference from the value (gate.extras, or gate.unplanned closing over hass at issues.py:146) back to the key keeps the coordinator strongly reachable from module globals, defeating weak-key eviction and cyclic GC. async_publish_solved (solve_gate.py:367-370) clears gate.extras and gate.unplanned, but async_shutdown (coordinator.py:4222-4231) never clears them (it only releases pump_arbiter.release(self)). tools/audit/classes/n_registry_leak.py already flags this exact seam (1/1), whereas bugclasses.json's residual prose is stale and still names arbiter_record.py STATES.
- **Command:** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/registry_leak_solve_gate.py`
- **Instrumented symbol:** `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._solve_tail`
- **Perturbation:** Clear gate.extras = () and gate.unplanned = None during coordinator shutdown (--perturb) → `0` (`to_zero`)
- **Proposed fix scope:** Clear gate.extras = () and drop gate.unplanned (or pop the coordinator entry from solve_gate._GATES via a helper) in HeatPumpOptimizerCoordinator.async_shutdown / _release_registrations, and refresh bugclasses.json N-registry-leak residual text.
- **Files:** `custom_components/heatpump_optimizer/coordinator.py`, `custom_components/heatpump_optimizer/solve_gate.py`

### D14-s2-72: HeatPumpOptimizer._co_optimize leaks _dhw_requirement and _space_avail on rejected early return and exception

- **Claim:** When HeatPumpOptimizer._co_optimize rejects a replan via the np.allclose early return or an exception in solve_space, 3 attribute leaks persist on self (1 on early return, 2 on exception).
- **Mechanism:** At custom_components/heatpump_optimizer/optimizer.py:4071-4088, _co_optimize saves kept_avail, kept_requirement = self._space_avail, self._dhw_requirement and overwrites self._dhw_requirement directly from _dhw_build(...). If np.allclose(replanned, dhw_power, atol=1e-4) triggers at line 4079, it returns the incumbent schedule without restoring self._dhw_requirement. If solve_space raises (caught at line 4087), execution falls through to return the incumbent without restoring either self._space_avail or self._dhw_requirement. Callers subsequently read both attributes for scoring and DHW breach accounting (optimizer.py:5555, 5569). tools/audit/classes/n_order_coupling.py catches the 2 except-path leaks (seams=2) but misses the early-return leak at line 4079.
- **Command:** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/order_coupling_co_optimize.py`
- **Instrumented symbol:** `custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize`
- **Perturbation:** Restore kept_avail and kept_requirement whenever the returned dhw schedule is the incumbent (--perturb) → `0` (`to_zero`)
- **Proposed fix scope:** Assign the _dhw_build result to a local variable and only write self._dhw_requirement on adoption (or restore kept_avail and kept_requirement in a try/finally unless adopted); extend n_order_coupling.py to flag unrestored early returns before the restore line.
- **Files:** `custom_components/heatpump_optimizer/optimizer.py`, `tools/audit/classes/n_order_coupling.py`

### D14-s2-73: 25 live-head non-bot ci.yml cancellations lost 260.3 runner-minutes in the 43h window with no barrier

- **Claim:** Over 2026-12-30T00:00:00Z..2026-12-31T19:15:35Z, r12_d14_gh_inputs.py and livehead_cancels.py classify 25 of 36 cancelled pull_request ci.yml attempts as live-head non-bot cancellations totaling 260.3 runner-minutes, while bugclasses.json keeps N-livehead-operator-cancel at total=0, status=detector, barrier=null.
- **Mechanism:** Using the committed snapshot exported from r12_d14_gh_inputs.py (window 2026-12-30T00:00:00Z..2026-12-31T19:15:35Z, base_sha 0875fa9d26dcabd0adacbb5033cac146ce5ca599, errors=[]), 243 ci.yml runs yielded 36 cancelled pull_request attempts: 25 live-head non-bot cancellations (14 code, 8 label, 3 edit; largest attempts: 52876219373/2 78.5 min, 52661960580/1 34.8 min, 52717672289/1 21.2 min, 52898259586/2 16.2 min, 52648716974/1 14.6 min), 4 bot-superseded non-live, 2 non-live non-bot, 2 unattributed live, 2 concurrency non-live, and 1 timeout live (52781482073/1, 122.0 min). Distinct from known-open D14-s1-83 (ledger lost-minutes) and D14-s1-84 (umbrella check names).
- **Command:** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/livehead_cancel_snapshot.py`
- **Instrumented symbol:** `dev/audit/harnesses/livehead_cancels.py:BOT`
- **Perturbation:** Re-attribute @<login> cancellations to @github-actions[bot] (--perturb) → `0` (`to_zero`)
- **Proposed fix scope:** Document or gate live-head ci.yml cancellations (e.g. distinguish intentional workflow cancel causes in concurrency/event handling, keep N-livehead-operator-cancel detector fed by scheduled audit snapshots, and record live window counts in bugclasses.json).
- **Files:** `dev/audit/harnesses/livehead_cancels.py`, `dev/audit/config/bugclasses.json`, `.github/workflows/ci.yml`

### D14-s2-74: bugclasses.json drifts from class_ratchet.json across 8 non-refused entries with no cross-check

- **Claim:** dev/audit/config/bugclasses.json disagrees with dev/audit/config/class_ratchet.json on 8 non-refused entries (2 open_but_ratcheted, 6 stale_count), and tools/audit/fold_ledger.py never reads class_ratchet.json.
- **Mechanism:** Comparing bugclasses.json against class_ratchet.json (measured_at=0607c41b14): (1) 2 classes without a barrier_refusal are marked status='open', detector=null, barrier=null in bugclasses.json despite being ratcheted at count=0 with gate_self_test=true in class_ratchet.json (N-objective-as-money, N-orphan-doc); (2) 6 barriered classes carry stale seam counts in residual/barrier prose relative to class_ratchet.json (N-finally-return 1/0 vs 0, N-staleness 18 vs 14, N-step-grid 1 vs 0, N-swallowed-failure 54 vs 53, N-untracked-task 9 vs 2, P1 80 vs 70). Additionally, N-registry-leak's residual still names arbiter_record.py STATES instead of solve_gate.py:217 _GATES, and class_ratchet.json holds 13 slack slots across 7 classes because tests/class_ratchet.py prints ok on drops without forcing re-record (N-order-coupling 2/5, N-record-before-send 1/3, N-solve-recompute 28/29, N-stale-step-actuation 25/26, P1 66/70, P2 32/33, P7 30/31). Resembles class summary D14-issue-4730 (I5), naming this concrete ledger-vs-ratchet cross-check seam.
- **Command:** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/ledger_ratchet_drift.py`
- **Instrumented symbol:** `tools/audit/fold_ledger.py:classes`
- **Perturbation:** Sync status, barrier/detector stubs, and recorded seam counts in a temporary copy of bugclasses.json against class_ratchet.json (--perturb) → `0` (`to_zero`)
- **Proposed fix scope:** Sync the 8 drifted entries (plus N-registry-leak's stale residual prose) in dev/audit/config/bugclasses.json, and add a cross-check between bugclasses.json and class_ratchet.json in tools/audit/fold_ledger.py or governance checks.
- **Files:** `dev/audit/config/bugclasses.json`, `dev/audit/config/class_ratchet.json`, `tools/audit/fold_ledger.py`

## Coverage (`python3 tools/audit/enumerate.py d14-classes` -> 88 lines)

| Step | Universe | Examined | Not reached | Redispatched answered |
|---|---:|---:|---:|---:|
| `D14.M1` | 88 | 88 | 0 | 0 |
| `D14.M2` | 88 | 50 | 38 | 27 |
| `D14.M3` | 88 | 49 | 39 | 60 |
| `D14.M4` | 88 | 49 | 39 | 64 |
| `D14.M5` | 88 | 88 | 0 | 0 |

### Non-findings and Verified Known-Open Items

- **known open D14-s2-05 no longer describes CI: nightly.yml:752 invokes python3 tests/class_ratchet.py --self-test and only 2 classes (N-leaf-imports-solver, P2) remain gate_self_test=false** — `rg -n 'class_ratchet.py --self-test' .github/workflows/nightly.yml && python3 -c "import json; cr=json.load(open('dev/audit/config/class_ratchet.json')); print(sorted(k for k,v in cr['classes'].items() if not v.get('gate_self_test')))"` → `nightly.yml:752; gate_self_test=false: ['N-leaf-imports-solver', 'P2']`
- **known open D14-s2-81 no longer reproduces: tools/audit/classes/n_staleness.py runs without import error** — `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_staleness.py` → `RC=0; RESULT seams=46 flagged=14`
- **known open D14-s1-84 still reproduces in r12_d14_gh_inputs.py (umbrella check names mismatch)** — `python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --out <tmp> --since 2026-12-30T00:00:00Z --until 2026-12-31T19:15:35Z` → `N-p2b-assembly-reader: universe=16 examined=16 name_mismatch_count=22`
- **N-dispatch-overreach reports zero lost ledger minutes over the 43h GitHub window and self-test passes** — `python3 -I dev/audit/harnesses/r10_rca_flush_dispatch.py --self-test` → `RC=0; planted=1 null=0; gh window: universe=70 examined=70 lost_ledger_min=0.0 total_runner_min=617.7`
- **tests/class_ratchet.py passes all 27 registered classes and 25 executed self-test controls with 0 failures** — `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` → `RC=0; RESULT classes=27 controls_run=25 void=1 failed=0 (13 slack slots across 7 classes)`
- **N-leaf-imports-solver standalone controls pass (skipped in default gate_self_test=false run)** — `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_leaf_imports_solver.py --controls` → `RC=0; null=0, perturb=1, refuse rc=1, failed=0`
- **coordinator.py:5178 N-record-before-send seam is an intentional fail-safe clear of self._ecl110_last_payload before heat_curve.publish so failed/partial sends retry** — `nl -ba custom_components/heatpump_optimizer/coordinator.py | sed -n '5175,5185p'` → `intentional fail-safe clear; class_ratchet N-record-before-send=1/3`
- **entry_tasks.py:53,109 N-untracked-task seams are the centralized EntryTasks tracker itself** — `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py N-untracked-task` → `RC=0; seams=2 at recorded 2`
- **6 barriered classes show trigger.barriered_any=False solely because fold_ledger.py:207 defines barriered_any as (status == 'barriered' and total >= 1)** — `nl -ba tools/audit/fold_ledger.py | sed -n '204,210p'` → `total==0 barriered classes read False by definition`
- **tests/closure.py selftest 2-of-137 failures and tests/entities.py line 2938 (closure.py check --partial) are prepare_baseline.sh --strip artifacts caused by deleted dev/audit/rounds/* files** — `python3 tests/closure.py check --partial --in-dir <tmp>` → `stripped_wt prints PHANTOM on dev/audit/rounds/round10/D0/leads/...; unstripped repo selftest returns expected skip-merge-failed/changed`
- **All remaining executed barrier/detector scripts and slices passed cleanly with 0 failures** — `relay_handoff_lag.py, pulse.py, r10_rca_sav_estimate.py, shell_hazard.py, topic_grammar.py, budget_raise_gate.py, selftest_absorb.py, record_row.py, merge_train.py, selftest_scope_mutants.sh, roster_sync.py, roster_edit.py, agreement.mjs, field_coverage.mjs --self-test, body_push.sh --self-test, moved_paths.py --self-test, features_inputs.py, dst_checks.py, features_cycle.py, features_surface.py, structure.py, ha_contract.py, finite_boundary.py, entities.py slices (P2, P6, P11, N-unload-return, N-no-expiry, N-log-flood, N-confounded-learner)` → `all RC=0 (or ok on every barrier assertion inside the entities.py slices); 0 missing paths in bugclasses.json`

### D14.M5 Permanent Homes & Gate Ceilings

- `tests/class_ratchet.py` (`tests/run.sh:706`, `ci.yml`/`tests.yml` `fast` job `timeout-minutes: 100`; `--self-test` in `nightly.yml:752`, `slow` job `timeout-minutes: 150`): 24 `s2` barriered classes + 3 `open`-but-ratcheted (`N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc`) + `void: P4`. Only `N-leaf-imports-solver` and `P2` keep `gate_self_test=false`.
- `tests/entities.py` (`tests/run.sh:629`, `fast`): `N-confounded-learner`, `N-log-flood`, `N-move-stale-path`, `N-no-expiry`, `N-unload-return`, `P2`, `P6`, plus pins for `I3`, `N-body-lint-bounce`, `N-shared-config`, `P11`.
- `tests/features.py` (`tests/run.sh:603`, `fast`): `N-restart`, `N-shared-config`, `N-staleness`, `P5`, `P7`.
- Other `tests/run.sh` homes: `I1` (`tests/mutation_table.py`, `tests.yml` `mutation` `160m` / `nightly.yml` `330m`), `I2` (`tests/closure.py`), `I5` (`tests/doc_claims.py`), `N-future-instant`/`P1` (`tests/finite_boundary.py`), `N-missing-unit-scale` (`tests/features_inputs.py`), `N-shared-config` (`tests/arch_score_head.py`, `arch-instrument` `60m`), `N-solve-recompute` (`tests/stress.py`, skipped on PRs — `D14-s2-06`), `N-structure-blind` (`tests/structure.py`), `N-untranslated-splice` (`tests/features_surface.py` + `tests/card.mjs`), `P11` (`tests/ha_contract.py`), `P3` (`tests/features_cycle.py`), `P4` (`tests/optimality.py`), `P7` (`tests/dst_checks.py`), `P9` (`tests/card_browser.mjs`, `browser` `20m`).
- Workflow/governance homes: `I3` (`tools/policy/field_coverage.mjs`, `governance.yml` `policy-docs` `20m`), `I4` (`tools/policy/agreement.mjs`, `governance.yml` `wave-script` `10m`), `N-body-lint-bounce` (`body_push.sh`/`prepr.sh`), `N-host-platform-unrun` (`shell_hazard.py`), `N-provisional-gate-red-read-final` + `R10-SELFTEST-RED-INTRODUCED` (`merge_train.py`), `N-train-only-predicate` (`budget_raise_gate.py`, `budget-raise-gate.yml` `5m`), `N-vocabulary-drift` (`roster_sync.py`/`roster_edit.py`, `governance.yml`), `R10-SELFTEST-TABLE-SHRINK` (`selftest_scope.py`), `R10-TOPIC-FAMILY` (`topic_grammar.py`, `pr-contract.yml` `20m`), `R11-SELFTEST-LIVE-CAP-RACE` (`check_scopes.py`), `R11-SELFTEST-TABLE-ADDITIONS` (`selftest_absorb.py`, `selftest-absorb.yml` `30m`), `R9-ROW-STALE` (`record_row.py`, `nightly.yml`).
- Detector-only (no CI barrier): `N-dispatch-overreach`, `N-livehead-operator-cancel`, `N-relay-handoff-starvation`, `N-silent-stop`, `N-unmetered-reference`, `P4`.
- Note: `tests/ci_budgets.json` tracks `critical_path_minutes`, `script_runs_per_push=78`, `script_runs_full_case_pr=88`, and `archscore.*` rather than per-script gate seconds. Wall seconds on this shared box are not reported as final.

### Unfinished

- **`D14.M2`:** I1 (mutation_table.py --scope changed needs origin/main diff and mutation drive budget), I3 (--only census timed out at 240s; --self-test passed), I5 (doc_claims.py timed out at 300s after D5-s2-01 and supported-installs checks passed), I2 (closure.py check needs strace recording dir), N-restart and P5 (features.py timed out at 480s before lines 51753/74212), N-shared-config (arch_score_head.py timed out at 240s), N-solve-recompute (stress.py not run on shared contended host), N-untranslated-splice JS half (card.mjs timed out at 300s; features_surface.py passed), P4 (optimality.py timed out at 240s), P9 (card_browser.mjs needs chromium_headless_shell-1260; VM has 1255), R11-SELFTEST-LIVE-CAP-RACE (check_scopes.py --self-test timed out at 600s).
- **`D14.M3`:** Same 10 s2 classes listed in D14.M3 not_reached (incl. P2 --self-test timing out at 600s); N-log-flood shipped-planted slice helper needed throwaway_git_init (live R10/R12 barrier checks passed); remaining historical pre-fix re-finds beyond N-host-platform-unrun, N-finally-return, N-staleness, and N-vocabulary-drift were not re-checked from git.
- **`D14.M4`:** Full seam sweep across the 10 unreached s2 classes awaits completion of M2/M3; quiet-window wall/CPU/RSS gate timings for M5 were not measured on this shared contended box.

## D14.M2 rerun (round 13 restart)
See `m2_rerun` in REPORT.json: I5, I3, N-shared-config pass; features.py (N-restart, P5) 1 load-sensitive unrelated failure; entities.py 3 failures attributed to worktree artifacts; I1, class_ratchet P2 self-test aborted on infra; N-solve-recompute not run by rule.
