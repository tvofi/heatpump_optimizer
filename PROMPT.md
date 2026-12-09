CLOUD DESIGNER seat for tvofi/heatpump_optimizer, topic r11-seam-store-cells-loaders-p2, at head 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab. Never send push notifications. Seat key: group=R11-SEAM-store-cells-loaders-P2 role=designer dimension=- model=opus seat=designer-r11-seam-store-cells-loaders-p2
The base is 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab (`git fetch origin 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`); name it in the note.
Output: write the note as design.md in a directory of your own and run `bash tools/audit/seat/bus.sh push-design r11-seam-store-cells-loaders-p2 <design.md>`, which pushes refs/heads/design/r11-seam-store-cells-loaders-p2; that push is the return signal, and the design/r11-seam-store-cells-loaders-p2 tip is the SHA you hand off. You may push only to that ref. Open no pull request, push no handoff ref and write no delivery row. Your stop channel: a stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) pushes, by the same push-design command, a design.md whose first line is `Design blocked: <the refusing line>`, then the refusing command and its last lines; the dispatcher refuses a design reviewer over it.
Never write to any branch except your return refs.

Brief (snapshotted when this payload was rendered):
The remaining parts (1, 2, 3, 6, 7 in the design's section 7 order) of the approved store-cells loaders design; parts 0 and 4 merged as #4170. No designer is owed: the design is approved. Carried from R11-SEAM-store-cells-loaders (carry 0, the _A6_CELL_SPENT table, item 8b287256).

After: none

Carry 0: Moved from R11-SEAM-store-cells-loaders carry 0 (0-based at roster 82289008) by the orchestrator's CARRY-ONLY-OPEN routing, 2026-12-09, on the owner's standing ruling of 2026-12-04 that carries route to live groups (R11-SEAM-store-cells-loaders merged and takes no carry): R11-SEAM-store-cells-loaders-P2 owns the seam (no live group owns it, so it is a group of its own). Re-measure at your merge base. Text verbatim:

Moved from R11-SEAM-store-cells carry 0 (0-based at roster 63555d03e1) by the carry-reroute seat, 2026-12-04, on the owner's instruction of 2026-12-04 that carries are always routed to live groups (R11-SEAM-store-cells is carries-open and takes no carry). Measured at origin/main 034dbb7f0d: the table still holds the entries parts 1 to 3 and 5 to 7 own; part 4 removed the manual_plan ones. Re-measure at your own merge base and drop what main already answers. Text verbatim:

Moved from R11-INTAKE-R10-RESIDUE carry 176 (0-based at roster ae31cab3a2) by the round-11 architect, plan revision 7, on the owner's ruling of 2026-12-02 that nothing is deferred to round 12 (the orchestrator's un-deferral under mandate 6893738184). Text verbatim:

From #3714 (r11-outside-honest-metered-floor-p2), body item 8b287256: The 86 cell-only declarations recorded in `_A6_CELL_SPENT` cost other leaves through their real loaders at head 2469c526: each owes a `whole=` reason or a loader that keeps its neighbours. Control: the cell check refuses any such field missing from the table, and refuses a stale entry. Re-measure with `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (`RESULT domain_cell_spent`). This group is carries-open, so the carry goes to the intake group. Carry: R11-INTAKE-R10-RESIDUE (items 8b287256)
