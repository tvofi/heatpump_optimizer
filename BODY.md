Mutation test debt for `custom_components/heatpump_optimizer/silent_mode.py` (group R11-MUTPIN-silent-mode, owner order "Start 1-3", 2026-12-05; register row owner R11-MUTPIN-silent-mode for R11-MUTATION-SURVIVOR-ROUTING).

The mutpin-b17 drain (`handoff/mutpin-b17` 1fd169e3, `mod/silent_mode/drain.log`) refused with `MUTATION TABLE REFUSED -- no full-line comment in any file in the pool`. Cause: `mutation_table.null_for` places the null control on the first whole-line comment of a pool file (`null_control`), and a module drain's pool is that one module; `silent_mode.py` held none (docstrings only). The pool is corrected by giving the module a whole-line comment that carries a fact (what the `caps` first guard's early-out saves); the table's refusal is unchanged.

Every unpinned site of the module sat on that guard (`caps`, `if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:`): three CMP_BOUND (`>=`→`>`, `<=`→`<` twice) and GUARD_OFF. On each bound the step walk also returns None, so the existing None-only checks could not see a moved bound. The guard's observable is the early-out, pinned the way #1384 pinned the no-window guard (a spy on the resolution seam): a new check in the plan seam script `tests/features_plan.py`, section `R11-MUTPIN-silent-mode`, spies on `utc_step_starts` over fraction exactly 1.0, nameplate exactly 0.0, a 0-step and a -1-step horizon, and requires None with no step grid built. The -1 horizon also kills GUARD_OFF behaviourally (`np.full` raises `ValueError`).

Freeze repair (ciproxy/4232-88ede450, ref da9d611b: `tests/entities.py` FAIL, "tests/features.py has 106409 lines, above the 106372 recorded in tests/features_frozen_budgets.json"): the check first landed as 38 lines in the frozen `tests/features.py`. It now runs in `tests/features_plan.py`, the home `dev/audit/harnesses/features_freeze.py`'s module table gives it (`silent_mode` is a plan-seam module; `dhw_schedule`, the other module it names, ties and loses on ORDER); `--seam tests/features_plan.py` prints `plan	R11-MUTPIN-silent-mode: ...`. Its fixtures are bound under its own `_smb_` names, not copied (freeze condition 4), and `tests/features.py` is byte-identical to the merge base. No budget moves.

Kill rate: 4 killed / 4 sites in scope; 0 equivalent, 0 gap. Pins recorded under `tests/mutation_ledger/killed_by/silent_mode.py/` (`caps.CMP_BOUND.c6a6886c.json`, `caps.GUARD_OFF.c6a6886c.json`), `killed_by` now `tests/features_plan.py`.

Alternatives: (a) triage the three CMP_BOUND as `equivalent` on return value (an 80-case probe over fraction {0.5, 1.0, 1.5, nan} x p_max {-2, -0.0, 0.0, 5, nan} x n_steps {-3, 0, 1, 16} found no output difference) — lost: the in-tree #1384 rule treats the early-out as the guard's observable, so they are killable and fixer.md step 17 refuses a triage on a killable mutant; (b) delete the redundant clauses — lost: changes the guard's cost contract for no behavioural gain and leaves the null-control gap; (c) teach `null_for` to place its comment in a file outside the pool — lost: the null control must sit in the file the mutants edit to show a driver is not reacting to that file's diff; (d) net the 38 lines out elsewhere in `tests/features.py` or raise its `lines` — lost: the freeze sends new checks to their seam script, and the move pays for itself.

D12 combination matrix: the production delta is one comment line; no axis (buffer, secondary heat, mixing valve, DHW, control surface, optional sensors, emitters, zones, cooling) is reached. Null control: `GOLDEN_MODE=drift` against the merge base reports no unclaimed drift and no stale fixture over 56 scenarios (previous head; the freeze repair moves only tests).

## Head

`131acc4280ce643aad0caad7ebdbe5ec89f0c85c` adds one commit to the previous head `88ede45050929a3fb73052fbc01b2bd112baed45`: the check moves from `tests/features.py` to `tests/features_plan.py`, and the two `killed_by` rows name the new script. Measured on merge base `3fe682eb283976047bcb9c9900f2a87886bb389a`, origin/main `187d6b2cd1452ae5ebdc946817aab4b64d195fdd` (`git merge-tree --write-tree` reports no conflict), 2026-12-10T22:27Z.

