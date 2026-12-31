# D14-s1-twin Audit Report (Round 13)

- **Dimension:** `D14` — Recurring bug classes
- **Seat:** `D14-s1-twin` (scope `D14-s1`: `M2`, `M3`, `M4`; axis `open`, `prototype-only`)
- **Model:** `neon-high`
- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Enumerator:** `python3 tools/audit/enumerate.py d14-classes` (88 total classes: 28 `open` + 1 `prototype-only` = **29** in `D14-s1`; 53 `barriered` + 6 `detector` = 59 in `D14-s2`)
- **Contention note:** shared remote container (`load1` 4.98–6.67, `thread_factor=1.000`); all findings rest on contention-immune counts or deterministic values.

## Exposure

Read `CLAUDE.md`, `AGENTS.md`, `dev/governance/roles/COMMON.md`, `dev/governance/dimensions/D14.md`, `dev/audit/README.md`, `dev/audit/config/finding.schema.json`, `dev/audit/config/scopes.json`, `dev/audit/config/class_ratchet.json`, and `dev/audit/config/bugclasses.json` (ledger exception granted by `D14.md`). Verified existence and subjects of the 32 commit SHAs referenced by the 29 open/prototype-only entries in `bugclasses.json` via `git cat-file`/`git show`, plus pre-fix snapshots of `1c4d70fdd~1:custom_components/heatpump_optimizer/coordinator.py`, `3defa2d58~1:custom_components/heatpump_optimizer/const.py`, and `c59672bc8~1:custom_components/heatpump_optimizer/currency.py`.

For the 5 authorized API-read classes (`N-postreview-merge-red`, `N-approval-rebuy`, `N-gate-yield`, `N-p2b-assembly-reader`, `N-orphaned-handoff`) only, ran `dev/audit/harnesses/r12_d14_gh_inputs.py` read-only over window `2026-12-30T00:00:00Z..2026-12-31T19:15:35Z` (`schema=r12-d14-gh-inputs/v1`, `base_sha=0875fa9d26dcabd0adacbb5033cac146ce5ca599`, `errors=0`, `rc=0`) and read only those 5 rows via `analyze_gh_inputs.py`. Did not inspect any earlier finding reports, registers, issues, PRs, `probe/r13-find-*` refs, `handoff/audit-r13-*` refs, or the paired finder directory.

## Method & Coverage

| Step | Enumerator | Universe | Examined | Not Reached | Notes |
|---|---:|---:|---:|---:|---|
| `D14.M2` | `python3 tools/audit/enumerate.py d14-classes` | 29 | 29 | 0 | All 28 `open` + 1 `prototype-only` classes mapped against `bugclasses.json`, `class_ratchet.json`, and baseline tree. |
| `D14.M3` | `python3 tools/audit/enumerate.py d14-classes` | 29 | 29 | 0 | Standalone harnesses + existing ratchets + 5 GH input rows executed with `--null`/`--perturb` controls; `N-postreview-merge-red` had 5/5 recarry merges unmeasured (see Unfinished). |
| `D14.M4` | `python3 tools/audit/enumerate.py d14-classes` | 29 | 29 | 0 | 4 new findings (`D14-s1-71`..`74`), 2 known-open reproductions (`D14-s1-04`, `D14-s1-84`), 1 known-open context (`D14-s1-82`), and 22 held/clean classes. |

Redispatched items `C1..C151`: 97 `examined` (D14-s1 open/prototype-only axis and the 5 GH API-read classes), 54 `not_reached` (owned by `D14-s2` detector/barriered axis or `D14-s3` nightly-replay axis). See `REPORT.json` for each `C<n>` disposition.

## Findings

### D14-s1-71 — `N-copy-style` (low, hygiene, `D14.M4`)
- **Claim:** `strings.json` and 5 shipped translations (`da`, `en`, `fi`, `nb`, `sv`) mix 60–66 straight double-quoted strings with 1 typographic single-quote string (`.issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store`), and `strings.json` plus `translations/en.json` write `7°C` without a space beside 77 spaced `°C` occurrences (`.services.set_thermal_parameters.fields.heat_pump_cop_nominal.description`).
- **Harness:** `dev/audit/rounds/round13/D14/s1-twin/detect_copy_style.py`
- **Result:** `quote_outliers=6`, `degree_nospace_outliers=2`, `total_outliers=8` (`--null`: `0`, `--perturb`: `4`).
- **Barrier:** normalize the 8 outlier entries and add this check (~0.2 s) to the fast lint gate.

