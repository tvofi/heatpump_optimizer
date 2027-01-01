# State, review-r13-comfort-money
Base 4989674191, looked at to 28f623414d.
Done: the production diff read; a home's life through migration, load, cycle, rollback (`harness/life.py`, `harness/roll.py`, run from a tree root); F1 and F2 settled at d6a6c90442; the currency table equals the ECB's list of 15 December 2026, all 29 codes.
Done: `harness/rows.py`, 14 houses at both ends: the krona plans are the same bit for bit in all 14; euro and yen cost what the krona does, most added breach 0.025 K h.
Done: 45 of the designer's 50 houses at the head; `capacity_tariff_15min` spends 1.07 (EUR) and 1.20 (DKK), but `harness/cap15.py` shows its whole objective is lower than the krona's (72.77, 73.26, 73.52): heat left at the end, inside the solver tolerance the design states.
Done: 15 mutants by `harness/section.py` at 28f623414d: 14 killed by the #5184 checks; `comfort/per_currency` out of store_schema.py survives them and is being run against finite_boundary.py.
Running: the last houses, the finder's harness at both ends.
Next: the delta to the frozen head, scoped gate, mutation table, closures, body and docs.
