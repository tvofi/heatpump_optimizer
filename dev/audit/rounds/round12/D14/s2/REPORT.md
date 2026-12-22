# Audit Round 12 — D14-s2 (`3b7bae2f984dbdc4b29666e326816db30af4c2ce`)

## Scope and Method

- Seat: `D14-s2` (recurring bug classes).
- Baseline SHA: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`.
- Round-12 delta (`W`): 496 paths (`changed=467`, `pulled_by_closures=29`) computed from `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` via `dev/audit/rounds/round12/finder-cut/cut.py` (including 44 files under `custom_components/heatpump_optimizer/`, all 15 files in `tools/audit/classes/`, `tests/class_ratchet.py`, `tests/mutation_table.py`, `tests/run.sh`, `.github/workflows/tests.yml`, `dev/audit/config/bugclasses.json`, and `dev/audit/config/class_ratchet.json`).
- Cells (from `tools/audit/check_scopes.py --seat D14-s2`):
  - `D14.M1` and `D14.M5`: `open`, `prototype-only`, `detector`, `barriered` (86 classes).
  - `D14.M2`, `D14.M3`, `D14.M4`: `detector`, `barriered` (49 classes: 5 `detector`, 44 `barriered`).
- Every finding below owns at least one file inside `W`, hooks a named production or barrier symbol, comes from a committed harness under `dev/audit/rounds/round12/D14/s2/`, carries a `--null` control, and moves under `--perturb`.
- All wall-clock timings are `provisional: true` (shared 4-vCPU box, `load1` 3.9–11.3 during fan-out).

## Exposure

Exception per `dev/governance/dimensions/D14.md`: read `dev/audit/config/bugclasses.json`, `dev/audit/config/class_ratchet.json`, `dev/audit/config/scopes.json`, `dev/audit/config/finding.schema.json`, `dev/audit/rounds/round12/finder-cut/README.md`, `dev/audit/rounds/round12/finder-cut/cut.py`, `git diff 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674..3b7bae2f984dbdc4b29666e326816db30af4c2ce` for files in `W`, `git log -S` for `scenario_offer.py:342`, and items `C1`–`C62` handed over in the seat prompt. Did not read earlier-round `REPORT.md` files or other seats' reports; did not run `gh`.

## Findings (7 in `W`)

| ID | Class | Step | Severity | Type | Metric | Baseline | Null | Perturb | Owning files in `W` |
|---|---|---|---|---|---|---:|---:|---:|---|
| `D14-s2-01` | `I1` | `D14.M3` | medium | bug | `invalid_mutants` | 1 | 0 | 0 | `tests/mutation_table.py`, `custom_components/heatpump_optimizer/scenario_offer.py` |
| `D14-s2-02` | `N-step-grid` | `D14.M3` | medium | bug | `false_unsnapped_writes` | 2 | 0 | 1 | `tools/audit/classes/n_step_grid.py`, `dev/audit/config/class_ratchet.json`, `custom_components/heatpump_optimizer/coordinator.py` |
| `D14-s2-03` | `P11` | `D14.M3` | medium | bug | `flagged_with_delivers_to` | 3 | 0 | 0 | `tools/audit/classes/p11_write_record.py`, `dev/audit/config/class_ratchet.json`, `custom_components/heatpump_optimizer/circulation.py`, `custom_components/heatpump_optimizer/coordinator.py` |
| `D14-s2-04` | `N-uncleared-issue` | `D14.M3` | medium | bug | `phantom_no_clear_seams` | 1 | 0 | 0 | `tools/audit/classes/n_uncleared_issue.py`, `dev/audit/config/class_ratchet.json`, `custom_components/heatpump_optimizer/scenario_offer.py` |
| `D14-s2-05` | `I3` | `D14.M5` | medium | bug | `unrun_control_classes` | 3 | 0 | 0 | `dev/audit/config/class_ratchet.json`, `tests/class_ratchet.py`, `dev/audit/config/bugclasses.json`, `tests/run.sh` |
| `D14-s2-06` | `N-solve-recompute` | `D14.M3` | low | hygiene | `pr_stress_skip_mismatch` | 1 | 0 | 0 | `dev/audit/config/bugclasses.json`, `tests/run.sh`, `.github/workflows/tests.yml` |
| `D14-s2-07` | `P1` | `D14.M3` | medium | bug | `samples_lost_on_reload` | 5 | 0 | 0 | `custom_components/heatpump_optimizer/flow_lift.py`, `custom_components/heatpump_optimizer/store.py` |

### `D14-s2-01` (`I1`) — `GUARD_OFF` UTF-8 byte-vs-char slice
- `tests/mutation_table.py:299` slices `line[node.test.end_col_offset:]` (a `str`) using a UTF-8 byte offset, unlike `_bound_mutants` (`:225`) and `CLAMP_DROP` (`:282`).
- On `custom_components/heatpump_optimizer/scenario_offer.py:342` (`    if dst == "°C":`), it drops `:` and emits `    if False` (`SyntaxError`).
- `failing_count()` (`:2607`) returns `0 + 1 = 1` when `Traceback` appears in stderr, so `killed()` counts the syntax error as a false-positive kill without exercising the guard (`syntax_error_failing_count=1`, `syntax_error_reads_killed=1`).
- Also quantified `I1` blind spots (card C7, `C59`): `multiline_if=141`, `multiline_clamp=70`, `multiline_cmp=44`, `ternary=1748`, `multi_and_oneline=174` across `custom_components/heatpump_optimizer/`.
- Proposed barrier: slice `line.encode()[node.test.end_col_offset:].decode()` and add a non-ASCII `GUARD_OFF` parseability check in `tests/entities.py`.

### `D14-s2-02` (`N-step-grid`) — detector drift in `n_step_grid.py`
- `SNAP` (`:45`) omits `on_entity_grid`, falsely flagging `inputs.py:844 write_setpoint` (snapped at `:843`) and `coordinator.py:10583 _command_frequency` (snapped at `:10572`, passed via `lambda hz:` to `_freq_watchdog.command`). Adding `on_entity_grid` to `SNAP` clears `inputs.py:844` (`false_unsnapped_writes` `2 -> 1`, `seams_writes` `3 -> 2`); `coordinator.py:10583` remains flagged because taint does not cross the lambda parameter.
- `--perturb-write` (`:236`) and `--perturb-freq` (`:241`) both crash with `AssertionError` against current source.
- `selector_seams()` (`:54-55`) discards `step_grid.py`'s returncode/stderr and prints `seams_selectors=0` with `rc=0` when `step_grid.py` is absent.
- `write_seams()` (`:180`) keys `funcs` by bare name, dropping an earlier class's method on a synthetic duplicate-name fixture (`dup_method_dropped=1`).
- Note: `inputs.py` and `pump_arbiter.py` are outside `W`; owning files in `W` are `tools/audit/classes/n_step_grid.py`, `dev/audit/config/class_ratchet.json`, and `custom_components/heatpump_optimizer/coordinator.py`.

### `D14-s2-03` (`P11`) — `p11_write_record.py` misses `delivers_to` and scans post-write strings
- `AVAIL` (`:38`) omits `delivers_to(...)`, falsely flagging 3 directly guarded write-record seams: `circulation.py::command` (`:61`), `coordinator.py::HeatPumpOptimizerCoordinator._command_frequency` (`:10563`, annotated `# D16-s1-05`), and `pump_arbiter.py::_write` (`:1635`) — plus caller-guarded `mixing_valve.py::ValveTarget.command` (guarded at `coordinator.py:7577`). Patching `AVAIL` to include `\bdelivers_to\(` moves `flagged_with_delivers_to` `3 -> 0` (`flagged` `23 -> 20`).
- `AVAIL.search(seg)` (`:118`) scans the whole unparsed function body including code and string literals *after* the write, so a planted unguarded write that logs `"entity may be unavailable"` afterwards reads `post_write_log_escape=1` (`flagged=0`).

