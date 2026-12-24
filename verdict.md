Design review: approve e4e25b86b43a6edea1cdcd58b5c66b9c18b70898 (part P1)
Design review: revise e4e25b86b43a6edea1cdcd58b5c66b9c18b70898 harness (part P5)

Group R12-MOVE-M2-SOLVE-PIPELINE. The note is read at its base fb6a588c058e with both prototype patches applied. P2, P3 and P4 are not in the note yet and are not ruled on. P5 cannot start before P1 is handed off, so its corrections can arrive with the next commit.

## P1: approved

- Seam: published_plan holds no state and imports neither the coordinator nor Home Assistant; the coordinator loses the five functions and keeps the assembly. No new write path.
- The zone flag now read from the thermal parameters is the same value `_thermal_view` copies into the payload.
- Read here on the two patches together: in the six recorded coordinator setups every published sensor, and the rest of the payload, is equal to the base. With the combi store active (valve mode `smart_write`, 500 L) the projected payload is equal too: hash b8d0ce3aa45b690c on both sides, 82,209 against 34,232 bytes, 395 against 11 row dicts. This fills the note's open row; with the probe's `thermostatic` the store was not active.

Conditions for the builder, before the handoff:

1. Read structure.py and the architecture score at the base and on P1 first. A budget that would rise goes back to the designer. Carry: dismissed: a condition on P1 itself (item 1)
2. `tools/audit/archscore/planted/redteam/20b_hub_event_pkg_wrap.py` line 14 asserts that `def _plain_types(` stands in `coordinator.py` and stops when it does not. It needs another anchor in the same pull request. Carry: dismissed: a condition on P1 itself (item 2)
3. `tools/audit/classes/p2_fact_twice.py` line 625 names `coordinator.py` with `_build_plan_views` as a judged site; it follows the function. `tests/entities.py` line 48260 looks two of the moved functions up in the module `coordinator`: the lookup changes, not only the names. `debugger.py` line 526 names a moved function in a docstring. Carry: dismissed: a condition on P1 itself (item 3)
4. R12-SEAM-money-settlement changes `_build_plan_views` (slots and totals priced with `paid_prices` and `spend`; read at its snapshot 84872743a370, which is not handed off). Whichever lands second carries that change into `plan_views`, and the payload comparison is read again on the merged base. The note's list of heads in flight gains this group. Carry: dismissed: a condition on P1 itself (item 4)

## P5: revise

The shape is right: one horizon in the payload, projections in the entities, no published attribute changed. Three statements in the evidence plan do not hold.

1. **Goldens.** "No golden moves" is wrong. `tests/golden.py` (`_capture_coordinator`) records the published dict as `data`. In all six fixtures `tests/golden/coord_*.json` the keys `data/schedule` and `data/dhw_schedule` leave and `data/horizon` (empty) enters; nothing else differs between the base and P5. Wanted: the note names the six fixtures and the three keys, and says how the change is declared under the claim rules.
2. **Failing test.** "No planned step's time stands in it more than once outside the slots" fails on P5 itself: a planned step's time also stands in `current_action` and in `why_now`. Wanted: count over the horizon and the two plans, or name those two keys as exceptions. The size half (under 50,000 bytes) holds.
3. **Files.** Missing from the list: `tests/plan_view.py`, which writes the two views, rows included, to the plan file that `docs/img/model/make_model_figures.py` line 231 reads as `["dhw_plan"]["forecast"]`; and `tests/guard_pins.py`, which calls the plan views. Wanted: both files, every reader of that plan file, and where its rows come from after P5.

Ruled on, no change wanted: P5 builds more short-lived rows (2,304 against 1,536 per cycle by the note's count). All four projections together took 1.5 ms per write on a loaded desktop, so they do not outweigh the retained rows that go. The recorder half of D9-s2-01 does not hold at this base: `schedule`, `dhw_schedule` and `forecast` are unrecorded attributes already.

Notes for the builder:

- `schedule_steps` leaves out the zone and solar series, which the base also cut by; a test holds a plan with a shorter solar series, or the body says why it cannot occur. Carry: dismissed: a check inside P5 (item 5)
- `heat_pump_on` now asks `plan_step_runs` for every step, also past the shortest series; a short plan must not raise. Carry: dismissed: a check inside P5 (item 6)

Not run: the converted tests, structure.py to its end, the architecture score.
