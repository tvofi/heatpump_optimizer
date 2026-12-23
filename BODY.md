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

- `#3761` `I2`: `tools/audit/prepare_baseline.sh` extracts `keep_earlier_rounds` (adds `--print-keep`), keeping `dev/audit/config/bundles.json` `evidence` files and non-docstring AST string file references under `tools/**/*.py` (excluding `tools/audit/round*`; directories deeper than a dimension dir keep `.py` only so no `FINDER.md` or verify reports leak behind the finder wall; `--strip-self-test` now pins that rule with a `tools/` string naming a directory that holds a `.py` and a `.md`). `tools/audit/text_ledger.py` `run_check(..., do_plant=True)` picks the first file whose plant yields new units under the dimension (still refusing if none does). Added `tools/audit/classes/i2_scope_divergence.py` (`count: 0`). Family B (`tests/closure.py select` file-level over-scope) stays as accepted over-scope (`RCA-BULK-2`), guarded by the strace recorder.
- `#3770` `N-instrument-locator`: `tools/audit/text_ledger.py` `scan_c_like` increments `line` for escaped newlines inside strings and before breaking on unescaped newlines in non-template JS strings (`2841/6482 -> 0/6483` mislocated comments across tracked `.js`, `.mjs`, `.sh`). Added self-test arms and `tools/audit/classes/n_instrument_locator.py` (`count: 0`).
- `#3766` `N-vocabulary-drift`: the three round-11 seams are closed at base. `tools/audit/classes/n_vocabulary_drift.py` (`count: 0`) reads `STAGE_KIND` against `KNOWN_STAGES`, `MECHANICAL_CLASSES` against `VERDICT_CLASSES`, and the refusal inside `checkPrBody` itself (not any `frictionResolves(` in the file). It exits non-zero when a vocabulary or `checkPrBody` is not found or a vocabulary is empty (`refuse` controls), and has one perturbation per seam.
- `#3771` `N-objective-as-money`: fixed at base (#3736). `tools/audit/classes/n_objective_as_money.py` (`count: 0`) checks `_Horizon.money_prices` by running it on a stub, `_solve_objectives`' fourth closure, the `baseline_cost`/`predicted_cost` bookings, the space baseline handed to `_settle_horizon`, the closure handed to `_baseline_dhw_economics`, and the price series of `OptimizationResult`, `_deferred_energy_cost` and `_start_gap_cost`. A booked figure of any other form is reported, and a site it cannot find is refused. One perturbation per site.
- `#3792` `N-orphan-doc`: `docs/CONTRIBUTING.md` is already linked from `docs/architecture.md:6`. Added `tools/audit/classes/n_orphan_doc.py` (`count: 0`), treating `README.md` and `docs/index.html` as entry points and requiring `# Moved:` redirect stubs (`docs/ecl110.md`) to carry a valid relative link to an existing reader document.
- `#3788` `N-finally-return`: excluded `dev/archive/` by default in `tools/audit/classes/n_finally_return.py` (`--include-archive` restores the archive scan), matching `R11-N-finally-return.md` and `dev/archive/README.md` (`count: 1 -> 0`).
- `#3783` `N-step-grid`: no change left in this diff; the earlier `n_step_grid.py` edits are on main.
- `#3794` `N-solve-recompute`: both R11 instances (`async_diagnose_interval` and `ForceOptimizationButton.async_press`) are already fixed at base; kept `count: 29` (AST trigger call sites).
- `#3796` `N-uncleared-issue`: `_iid` looks a constant up in its own module first, so one name holding two issue ids in two modules is two issues (`--perturb-modules` pins it). `count: 10` at both ends; the `AnnAssign` change is on main. `dhw_disinfection_switch_lost_{}` and `_audit_grid_fee` remain open production residue.
- `#3800` `P11`: no change left in this diff; the earlier `p11_write_record.py` edit is on main.
- `tests/class_ratchet.py`'s closure is re-recorded on Linux (`tests/derive_closures.sh --single tests/class_ratchet.py`); two deleted files a merge had left in it (`.claude/workflows/audit-fix.js`, `.claude/workflows/audit-wave.js`) are pruned. `tests/entities.py` `_D308_ADMITTED` admits the script, because `n_instrument_locator.py` scans the card alongside every tracked `.js`, `.mjs` and `.sh`.
- `I2`, `N-instrument-locator`, `N-objective-as-money`, `N-orphan-doc` and `N-vocabulary-drift` declare `reads` in #4830's form.

## Head

`c08ddfe8ee50ab3166741c5b10bf3ff62ab60bbf`

It adds the answer to the review at `189e8cf05740ec25c6ce487e8aaa66c68448ba5a` and then merges `origin/main` at `7755b3d4c4ff`: #4831, whose files this branch carried, had landed, and `tests/closures.json` conflicted where the ledger merge driver is not installed. The driver resolved it; the re-recorded `tests/class_ratchet.py` closure equals the result. The figures below are of this head, except the mutant runs, `prepr.sh --self-test` and `n_*` plants, taken at `1123a9ac0574`, whose `tools/audit/classes/` and `tools/pr/prepr.sh` it leaves unchanged.

## Mutation proof

The killing checks are the class controls in `dev/audit/config/class_ratchet.json`, run by `python3 tests/class_ratchet.py <class>`, and `prepare_baseline.sh --strip-self-test`.

- `mutant_run.py --diff 189e8cf05740...HEAD --path <file> --max-mutants 200 --cmd 'python3 tests/class_ratchet.py <class>'`: no survivor in `n_objective_as_money.py` (73 drawn), `n_vocabulary_drift.py` (33) or `n_uncleared_issue.py` (6). Control: with `--cmd true` all 33 and all 6 of the last two survive.
- `n_uncleared_issue.py:57 LINE_REVERT` (the review's survivor): killed, `--perturb-modules` reads 0, want 1. `--probe` calls it `VACUOUS` under rule A, since the control is in the class file and the config and `tests/class_ratchet.py` itself is unchanged.
- `prepare_baseline.sh` with the `py_only_dir` filter removed: `rc=1` `FAIL strip kept a report under a tools/ referenced directory`.
- The review's six unseen edits, each made in a copy of `optimizer.py` read with `--pkg`: `baseline_cost` and `predicted_cost` on `energy_cost_of`, the combined solve's `float(energy_cost_of(...))`, the closure returned by name, `_baseline_dhw_economics` handed `objective`, `money_prices` returning `self.prices`: `seams=1` each. The unedited copy: `seams=0`.
- `checkPrBody`'s friction test replaced by `if (false) {`: `seams=1`. `STAGE_KIND` or `MECHANICAL_CLASSES` renamed in the real files: `REFUSE ... not found`, `rc=1`.

From the earlier rounds, re-run by the review and killed: the escaped newline, broken string and `--plant` loop in `text_ledger.py`; the `bundles.json` and `tools/` keeps in `prepare_baseline.sh`; the archive filter in `n_finally_return.py`.

## Null control

- Every class's `--null` reads 0 and each perturbation reads its base plus one: the `CONTROL` lines of `python3 tests/class_ratchet.py`.
- The closures red: `apply_under_scoped_recordings`' `check()` was printed for both drives of `_selftest_merge_failure_diagnostic`. At `189e8cf05740` both print `files on the INERT list are inside a recorded closure: .claude/workflows/audit-fix.js, .claude/workflows/audit-wave.js`; at main `9f0a815d3cfc` both print `UNDER-SCOPED`, as the pins expect. Pruning those two paths, and nothing else, turns `tests/closure.py selftest` from 2 failed of 137 to all passed.
- `reads`: with #4830 (`fc812189c61a`) merged in, `ci_predict.py --class-reads` prints 0 unselected reads of 23 classes. Before `I2` and `N-instrument-locator` named everything they open it printed 397.

## Figures

- `python3 tests/class_ratchet.py`, with #4830 merged in: `RESULT classes=23 controls_run=20 void=2 failed=0`.
- `python3 tools/pr/ci_predict.py --class-reads`, with #4830 merged in: `CLASS READS: 23 class(es), 0 unselected read(s), 0 stopped early`.
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED`.
- `tests/derive_closures.sh --single tests/class_ratchet.py`: 810 files, no change to the committed table.
- `prepare_baseline.sh --strip-self-test`, `--wall-self-test`, `--copy-self-test`: `ok` each.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3259 ENTITY CHECKS PASSED`.
- `tools/pr/prepr.sh --self-test`: `628 passed, 0 failed`.
- `tests/doc_claims.py`, `tests/plan_view.py`, `tests/layout.py`, `tests/harness_headers.py`, `tests/structure.py`, `tests/card.mjs`, `tests/closure.py no-copies`: exit 0 each.
- The round-11 finder's harness for D5-s8-07, as the review ran it: mislocated 1358 at its merge base, 0 at `189e8cf05740`; `text_ledger.py` is unchanged since.

## Red checks

Every red of `189e8cf05740` below but the gate pair has one cause: `tests/class_ratchet.py`'s closure in `tests/closures.json` named `.claude/workflows/audit-fix.js` and `.claude/workflows/audit-wave.js`, which main had deleted before this branch merged it. `closure.check()` refuses that table before it compares anything. Repaired by `python3 tests/closure.py prune`; a re-recording on Linux gives the same table. The cheaper detector exists: `python3 tests/closure.py selftest`, run after a merge of main (seconds).

- `tests / closures`: it runs `closure.py check` on that committed table, which refuses at `189e8cf05740` when run by hand. Same cause; its log was not read, and a stale recording of another script would have been hidden behind that refusal.
- `tests / fast (3.14, 4/4)`: `tests/closure.py selftest`, 2 of 137 pins. Same cause.
- `tests / fast (3.14, 2/4)`: `tests/entities.py`, `no file is both INERT and inside a recorded closure` and the `inert_reads` arm. Same cause.
- `governance / instrument-self-tests`: `prepr.sh --self-test`, 5 of its 6b arms, which run `closure.py check` on the committed table. Same cause.
- `gate` and `sweep-self`: they judge the other checks at the head. Their job logs answer HTTP 404, so no other cause was read; no cheaper detector.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change; it is on `main` in `tests/entities.py`, whose blueprint-template test compares the rendered text and serves no page. No cheaper detector: the alert is CodeQL's own.

## Forward-carry

n/a: no round-12 roster group exists yet on `origin/handoff/audit-r11-roster` for the remaining production items noted above (`#3783` card step-grid inputs and `pump_arbiter._write`, `#3796` `_audit_grid_fee` and `dhw_disinfection_switch_lost_{}`, `#3800` 20 flagged `p11_write_record.py` sites).

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`