### `D14-s2-04` (`N-uncleared-issue`) — `AnnAssign` and `module.CONST` blindness
- `_const_map()` (`:26-34`) ignores `ast.AnnAssign` (`ISSUE_EXTERNAL_OFFER: Final = "scenario_external_offer"` at `scenario_offer.py:32`), and `_iid()` (`:37-44`) ignores `ast.Attribute` (`scenario_offer.ISSUE_EXTERNAL_OFFER` at `repairs.py:98,138`).
- Result: phantom `no_clear` seam `$ISSUE_EXTERNAL_OFFER` (`seams=11` instead of `10`). Resolving both drops `phantom_no_clear_seams` `1 -> 0` and `seams` `11 -> 10`.

### `D14-s2-05` (`I3`) — `class_ratchet.py --self-test` unrun in CI
- `dev/audit/config/class_ratchet.json` sets `gate_self_test: false` for `N-finally-return`, `N-leaf-imports-solver`, and `P2`, leaving their controls to `tests/class_ratchet.py --self-test`.
- No workflow under `.github/workflows/`, `tests/run.sh`, or `tools/pr/*.sh` invokes `class_ratchet.py --self-test` or those enumerators' `--controls` (`unrun_control_classes=3`).
- `N-finally-return --controls` (0->2, 93s provisional) and `N-leaf-imports-solver --controls` (0->1, 63s provisional) pass when invoked manually.

