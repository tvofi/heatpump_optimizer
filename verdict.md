Fix review: merge 2fee01b4ce21d9c3aea783e469363f43491c3a83
pending-ci: gate

Delta review of one commit on e27af03c614a (merge: `probe/pre-batch-outside-e27af03c-local`): the account of a run walks the hot-water tank alone, and walks it with the house only where the house moves it.

## Is it one physical fact, read in one place?

Yes. `tank_shared` is the only place that decides it, and both callers ask it. It reads the plant's own two properties, `dhw_store.combi` and `dhw_coil_active`. These are the same two the joint walk branches on when it lets the house's heat reach the tank. Without them the joint walk's tank step takes the hot-water draw, the outdoor air, the humidity, the drawn water and the compressor's level, and nothing of the house. The level counts only with the part-load derate, and there the account already read the tank at the hot-water draw's own level. So the lone walk is the same sum. No threshold, constant, option or special case is added.

## Attempt to break it

600 random plants, the tank as the account read it before against the tank it reads now (`ev/tankfuzz.py`). The draws add shapes the author's list may lack: a COP map, an outlet limit of 50 to 62 C, a charging offset, a wood tank without its coil, a coil whose wood tank is not read, a second heat source, measured room heat, no humidity and missing humidity values, half-hour steps, a tank from 5 to 68 C. One and two zones, every valve mode, with and without the derate.

- 0 of 600 differ, to the bit.
- 85 plants share their tank. In 80 of them the lone walk would have been wrong, so the rule is needed and is drawn where it belongs.

The explanations over the generality matrix are the author's run, still going when this was written, and are not repeated here.

## Mutants

The why-now section of tests/features_surface.py alone (7 checks; unmutated all pass), seven mutants of the new code (`ev/whymut.py`). Five fail it: sharing read from the combi store only, from the coil only, every tank walked with the house, the lone walk started 1 K warm, the draws left out.

## Notes

- Note: humidity-row: a mutant that leaves the humidity out of the lone walk passes that section. The bit-for-bit check calls `simulate_dhw_only` itself and not `planned_tank`. Calling `planned_tank` there pins the argument.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: derate-row: so does a mutant that reads a derated published plan at both circuits' level. The rule is older than this commit; the same row over `planned_tank` would pin it. I ran only this section, so another one may catch it.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY
- Note: place: `tank_shared` is a fact of the plant but sits in `dhw_charges.py`. Beside `combi_tank_active` and `dhw_coil_active` the next reader would find it.
  Carry: dismissed: placement only, one definition exists

## Still owed before the merge

- The matrix run of the explanations, null in every row, and tests/stress.py on a cloud box: the counted calls (1.025x) are the author's figure.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/features_surface.py as a whole, tests/stress.py, tests/entities.py, the generality matrix and the rest of the gate.