### D14-s1-72 — `P10` (medium, bug, `D14.M4`)
- **Claim:** On a coupled two-tank install with a space-dominant cycle and wood-tank rate, `coordinator._best_effort_cycle_step(self._record_accuracy)` (`coordinator.py:3854` -> `coordinator.py:516`) executes `ThermalModel.simulate_step` synchronously on the asyncio event loop thread via `coordinator.py:7036` (`fold_flow_lift`) -> `thermal_learning.py:1411` (`fold_coupling`) -> `flow_lift.py:449` (`coupling_sample`) -> `flow_lift.py:238`.
- **Harness:** `dev/audit/rounds/round13/D14/s1-twin/detect_p10_coupling_loop.py`
- **Result:** `loop_thread_simulate_step_calls=1`, `total_simulate_step_calls=1`, `null_separate_tanks_calls=0`, `perturb_tanks_coupled_false_calls=0` (`--null`: `0`, `--perturb`: `0`).
- **Barrier:** run `coupling_sample` through `_await_off_loop` (matching `_hybrid_replayed` at `coordinator.py:826`) and add a coupled two-tank scenario to `tests/replay.py`'s P10 arm (~1 s).

### D14-s1-73 — `N-period-rollover` (medium, bug, `D14.M4`)
- **Claim:** `tariff.PeakTracker.observe` (`tariff.py:277`) rolls over on `month != self.month` instead of `month > self.month`, so one backward-dated prior-month sample (`2026-11-30`) followed by a resumed December sample wipes December's billable peaks (`7.000 kW` -> `1.000 kW`, `lost_kw=6.000 kW`) and overwrites `closed_peaks` with November's `2.000 kW`. Call sites `coordinator.py:6080` and `6188` pass `dt_util.now()` without monotonicity filtering.
- **Harness:** `dev/audit/rounds/round13/D14/s1-twin/detect_period_rollover.py`
- **Result:** `dec_peak_before_kw=7.000`, `dec_peak_after_kw=1.000`, `closed_peak_after_kw=2.000`, `lost_kw=6.000`, `null_forward_closed_peak_kw=7.000` (`--null`: `lost_kw=0.000`, `--perturb`: `lost_kw=6.000`). Also notes `dhw_draws.py:75` splits direct wrapped tuples at midnight (`dhw_wrapped_split_entries=2`); `parse_windows` splits wrapping specs into two segments before calling it.
- **Barrier:** roll over only on `month > self.month` and add a backward-timestamp regression check to `tests/features.py` (<0.1 s).

### D14-s1-74 — `N-orphaned-handoff` (low, hygiene, `D14.M4`)
- **Claim:** In window `2026-12-30T00:00:00Z..2026-12-31T19:15:35Z`, `r12_d14_gh_inputs.py`'s 3-juncture predicate over 49 origin `handoff`/`handoff-body` refs reports 1 stranded pair (`r13-nzone-proto-p1-p3`, `age_h=56.73`, `handoff_sha=40ece60994b595fecb772a2d002051855993572f`, `body_sha=53b638dcd56c651a04a801694c2126f57dc8344e`, `open_prs=[]`, `closed_prs=[]`, `repair=opener`), plus 1 dangling `handoff-body` ref without a `handoff` ref (`r12-nzone-card-docs-r3`). Distinct from known open `D14-s1-82` (`bus.sh orphans` false positives).
- **Harness:** `dev/audit/rounds/round13/D14/s1-twin/analyze_gh_inputs.py`
- **Result:** `orphaned_handoff_universe=49`, `orphaned_handoff_examined=49`, `orphaned_handoff_stranded=1`, `orphaned_handoff_no_handoff_ref=1`, `no_body=46` (`--null`: `0`, `--perturb`: `1`).
- **Barrier:** disposition `r13-nzone-proto-p1-p3` and `r12-nzone-card-docs-r3`, and promote the 3-juncture predicate to a standing read-only check.

## Known-Open Reproductions & Non-Findings

