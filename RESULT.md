Fix review: blocked 4d2b45880f581946117fc3b8cec153e648504571 stale-plant: an assignment by another thread between the deep copy and the stamp in _PreparedPlant.__init__ leaves the plant stale until the next assignment

Round 1. The brief gave no bus nonce, so none is stated. The head was re-read before publishing and had not moved. The harnesses in harness/ are the reviewer's own; the frontier script is the repository's.

## Blocking findings

1. **A stale plant under threads.** `_PreparedPlant.__init__` (zone_physics.py) deep-copies the parameters first and takes the stamp second. A field assigned between the two drops the old stamp, the plant then takes the new one, and its own copy holds the old value. The next steps match the stamp and never compare the parameters. With the edit placed in that window (harness/thread.py), all 10 houses stay stale in 2 of 8 fields each, except 2z-valve-wood in 1: buffer_tank_volume with tank_room_temp (unvalved) or max_electrical_power (valved). v12.0.0 is stale in none, because it compared the whole parameters every step.
   Reach: no executor call traced in the program hands a thread the live parameters; each copies them first (one, the debugger's fit download, was not traced to its model). So no wrong plan is shown in the running program today. It blocks because the brief names threads and says a stale plant anywhere is a block.
   Remedy: take the stamp before the copy.
   Carry: r13-step-speed
2. **A new exception under threads.** An assignment now removes `_stamp` from the parameters' `__dict__` and the next step puts it back, so the dict changes size while another thread's deep copy walks it: `RuntimeError: dictionary changed size during iteration`, 28 times in 2.0 million free-running steps at the head, 0 in 1.3 million at v12.0.0 (harness/crash.py, 45 s each). Same reach as finding 1. Moving the stamp line alone does not cure it (49 in 1.9 million).
   Remedy: `assign_dropping_stamp` writes a new token instead of popping the old one.
   Carry: r13-step-speed

Both remedies are two lines, in remedy.patch. With them: 0 exceptions in 2.0 million steps, no stale window in any house, the builder's four pins hold, output is bit-identical to v12.0.0 on the 600 cases below, and the step time is unchanged (8.3 us). The guard pins need a case for each; neither is seen by the present ones.

## Notes

Note: time: the slow-runner goal is not met at its worst reading. harness_headers.py reddens above 240 s of processor time (half of its 480 s bound). Frontier here, alternating: v12.0.0 158.9 and 157.6 s, head 123.3 and 119.3 s, a ratio of 0.77, same RESULT lines at both. Scaled: GitHub's 262 s becomes about 201 s, but its 342 s becomes about 262 s, still red. The builder's own ratio (136.7 / 185.1 = 0.74) gives about 253 s.
Carry: r13-step-speed
Note: gate: the builder's report is INCOMPLETE. It says its scoped gate failed one script, tests/golden.py, and that the comparison with the base is still running. Not re-run here. It must be answered before a merge.
Carry: r13-step-speed
Note: bypass: a write past `__setattr__` (`object.__setattr__` on the parameters, or into their `__dict__`) is now unseen, where v12.0.0 saw it. My search found no such write to the parameters in custom_components.
Carry: dismissed: no caller found
Note: whitespace: tests/features_model.py gains a stray third blank line, its only change.
Carry: dismissed: cosmetic only

## What was measured

1. Staleness, one thread (harness/stale.py): 12,921 comparisons with a fresh model on 10 houses: every compared field that has a test value assigned, assigned and set back, and through replace(); lists and the defrost table edited in place, also after being assigned, swapped for equal ones or shared; copy, deepcopy and pickle of parameters and of the model, edited on either side; two sets alternating; two models on one set; random walks. Stale: 0, apart from 16 in the bypass rows above.
   Power: with the stamp never dropped, the harness reports 760 stale. With the in-place watch blinded it reports nothing new: in the cases run, no step output depends on a prepared value of a watched container. So my in-place rows have no power over the watch; the builder's pins hold it by checking that the plant is remade.
2. Bit identity against v12.0.0 (harness/ident.py): 600 random cases, 10 houses of one to three zones: no valve, valve, direct slab, two tanks with wood, combi store, separate hot water; 12 chained steps and a batch each, half on one model walked through the houses. All digests equal, no errors.
3. One simulate_step, best of 7, three alternating rounds, us (v12.0.0 then head): one zone 13.7 to 13.8 / 8.3 to 8.4 (goal 9: met here); two zones 24.1 to 24.4 / 18.1 to 18.2; three zones 26.8 / 18.9 to 19.0; one zone with valve 82.3 to 82.8 / 76.7 to 76.9; three with valve 84.6 to 85.6 / 78.2 to 78.9.
4. Mutation: all 11 sites killed by the step-speed pins alone, unmutated control clean (harness/mut.sh; textual mutants from the ledger, not mutation_table.py). Structure ratchet passes: class_excess_loc 13989 and module_excess_loc 16677, each down by 1. That unit comes from two deleted blank lines, as the commit says. Join with main at 718a1296a75310becb712074a1a93a5ffbb8ff2e: merges without conflict, and the only production files that differ from main are the fix's two. No suite was run on the joined tree.
5. Simple and general: yes. One mechanism for every house, no branch by kind of house. The lone-step state copy is equal to copy.copy for ThermalState in all cases run.
