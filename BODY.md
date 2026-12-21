Instrument fixes and class-ratchet tightening for round 11's handed-over class issues (`R12-CLASS-R11-RESIDUE`, base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`).

Issues ready to close once landed: `#3761`, `#3766`, `#3770`, `#3771`, `#3788`, `#3792`.
Issues with documented open residue: `#3783`, `#3794`, `#3796`, `#3800`.

Refs #3761
Refs #3766
Refs #3770
Refs #3771
Refs #3783
Refs #3788
Refs #3792
Refs #3794
Refs #3796
Refs #3800

Changes (all in `tools/`, `tests/`, and `dev/audit/config/class_ratchet.json`; no `custom_components/`, `docs/`, `dev/archive/`, `VERSION`, `manifest.json`, or `RELEASE_NOTES.md` edits):

- `#3761` `I2`: `tools/audit/prepare_baseline.sh` extracts `keep_earlier_rounds` (adds `--print-keep`), keeping `dev/audit/config/bundles.json` `evidence` files and non-docstring AST string file references under `tools/**/*.py` (excluding `tools/audit/round*`; directories deeper than a dimension dir keep `.py` only so no `FINDER.md` or verify reports leak behind the finder wall). `tools/audit/text_ledger.py` `run_check(..., do_plant=True)` picks the first file whose plant yields new units under the dimension (still refusing if none does). Added `tools/audit/classes/i2_scope_divergence.py` (`count: 0`). Family B (`tests/closure.py select` file-level over-scope) stays as accepted over-scope (`RCA-BULK-2`), guarded by the strace recorder.
- `#3770` `N-instrument-locator`: `tools/audit/text_ledger.py` `scan_c_like` increments `line` for escaped newlines inside strings and before breaking on unescaped newlines in non-template JS strings (`2841/6482 -> 0/6483` mislocated comments across tracked `.js`, `.mjs`, `.sh`). Added self-test arms and `tools/audit/classes/n_instrument_locator.py` (`count: 0`).
- `#3766` `N-vocabulary-drift`: all three R11 sweep seams are already closed at base (`roster_lib.STAGE_KIND` vs `web-fix-wave.js` `KNOWN_STAGES`, `bus.sh` `MECHANICAL_CLASSES` vs `web-fix-wave.js` `VERDICT_CLASSES`, and `policy_lint.mjs` `frictionResolves`). Added `tools/audit/classes/n_vocabulary_drift.py` (`count: 0`).
- `#3771` `N-objective-as-money`: already fixed at base (#3736, `h.money_prices`). Added `tools/audit/classes/n_objective_as_money.py` (`count: 0`), exempting parameter-forwarding calls inside `_deferred_energy_cost` and `_start_gap_cost` whose `prices` parameter is checked at `_settle_horizon`.
- `#3792` `N-orphan-doc`: `docs/CONTRIBUTING.md` is already linked from `docs/architecture.md:6`. Added `tools/audit/classes/n_orphan_doc.py` (`count: 0`), treating `README.md` and `docs/index.html` as entry points and requiring `# Moved:` redirect stubs (`docs/ecl110.md`) to carry a valid relative link to an existing reader document.
- `#3788` `N-finally-return`: excluded `dev/archive/` by default in `tools/audit/classes/n_finally_return.py` (`--include-archive` restores the archive scan), matching `R11-N-finally-return.md` and `dev/archive/README.md` (`count: 1 -> 0`).
- `#3783` `N-step-grid`: added `on_entity_grid` to `SNAP`, propagated lambda-argument taint for `self._freq_watchdog.command(target, ..., lambda hz: ...)`, and updated `--perturb-write`/`--perturb-freq` in `tools/audit/classes/n_step_grid.py` (`count: 3 -> 1`; `pump_arbiter.py:1647 _write` for `_NIGHT_KEYS` stays counted, and the 4 card inputs in `www/heatpump-optimizer-card.js` stay open outside `--no-card`).
- `#3794` `N-solve-recompute`: both R11 instances (`async_diagnose_interval` and `ForceOptimizationButton.async_press`) are already fixed at base; kept `count: 29` (AST trigger call sites).
- `#3796` `N-uncleared-issue`: extended `_const_map` for `ast.AnnAssign` and module-qualified attribute lookup in `_iid` in `tools/audit/classes/n_uncleared_issue.py`, resolving `scenario_offer.ISSUE_EXTERNAL_OFFER` (`count: 11 -> 10`). `solve_worker_fallback` and `solve_failures` are already fixed at base; `dhw_disinfection_switch_lost_{}` (manual-check safety warning) and non-persistent `coordinator.py:7084 _audit_grid_fee` (gated behind `schedule.active`) remain open production residue outside this instrument lane.
- `#3800` `P11`: added `delivers_to(` to `AVAIL` in `tools/audit/classes/p11_write_record.py` (`flagged: 23 -> 20`), clearing `circulation.py::command`, `coordinator.py::_command_frequency`, and `pump_arbiter.py::_write` (`_async_set_pump` is absent at base); 20 flagged sites remain counted.
- Re-recorded `tests/class_ratchet.py` closure via `bash tests/derive_closures.sh --single tests/class_ratchet.py`, and admitted `tests/class_ratchet.py` in `tests/entities.py` `_D308_ADMITTED` because `n_instrument_locator.py` scans `www/heatpump-optimizer-card.js` alongside all tracked `.js`/`.mjs`/`.sh` files (bringing `tests/class_ratchet.py` from 150/151 to 151/151 production files).

## Head

248b7223256411d5c54c74be2e5d300e315e4e90

## Mutation proof

Hand-reverted predicate mutations (run in isolated scratch copies for `text_ledger.py` and `prepare_baseline.sh`, and in-worktree with immediate `finally` restore for `n_finally_return.py` and `n_uncleared_issue.py`):

- `text_ledger.py` escaped newline (`if j + 1 < n and text[j + 1] == "\n":` -> `if False:`): `rc=1` `FAIL scan_c_like preserves line numbers across escaped and line-broken strings`.
- `text_ledger.py` broken string newline (dropped `line += 1` before `break`): `rc=1` `FAIL scan_c_like preserves line numbers across escaped and line-broken strings`.
- `text_ledger.py` `--plant` loop (`for cand in files:` -> `for cand in files[:1]:`): `rc=1` `FAIL D5 --plant skips a non-yielding leading file and plants into the next yielding file`.
- `prepare_baseline.sh` `bundles.json` keep (`if bundles_path.is_file():` -> `if False:`): `rc=1` `FAIL strip removed a bundles.json evidence file`.
- `prepare_baseline.sh` `tools/` AST keep (`if tools_dir.is_dir():` -> `if False:`): `rc=1` `FAIL strip removed a tools/ referenced file`.
- `n_finally_return.py` (`include_archive = True`): `python3 tests/class_ratchet.py N-finally-return` `rc=1` `FAIL N-finally-return: seams=1 above its recorded 0 (#3788)`.
- `n_uncleared_issue.py` (drop `ast.AnnAssign` from `_const_map`): `python3 tests/class_ratchet.py N-uncleared-issue` `rc=1` `FAIL N-uncleared-issue: seams=11 above its recorded 10 (#3796)`.

`mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`:
- `tools/audit/classes/p11_write_record.py:38 LINE_REVERT`: `VACUOUS` under rule A (`tests/class_ratchet.py` killed it, and the diff did not edit `tests/class_ratchet.py`).
- `tools/audit/classes/n_step_grid.py:45 LINE_REVERT`: `VACUOUS` under rule A (`tests/class_ratchet.py` killed it, and the diff did not edit `tests/class_ratchet.py`).
- `tools/audit/classes/n_uncleared_issue.py:156 LINE_REVERT`: `SURVIVED` (`bare` in `_const_map` already resolved `ISSUE_EXTERNAL_OFFER`; `p.stem` disambiguates colliding bare names across modules).
- `tools/audit/classes/n_finally_return.py:79 LINE_REVERT`: `SURVIVED` (the `os.walk` fallback handles non-git exports without `.git`).

## Null control

At base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
- `prepare_baseline.sh --strip` on minimal fixture: `intake_exists_after_strip= False`, `yield_probe_exists_after_strip= False`.
- `text_ledger.py` `run_check(..., ["README.md", "card.js"], "D5", ..., True)`: `RESULT plant_refused=0 planted_units=0 in README.md`, `text_ledger_plant_rc= 1`.
- `text_ledger.py` `scan_c_like`: `'a = "x\\\ny";\n// c\n'` -> `[(2, 'comment', '// c')]`, `'a = "x\ny";\n// c\n'` -> `[(1, 'comment', '// c')]`; repo-wide scan `total_comments=6482 mislocated=2841`.
- `tools/audit/classes/ratchet.py N-step-grid N-finally-return N-solve-recompute N-uncleared-issue P11`: `seams_total=3`, `seams=1`, `seams=29`, `seams=11`, `flagged=23`.

At head `248b7223256411d5c54c74be2e5d300e315e4e90`, every enumerator's `--null` reads `0` and every perturbation reads `base + 1`:
`PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test I2 N-vocabulary-drift N-instrument-locator N-objective-as-money N-step-grid N-finally-return N-orphan-doc N-solve-recompute N-uncleared-issue P11` -> `RESULT classes=10 controls_run=10 void=2 failed=0`.

## Figures

- `bash tools/audit/prepare_baseline.sh --strip-self-test`: `RESULT strip_earlier_rounds=ok` (3 kept, 2 removed including docstring-only decoy).
- `bash tools/audit/prepare_baseline.sh --wall-self-test`: `RESULT finder_wall=ok`.
- `bash tools/audit/prepare_baseline.sh --copy-self-test`: `RESULT copy_current=ok`.
- `python3 tools/audit/text_ledger.py --self-test`: `text_ledger self-test: 22 checks, 0 failed`.
- `python3 tools/audit/seat/roster_lib.py --self-test`: `roster_lib self-test: 135 checks, 0 failed`.
- `python3 tools/audit/enumerate.py d15-installs`: `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7`.
- `python3 -c "..."` (`scan_c_like` over `git ls-files '*.js' '*.mjs' '*.sh'`): `total_comments=6483 mislocated=0` (base: `total_comments=6482 mislocated=2841`).
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_step_grid.py --no-card --perturb-write`: `RESULT seams_total=2` (tree: `1`).
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_step_grid.py --no-card --perturb-freq`: `RESULT seams_total=2` (tree: `1`).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=19 controls_run=16 void=2 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test I2 N-vocabulary-drift N-instrument-locator N-objective-as-money N-step-grid N-finally-return N-orphan-doc N-solve-recompute N-uncleared-issue P11`: `RESULT classes=10 controls_run=10 void=2 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 476 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`.
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 8178ae9f363a`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-class-r11-residue --commits HEAD --over 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 -C .`: exit `0`, no violations.
- `python3 -I tools/policy/agreement_py.py --restore`: `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing`.
- `_D308_FULLCOV` check against `tests/closures.json`: `fullcov: ['tests/arch_score_head.py', 'tests/class_ratchet.py', 'tests/deployment_shape.py', 'tests/entities.py']`, `admitted match: True`.
- `tests/entities.py` (prior commit `75010d0cc7`, timed out at 600s near line 37782/50684): caught `_D308_FULLCOV` (fixed in `248b722325`); `every tracked file is either measured or deliberately classified` passed; full re-run deferred to CI.
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a (a data-file read is not seen)` (`rc=0`, after fetching `refs/tags/v6.5.0` with `--no-tags`).

## Red checks

`none`

## Forward-carry

n/a: no round-12 roster group exists yet on `origin/handoff/audit-r11-roster` for the remaining production items noted above (`#3783` card step-grid inputs and `pump_arbiter._write`, `#3796` `_audit_grid_fee` and `dhw_disinfection_switch_lost_{}`, `#3800` 20 flagged `p11_write_record.py` sites).

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
