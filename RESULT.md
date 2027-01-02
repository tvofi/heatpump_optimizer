INCOMPLETE (Parts A, B, E and OPTION_KEYS carry built; Part C, Part D, E13-RULE-LINK, D16-s1-78 and calendar.py carry deferred)
Code head: 2ae7f081d54f305e171f980d0f73f711b0b5df8f on refs/heads/handoff-wip/r13-audit-universe-agy
Base: 2f84075bd919e20df1bef111db879414b2e34b6d on refs/heads/handoff-wip/r13-hold-ledger-joined2

## Delivered (11 files, +297/-129)
- **Part A**
  - `E13-T-band_model_gap`: set `thresholds.band_model_gap` to `0.2` (`provisional: true`) in `dev/audit/config/objective.json`; updated `tools/audit/regret_oracle.py` arm :672 to `band=inside` (measured `winter_typical/winter_cold` `plant-error 1.0`: `C_real=49.2490`, `model_gap=0.0000`, `band=inside`).
  - `D14-s2-74`: moved `N-objective-as-money`, `N-orphan-doc`, `N-instrument-locator` to `status: "barriered"` pointing to `dev/audit/config/class_ratchet.json` (`N-instrument-locator` retains `barrier_refusal`); removed stale hardcoded counts from `N-finally-return`, `N-staleness`, `N-step-grid`, `N-swallowed-failure`, `N-untracked-task`; added `RATCHETED-OPEN` violation + 2 self-test arms in `tools/audit/fold_ledger.py`; ran `fold_ledger.py refresh`.
  - `D14-s2-04`: updated detector strings for `R10-SELFTEST-TABLE-SHRINK`, `R11-SELFTEST-TABLE-ADDITIONS` (`check --traces DIR`), and `I4` (`agreement_py.py --out AGREEMENT_JSON && node tools/policy/agreement.mjs --py-json AGREEMENT_JSON`).
  - `D14-s2-75`: dropped the 3 dead anchors (`D12-s2-01` `thermal_model.py`, `D2-s1-01` `thermal_model.py`, `D2-s1-02` `mixing_valve.py`) from `PLANTS` and `JUDGED` in `tools/audit/classes/p2_fact_twice.py`. `--control` no longer crashes with `AssertionError`; `--fixture` passes (`fixture.sites=22`, `fixture.total=0`); tree `seams_live=33` matches `class_ratchet.json`.
  - `D1-s1-74`: added `_await_process` to `SOLVE_FNS` and `EXECUTOR_DISPATCHERS` in `tools/audit/enumerate.py`, excluded dispatcher definitions themselves, and emitted `<fn> copies its inputs` when no coordinator attribute crosses (`d1-solve-state`: 4 lines / 2 fns -> 11 lines / 9 fns); added self-test arm.
- **Part B** (`R13-WRITE-DOOR` and `R13-HOLD-LEDGER` present on `2f84075bd919`)
  - `D16-s1-05`: moved `import harness` block below `sys.meta_path.insert(0, _Hook(patches))` in `tools/audit/product_reads.py` `launch()` and added re-entry guard in `held()` + `inputs.py` self-test arms (`inputs-held` reached, 0 holds outside `PKG`).
  - `D16-s2-03`: tracked `by_services`/`by_entry` in `patch_coordinator` and shared `_coord_pass()` so writes/holds outside `pump_arbiter.apply` receive a coordinator pass while coordinator-less calls remain `outside every pass` (+ `write_outside` self-test arm).
  - `D16-s1-04`: recorded `boost_active`, `disinfection` (`_disinfecting`, `REASON_LEGIONELLA`, `legionella.arbiter_view()`), `upgrade` (`store` migration hook + `_store_origin`), and `unavailable_any` on every pass without touching `InputReader`; `token_holds` keeps returning `None` when a field is absent. Self-test proves all 14 `census.STATES` are witnessable and `unavailable_any=False` reads `False`.
