INCOMPLETE
Live review of R13-SEAM-HOLD-LEDGER. Newest head read and run: b0f0e2cc516aad77682c63b50a2ef86ff537d372; merge base with the write door e36625c8885d25c5cad923876b4cb0ef9ca2cd40. The head is not frozen, so there is no verdict.

Findings: 11 sent while the group was being built (FOUND.tsv): 7 blocking, 1 class open, 3 notes. All 11 are corrected and settled by my own runs. None is open and none is unsent.

What was asked, and the run that answers it. Base figures are from ef20ecc172 or ad56d666dc, the earlier merge bases.

1. Every exit gives back every kind of hold, to the person's value
- Finder's harnesses, base ef20ecc172 to head b0f0e2cc51: h1 left_live 8 to 0 and left_gone 14 to 0; h2 sibling_left 27 to 0 and retry_left 2 to 0; h4 stranded_cycles 24 to 0; h8 stranded_off_cycles 24 to 0. Their null controls are 0 at both ends.
- h6 not_back 0 and extra_writes 0 of 112 cells, h7 never_released 0, h10 and h11 0, at both ends (head fe25694682).
- h12, the census of every site, with its stop drive fitted to the new module: 0 latched, 0 not back, 63 of 73 sites run at 359fca9573 (base 66 of 75).
- p7, random house histories (passes, devices away, calls that fail or arrive late, reloads, stops, crashes, slots moved, swapped and cleared, options off): an entity left displaced in 55 of 400 at the base, 0 of 300 at f948debd20, 0 of 250 at 3134eacbff.
- p8, the same with a person's own changes, cooling and the fault alarm: 30 of 500 at the base end at a value only the optimizer put there. At the head 5 of 1950 (359fca9573 to 3134eacbff), each time the silent switch of a pump whose power switch the person has turned off: it waits until the pump is on, by design, and the base does the same.
- p10, the first write of every slot raises though it arrived: 0 of 48 left at both ends.

2. Migration
- p4: 510 stores of the old release, each met by a plan that runs on, at once, or after one more restart, then Off, disable or removal: 4590 runs. The old runs had crashed, stopped, been cut between a call and its save, or chosen Off with a device away. The old release had moved 2694 entities; 0 stay displaced, from v12.0.0 (last run at 3134eacbff) and from the candidate of v12.0.1, c30f79a4c5 (last run at f948debd20).

3. A device that is away or deleted
- p5 e1, a slot moved away and back while the first entity is silent: 0 of 34 wrong (base 10). p6 g6: a deleted entity gets the repair after seven days, a renamed number goes back to the person's value. p9 k4: the repair names the unit.

4. Two holds on one entity
- p5 e4: 0 of 30 left at both ends. p5 e5, two entities that trade slots while one is away: each goes back to the person's value; an entity now in the tank slot goes to the configured set-point, as at the base.

5. Nothing given back twice
- p6 g1: 1 write in 3 of 3. p5 e2: no unload timer runs on the loaded entry.

6. A house that uses none of it
- p6 g5: the same calls at both ends, no timer, equal stores but for the key night_before, gone from the pump duty store (fe25694682).
- The group's null control, recorded at ad56d666dc and compared at 359fca9573: 0 of 1296 houses moved; its --perturb moves 1296.

Budgets: max_class_loc 5423 to 5422, module_excess_loc 16617 to 16597; nothing raised.
Note: the hold record is saved 85 times over a day of 96 passes that send 325 writes, 11 times at the base; the arbiter's own record 131 times at both ends (p9 k5).
Note: a removal while the fault alarm is on leaves the mode and the silent switch as they stand, with a log line that names the value; the base does the same (p6 g3).
To run a probe: from the root of a tree, PYTHONPATH=tests/hastub python3 <this folder>/p9_cells.py. rig.py is the finder's. p4 first needs --old in the old release's tree.
Left: a frozen head and the verdict; the scoped gate, the mutation table and the closures; the bodies of the changed checks in tests/features_actuation.py, compared by name only; p4, p7, p8, h6, h7, h10 to h12 and the null control once more at the frozen head.
