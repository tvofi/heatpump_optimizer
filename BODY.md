The carries R11-OWNER-COOLING-AUTORETURN took after #4006 (item 17a0e63d, the seam half of 76e9daca). `dev/audit/harnesses/features_freeze.py`'s `SEAMS` now assigns `button` to actuation, `entry_config` to inputs and `store` to surface. "R10-DRAW-MAP-EVIDENCE part B" moves verbatim from `tests/features_surface.py` into `tests/features_actuation.py`, and the `tests/plants.py` fixtures it reads move with it: 20 names, all that the surface script imported from plants and all that part B reads. With that order, freeze condition 3 holds. No `seam_pins` entry is added, and `tests/ci_budgets.json` and `tests/structure_budgets.json` are unchanged: the span joins a script that #4006 already runs.

The 52 mutation-ledger pins that part B killed name `tests/features_actuation.py` now. Otherwise the nightly `pin_reverification` would read each one `PIN NOT REPRODUCED` under the surface script.

## Head

392771196bcde6a85a08558e63bf2a0c009484a2, measured on origin/main 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c (the merge base), 2026-12-02T23:53Z.

## Mutation proof

The moved checks still kill. I re-drove every `tests/mutation_ledger/killed_by/{sysid,draw_range,pump_arbiter,supply_hold}.py/*.json` row whose `killed_by` was `tests/features_surface.py` (54 rows) at the head with `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --anchor "<anchor>" --scripts tests/features_<seam>.py`, once for each seam script:
- 52 rows: `killed by tests/features_actuation.py`, and under `tests/features_surface.py` they read `LIVES` / `PIN NOT REPRODUCED`. These are re-pinned to actuation in this diff.
- `pump_arbiter.py:_held_back BOOLOP ee2f800e`: killed by both scripts, so it stays at surface.
- `supply_hold.py:freeze_span RETURN_DEL cc6f4da1`: killed by surface only, so it stays at surface.

Example, `sysid.py:_sweep_level GUARD_OFF 24d62899`: `killed by tests/features_actuation.py: custom_components/heatpump_optimizer/sysid.py:1658 GUARD_OFF`.

The freeze edit is mutated by applying the `SEAMS` edit without the span move. `features_freeze.py --check` then reads `seam: tests/features_surface.py holds span 'R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence', whose home is tests/features_actuation.py` / `FEATURES FREEZE: REFUSED (1 refusal(s))`.

## Null control

At origin/main 7c9ffb609d (the merge base), before the edit:
- `python3 dev/audit/harnesses/features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 dev/audit/harnesses/features_freeze.py --seam tests/features_surface.py` homes part B at `surface`.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` reads `ALL 192 FEATURE CHECKS (surface) PASSED`, and `tests/features_actuation.py` reads `ALL 26 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

## Figures

- Span homes. Rule: `features_freeze.py --seam F` for F in `tests/features.py tests/features_*.py`, diffed between the merge base and the `SEAMS` edit. Exactly five lines differ:
  - the four `tests/features.py` spans the reassignment moves: "R9 P2: the cycle's own outcome …" model->actuation, "°F set-points: one unit rule …" plan->inputs, "duty-switch restart learning, part A …" model->inputs, "R10-DRAW-MAP-EVIDENCE part A …" model->inputs;
  - part B surface->actuation.
  
  The four `tests/features.py` spans stay in the frozen file, which condition 3 does not read. Part B is the one seam-script span that moved, and it is now homed in `tests/features_actuation.py`.
- Freeze at the head: `python3 dev/audit/harnesses/features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- Checks conserved. `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` reads `ALL 101 FEATURE CHECKS (ACTUATION SEAM) PASSED` and `tests/features_surface.py` reads `ALL 117 … PASSED`, against 26 + 192 at the base. The sorted `ok`/`FAIL` lines of both scripts are byte-identical between the base and the head (`cmp`; 218 lines).
- Names. An AST scan (names loaded and never bound, and `plants` imports never loaded) reads none undefined and none unused in either script at the head. At the base, before the plants import moved with the span, the actuation script had 20 undefined names.
- Closures. `./tests/derive_closures.sh --single tests/features_surface.py`, `--single tests/features_actuation.py`, and `PYTHONPATH=tests/hastub python3 tests/case_select.py record tests/features_surface.py`. Actuation's closure gains 8 files (`button.py`, `debugger.py`, `replay_doc.py`, `tests/profiles.py` and 4 hastub modules). Surface's closure is unchanged.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tests/structure_budgets.json` and `tests/ci_budgets.json` are not in the diff (`git diff --stat origin/main...HEAD`).
- Scope: `tests/closure.py select --diff 7c9ffb609d` reads `MODE: SCOPED -- 5 script(s) run, 33 scoped out`. All five ran green at the head: `doc_claims.py` (449), `harness_headers.py` (112), `entities.py`, and the two seam scripts.

## Red checks

none

## Forward-carry

none

## Friction

none
