Fix review: blocked 211b961299e10cf8beed1e722d907a4c325daa8d class-open: note_plan_breaches in a mode that does not solve (off, comfort, boost)

Round 1 of this pull request, full scope. Measured at the head, merge base e24da1b7f0; the head was re-read before publishing and had not moved.

## Blocking

1. **A breach notice never ends once the mode stops solving.** `coordinator.py:2280` calls `issues.note_plan_breaches` on every cycle, in every mode. In `off`, `comfort` and `boost` no plan is solved, so `_optimization_result` and its `predictive_info` are the last solve's, and each cycle raises the notice again from them.
   Measured through `async_set_mode`: a breaching cycle in auto, the mode change, then 24 h later with the house at 0.5 kW and +12 °C, so that no limit binds:

   | mode | notices before | notices after | space figure after |
   |---|---|---|---|
   | off | 2 | 2 | 5.5 K, idle_fuse |
   | comfort | 2 | 2 | 5.5 K, idle_fuse |
   | boost | 2 | 2 | 5.5 K, idle_fuse |
   | economy (null control) | 2 | 0 | 0.0 K |
   | auto (null control) | 2 | 0 | 0.0 K |

   In off it was also still raised after a further 73 h of plan age. So a user who turns the optimizer off keeps two repair notices saying the fuse guard holds the pump back "within the planned hours", which are past, and the text's "clears when the plan recovers" cannot happen there. Only a solving mode, an unload or a restart ends it. The plan sensors already held an old plan in these modes before this change; the notice is new, and so is its false claim.
   What would close it: clear both notices when the mode does not solve (the unload path already passes `None` for that), and decide the same for the two attributes; a check that drives a raised notice into off, comfort and boost and reads none; the operating mode as a row of the body's null control, which today names only a recovered solve and an unload.
   Harness: `ev/release_modes.py`, output `ev/release_modes.txt`; the reviewer's instrument, not the finder's.
   Carry: R12-SEAM-PLAN-BREACH-SURFACE

## Verified

- RESULT finder_v_fuse cells_where_a_surface_names_it: 0 of 4 at the base, 4 of 4 at the head (`v_fuse.py`, sha1 dc5e6dff39).
- RESULT finder_fuse_breach_surface entities_differing_total: 0 at the base, 1 at the head (sha1 3693d0c4ed). Its `*_naming_breach` rows read 0 at both ends, as the body says.
- RESULT mutation: `optimizer.py:4999` with its result dropped fails 3 checks of `tests/features_surface.py`; `coordinator.py:2280` deleted fails 4; the head passes all 892. The first is my variant of the body's LINE_REVERT. The mutation lane at this head: 0 survivors of 2 evaluated. The body's 85-mutant figure was not re-derived.
- RESULT matrix: 80 cells, 0 bad, 56 with a notice; with `--drop`, 56 bad. This is the fixer's harness.
- RESULT attack probes, reviewer's: the pump's night schedule, a silent and an Off window together, a measured-capacity cap (patched in at 0.8 kW), the fuse with a silent window, a swinging price, a room starting at 15 °C, no optional entity. Each cause was the limit set, or none where the limit did not bind.
- RESULT structure ratchet passes, class_excess_loc 16360, module_excess_loc 21511. RESULT architecture score dS +0.0000 NULL.
- Cap reasons: no producer in the tree writes an empty element, so `str(cap_reasons[step])` cannot yield a missing text today.
- `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` are untouched.
- `git merge-tree` is clean onto main 0c3dbf01df and onto #4851 at d1924d8eb4. #4860 is merged, #4851 is still open.
- RESULT env_drift --all against the merge base: 57 scenarios, no unclaimed drift, no stale fixture.
- RESULT the changed check "clamped caps P1" in `tests/features_plan.py` passes. The whole script had not finished when this was written (no failure to that point); CI's fast shards run it.

## Checks at this head

The `gate` failure on the edit-triggered run reads "run(s) [51350967551] at this head are still being judged", so it names no defect. When last read, closures, fast 2/4 and 3/4, replay and coverage were still running; they are not covered by this verdict.
