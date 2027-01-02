Fix done: 6a407a5f0d3ff32e03dae940ebb25a958358d17a

R13-SEAM-NOTICES, B1, B2 and the five further windows of the review at e93b801c1f. Branch handoff-wip/r13-notices-d. Main 307d9a2dff merges clean and is not merged here.

## Not met, and limits
- The review's f_rest.py frequency row still reads 5 / 65 / 185: it evaluates the old comparison itself, not the writer. Through `_command_frequency` it is 5 unstepped and 6 set back 3 h (a features_surface check).
- After a step a limit is counted from the first look past it, so it reads one look longer than unstepped, never the step longer.
- The scoped gate ran whole before the last three commits: 2 of 43 scripts failed (features.py, doc_claims.py), both repaired. Not re-run whole after: re-run at the head are features.py, features_dhw, features_surface, structure, entities, doc_claims, mutation_table.
- prepr.sh was not run (no pull request); red history not read (boxlint).
- By reading only: a held disinfection cycle's stall stop (running_cycle.stalled) still lasts a step longer. Carry: dismissed: the twelve-hour bound, now counted right, ends it

## Figures, at e93b801c1f and here (clock set back 3 h unless said)
- B1, f_unread.py: store unread at one start, notice gone for good before; up at both starts here. Null, store read: up at both, as before.
- B2, f_fault.py: writes 9 in 2 h, notice gone, ignored shown again before; 0 writes, notice up, ignored stays ignored here. f_clock7.py: hold let go 160 min before, 0 here. A fault not yet held: held after 190 min before, 15 here (unstepped 10).
- Ignored write sent again (pump_arbiter): 185 min before, 6 here (unstepped 5).
- Hot-water-only stretch ends (pump_arbiter): 271 before, 92 here (unstepped 91).
- Lost disinfection switch told (disinfection): 210 before, 31 here (unstepped 30).
- Frequency written again (coordinator): 185 before, 6 here (unstepped 5).
- Twelve-hour bound of a cycle (legionella, both sites): 15 h before, 13 h here (unstepped 12, hourly looks); a held boost stays held past it before, not here.
- Seven new checks in features_surface and features_dhw fail on e93b801c's code and pass here. Seven LINE_REVERT proofs, each PROOF.
- Null control: f_null.py, eight houses, three cycles, at e93b801c and this head: commands, payload, notices and stores equal but the fault log's start time, the run's wall clock.
- features.py 6456, entities 3535, doc_claims 493, surface 1525, DHW 228 pass; structure passes, no budget raised; `mutation_table.py --scope changed --max 0` rc 0, 10 sites pinned. Architecture score: dS +1.0028.

## What R13-MESSAGE-PATH must merge
`issues.set_issue` and `issues.up_now` are unchanged. `issues.settle`'s `latched()` now gives `(stands, store)` per notice, not a bool; any call it adds passes pairs. git merge-tree of 6b587fdfbd with this head is clean. Carry: R13-MESSAGE-PATH
