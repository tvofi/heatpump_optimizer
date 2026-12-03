Fix review: merge ffe0b49415d25b922357c2a876b98ce6f666bdc2

bus-nonce: rev4040-1796257788
pending-ci: gate

Round 1 (first review, full scope). Reviewed head `ffe0b49415d25b922357c2a876b98ce6f666bdc2` (authored code head `392771196b` plus the delivery-row commit), merge base `7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c`.

## Evidence

- RESULT: move verbatim. The 1320-line span removed from `tests/features_surface.py` and added to `tests/features_actuation.py` is byte-identical (`cmp`, ev/span-identical.txt). Only the `plants` import blocks differ (ev/move-diff.txt).
- RESULT: checks conserved. At base: surface `ALL 192 FEATURE CHECKS (surface) PASSED`, actuation `ALL 26 ... PASSED`. At head: surface `ALL 117`, actuation `ALL 101`. The sorted `ok`/`FAIL` lines of both scripts are byte-identical between base and head (218 lines, ev/checklines-cmp.txt, ev/{base,head}-*.log).
- RESULT: freeze. `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))` at base and at head (ev/runs-summary.txt).
- RESULT: freeze-edit mutant. Applying the head's `SEAMS` edit to the base tree without the span move gives `FEATURES FREEZE: REFUSED (1 refusal(s))` on part B homed at actuation while it sits in surface (ev/freeze-mutant.txt). This matches the body.
- RESULT: span homes re-derived. Running `features_freeze.py --seam F` over `tests/features.py tests/features_*.py` with the base files, under the base table and then the head table, changes exactly 5 lines: the four `tests/features.py` spans and part B (surface->actuation). This is the body's figure (ev/homes-diff.txt). Class: condition 3 reads every seam script, and its 0 refusals at head is the enumeration. Part B is the only seam-script span whose home moved.
- RESULT: ledger re-pins (sample). I re-drove all 9 re-pinned `draw_range.py` anchors and `sysid.py:_sweep_level GUARD_OFF 24d62899` with `mutation_table.py --anchor ... --scripts`. Each is `killed by tests/features_actuation.py`, and under `tests/features_surface.py` each reads `LIVES` / `PIN NOT REPRODUCED` (ev/anchors/lane*.txt). The other 42 sysid re-pins were not re-driven here, because a lane takes about 60 s per run. Those rows rest on the body's own re-drive and on the nightly `pin_reverification`.
- RESULT: rows kept at surface. `pump_arbiter.py:_held_back BOOLOP ee2f800e` is killed by both scripts, and `supply_hold.py:freeze_span RETURN_DEL cc6f4da1` is killed by surface and LIVES under actuation (ev/anchors/kept-*.txt). This matches the body.
- RESULT: closures. `tests/closures.json` adds 8 files to actuation's closure (button.py, debugger.py, replay_doc.py, tests/profiles.py and 4 hastub modules) and leaves surface's unchanged. Both match the body.
- RESULT: `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`. `tests/closure.py select --diff 7c9ffb609d` reads `MODE: SCOPED -- 5 script(s) run, 33 scoped out.` (ev/structure.txt, ev/closure-select.txt). No `*_budgets.json` is in the diff.
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are untouched (three-dot diff empty). The diff touches no `custom_components/` file, so step 16 (actuator-write release) does not apply. No golden or claim file moved, so step 4 is vacuous.
- RESULT: `git merge-tree --write-tree origin/main ffe0b49415` exits 0 (ev/merge-tree.txt).
- RESULT: the carry. #4006's body routes carry-0 here: reassign button, entry_config and store in `SEAMS`, then move part B into `tests/features_actuation.py` once #4006 is on main. The diff does exactly that.
- Note: figure: the body says the moved import is "20 names, all that the surface script imported from plants". At the base, `features_surface.py` imported 37 names from `plants`. The diff removes 28 of them: 20 move to actuation, and 8 are dropped because nothing loaded them (`_CP_COORD_DATA _CP_T0 _FB_LIMITS _FB_LIMIT_KEYS _FB_RETURN _FB_SET _cp_cfg _fb_draw_kw`, by AST scan at base). 9 stay at surface. The behaviour is sound and the dead imports are gone; only the wording overstates. Carry: dismissed: paperwork on a merged-as-is body, no stage changes
- CI: `merge_train.py classify ffe0b49415 --pr 4040` polled from 00:34Z to 01:07Z UTC and returned only WAIT; the last line is `WAIT ffe0b49415d25b922357c2a876b98ce6f666bdc2 pending: gate red: none` (ev/classify-log.txt). No red, so no `## Red checks` answer is owed at this head. The relay posts this verdict once `gate` is green at this head.
