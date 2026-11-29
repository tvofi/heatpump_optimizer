# R11-ARBITER-PLANT: design note (WIP, incomplete; not for design review)

**WIP.** The local seat was moved to cloud mid-measurement. Sections marked OPEN still need work
before handoff. Every figure below was measured at origin/main `b34a7a2386` (no predecessor). The
spike instruments are under `spike/` on this ref. They never merge.

## 1. Owning seam

One new test module owns the shared fixture plants. Name: **`tests/plants.py`** (the file does not exist tests/plants.py
on main). The name is constrained by the freeze, `dev/audit/harnesses/features_freeze.py`:
- a `tests/features_*.py` name is globbed as a seam script, and "named for no seam" is refused;
- a module whose last import component is `features` is refused when a seam script imports it.

Its callers: `tests/features.py` imports it in its header, and each `tests/features_<seam>.py` that
needs a plant imports it too. No production module changes. `tests/seam_map.json` does not apply,
because it maps coordinator methods only.

The precedent is `tests/worker_deadlines.py` (#3232, commit 1de1b2ec85), a module features.py imports.
It is classified the same way: an entry in `tests/closure.py` `NOT_A_TEST`, the two skip lists in
`tests/run.sh` (lines 490 and 844), and membership in the measured closures of every script that
reads it (`tests/features.py`, `tests/doc_claims.py` and `tests/entities.py` for worker_deadlines).
**Classification: closure, never INERT.** Closures are recorded on Linux, or by the closures
autofix (`ci-autofix.md`). There is never a full `derive_closures.sh` off Linux.

**Design findings (two owners, reported, not designed around):**
- Carry 76e9daca's *move* half: part B's span, plus the `_map_inputs` two-floor-paths test that goes
  with it, needs `button`, `entry_config` and `store` assigned in `features_freeze.SEAMS`. That table
  is a different owner from this group. This group delivers only the extraction the move needs.
  The move waits on #3933 merging and on the SEAMS assignment.
- Carry 788ffda3 (FROST-HOLD's span to the surface seam script) waits on #3845, which creates
  `tests/features_surface.py` and is still open.

## 2. Shape

- R1. Candidates are top-level defs, classes and UPPER_CASE constants binding a family name. The
  families are the brief's and the carries' patterns (`spike/plant_closure.py` `FAM`). The names
  `features_block.py --emit-prelude` finds a target span reading are added (`--prelude`).
- R2. Imports never move. features.py keeps every import line, and plants.py carries its own. This
  removes every rebinding-order hazard, e.g. `_pa` is an object at features.py line 4118 and
  `pump_arbiter` from line 65734.
- R3. A candidate stays when its free reads resolve to a test-bound global that does not move
  (spies, check results), and so does everything that reads it (fixpoint).
- R4. A name bound more than once is re-imported at its old site (`from plants import X  # noqa: E402`),
  not in the header.
- R5. One module holds one binding per name. Of the two `_t2_coord` defs (lines 19900 and 52887),
  only the later one, which reads `_T2_DATA`, moves.
- Monkeypatches of production modules stay where they are. The arbiter span does
  `_pa.async_track_time_interval = ...`, `_pa.ir.async_delete_issue = ...` and `_pa._store = ...`,
  and FROST-HOLD's prelude needs them. They must never run at import time.
  OPEN: wrap them in one `plants` function called at the original site.
- The moved text stays byte-identical, in base order, comments included.

## 3. Measured so far (b34a7a2386, before R5 and the prelude seeds; re-run owed)

- features.py: 105810 lines, 253 spans. Family-named top-level bindings: 1177.
- Moving: 285 statements, 287 names, 2085 lines, from 18 spans. Stay by R3: 2 (`_mr_dither`,
  `_sw_run`). R4 in place: `_hsr_under`, `_pa_sw`, `_t2_coord`.
- `case_select.static_needs` transitive closure, before -> after: release 132->120,
  pump-duty arbiter 119->116, FROST-HOLD 160->160, RESIDUE-PINS 173->173, HONEST-STARTS-RUNS 170->161.
  The static closure is dominated by generic names that static_effects reads as globals (`c`, `d`,
  `k`, `self`) and by aliases rebound by non-import statements (`Coord`, `_pa`, `boost_mod`, `np`).
  **The static closure is therefore not the acceptance metric.**
- Dynamic measure (`tools/audit/seat/features_block.py --emit-prelude`): the release span needs 37
  statements, 18 of them imports and 19 not (`_T1_DATA`, `_t1_coord`, `_T1DictStore`, `_T2_DATA`,
  `_t2_coord`, `_PA_*`, `_ML_OFF`, `_PaCoord`, `_pa_run`, ...). `_t1_*` is outside the brief's
  families; the prelude seeds add it. FROST-HOLD and HONEST-STARTS-RUNS timed out at 1200 s
  (partial preludes are in `spike/`).
- Structure budget: `tests/structure.py` scans only `custom_components/heatpump_optimizer`
  (`PACKAGE_DIR`), so a tests-only diff moves none of the budget keys. At base all are `ok` at
  their budgets. The comment ratchet counts a new file by its total only.

## 4. Acceptance, null control, stop rule

- Acceptance: for each target span, `--emit-prelude` after the extraction writes only import
  statements plus `from plants import ...`. features.py's check list and outcomes are identical
  to base. `case_select._state()` is equal before and after `import plants`.
- Null control for the reviewer: run the same `--emit-prelude` at base. It must report the non-import
  statements above (the harness can see copies). Then delete one moved def from plants.py: features.py
  must fail with NameError. An AST scan must find no family name defined in both files, and must
  fire when a duplicate def is planted in features.py.
- Stop rule: stop and report if any check's text or outcome changes, if a target span still needs a
  non-import statement after R1-R5, if the plants import moves process state, or if the diff to
  features.py is anything but deletions, the header import and the R4 import lines.

## 5. Sequencing against open PRs (three-dot hunks mapped to spans)

| PR | spans losing statements it edits | moving statements it edits |
|---|---|---|
| #3897 | RESIDUE-PINS, actuation-release, HOTFIX-COP-UNMEASURED, T2 | `_r11ar_cycle`, `_r11ar_plant` |
| #3907 | CEILING-PROBE, COMBI-TANK-STORE, HOTFIX-COP-UNMEASURED, RESIDUE-PINS | `_cp_fold`, `_cp_pump` |
| #3933 | CEILING-PROBE, DRAW-MAP part A | (other base, 258b090997) |
| #3872 | pump-duty arbiter | (other base) |
| #3845 | pump-duty arbiter | (other base) |
| #3870 | none | none |

The extraction lands **last** in the features.py queue, after #3897, #3907, #3933, #3872 and #3845.
It is re-derived by the spike script at its own merge base. A reversed order would force each of
those PRs to port its reviewed edits into plants.py as a modify/delete conflict. #3870 is independent.

## 6. OPEN (next steps for the resuming seat)

1. Re-run `spike/plant_closure.py` (R5 fixed) with `--prelude` on the three preludes. Record the
   final symbol list on this ref as `spike/symbols.txt`.
2. Finish FROST-HOLD's and HONEST-STARTS-RUNS's `--emit-prelude` with a longer timeout. Add
   START-APPROACH (#3907 head) and part B (#3933 head).
3. Settle the monkeypatch wrapper (section 2), and list the alternatives: extend `tests/harness.py`
   (lost: every script imports it, so every closure widens, as #3933's body records), and copy the
   fixtures per seam script (lost: a second copy of each).
4. Write the Notes for the fixer in `carry_audit.py` grammar. Run `brief_lint.mjs` over this note.