- **Known open `D14-s1-04` (`N-comment-style`):** `tests/comment_ratchet.py` -> `RESULT base=1a7fac2950a0 files=282 long_units_base=1844 long_units_head=1844` (`rc=0`).
- **Known open `D14-s1-84` (`N-p2b-assembly-reader`):** `analyze_gh_inputs.py` -> `p2b_universe=16 p2b_examined=16 p2b_items=22 p2b_name_mismatch=22` (every `ci.yml` push run rewritten to `CI code pr=- base=- sha=...`).
- **Known open `D14-s1-82` context (`N-orphaned-handoff`):** 46/49 origin handoff refs carry `reason='no_body'` under the 3-juncture predicate.
- **`N-approval-rebuy`:** `universe=20`, `examined=20`, `unchanged_rebuy=0`, `same_head_repeat=7`.
- **`N-gate-yield`:** `universe=42`, `examined=42`, `blocked=0`.
- **`N-instrument-locator`:** `tools/audit/classes/n_instrument_locator.py` -> `mislocated=0` (`rc=0`). `text_ledger.py`'s `outline` (3,852 files) and `scan_js` (149 files) also returned 0 mismatches; `py_units` (2,530 files) showed 3 escape-sequence differences (AST-unescaped `\"`/`\\` on the reported lines).
- **`N-objective-as-money`:** `tools/audit/classes/n_objective_as_money.py` -> `seams=0` (`rc=0`).
- **`N-orphan-doc`:** `tools/audit/classes/n_orphan_doc.py` -> `orphan_doc=0` (`rc=0`).
- **`N-name-sort`:** `detect_open_classes.py` -> `name_sort_splits=0` across all 6 shipped languages (`da`, `de`, `en`, `fi`, `nb`, `sv`, 92 entities each) with `ENTITY_FAMILY_OVERRIDES`.
- **Remaining classes (`detect_open_classes.py`, `new_violations=0`, `--null`: `0`, `--perturb`: `2`):** `N-dead-input=0`, `N-duplicated-rule=0`, `N-entity-metadata=0`, `N-entry-data-placement=0`, `N-event-misattribution=0`, `N-future-clamp=0`, `N-inverted-aggregate=0`, `N-partial-payload-parse=0`, `N-partial-window-extrapolation=0`, `N-reap-lock=0`, `N-stamp-claim-conflict=0` unexpected (1 documented empty-base refusal), `N-table-value=0`, `N-unbounded-retention=0`, `N-unordered-tiebreak=0`, `N-wrong-law=0`, `P8=0`.

## Leads (Outside Findings)

1. `unknown` — `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:4250` (`STRINGS.fi['editor.currency']`): `"Valuta"` (Swedish/Norwegian/Danish) instead of Finnish `"Valuutta"`.
2. `unknown` — `custom_components/heatpump_optimizer/curve_learning.py:89` (`CurveLearner.observe`): `closed = day != self.open_day` shares the non-monotonic rollover operator of `tariff.py:277`.
3. `unknown` — `custom_components/heatpump_optimizer/translations/fi.json:1452-1453`: `+1…+2` uses Unicode ellipsis for numeric range notation (2 occurrences, 0 ASCII `...`).

## Unfinished

- `D14.M3` / `D14.M4`: `N-postreview-merge-red` had 5/5 recarry merges in window `2026-12-30T00:00:00Z..2026-12-31T19:15:35Z` unmeasured (`no_runs_at_merge=2`, `no_runs_at_parent1=3`), so `reddened_merge_count=0` is not a clean verdict.
- `D14.M4`: static sweeps for `N-reap-lock`, `N-event-misattribution`, `N-wrong-law`, `N-table-value`, and `N-duplicated-rule` ran targeted checks rather than full symbolic proofs across all 160 Python modules.

## Harnesses

- `dev/audit/rounds/round13/D14/s1-twin/detect_copy_style.py`
- `dev/audit/rounds/round13/D14/s1-twin/detect_p10_coupling_loop.py`
- `dev/audit/rounds/round13/D14/s1-twin/detect_period_rollover.py`
- `dev/audit/rounds/round13/D14/s1-twin/analyze_gh_inputs.py`
- `dev/audit/rounds/round13/D14/s1-twin/detect_open_classes.py`