### `D14-s2-06` (`N-solve-recompute`) — stale PR-gate claim in `bugclasses.json`
- `bugclasses.json` asserts `tests/stress.py`'s work-drift section runs *"on every pull request whose closure reaches the solve"*.
- Since `#3885`, `.github/workflows/tests.yml:461` passes `HPO_CI_EVENT` and `tests/run.sh:827` skips `tests/stress.py` when `HPO_CI_EVENT=pull_request` (`stress_skipped_on_event=1`, `0` on `push`).

### `D14-s2-07` (`P1`) — `ChargeOffset.observe` vs reload domain wipe
- `const.INPUT_PLAUSIBLE_RANGE_C` puts supply, buffer, and DHW probes in `WATER_RANGE_C = (-20.0, 100.0)`.
- Neither `FlowCurveBias.fold_charge()` (`flow_lift.py:417-431`) nor `ChargeOffset.observe()` (`flow_lift.py:168-179`) enforces `0.0 <= supply - store <= FLOW_SUPPLY_MAX_C` (75.0 K), unlike `FlowCurveBias.observe()` (`:390`).
- With 5 valid prior samples (`50 - 40 = 10 K`), one reading (`supply=90.0`, `buffer_c=10.0`, `diff=80.0 K`) is stored via `as_dict()` and rejected whole by both `ChargeOffset.restore()` and `store.DOMAINS["thermal_learning"]["flow_bias/charge_space/#"]`, wiping all 5 prior samples (`samples_before_reload=6`, `samples_after_reload=0`, `samples_lost_on_reload=5`).
- Patching `observe()` in memory to drop diffs outside `[0.0, FLOW_SUPPLY_MAX_C]` gives `samples_lost_on_reload=0` and `store_domain_rejects=0`; `--null` (`80 - 10 = 70 K`) gives `samples_lost_on_reload=0`.

## Non-Findings and Verified Passes

- `ledger_audit.py`: 86 classes (`36 open`, `1 prototype-only`, `5 detector`, `44 barriered`), `enum_drift=0`, `count_errors=0`, `trigger_mismatch=0`, `missing_paths=0`, `class_ratchet=14` (`2 void`: `N-unreleased-hold`, `P4`).
- `barriered_any=false` on 6 `total=0` barriered classes matches `tools/audit/fold_ledger.py:178` (`status == "barriered" and total >= 1`).
- `N-swallowed-failure` ratchet reads `54` below recorded `56` (exit 0 re-record notice); all 4 helper skips in `n_swallowed_failure.py` resolve to unique coordinator methods.
- `N-staleness` flags 12 `unknown` `QUIET` keys (5 with `limit=inf`, 7 finite) by deliberate fail-closed design (`n_staleness.py:15-16`).
- `legionella.py:666` `set_issue("dhw_legionella_unreachable", self.off_step.signature is None, ...)` genuinely raises and clears.
- `livehead_cancels.py:127` (`time.mktime` on UTC strings): `--selftest` passes; file is **outside the round-12 delta**.
- `valve_store.py:73` `coupling_flux_kw` divides by raw `dt_hours` (no live caller passes `0.0`).
- Executed checks (all `RC=0`, wall times `provisional: true`):
  - `tests/class_ratchet.py`: 14 classes, 11 controls, 0 failed (`228s`).
  - `n_finally_return.py --controls`: `0->2`, failed=0 (`93s`).
  - `n_leaf_imports_solver.py --controls`: `0->1`, failed=0 (`63s`).
  - `tests/finite_boundary.py`: 138 passed (`334s`).
  - `tests/ha_contract.py`: 129 contracts + 4 convention checks passed (`2s`).
  - `tests/dst_checks.py` (`HASTUB_TZ=Europe/Stockholm`): 142 passed (`198s`).
  - `tests/doc_claims.py`: 476 passed (`417s`).
  - `tests/structure.py`: passed (`56s`).
  - `tests/delivery_status.py`: 39 rowed, 5 pending, 0 overdue (`3s`).
  - `r10_rca_sav_estimate.py census`: 6/6 ok (`92s`).
  - `agreement.mjs --self-test`: 233/233; `shell_hazard.py --self-test`: ok (`0s`); `topic_grammar.py --self-test`: ok (`1s`); `pulse.py --self-test`: 70/70 (`5s`); `roster_edit.py --self-test`: 327/327 (`118s`); `roster_sync.py --self-test`: 98/98 (`9s`); `selftest_absorb.py --self-test`: 112/112 (`10s`); `merge_train.py --self-test`: 952/952 (`229s`); `selftest_scope.py --self-test` (`24s`, 185/185) + `static` (134 gated, 0 problem); `budget_raise_gate.py --self-test`: 305/305 (`11s`); `relay_handoff_lag.py --self-test`: ok (`0s`); `livehead_cancels.py --selftest`: ok.

