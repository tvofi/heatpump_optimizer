Fix review: merge f07477bfd77220a2243e3d0b3e582499d7c6aa5b

Delta reviewed: this branch's own commits after its stacked base 324ee832aae81a54ce0133ea46cbb16ec9301b94 (`handoff/r12-batch-a`). pending-ci: gate.

What was checked

- All eight changed production files, whole hunks, against the approved design ba2e807090. The one departure is sound: `_split_wood_energy` returns the split and the detector assigns it, so no function writes another owner's state.
- The design's three probes, unchanged, at the base and at this head:

| reading | base | this head | null, same at both |
|---|---|---|---|
| fade confidence after a 60 min step back | 1.6667 | 1.0 | 1.0 at 0 min, 0.6667 at 30 min |
| state age over spring, autumn and a January hour, min | 120, 0, 60 | 60, 60, 60 | the January hour |
| booleans kept of two | 2 | 0 | numbers and numeric text keep 2 |
| pump-origin kWh and fire share in a cycle without the pump heat, buffer, pump-tank or wood-top reading | 0 and 1.00 in all four | 6.38 and 0.29 in all four | no gap 6.94 and 0.23; separate tanks 0 and 1.00 |
| wood top unread for two hours | 0 and 1.00 | 6.38 and 0.29 | as above |
| probe and fit with a run stamped a day ahead | both wait | neither waits | a second probe an hour after a run is still refused |

- A split held through a long outage errs to the safe side: a fire that heated the tank meanwhile is credited less free heat, never more, and the held energy is capped by the tank's own.
- 17 pins are deleted. For 15 the pinned line is gone from the file. The other two pinned the memo guard of `dhw_inlet_reference`; the same text remains only in the sibling memo, and the inlet's own guard is a new line.
- The merge with the base has no hand resolution. The head merges without conflict with main 4230235a, batch B 4623d0ed, batch C at 7ead43eb and the money settlement at 4a90d7e9.
- No comment sentence over 40 words is gained. No policy file is touched by this delta.
- `tests/open_meteo.py` passes at this head on this machine.

Findings

- m1-1 (note). Ten other windows still outlast a clock set back, measured again here: for example the return-heating hold acts after 65 minutes instead of 5 with a 60 minute step, and `heat_energy._close` books 9.7 kWh to 1.42 hours where the null books 5.7. They are older than this branch and its body lists them. The `_close` one gives a learner a wrong number and should be first. Carry: R12-CLASS-CLOSE-PRODUCT
- m1-2 (note). `_fold_away` still reads a boolean as a number, left out with `coordinator.py` by the design. Carry: R12-SEAM-inputs-freshness-F
- m1-3 (note). The body dismisses five carries only because the check reads the round 11 list. They are real and need their round 12 groups; the first two are m1-1 and m1-2, the rest are the four findings without a text and the shared one-hour limit in `account_provenance`. Carry: R12-MOVE-M1-INPUT-BOUNDARY

Not run here: `tests/features_inputs.py`, `tests/features_actuation.py`, `tests/dst_checks.py`, `tests/config_flow_steps.py` (their new checks were read, not executed), `tests/entities.py`, `tests/features.py`, `tests/env_drift.py`, `tests/structure.py`, `tests/stress.py`, the closures, the mutants, the architecture score and the full gate.