- **Carry (`OPTION_KEYS`)**: `tools/audit/product_reads.py` AST-loads `OPTION_KEYS` from `tests/generality_matrix.py:OPTION_AXIS_KEYS` (`combi_tank` now includes `CONF_COMBI_STORE`).
- **Part E** (`R13-SEVERITY-TEXT` PR #5813 present on `2f84075bd919`)
  - Added `effect`, `reach`, and `effect_size` to `dev/audit/config/finding.schema.json` properties (round 14+ requirement; kept optional in top-level `required` for older rounds), regenerated `.claude/workflows/audit-find.js` via `fold_ledger.py sync`, and added the three fields to verifier votes and judge verdicts in `.claude/workflows/audit-verify.js`.
  - Updated `dev/governance/dimensions/D16.md` lines 67 and 71 to separate uncrossed levels with `;` (95/95 lines, 1523/1523 tokens).
  - Added `uncrossed-levels` universe in `tools/audit/enumerate.py` splitting on `;` (preserves D4's internal comma; prints 9 levels live) + 2 self-test arms.

## Deferred / not built
- `E13-RULE-LINK`: `_unlinked_rules` states no existing class holds an instance of `comment-readback.md` or `writing-for-agents.md`; `PREP.md` says the planner names the two classes first.
- `D16-s1-78`: `assistant_flow.py` is already absent on `2f84075bd919`; remaining 8 `domain=?` lines in `d16-writes` (incl. `coordinator.py:2467 _disinfection_switch`) are dynamic/uncalled wrapper senders (`service_calls.py` / `enumerate.py:144`).
- Part C (`D12-s2-05`, `D12-s3-76`, `D12-s1-73`): waits on `R13-SETTINGS-TABLE` (`setting_ranges.py` absent on `2f84075bd919`).
- Part D (`D14-s3-01`, `E13-D12-LEDGER`, `E13-D16-LEDGER`): waits on `R13-FINDER-RECORDS` (`round12/JUDGE.json`, `round13/JUDGE.json`, `round13/product-reads/` absent on `2f84075bd919`; turning on `D14-s3-01` before round 9/12 records or reasons land would redden `check`).
- Carry `SURFACE_MODULES`/`P6_CONSUMER_MODULES`/`USER_PLATFORMS`: `calendar.py` is absent on `2f84075bd919`.

## Verified (rc=0 unless noted)
- `tools/audit/product_reads.py --self-test`: `SELF-TEST passed (644 arms)` (`logs/product_reads_selftest.log`)
- `tools/audit/fold_ledger.py --self-test` + `check`: passed, `0 violation(s)` (`logs/fold_ledger.log`)
- `tools/audit/enumerate.py --self-test` (after `D1-s1-74`, before `uncrossed-levels`): `SELF-TEST passed (186 arms)`; post-edit targeted `uncrossed-levels` (9 live + comma/drop) + `d1-solve-state` (11 live) passed (`logs/enumerate_checks.log`)
- `tools/audit/classes/p2_fact_twice.py --fixture`: `fixture.sites=22`, `fixture.total=0`; tree `seams_live=33` (`logs/p2_fact_twice.log`)
- `tools/audit/regret_oracle.py grid --cells winter_typical/winter_cold` + `band()`/`judge_gap()` check: `band=inside`, `model_gap=0.0000` (`logs/regret_oracle.log`)
- `node tools/policy/check-wave-script.mjs`: `385 passed, 0 failed` (`logs/check_wave_script.log`)
- `node tools/policy/agreement.mjs --self-test`: `SELF-TEST 253 of 253 probes held` (`logs/agreement_selftest.log`)
- `node tools/policy/policy_lint.mjs --budgets`: `D16.md` `95/95` lines, `1523/1523` tokens (`logs/policy_budgets.log`)
- `git diff --check`: clean; no machine/tmp paths added.

## Not run locally on Mac (leave to CI / quiet Linux box)
- `tools/audit/regret_oracle.py --self-test` after the `objective.json` / line-672 edit (ran before edit: 92 arms passed; after edit only single-cell `grid` + `band()`/`judge_gap()` ran).
- `tools/audit/enumerate.py --self-test` after adding `uncrossed-levels` (ran after `D1-s1-74`, 186 arms passed; post-edit targeted script ran).
- `tools/policy/agreement_py.py --out` (shallow clone lacks tag `v6.5.0`, exit 128 in `git describe`).
- `tools/audit/classes/p2_fact_twice.py --control` exits 1 (`missed_sites=13` of 26 non-planted rows fixed on tree; no longer crashes on dead `PLANTS` anchors).
- `tests/class_ratchet.py`, `tests/entities.py`, `tests/card.mjs`, `prepr.sh`, `tools/audit/archscore`.
