Mutation test debt for `custom_components/heatpump_optimizer/silent_mode.py` (group R11-MUTPIN-silent-mode, owner order "Start 1-3", 2026-12-05; register row owner R11-MUTPIN-silent-mode for R11-MUTATION-SURVIVOR-ROUTING).

The mutpin-b17 drain (`handoff/mutpin-b17` 1fd169e3, `mod/silent_mode/drain.log`) refused with `MUTATION TABLE REFUSED -- no full-line comment in any file in the pool`. Cause: `mutation_table.null_for` places the null control on the first whole-line comment of a pool file (`null_control`), and a module drain's pool is that one module; `silent_mode.py` held none (docstrings only). The pool is corrected by giving the module a whole-line comment that carries a fact (what the `caps` first guard's early-out saves); the table's refusal is unchanged.

Every unpinned site of the module sat on that guard (`caps`, `if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:`): three CMP_BOUND (`>=`→`>`, `<=`→`<` twice) and GUARD_OFF. On each bound the step walk also returns None, so the existing None-only checks could not see a moved bound. The guard's observable is the early-out, pinned the way #1384 pinned the no-window guard (a spy on the resolution seam): a new `tests/features.py` check in block `#1067 W1067-G4` spies on `utc_step_starts` over fraction exactly 1.0, nameplate exactly 0.0, a 0-step and a -1-step horizon, and requires None with no step grid built. The -1 horizon also kills GUARD_OFF behaviourally (`np.full` raises `ValueError`).

Kill rate: 4 killed / 4 sites in scope; 0 equivalent, 0 gap. Pins recorded under `tests/mutation_ledger/killed_by/silent_mode.py/` (`caps.CMP_BOUND.c6a6886c.json`, `caps.GUARD_OFF.c6a6886c.json`).

Alternatives: (a) triage the three CMP_BOUND as `equivalent` on return value (an 80-case probe over fraction {0.5, 1.0, 1.5, nan} x p_max {-2, -0.0, 0.0, 5, nan} x n_steps {-3, 0, 1, 16} found no output difference) — lost: the in-tree #1384 rule treats the early-out as the guard's observable, so they are killable and fixer.md step 17 refuses a triage on a killable mutant; (b) delete the redundant clauses — lost: changes the guard's cost contract for no behavioural gain and leaves the null-control gap; (c) teach `null_for` to place its comment in a file outside the pool — lost: the null control must sit in the file the mutants edit to show a driver is not reacting to that file's diff.

D12 combination matrix: the production delta is one comment line; no axis (buffer, secondary heat, mixing valve, DHW, control surface, optional sensors, emitters, zones, cooling) is reached. Null control: `GOLDEN_MODE=drift` against the merge base reports no unclaimed drift and no stale fixture over 56 scenarios.

## Head

3807b7be720d6131b29fce3e6ee5d78c0dd28504, measured on origin/main a5dbe3d3a034ea81adbedcbfd967bed407465dd1 (merge base), 2026-12-10T21:05Z.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'bash kill.sh'`, kill.sh = `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude "exec(open('<prelude>').read())" 'R.section("#1067 W1067-G4' 'R.section("#1910 SW-1'`, the prelude written by `features_block.py --emit-prelude <prelude> 'R.section("#1067 W1067-G4' 'R.section("#1910 SW-1'`; the spec holds the four line-74 mutants (`fraction > 1.0`, `p_max < 0.0`, `n_steps < 0`, `if False:`).
- at the head: `SURVIVED NULL`, `KILLED CMP_BOUND_frac`, `KILLED CMP_BOUND_pmax`, `KILLED CMP_BOUND_nsteps`, `KILLED GUARD_OFF`.
- at the merge base (a5dbe3d3a0, the same spec and command): `SURVIVED NULL` and all four `SURVIVED` — alive before, killed after.
- table route: `python3 tests/mutation_table.py --anchor 'custom_components/heatpump_optimizer/silent_mode.py:caps CMP_BOUND c6a6886c' --scripts tests/features.py` printed `null control custom_components/heatpump_optimizer/silent_mode.py:74 NULL_COMMENT survived every driver` and `baseline tests/features.py: rc=0 failed=0 1093s`; stopped before its mutant runs (about 18 min of features.py each on this host), so its per-site verdict is not claimed here. Pins recorded by hand under `killed_by`, as `--anchor`'s help names the human step. `mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (no production code line added).

## Null control

The unmodified tree passes the new check (`features_block.py` rc 0, `ok on each bound of the first guard caps returns None before building the step grid`); the mutation table's own null control `silent_mode.py:74 NULL_COMMENT survived every driver`. At the merge base the table refused the module for want of one.

## Figures

- unpinned sites in `silent_mode.py`: before 4 (CMP_BOUND 3, GUARD_OFF 1, all line 74), after 0 — `for k in BOOLOP CLAMP_DROP CMP_BOUND CONST GUARD_OFF RAISE_DEL RETURN_DEL; do python3 tests/mutation_table.py --list $k | grep 'UNPINNED.*silent_mode.py'; done | wc -l`
- kill rate 4/4, equivalent 0, gap 0 — the `mutant_run.py --spec` lines above.
- class seam (step 8), rule: `null_control(p) is None` over every `custom_components/heatpump_optimizer/**/*.py` (117 modules): `silent_mode.py` (closed in this diff) and `flow_limit.py` (0 unpinned sites across the seven `--list` kinds at the merge base, so no drain or PR lane draws it; a PR adding a site there hits the same table refusal at no extra cost). Carry: dismissed: no unpinned site, the refusal itself is the detector
- scoped gate: `python3 tests/closure.py select --diff a5dbe3d3a0` — `MODE: SCOPED -- 26 script(s) run, 15 scoped out`.
- `python3 tests/structure.py` — `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` — `ALL 462 checks PASSED`.
- `GOLDEN_MODE=drift python3 tests/golden.py` against a5dbe3d3a0 — `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE`.
- `python3 tools/audit/archscore/score.py --diff a5dbe3d3a0` — `Architecture score: dS +0.0000 NULL`.
- vacuous probe (`proto/vacuous-probe`) — `VACUOUS-PROBE: PASS`, rule A 0, B 0, C 0.

## Red checks

none

## Forward-carry

- Carry 0 (gap rows carry `owner` and `due`): this diff writes no `survivor_triage` row (0 gap, 0 equivalent); the control `python3 tests/mutation_table.py --routing` exits 0 at the head: `MUTATION ROUTING @2026-12-10: 217 open, 217 routed, 0 unrouted (0 past 3 d), 66 gap, 0 gap unowned, 0 gap past due`. Carry: dismissed: answered in this diff, which writes no gap row

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