## Coverage and Redispatched Items (`C1`–`C62`)

- `D14.M1`: 86/86 examined (`not_reached: []`).
- `D14.M2`: 49/49 examined (`not_reached: []`); `C1` (`P8` open) and `C2` (`N-step-grid` examined; `N-name-sort`/`N-reap-lock` open) marked `not_reached` for `D14-s1` items.
- `D14.M3`: 34/49 examined, 15 `not_reached` (`I2`, `N-body-lint-bounce`, `N-confounded-learner`, `N-log-flood`, `N-move-stale-path`, `N-no-expiry`, `N-restart`, `N-shared-config`, `N-unload-return`, `P3`, `P4`, `P5`, `P6`, `P9`, `R11-SELFTEST-LIVE-CAP-RACE`); `C14`, `C15`, `C19` examined, remaining M3 `C` items `not_reached`.
- `D14.M4`: 34/49 examined, same 15 `not_reached`; `C36`, `C37`, `C41` examined, remaining M4 `C` items `not_reached`.
- `D14.M5`: 86/86 examined (`not_reached: []`). All 44 `barriered` classes are wired into `tests/run.sh`, `governance.yml`, `tests.yml`, or `prepr.sh`, with the two gaps in `D14-s2-05` and `D14-s2-06`; 3 `detector` classes (`N-livehead-operator-cancel`, `N-relay-handoff-starvation`, `N-unmetered-reference`) are manual, `N-silent-stop` is in `governance.yml` (`pulse.py --self-test`), and `P4` is in `tests/run.sh` / `kernel-points.yml`.

## Unfinished

- Timed out at 600s under shared CPU load: `tests/class_ratchet.py --self-test` (and `p2_fact_twice.py --controls`), `tools/policy/field_coverage.mjs` and `--only census`, `tools/audit/check_scopes.py --self-test --repo .`, and `tests/arch_score_head.py` (in batch after `doc_claims.py` + `structure.py`).
- Environment/wall limits: `agreement_py.py --run` requires tag `v6.5.0` (absent under `--no-tags`); `livehead_cancels.py --fetch` requires GitHub API (disallowed for D14).
- Unrun heavy suites: `tests/entities.py`, `tests/features.py`, `tests/optimality.py`, `tests/card_browser.mjs`, `tests/stress.py`, `tests/closure.py check`, `tools/pr/prepr.sh --self-test`.
- Unbuilt probes: `C22`/`C56` quiet-night fixture (>60 min gap), `C59` remaining pre-fix re-finds, `C60` R11 q255/20 census candidates, `C62` replay sweep across barriered/detector classes, and all `D14-s1` open/prototype-only items.

## Harnesses

- `dev/audit/rounds/round12/D14/s2/i1_guard_off_utf8.py`
- `dev/audit/rounds/round12/D14/s2/n_step_grid_drift.py`
- `dev/audit/rounds/round12/D14/s2/p11_write_record_audit.py`
- `dev/audit/rounds/round12/D14/s2/n_uncleared_issue_annassign.py`
- `dev/audit/rounds/round12/D14/s2/ratchet_selftest_wiring.py`
- `dev/audit/rounds/round12/D14/s2/solve_recompute_pr_gap.py`
- `dev/audit/rounds/round12/D14/s2/charge_offset_domain_wipe.py`
- `dev/audit/rounds/round12/D14/s2/ledger_audit.py`
