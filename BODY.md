R11-ARBITER-PLANT, the carries-open part (the group's design fec90d347c; its first PR #3973 merged). Built: carry 788ffda3, the R11-OWNER-FROST-HOLD span moved out of `tests/features.py` into `tests/features_surface.py`, the surface seam script #3845 created. Carry 7fac3ada was built by #3973. Of carry 76e9daca, the move half was done by #3933 itself: the "R10-DRAW-MAP-EVIDENCE part B" span is on main in `tests/features_surface.py`. Its seam half is not built here (`## Forward-carry`). No production file changes.

- The span moves byte-identical (506 lines), appended after main's last surface span. One import block is added after the span's own imports. It binds by import every name the span read from `tests/features.py`'s namespace, with `_sh_coord_mod` written as `from heatpump_optimizer import coordinator as _sh_coord_mod`: an assignment there would be a copy that freeze condition 4 refuses, and both forms give the same module object.
- `_R11AR_T0` and `_r11ar_plan` move byte-identical from `tests/features.py` into `tests/plants.py`, in base order before `_SA_T0`, and both scripts import them. The frost-hold span and four `tests/features.py` spans read them, so by the design's rule (section 2, R0) they are plant. `_R11AR_T0` reads `DEFAULT_TIME_ZONE`, and no top-level statement of `tests/features.py` before its old line stores that, so its value at plants import time is the same.
- `tests/features.py` line 105433 (the room-history span) read `_fh_diag`, the frost-hold span's diagnostics import. It now reads `_rh_diag`, the same module, which its own span binds.
- `tests/features_frozen_budgets.json`: `lines` 107127 -> 106609, as `features_freeze.record()` counts it. `spans` and `seam_pins` stay as main has them, because `budget_raise_gate`'s SCHEMA reads both as FROZEN. The moved span's id stays listed, and condition 1 passes a deleted span.
- Mutation ledger: 29 `killed_by` rows re-pointed from `tests/features.py` to `tests/features_surface.py`, each on a measured kill (`## Mutation proof`).
- `tests/closures.json`: `tests/derive_closures.sh --single tests/features_surface.py` (macOS, partial) adds `tests/plants.py`, `strings.json` and the three translations.

## Head

3d3b55a715493a166ab980261beaf70e2821572f (the merge of origin/main 42d4b33cf3 into the branch). Every figure below was measured at that head against merge base 42d4b33cf3, on 2026-12-02 before 06:00Z. At 05:59Z origin/main was c33242b84f, one commit later (`ci: record nightly kills`). That commit touches none of this diff's files, and `git merge-tree` reports no conflict.

## Mutation proof

The checks that moved still kill what they killed. `mutation_table.py --anchor "<anchor>" --scripts tests/features_surface.py` was run at the head for each re-pointed row. The rows are the 28 frost_hold.py rows pinned to `tests/features.py`, plus one row the rule below found. Every one of the 29 drives printed `killed by tests/features_surface.py`. Before the merge they were driven the same way at 52804758a0, with the same result for all 29.

The rule for rows outside frost_hold.py: rows whose JSON names the frost hold (`R11-OWNER-FROST-HOLD`, `frost.hold` or `frost_hold`), which are pinned to `tests/features.py`. It matches 6 rows. `tests/features_surface.py` killed one of them, `supply_hold.py:freeze_span RETURN_DEL cc6f4da1`, which is re-pointed. The other five LIVE under `tests/features_surface.py`, so the moved span is not their killer and their `tests/features.py` pins stay. A row whose JSON does not name the frost hold, and which the moved span alone killed, is outside that rule. The nightly's pin re-verification reports one as `PIN NOT REPRODUCED`.

The move's own breakage, measured: at the first move commit 52804758a0, a full `tests/features.py` run stopped on `NameError: name '_fh_diag' is not defined`. 7a376eca7f repairs it.

## Null control

- At base 42d4b33cf3 the frost-hold section runs in `tests/features.py` (67 checks) and `tests/features_surface.py` holds none of them. At the head `tests/features.py` holds no `R11-OWNER-FROST-HOLD` section.
- Each anchor drive's NULL_COMMENT mutant survived `tests/features_surface.py`, and each baseline was rc=0.
- The later-reader census (`## Friction`) finds `_fh_diag` at base, the name whose loss stopped the full run. That is the census's positive control.
- `budget_raise_gate.raises_between(merge base, HEAD)` reads 0 raises. The same tree with `features_freeze.py --record`, which also drops the span id, reads 1 raise (`spans`, FROZEN), measured at the pre-merge base 9ad238f108.

## Figures

Each check-level figure comes from full runs at both ends, with stdout and stderr captured apart. The runs used a seat overlay that wraps `harness.Results.check` to print each check's outcome, name and detail (`## Friction`). The ok/FAIL lines are the script's own.

- Check set and outcomes: `(PYTHONPATH=tests/hastub python3 tests/features.py; PYTHONPATH=tests/hastub python3 tests/features_surface.py) 2>/dev/null | grep -E '^  (ok|FAIL) ' | sort`, at 42d4b33cf3 and at the head, compared with `cmp`: identical, 6803 lines on each side, no `FAIL`. Check counts: base `ALL 6528 FEATURE CHECKS PASSED` + `ALL 125 FEATURE CHECKS (surface) PASSED`; head `ALL 6461` + `ALL 192`, so 6653 on each side. The R11-OWNER-FROST-HOLD section (67 checks) is in base `tests/features.py`, and at the head it is in `tests/features_surface.py` only.
- The moved section's printed output (every line from its `-- ` header to the next section) is the same at both ends, 136 lines. One line differs, and only in object addresses (`0x...`): the detail of "frost hold: an early cut-off armed or wired with no frost answer never holds" prints a `CutoffInputs` repr.
- Check details over both scripts: 6537 equal, 30 differ in addresses only, 47 only in wall-clock values, 39 otherwise. Run-to-run control: two full base runs of `tests/features.py` on the same tree. 36 of the 39 checks are in that script, and 32 of those 36 differ between the two base runs too. The other four, and the three surface checks, differ by set iteration order (`PYTHONHASHSEED`), by the worktree path, or by an elapsed-time figure (0.00 s against 0.01 s).
- Later readers of the moved span: of the 66 names it binds at top level, one is read by a later top-level statement before any rebinding (`_fh_diag`, base line 105951). The census reads every statement after the span through `features_freeze._binds` and `_global_reads`, at 42d4b33cf3 and at 9ad238f108 alike. At the head `git grep -n _fh_ -- tests/features.py` finds no match (exit 1).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. `wc -l tests/features.py` 106609, which equals the manifest's `lines` (107127 on main).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `budget_raise_gate.raises_between(git merge-base origin/main HEAD, HEAD)`: 0 raises. Null control in `## Null control`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`: `MODE: SCOPED -- 5 script(s) run, 31 scoped out`. It runs doc_claims, entities, features, features_plan and features_surface. At the head `tests/doc_claims.py`, `tests/features_plan.py`, `tests/features.py` and `tests/features_surface.py` exit 0. `tests/entities.py` prints `2 of 2849 ENTITY CHECKS FAILED`: "a measured script's late-writing descendant is waited for, not recorded as nodata" and "hb:positive_control survives one hung py-spy sample ...". Run at base 42d4b33cf3 on the same host, it prints the same two, both wait-bound or sampler-timing checks, on a host at load average above 100. CI is the authority.
- Ledger: `mutation_table.ledger_form_problems(load_budgets())` prints `[]`. Among frost_hold.py's `killed_by` rows, 28 point at `tests/features_surface.py`, 3 at `tests/solar_alignment.py` and 1 at `tests/harness_headers.py`.
- `case_closures.json` is not re-recorded here, because `case_select.py record` runs on Linux only. A stale entry runs every span (`case_select.plan`'s fail-safe).

## Red checks

none

## Forward-carry

- 76e9daca's seam half: assign `button` -> actuation, `entry_config` -> inputs and `store` -> surface in `dev/audit/harnesses/features_freeze.py`'s `SEAMS`, and move "R10-DRAW-MAP-EVIDENCE part B" from `tests/features_surface.py` into the actuation seam script that R11-OWNER-COOLING-AUTORETURN creates (handoff-wip/r11-owner-cooling-autoreturn at f873cdae52), with its own `ci_budgets.json` raise. Add no `seam_pins` entry. The orchestrator ruled both on 2026-12-02 under mandate 6893738184. The order is a precondition, measured over the merged tree: taking any of the three out of the unlisted->surface default moves part B's home (with this assignment, surface -> actuation, plus 4 `tests/features.py` spans). Until part B leaves `tests/features_surface.py`, freeze condition 3 refuses the SEAMS edit. Re-measure `features_freeze.py --seam` at that stage's merge base. Carry: R11-OWNER-COOLING-AUTORETURN
- A span move out of `tests/features.py` has two dependency directions. `features_block.py --emit-prelude` derives what the span reads. Nothing in the tree derives what later spans read from it, and that gap cost this branch a full run. A later mover checks both: every name the span binds at top level that a later top-level statement reads before rebinding it (`features_freeze._binds` / `_global_reads` over `case_select.split`'s spans). Carry: dismissed: proposal line in `## Friction` for round-end instrument triage, which owns new tooling under the freeze
- The span id 'R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on' stays in the manifest's FROZEN `spans`. Dropping it is a gate-reviewed edit. Carry: dismissed: harmless to condition 1, and a later reviewed re-record drops it

## Friction

- `fixer.md`: cost: step 18, the parity proof for a span move (each check's outcome, name and detail at both ends, the later-reader census, the moved section's line-for-line output) has no in-tree instrument. It ran from a seat overlay, and every later mover (part B to the actuation seam script) needs it again. Proposal for round-end instrument triage: a `dev/audit/harnesses/span_move_parity.py` that runs both scripts at both ends with a check-detail wrapper, compares them, and prints the later-reader census, with an address and wall-clock run-to-run control. Carry: dismissed: tooling freeze routes new instruments to round-end triage
- `features_freeze.py`: unclear: its docstring and `CLAUDE.md` rule 2 name `--record` as the only sanctioned writer of the manifest, but it also drops a moved span's id from FROZEN `spans`. So a lines-down re-record after a move either trips budget-raise-gate or is written as `record()`'s `lines` with `spans` kept, which this branch did through `record()` itself. Carry: dismissed: proposal for round-end triage (a `--record --lines-only` arm)