Earlier: `88ede45050929a3fb73052fbc01b2bd112baed45` added this PR's own row, `dev/programme/delivery/4232.md`; `45d59a409ee3659448edffe123925fdcca6150ef` merged origin/main `3fe682eb28` into the authored code head `3807b7be720d6131b29fce3e6ee5d78c0dd28504` (an automatic merge).

## Mutation proof

At `131acc42`: `python3 tools/audit/seat/mutant_run.py --spec spec.json --cmd 'env PYTHONPATH=tests/hastub:tests python3 run_section.py'`, run_section.py executing `tests/features_plan.py`'s header (its imports and `R`) followed by its `R11-MUTPIN-silent-mode` section through the close; the spec holds the four guard-line mutants (`fraction > 1.0`, `p_max < 0.0`, `n_steps < 0`, `if False:`) on `    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:`:
- `SURVIVED NULL`, `KILLED CMP_BOUND_fraction`, `KILLED CMP_BOUND_p_max`, `KILLED CMP_BOUND_n_steps`, `KILLED GUARD_OFF`.
- previous head, merge base a5dbe3d3a0, `features_block.py` over the `#1067 W1067-G4` block: all four `SURVIVED` at the base, killed at the head — alive before, killed after; the moved check is the same statements under new names.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` at `131acc42`: `PIN KILLED: nothing to pin`.

## Null control

The unmutated tree passes the moved check: `PYTHONPATH=tests/hastub:tests python3 tests/features_plan.py` — `ok   on each bound of the first guard caps returns None before building the step grid`, `ALL 202 FEATURE CHECKS (PLAN SEAM) PASSED`; the spec run's `SURVIVED NULL`. The mutation table's own null control: `silent_mode.py:74 NULL_COMMENT survived every driver` (previous head).

## Figures

- unpinned sites in `silent_mode.py`: before 4 (CMP_BOUND 3, GUARD_OFF 1, all line 74), after 0 — `for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 tests/mutation_table.py --list $k | grep 'UNPINNED.*silent_mode.py'; done | wc -l` (previous head).
- kill rate 4/4, equivalent 0, gap 0 — the `mutant_run.py --spec` lines above.
- `tests/features.py` against the merge base: `git diff --quiet 3fe682eb28 -- tests/features.py && echo FEATURES_IDENTICAL_TO_MB` printed `FEATURES_IDENTICAL_TO_MB`.
- class seam (step 8), rule: `null_control(p) is None` over every `custom_components/heatpump_optimizer/**/*.py` (117 modules): `silent_mode.py` (closed in this diff) and `flow_limit.py` (0 unpinned sites across the seven `--list` kinds at the merge base, so no drain or PR lane draws it; a PR adding a site there hits the same table refusal at no extra cost). Carry: dismissed: no unpinned site, the refusal itself is the detector
- `python3 tests/structure.py` at `131acc42` — `STRUCTURE RATCHET PASSED`.
- `python3 dev/audit/harnesses/features_freeze.py --seam tests/features_plan.py` — the section's home `plan`.
- `PYTHONPATH=tests/hastub:tests python3 tests/doc_claims.py` at `131acc42` — `ALL 462 checks PASSED` (rc 0); this diff adds no sentence to `tests/features_plan.py`'s docstring.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at `131acc42` — the clean run this body was handed off on (merged structure `STRUCTURE RATCHET PASSED`).
- vacuous probe (`proto/vacuous-probe`) at `131acc42` — `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

none at `131acc42`. The previous head's red, `python3 tests/entities.py` (ciproxy/4232-88ede450, ref da9d611b, VERDICT FAIL, 4 of 2947 checks, at 88ede450): `tests/entities.py` refused `tests/features.py has 106409 lines, above the 106372 recorded in tests/features_frozen_budgets.json`, with three seam null controls failing on the same cause. Repaired at `131acc42`: the check moves to `tests/features_plan.py` and `tests/features.py` is byte-identical to the merge base. Cheaper detector: `python3 dev/audit/harnesses/features_freeze.py` (the freeze's own refusals, seconds, run by `tests/entities.py`) already exists and refuses this growth; the miss was that no local run of it happened before that handoff, not a missing detector.

## Forward-carry

- Carry 0 (gap rows carry `owner` and `due`): this diff writes no `survivor_triage` row (0 gap, 0 equivalent); the control `python3 tests/mutation_table.py --routing` exits 0 at the previous head: `MUTATION ROUTING @2026-12-10: 217 open, 217 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`. Carry: dismissed: answered in this diff, which writes no gap row

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
