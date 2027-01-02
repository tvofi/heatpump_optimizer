Fix done: 6eecee9d5dbf6e187b9b0e4cbd754324f9ff81ea

Code: `handoff-wip/r13-calendar-and-small`. BODY.md and TITLE.txt are beside this file. No pull request opened.
Base: origin/main 463533c559 merged in (never rebased).

## The group
- idea:plan-calendar: built, off from the start.
- plan:forecast-row-guard: closed.
- plan:fuse-advisor-pickle: reproduced with real Home Assistant, closed.
- plan:plan-sensor-size: closed for the hot-water plan only. The space plan (37117 bytes with unrecorded, 928 recorded) needs a card change: Carry: R13-NZONE-PUBLISH.
- D9-s2-71 (#5502): closed. The survey's class guard (a base refusing a list attribute neither listed nor declared recorded) is not built: other recorded lists are unmeasured.

## Not as the brief asks
- The coordinator.py edits are in two commits (9acf03878d, 3c40b6b494), not one last one.
- The whole scoped gate ran on 2e3cbb2859: 42 scripts, one failed check, main's own D16.md cap (fixed on main since). Two more merges followed and the whole gate was not run again.
  Run again on 6eecee9d5d, all rc 0: structure, class_ratchet, typing_ruler, ha_contract, features_surface, features_inputs, features_plan, entities, doc_claims, env_drift --all, no-copies, mutation_table --max 0.
- Pins: the run over every closure did not finish within its time limit. The rows were recorded with --scripts narrowed to the three seam scripts.
- prepr.sh ran scoped with the code and closure steps skipped. The red history was not read in this box.
- The harness measurements (h_payload.py) were taken before the last three merges of main.
- tests/ha_floor_names.json was re-recorded from the 2025.6.0 release wheel, not through gh; every earlier row reproduced.
- No review verdict ref (probe/pre-t-review-r13-calendar-and-small) existed when read. The second reader's report (probe/pre-t-par-c-calendar-and-small@23fa75c017) is answered in BODY.md.

Decision: R13-CALENDAR-AND-SMALL can open as a pull request after v12.0.1.
