INCOMPLETE (product findings and repairs measured; test repairs and the full run to follow)

# judge-brc-features-model: head 820242c65bb0, base a5b4956115a9

Findings so far, worst first. Oracle for P1, P2 and P4: the batch of the same engine, harness/parity.py, 4500 random houses, base 0 differ, head 380 differ, repaired 0 differ (two seeds).

- **P1. One zone with two circuits and no valve loses every circuit's heat but the first, in the lone step** (`_step_unvalved_1z`). -10 C, 24 h: 16.64 C, batch 17.91, base 17.90.
- **P2. Radiators on both floors, no valve, calm weather: the lower floor never feels the outdoor air in the lone step** (`_eval_small_tuples` keeps one air column). 24 h at -10 C: 16.55 / 18.25 C, batch and base 15.75 / 17.11.
- **P3. The tank of a house without a valve no longer cools** (`_unvalved_flows` and both packers). 45 C, 48 h: 45.00; base (two zones) 31.67, closed form 31.69.
- **P4. Zone groups without a valve: the house's slab is averaged by floor area in the lone step, by mass in the batch.** Up to 0.57 K after one step.
- **P5. A lone step answers for the old house after a parameter is edited in place**; the prepared plant compares the parameters with themselves. 20.744 C, fresh model 20.134.
- **Open: `space_flow` is accepted and read nowhere.** Valved house, tank 45 C, flow 0: tank after a step base 44.90, head 21.23. Who sets it is being traced.
